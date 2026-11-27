import React, { useState, useEffect, useRef } from 'react';
import {
  Play, Pause, Octagon, CheckCircle2, XCircle, RotateCcw, Lock, Unlock,
  Edit2, Maximize2, Download, ArrowUp, ArrowDown, Shield, Sliders, Zap,
  FileText, History, Star, Eye, Code, Check
} from 'lucide-react';
import { API_BASE_URL } from '../config';
import { api } from '../api/client';
import ConfidenceBadge from '../components/ConfidenceBadge';
import AutonomyBadge from '../components/AutonomyBadge';
import CheckpointModal from '../components/CheckpointModal';
import TaskEvaluationModal from '../components/TaskEvaluationModal';

export default function WorkspacePage({ selectedTask, user }) {
  const [taskId, setTaskId] = useState(selectedTask?.id || 'T1');
  const [taskTitle, setTaskTitle] = useState(selectedTask?.title || 'High-Throughput Edge Gateway Architecture');
  const [taskPrompt, setTaskPrompt] = useState(selectedTask?.description || 'Design high-throughput edge gateway architecture with rate-limiting and TLS 1.3');
  
  const [sessionId, setSessionId] = useState(null);
  const [sessionStatus, setSessionStatus] = useState('idle'); // idle, RUNNING, PAUSED, AWAITING_APPROVAL, COMPLETED, INTERRUPTED
  const [autonomyMode, setAutonomyMode] = useState(selectedTask?.autonomy_mode || 'balanced');
  const [requireApproval, setRequireApproval] = useState(false);
  const [overrideCount, setOverrideCount] = useState(0);
  const [activeStepId, setActiveStepId] = useState(null);
  
  // Plan steps & Artifact
  const [steps, setSteps] = useState([]);
  const [artifactContent, setArtifactContent] = useState('');
  const [artifactVersion, setArtifactVersion] = useState(1);
  const [artifactAuthor, setArtifactAuthor] = useState('agent'); // agent, user, hybrid
  
  // Inline Step Editing
  const [editingStepKey, setEditingStepKey] = useState(null);
  const [editStepTitle, setEditStepTitle] = useState('');
  const [editStepInstruction, setEditStepInstruction] = useState('');

  // Artifact View/Edit mode
  const [isEditingArtifact, setIsEditingArtifact] = useState(false);
  const [artifactDraft, setArtifactDraft] = useState('');

  // Modals
  const [showCheckpointModal, setShowCheckpointModal] = useState(false);
  const [showEvaluationModal, setShowEvaluationModal] = useState(false);
  
  // Status toast
  const [toastMessage, setToastMessage] = useState('VYRO-X Collaborative Workspace ready.');

  const eventSourceRef = useRef(null);

  useEffect(() => {
    if (selectedTask) {
      setTaskId(selectedTask.id);
      setTaskTitle(selectedTask.title);
      setTaskPrompt(selectedTask.description);
      setAutonomyMode(selectedTask.autonomy_mode || 'balanced');
    }
  }, [selectedTask]);

  // Clean up EventSource
  useEffect(() => {
    return () => {
      if (eventSourceRef.current) {
        eventSourceRef.current.close();
      }
    };
  }, []);

  const connectSSE = (sessId) => {
    if (eventSourceRef.current) {
      eventSourceRef.current.close();
    }

    const sseUrl = `${API_BASE_URL}/api/stream/${sessId}`;
    const es = new EventSource(sseUrl);
    eventSourceRef.current = es;

    es.addEventListener('plan_update', (e) => {
      try {
        const data = JSON.parse(e.data);
        if (data.steps) setSteps(data.steps);
        if (data.status) setSessionStatus(data.status);
        if (data.active_step_id !== undefined) setActiveStepId(data.active_step_id);
        if (data.autonomy_mode) setAutonomyMode(data.autonomy_mode);
        if (data.require_approval !== undefined) setRequireApproval(data.require_approval);
        if (data.override_count !== undefined) setOverrideCount(data.override_count);
      } catch (err) {
        console.error('Failed to parse plan_update:', err);
      }
    });

    es.addEventListener('artifact_patch', (e) => {
      try {
        const patch = JSON.parse(e.data);
        if (patch.full_content) {
          setArtifactContent(patch.full_content);
          setArtifactDraft(patch.full_content);
        } else if (patch.content) {
          setArtifactContent((prev) => prev + `\n\n---\n\n## ${patch.section_title}\n\n${patch.content}`);
          setArtifactDraft((prev) => prev + `\n\n---\n\n## ${patch.section_title}\n\n${patch.content}`);
        }
        if (patch.version) setArtifactVersion(patch.version);
        if (patch.author_type) setArtifactAuthor(patch.author_type);
        setToastMessage(`Artifact updated for step: ${patch.section_title || patch.step_id}`);
      } catch (err) {
        console.error('Failed to parse artifact_patch:', err);
      }
    });

    es.addEventListener('interrupt_ack', (e) => {
      try {
        const data = JSON.parse(e.data);
        setSessionStatus(data.status || 'PAUSED');
        setToastMessage(`Execution ${data.status.toLowerCase()}. System state preserved.`);
      } catch {
        setSessionStatus('PAUSED');
      }
    });

    es.addEventListener('autonomy_mode', (e) => {
      try {
        const data = JSON.parse(e.data);
        setSessionStatus(data.status || 'AWAITING_APPROVAL');
        setRequireApproval(true);
        setToastMessage(data.reason || 'Human approval required before proceeding.');
      } catch {
        setSessionStatus('AWAITING_APPROVAL');
      }
    });

    es.addEventListener('done', (e) => {
      setSessionStatus('COMPLETED');
      setActiveStepId(null);
      setToastMessage('Task completed successfully! All steps generated and verified.');
      setShowEvaluationModal(true); // Prompt rating
    });

    es.onerror = () => {
      // Reconnect handled automatically by EventSource
    };
  };

  const handleStartSession = async () => {
    try {
      setToastMessage('Decomposing task and initializing stateful agent session...');
      const data = await api.startSession(taskId, taskPrompt, autonomyMode);
      setSessionId(data.session_id);
      setSessionStatus(data.status || 'RUNNING');
      setSteps(data.steps || []);
      setOverrideCount(data.override_count || 0);
      setRequireApproval(data.require_approval || false);
      connectSSE(data.session_id);
      setToastMessage(`Session ${data.session_id.slice(0, 8)}... initialized. Streaming execution.`);
    } catch (err) {
      alert(`Failed to start session: ${err.message}`);
    }
  };

  const handlePauseResume = async () => {
    if (!sessionId) return;
    try {
      if (sessionStatus === 'RUNNING') {
        await api.pauseSession(sessionId);
        setSessionStatus('PAUSED');
        setToastMessage('Execution paused by user.');
      } else {
        await api.resumeSession(sessionId);
        setSessionStatus('RUNNING');
        setToastMessage('Execution resumed from current checkpoint.');
      }
    } catch (err) {
      console.error('Pause/Resume error:', err);
    }
  };

  const handleInterrupt = async () => {
    if (!sessionId) return;
    try {
      await api.interruptSession(sessionId);
      setSessionStatus('INTERRUPTED');
      setToastMessage('Immediate cooperative interrupt triggered. Progress preserved.');
    } catch (err) {
      console.error('Interrupt error:', err);
    }
  };

  const handleApprove = async () => {
    if (!sessionId) return;
    try {
      await api.approveStep(sessionId, activeStepId || 'current');
      setSessionStatus('RUNNING');
      setToastMessage('Step approved by human oversight. Agent proceeding.');
    } catch (err) {
      console.error('Approve error:', err);
    }
  };

  const handleReject = async () => {
    if (!sessionId) return;
    const reason = prompt('Please enter feedback or reason for rejecting this step:');
    if (reason === null) return;
    try {
      await api.rejectStep(sessionId, activeStepId || 'current', reason);
      setSessionStatus('PAUSED');
      setToastMessage('Step rejected. Step paused for human modification.');
    } catch (err) {
      console.error('Reject error:', err);
    }
  };

  const handleLockStep = async (stepKey, currentLocked) => {
    if (!sessionId) return;
    try {
      await api.lockStep(sessionId, stepKey, !currentLocked);
      setSteps((prev) =>
        prev.map((s) => (s.step_id === stepKey ? { ...s, locked: !currentLocked } : s))
      );
      setToastMessage(`Step ${stepKey} lock set to ${!currentLocked}. Agent cannot modify locked steps.`);
    } catch (err) {
      console.error('Lock step error:', err);
    }
  };

  const handleExpandStep = async (stepKey) => {
    if (!sessionId) return;
    try {
      await api.expandStep(sessionId, stepKey);
      setToastMessage(`Expanded step ${stepKey} into granular execution sub-steps.`);
      // Reload session details to get updated steps
      const updated = await api.getSession(sessionId);
      if (updated.steps) setSteps(updated.steps);
    } catch (err) {
      console.error('Expand step error:', err);
    }
  };

  const handleSaveStepEdit = async (stepKey) => {
    if (!sessionId) return;
    try {
      await api.editStep(sessionId, stepKey, editStepTitle, editStepInstruction);
      setSteps((prev) =>
        prev.map((s) =>
          s.step_id === stepKey
            ? { ...s, title: editStepTitle || s.title, instruction: editStepInstruction || s.instruction }
            : s
        )
      );
      setEditingStepKey(null);
      setOverrideCount((prev) => prev + 1);
      setToastMessage(`Step ${stepKey} edited. Human override recorded.`);
    } catch (err) {
      console.error('Step edit error:', err);
    }
  };

  const handleMoveStep = async (index, direction) => {
    if (!sessionId) return;
    const targetIndex = index + direction;
    if (targetIndex < 0 || targetIndex >= steps.length) return;
    const newSteps = [...steps];
    const temp = newSteps[index];
    newSteps[index] = newSteps[targetIndex];
    newSteps[targetIndex] = temp;
    setSteps(newSteps);
    try {
      await api.reorderSteps(sessionId, newSteps.map((s) => s.step_id));
      setToastMessage('Step sequence reordered safely.');
    } catch (err) {
      console.error('Reorder error:', err);
    }
  };

  const handleAutonomyChange = async (newMode) => {
    setAutonomyMode(newMode);
    if (sessionId) {
      try {
        await api.updateAutonomy(sessionId, newMode);
        setToastMessage(`Autonomy calibrated to ${newMode} mode.`);
      } catch (err) {
        console.error('Autonomy update error:', err);
      }
    }
  };

  const handleSaveArtifact = async () => {
    if (!sessionId) return;
    try {
      await api.editArtifact(sessionId, 'full_document', artifactDraft);
      setArtifactContent(artifactDraft);
      setIsEditingArtifact(false);
      setArtifactAuthor('hybrid');
      setArtifactVersion((prev) => prev + 1);
      setToastMessage('Shared artifact saved persistently. Revision recorded.');
    } catch (err) {
      alert(`Failed to save artifact: ${err.message}`);
    }
  };

  const handleDownloadArtifact = () => {
    const blob = new Blob([artifactContent || `# ${taskTitle}\n\n*No content generated yet.*`], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `vyrox_artifact_${taskId}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleRollbackSuccess = (cpNum) => {
    setToastMessage(`State rolled back to checkpoint #${cpNum}. Plan and artifact reverted.`);
    if (sessionId) {
      api.getSession(sessionId).then((s) => {
        if (s.steps) setSteps(s.steps);
        if (s.artifact) {
          setArtifactContent(s.artifact.content);
          setArtifactDraft(s.artifact.content);
          setArtifactVersion(s.artifact.version);
        }
        if (s.status) setSessionStatus(s.status);
      });
    }
  };

  return (
    <div className="flex flex-col h-[calc(100vh-4rem)] bg-[#FBFBFD] dark:bg-[#0B0F17] text-[#1D1D1F] dark:text-[#F5F5F7] overflow-hidden transition-colors duration-200">
      {/* Top Execution Control Bar */}
      <div className="h-16 px-4 sm:px-6 border-b border-[#E5E5EA] dark:border-[#1E293B] bg-white dark:bg-[#0E1420] flex items-center justify-between shrink-0 gap-3">
        {/* Left: Task Info & Status */}
        <div className="flex items-center gap-3 overflow-hidden">
          <div className="truncate">
            <div className="flex items-center gap-2">
              <h2 className="font-bold text-sm sm:text-base text-[#1D1D1F] dark:text-white truncate max-w-xs sm:max-w-md">
                {taskTitle}
              </h2>
              <span className="text-[10px] px-2 py-0.5 rounded font-mono bg-black/5 dark:bg-white/10 text-[#86868B] shrink-0">
                {taskId}
              </span>
            </div>
            <div className="flex items-center gap-2 mt-0.5 text-xs text-[#86868B]">
              <span className="flex items-center gap-1">
                <span className={`w-2 h-2 rounded-full ${
                  sessionStatus === 'RUNNING' ? 'bg-blue-500 animate-pulse' :
                  sessionStatus === 'AWAITING_APPROVAL' ? 'bg-amber-500 animate-ping' :
                  sessionStatus === 'COMPLETED' ? 'bg-emerald-500' :
                  sessionStatus === 'INTERRUPTED' || sessionStatus === 'PAUSED' ? 'bg-amber-500' :
                  'bg-gray-400'
                }`}></span>
                Status: <strong>{sessionStatus}</strong>
              </span>
              <span>•</span>
              <span>Overrides: <strong>{overrideCount}</strong></span>
            </div>
          </div>
        </div>

        {/* Center: Autonomy Tier Selector */}
        <div className="hidden lg:flex items-center gap-1 bg-[#F5F5F7] dark:bg-[#182030] p-1 rounded-xl border border-[#E5E5EA] dark:border-[#263348]">
          <span className="text-[11px] font-semibold text-[#86868B] px-2">Autonomy:</span>
          {['supervised', 'balanced', 'high'].map((mode) => (
            <button
              key={mode}
              onClick={() => handleAutonomyChange(mode)}
              className={`px-2.5 py-1 rounded-lg text-xs font-semibold capitalize transition-all ${
                autonomyMode === mode
                  ? 'bg-white dark:bg-[#0071E3] text-[#1D1D1F] dark:text-white shadow-sm'
                  : 'text-[#86868B] hover:text-[#1D1D1F] dark:hover:text-white'
              }`}
            >
              {mode}
            </button>
          ))}
        </div>

        {/* Right: Real Execution Controls */}
        <div className="flex items-center gap-2 shrink-0">
          {!sessionId || sessionStatus === 'idle' ? (
            <button
              onClick={handleStartSession}
              className="px-4 py-2 rounded-xl bg-[#0071E3] text-white text-xs font-semibold hover:bg-[#0077ED] transition-all flex items-center gap-1.5 shadow-md shadow-[#0071E3]/25"
            >
              <Play className="w-3.5 h-3.5 fill-white" />
              Start Execution
            </button>
          ) : (
            <>
              {/* Approval Button when gated */}
              {sessionStatus === 'AWAITING_APPROVAL' && (
                <div className="flex items-center gap-1.5">
                  <button
                    onClick={handleApprove}
                    className="px-3.5 py-2 rounded-xl bg-emerald-600 text-white text-xs font-bold hover:bg-emerald-700 transition-all flex items-center gap-1.5 shadow-md shadow-emerald-600/30 animate-pulse"
                  >
                    <CheckCircle2 className="w-4 h-4" />
                    Approve Step
                  </button>
                  <button
                    onClick={handleReject}
                    className="px-2.5 py-2 rounded-xl bg-rose-500/15 text-rose-600 dark:text-rose-400 text-xs font-semibold hover:bg-rose-500/25 transition-all flex items-center gap-1"
                    title="Reject Step"
                  >
                    <XCircle className="w-4 h-4" />
                  </button>
                </div>
              )}

              {/* Pause / Resume */}
              <button
                onClick={handlePauseResume}
                className="px-3 py-2 rounded-xl bg-black/5 dark:bg-white/10 hover:bg-black/10 dark:hover:bg-white/15 text-xs font-semibold transition-all flex items-center gap-1.5"
                title={sessionStatus === 'RUNNING' ? 'Pause Agent' : 'Resume Agent'}
              >
                {sessionStatus === 'RUNNING' ? (
                  <>
                    <Pause className="w-3.5 h-3.5" />
                    <span className="hidden sm:inline">Pause</span>
                  </>
                ) : (
                  <>
                    <Play className="w-3.5 h-3.5 fill-current" />
                    <span className="hidden sm:inline">Resume</span>
                  </>
                )}
              </button>

              {/* Interrupt Button */}
              <button
                onClick={handleInterrupt}
                disabled={sessionStatus !== 'RUNNING'}
                className="px-3 py-2 rounded-xl bg-amber-500/15 text-amber-700 dark:text-amber-400 text-xs font-semibold hover:bg-amber-500/25 disabled:opacity-40 transition-all flex items-center gap-1"
                title="Immediate Cooperative Interrupt"
              >
                <Octagon className="w-3.5 h-3.5" />
                <span className="hidden md:inline">Interrupt</span>
              </button>

              {/* Checkpoints & Rollback */}
              <button
                onClick={() => setShowCheckpointModal(true)}
                className="px-3 py-2 rounded-xl bg-black/5 dark:bg-white/10 hover:bg-black/10 dark:hover:bg-white/15 text-xs font-semibold transition-all flex items-center gap-1.5"
                title="View Checkpoints & Rollback"
              >
                <History className="w-3.5 h-3.5" />
                <span className="hidden lg:inline">Checkpoints</span>
              </button>

              {/* Evaluation Rating Modal */}
              <button
                onClick={() => setShowEvaluationModal(true)}
                className="px-3 py-2 rounded-xl bg-purple-500/10 text-purple-600 dark:text-purple-400 hover:bg-purple-500/20 text-xs font-semibold transition-all flex items-center gap-1.5"
                title="Rate Task (1-7 Effort, Trust, Control)"
              >
                <Star className="w-3.5 h-3.5" />
                <span className="hidden xl:inline">Rate</span>
              </button>
            </>
          )}
        </div>
      </div>

      {/* Split-Pane Main Body */}
      <div className="flex-1 grid grid-cols-1 md:grid-cols-12 overflow-hidden">
        {/* LEFT PANEL — LIVE AGENT PLAN (42%) */}
        <div className="md:col-span-5 border-r border-[#E5E5EA] dark:border-[#1E293B] bg-[#FAFAFC] dark:bg-[#0D131F] flex flex-col overflow-hidden">
          <div className="p-4 border-b border-[#E5E5EA] dark:border-[#1E293B] flex items-center justify-between shrink-0">
            <div className="flex items-center gap-2">
              <span className="text-xs font-bold uppercase tracking-wider text-[#1D1D1F] dark:text-white">
                Live Agent Plan
              </span>
              <span className="text-[11px] font-bold px-2 py-0.5 rounded-full bg-[#0071E3]/15 text-[#0071E3]">
                {steps.length} Steps
              </span>
            </div>
            {requireApproval && (
              <span className="text-[10px] font-bold text-amber-600 dark:text-amber-400 bg-amber-500/15 px-2 py-0.5 rounded-full">
                Human-in-the-Loop Active
              </span>
            )}
          </div>

          {/* Steps List */}
          <div className="flex-1 p-4 space-y-3 overflow-y-auto">
            {steps.length === 0 ? (
              <div className="py-20 text-center text-xs text-[#86868B]">
                Plan not generated yet. Click "Start Execution" above to decompose this task into structured steps.
              </div>
            ) : (
              steps.map((step, idx) => {
                const isActive = activeStepId === step.step_id;
                const isEditing = editingStepKey === step.step_id;

                return (
                  <div
                    key={step.step_id}
                    className={`rounded-2xl p-4 border transition-all ${
                      isActive
                        ? 'border-[#0071E3] bg-white dark:bg-[#182030] shadow-md ring-1 ring-[#0071E3]'
                        : step.locked
                        ? 'border-amber-500/40 bg-amber-500/[0.03] dark:bg-amber-500/[0.06]'
                        : 'border-[#E5E5EA] dark:border-[#263348] bg-white dark:bg-[#141B28]'
                    }`}
                  >
                    {isEditing ? (
                      /* Inline Step Editor */
                      <div className="space-y-2">
                        <input
                          type="text"
                          value={editStepTitle}
                          onChange={(e) => setEditStepTitle(e.target.value)}
                          className="w-full px-2.5 py-1.5 text-xs font-bold rounded-lg border border-[#0071E3] bg-[#F5F5F7] dark:bg-[#121824] text-[#1D1D1F] dark:text-white"
                        />
                        <textarea
                          rows="2"
                          value={editStepInstruction}
                          onChange={(e) => setEditStepInstruction(e.target.value)}
                          className="w-full px-2.5 py-1.5 text-xs rounded-lg border border-[#E5E5EA] dark:border-[#263348] bg-[#F5F5F7] dark:bg-[#121824] text-[#1D1D1F] dark:text-white"
                        />
                        <div className="flex justify-end gap-1.5">
                          <button
                            onClick={() => setEditingStepKey(null)}
                            className="px-2.5 py-1 text-xs text-[#86868B]"
                          >
                            Cancel
                          </button>
                          <button
                            onClick={() => handleSaveStepEdit(step.step_id)}
                            className="px-3 py-1 bg-[#0071E3] text-white text-xs font-semibold rounded-lg"
                          >
                            Save Step
                          </button>
                        </div>
                      </div>
                    ) : (
                      /* Normal Step View */
                      <>
                        <div className="flex items-start justify-between gap-2 mb-2">
                          <div className="flex items-center gap-2">
                            <span className="w-5 h-5 rounded-full bg-black/5 dark:bg-white/10 flex items-center justify-center font-bold text-[10px] text-[#86868B]">
                              {idx + 1}
                            </span>
                            <h4 className="font-bold text-xs sm:text-sm text-[#1D1D1F] dark:text-white">
                              {step.title}
                            </h4>
                          </div>
                          <ConfidenceBadge confidence={step.confidence} />
                        </div>

                        <p className="text-xs text-[#515154] dark:text-[#94A3B8] leading-relaxed mb-3">
                          {step.instruction}
                        </p>

                        {/* Step Controls Bar */}
                        <div className="flex items-center justify-between pt-2 border-t border-[#E5E5EA] dark:border-[#263348] text-xs">
                          <div className="flex items-center gap-1.5">
                            <span className={`text-[10px] px-2 py-0.5 rounded font-semibold capitalize ${
                              step.status === 'completed' ? 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400' :
                              step.status === 'in_progress' ? 'bg-blue-500/10 text-blue-600 dark:text-blue-400 animate-pulse' :
                              step.status === 'paused' ? 'bg-amber-500/10 text-amber-600 dark:text-amber-400' :
                              'bg-gray-500/10 text-gray-500'
                            }`}>
                              {step.status}
                            </span>
                            {step.locked && (
                              <span className="text-[10px] text-amber-600 dark:text-amber-400 font-semibold flex items-center gap-0.5">
                                <Lock className="w-3 h-3" /> Locked
                              </span>
                            )}
                          </div>

                          {/* Quick Action Icons */}
                          <div className="flex items-center gap-1">
                            {/* Reorder Up/Down */}
                            <button
                              onClick={() => handleMoveStep(idx, -1)}
                              disabled={idx === 0}
                              className="p-1 text-[#86868B] hover:text-[#1D1D1F] dark:hover:text-white disabled:opacity-20"
                              title="Move Up"
                            >
                              <ArrowUp className="w-3.5 h-3.5" />
                            </button>
                            <button
                              onClick={() => handleMoveStep(idx, 1)}
                              disabled={idx === steps.length - 1}
                              className="p-1 text-[#86868B] hover:text-[#1D1D1F] dark:hover:text-white disabled:opacity-20"
                              title="Move Down"
                            >
                              <ArrowDown className="w-3.5 h-3.5" />
                            </button>

                            {/* Lock Toggle */}
                            <button
                              onClick={() => handleLockStep(step.step_id, step.locked)}
                              className={`p-1 transition-colors ${
                                step.locked ? 'text-amber-500' : 'text-[#86868B] hover:text-[#1D1D1F] dark:hover:text-white'
                              }`}
                              title={step.locked ? 'Unlock Step' : 'Lock Step (Prevent Agent Modification)'}
                            >
                              {step.locked ? <Lock className="w-3.5 h-3.5" /> : <Unlock className="w-3.5 h-3.5" />}
                            </button>

                            {/* Expand into Sub-steps */}
                            <button
                              onClick={() => handleExpandStep(step.step_id)}
                              className="p-1 text-[#86868B] hover:text-[#0071E3] transition-colors"
                              title="Decompose / Expand Step into Granular Sub-steps"
                            >
                              <Maximize2 className="w-3.5 h-3.5" />
                            </button>

                            {/* Edit Step */}
                            <button
                              onClick={() => {
                                setEditingStepKey(step.step_id);
                                setEditStepTitle(step.title);
                                setEditStepInstruction(step.instruction);
                              }}
                              className="p-1 text-[#86868B] hover:text-[#0071E3] transition-colors"
                              title="Edit Step Instructions"
                            >
                              <Edit2 className="w-3.5 h-3.5" />
                            </button>
                          </div>
                        </div>
                      </>
                    )}
                  </div>
                );
              })
            )}
          </div>
        </div>

        {/* RIGHT PANEL — SHARED LIVING ARTIFACT (58%) */}
        <div className="md:col-span-7 bg-white dark:bg-[#0B0F17] flex flex-col overflow-hidden">
          {/* Artifact Header */}
          <div className="p-4 border-b border-[#E5E5EA] dark:border-[#1E293B] flex items-center justify-between shrink-0">
            <div className="flex items-center gap-2">
              <span className="text-xs font-bold uppercase tracking-wider text-[#1D1D1F] dark:text-white">
                Shared Living Artifact
              </span>
              <span className="text-[10px] px-2 py-0.5 rounded font-semibold bg-blue-500/10 text-blue-600 dark:text-blue-400">
                v{artifactVersion} • {artifactAuthor === 'user' ? 'User-Edited' : artifactAuthor === 'hybrid' ? 'Jointly Modified' : 'AI-Generated'}
              </span>
            </div>

            <div className="flex items-center gap-2">
              <button
                onClick={() => setIsEditingArtifact(!isEditingArtifact)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all flex items-center gap-1.5 ${
                  isEditingArtifact
                    ? 'bg-[#0071E3] text-white shadow-sm'
                    : 'bg-black/5 dark:bg-white/10 text-[#515154] dark:text-[#94A3B8] hover:text-[#1D1D1F] dark:hover:text-white'
                }`}
              >
                {isEditingArtifact ? (
                  <>
                    <Eye className="w-3.5 h-3.5" />
                    Preview
                  </>
                ) : (
                  <>
                    <Edit2 className="w-3.5 h-3.5" />
                    Edit Artifact
                  </>
                )}
              </button>

              <button
                onClick={handleDownloadArtifact}
                className="px-3 py-1.5 rounded-lg bg-black/5 dark:bg-white/10 hover:bg-black/10 dark:hover:bg-white/15 text-[#515154] dark:text-[#94A3B8] hover:text-[#1D1D1F] dark:hover:text-white text-xs font-semibold transition-all flex items-center gap-1.5"
                title="Export Final Artifact as Markdown"
              >
                <Download className="w-3.5 h-3.5" />
                Export (.md)
              </button>
            </div>
          </div>

          {/* Artifact Content Area */}
          <div className="flex-1 p-6 overflow-y-auto">
            {isEditingArtifact ? (
              <div className="h-full flex flex-col">
                <div className="mb-2 flex items-center justify-between">
                  <span className="text-xs text-[#86868B]">Editing shared document in Markdown...</span>
                  <button
                    onClick={handleSaveArtifact}
                    className="px-4 py-1.5 rounded-lg bg-[#0071E3] text-white text-xs font-semibold hover:bg-[#0077ED] flex items-center gap-1"
                  >
                    <Check className="w-3.5 h-3.5" />
                    Save Changes
                  </button>
                </div>
                <textarea
                  value={artifactDraft}
                  onChange={(e) => setArtifactDraft(e.target.value)}
                  className="flex-1 w-full p-4 rounded-xl bg-[#F5F5F7] dark:bg-[#121824] border border-[#E5E5EA] dark:border-[#263348] text-xs font-mono text-[#1D1D1F] dark:text-white focus:outline-none focus:ring-2 focus:ring-[#0071E3]"
                />
              </div>
            ) : (
              <div className="prose dark:prose-invert max-w-none text-xs sm:text-sm text-[#1D1D1F] dark:text-[#F5F5F7] space-y-4">
                {artifactContent ? (
                  <div className="whitespace-pre-wrap leading-relaxed font-sans">
                    {artifactContent}
                  </div>
                ) : (
                  <div className="py-24 text-center text-[#86868B] text-xs">
                    No artifact content generated yet. The agent will collaboratively write and update this document as plan steps execute.
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Persistent Toast Status Bar */}
      <div className="h-8 px-4 bg-[#F5F5F7] dark:bg-[#0E1420] border-t border-[#E5E5EA] dark:border-[#1E293B] flex items-center justify-between text-[11px] text-[#86868B] shrink-0 font-mono">
        <span className="truncate">▶ {toastMessage}</span>
        <span className="hidden sm:inline text-[10px] text-emerald-600 dark:text-emerald-400 font-bold">
          Zero-Crash Resilient Engine Active
        </span>
      </div>

      {/* Modals */}
      <CheckpointModal
        isOpen={showCheckpointModal}
        onClose={() => setShowCheckpointModal(false)}
        sessionId={sessionId}
        onRollbackSuccess={handleRollbackSuccess}
      />

      <TaskEvaluationModal
        isOpen={showEvaluationModal}
        onClose={() => setShowEvaluationModal(false)}
        taskId={taskId}
        sessionId={sessionId}
        onSubmitted={() => setToastMessage('Task ratings successfully submitted.')}
      />
    </div>
  );
}
