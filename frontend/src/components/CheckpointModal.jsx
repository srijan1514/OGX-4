import React, { useState, useEffect } from 'react';
import { X, History, RotateCcw, ShieldAlert, Check } from 'lucide-react';
import { api } from '../api/client';

export default function CheckpointModal({ isOpen, onClose, sessionId, onRollbackSuccess }) {
  const [checkpoints, setCheckpoints] = useState([]);
  const [selectedCp, setSelectedCp] = useState(null);
  const [loading, setLoading] = useState(false);
  const [rollingBack, setRollingBack] = useState(false);

  useEffect(() => {
    if (isOpen && sessionId) {
      loadCheckpoints();
    }
  }, [isOpen, sessionId]);

  const loadCheckpoints = async () => {
    setLoading(true);
    try {
      const data = await api.getCheckpoints(sessionId);
      setCheckpoints(data || []);
      if (data && data.length > 0) {
        setSelectedCp(data[data.length - 1]);
      }
    } catch (err) {
      console.error('Failed to load checkpoints:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleRollback = async () => {
    if (!selectedCp) return;
    setRollingBack(true);
    try {
      await api.rollback(sessionId, selectedCp.checkpoint_num);
      onRollbackSuccess && onRollbackSuccess(selectedCp.checkpoint_num);
      onClose();
    } catch (err) {
      alert(`Rollback failed: ${err.message}`);
    } finally {
      setRollingBack(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm animate-fade-in">
      <div className="bg-white dark:bg-[#182030] rounded-2xl max-w-2xl w-full p-6 shadow-2xl border border-[#E5E5EA] dark:border-[#263348] flex flex-col max-h-[85vh]">
        <div className="flex items-center justify-between pb-4 border-b border-[#E5E5EA] dark:border-[#263348]">
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-xl bg-[#0071E3]/10 text-[#0071E3]">
              <History className="w-5 h-5" />
            </div>
            <div>
              <h3 className="font-bold text-lg text-[#1D1D1F] dark:text-white">Execution Checkpoints & Rollback</h3>
              <p className="text-xs text-[#86868B] dark:text-[#94A3B8]">Restore task plan and artifact state to any snapshot</p>
            </div>
          </div>
          <button onClick={onClose} className="p-1 rounded-lg text-[#86868B] hover:text-[#1D1D1F] dark:hover:text-white">
            <X className="w-5 h-5" />
          </button>
        </div>

        {loading ? (
          <div className="py-16 text-center text-xs text-[#86868B]">Loading checkpoint snapshots...</div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 my-4 overflow-y-auto flex-1">
            {/* List */}
            <div className="space-y-2 pr-1">
              <span className="text-[11px] font-bold uppercase tracking-wider text-[#86868B]">Available Snapshots</span>
              {checkpoints.length === 0 ? (
                <p className="text-xs text-[#86868B] py-4">No checkpoints recorded yet.</p>
              ) : (
                checkpoints.map((cp) => {
                  const isSelected = selectedCp && selectedCp.checkpoint_num === cp.checkpoint_num;
                  return (
                    <div
                      key={cp.checkpoint_num}
                      onClick={() => setSelectedCp(cp)}
                      className={`p-3 rounded-xl border cursor-pointer transition-all ${
                        isSelected
                          ? 'border-[#0071E3] bg-[#0071E3]/5 dark:bg-[#0071E3]/15'
                          : 'border-[#E5E5EA] dark:border-[#263348] hover:border-[#0071E3]/40'
                      }`}
                    >
                      <div className="flex justify-between items-center mb-1">
                        <span className="font-bold text-xs text-[#1D1D1F] dark:text-white">
                          Checkpoint #{cp.checkpoint_num}
                        </span>
                        <span className="text-[10px] px-1.5 py-0.5 rounded bg-black/5 dark:bg-white/10 font-mono">
                          {cp.status_snapshot}
                        </span>
                      </div>
                      <div className="flex justify-between text-[11px] text-[#86868B] dark:text-[#94A3B8]">
                        <span>Step: {cp.active_step_id || 'Init'}</span>
                        <span>Overrides: {cp.override_count}</span>
                      </div>
                      <span className="text-[10px] text-[#86868B]/70 block mt-1">
                        {new Date(cp.created_at).toLocaleTimeString()}
                      </span>
                    </div>
                  );
                })
              )}
            </div>

            {/* Preview Details */}
            <div className="p-4 rounded-xl bg-[#F5F5F7] dark:bg-[#121824] border border-[#E5E5EA] dark:border-[#263348] flex flex-col justify-between">
              {selectedCp ? (
                <div>
                  <h4 className="font-bold text-sm text-[#1D1D1F] dark:text-white mb-2">
                    Snapshot Details (Checkpoint #{selectedCp.checkpoint_num})
                  </h4>
                  <ul className="text-xs space-y-2 text-[#515154] dark:text-[#94A3B8]">
                    <li><strong>Status:</strong> {selectedCp.status_snapshot}</li>
                    <li><strong>Active Step:</strong> {selectedCp.active_step_id || 'Initial'}</li>
                    <li><strong>Human Overrides:</strong> {selectedCp.override_count}</li>
                    <li><strong>Approval Required:</strong> {selectedCp.require_approval ? 'Yes' : 'No'}</li>
                    <li><strong>Timestamp:</strong> {new Date(selectedCp.created_at).toLocaleString()}</li>
                  </ul>
                  <div className="mt-4 p-3 rounded-lg bg-amber-500/10 border border-amber-500/20 text-amber-700 dark:text-amber-400 text-xs flex items-start gap-2">
                    <ShieldAlert className="w-4 h-4 shrink-0 mt-0.5" />
                    <span>Rollback safely reverts the plan and artifact without data loss. An audit interaction will be recorded.</span>
                  </div>
                </div>
              ) : (
                <p className="text-xs text-[#86868B]">Select a checkpoint to preview.</p>
              )}

              <div className="pt-4 flex justify-end gap-2 border-t border-[#E5E5EA] dark:border-[#263348] mt-4">
                <button
                  onClick={onClose}
                  className="px-4 py-2 rounded-xl text-xs font-medium text-[#86868B] hover:bg-black/5 dark:hover:bg-white/5"
                >
                  Cancel
                </button>
                <button
                  onClick={handleRollback}
                  disabled={!selectedCp || rollingBack}
                  className="px-4 py-2 rounded-xl text-xs font-semibold bg-rose-600 text-white hover:bg-rose-700 disabled:opacity-50 flex items-center gap-1.5 shadow-sm"
                >
                  <RotateCcw className="w-3.5 h-3.5" />
                  {rollingBack ? 'Restoring...' : `Restore to #${selectedCp?.checkpoint_num}`}
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
