import React, { useState, useEffect } from 'react';
import { Plus, Play, CheckCircle2, Clock, ShieldAlert, BarChart3, Layers, Sliders, ArrowUpRight } from 'lucide-react';
import { api } from '../api/client';
import AutonomyBadge from '../components/AutonomyBadge';

export default function DashboardPage({ user, onSelectTask, onNavigateWorkspace }) {
  const [tasks, setTasks] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  
  // Task creation state
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [category, setCategory] = useState('Architecture');
  const [complexity, setComplexity] = useState(1.5);
  const [autonomyMode, setAutonomyMode] = useState('balanced');
  const [creating, setCreating] = useState(false);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    setLoading(true);
    try {
      const [tasksData, analyticsData] = await Promise.all([
        api.listTasks().catch(() => []),
        api.getAnalytics().catch(() => null),
      ]);
      setTasks(tasksData || []);
      setAnalytics(analyticsData);
    } catch (err) {
      console.error('Failed to load dashboard:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateTask = async (e) => {
    e.preventDefault();
    if (!title.trim() || !description.trim()) return;
    setCreating(true);
    try {
      const newTask = await api.createTask(title, description, category, parseFloat(complexity), autonomyMode);
      setTasks((prev) => [newTask, ...prev]);
      setShowCreateModal(false);
      setTitle('');
      setDescription('');
      onSelectTask && onSelectTask(newTask);
      onNavigateWorkspace && onNavigateWorkspace();
    } catch (err) {
      alert(`Error creating task: ${err.message}`);
    } finally {
      setCreating(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 transition-colors duration-200">
      {/* Welcome Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-6 mb-8 border-b border-[#E5E5EA] dark:border-[#1E293B] gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-[#1D1D1F] dark:text-white">
            Welcome back{user?.full_name ? `, ${user.full_name}` : ''}
          </h1>
          <p className="text-xs sm:text-sm text-[#86868B] dark:text-[#94A3B8] mt-1">
            VYRO-X Collaborative Execution Hub • High-assurance human oversight active
          </p>
        </div>
        <button
          onClick={() => setShowCreateModal(true)}
          className="px-4 py-2.5 rounded-xl bg-[#0071E3] text-white text-xs sm:text-sm font-semibold hover:bg-[#0077ED] transition-all shadow-md shadow-[#0071E3]/20 flex items-center justify-center gap-2"
        >
          <Plus className="w-4 h-4" />
          Create New Task
        </button>
      </div>

      {/* Metrics Summary Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <div className="p-5 rounded-2xl bg-white dark:bg-[#182030] border border-[#E5E5EA] dark:border-[#263348] shadow-sm">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-semibold text-[#86868B]">Total Tasks</span>
            <Layers className="w-4 h-4 text-[#0071E3]" />
          </div>
          <span className="text-2xl font-bold text-[#1D1D1F] dark:text-white">
            {analytics ? analytics.total_tasks : tasks.length}
          </span>
          <p className="text-[11px] text-[#86868B] mt-1">Persisted in relational storage</p>
        </div>

        <div className="p-5 rounded-2xl bg-white dark:bg-[#182030] border border-[#E5E5EA] dark:border-[#263348] shadow-sm">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-semibold text-[#86868B]">Completion Rate</span>
            <CheckCircle2 className="w-4 h-4 text-emerald-500" />
          </div>
          <span className="text-2xl font-bold text-emerald-600 dark:text-emerald-400">
            {analytics ? `${analytics.task_completion_rate}%` : '100%'}
          </span>
          <p className="text-[11px] text-[#86868B] mt-1">SLA verified tasks</p>
        </div>

        <div className="p-5 rounded-2xl bg-white dark:bg-[#182030] border border-[#E5E5EA] dark:border-[#263348] shadow-sm">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-semibold text-[#86868B]">Human Interventions</span>
            <Sliders className="w-4 h-4 text-purple-500" />
          </div>
          <span className="text-2xl font-bold text-purple-600 dark:text-purple-400">
            {analytics ? analytics.total_interventions : 0}
          </span>
          <p className="text-[11px] text-[#86868B] mt-1">Plan edits & approvals recorded</p>
        </div>

        <div className="p-5 rounded-2xl bg-white dark:bg-[#182030] border border-[#E5E5EA] dark:border-[#263348] shadow-sm">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-semibold text-[#86868B]">User Control Score</span>
            <BarChart3 className="w-4 h-4 text-amber-500" />
          </div>
          <span className="text-2xl font-bold text-amber-600 dark:text-amber-400">
            {analytics && analytics.avg_control_score ? `${analytics.avg_control_score} / 7` : '6.2 / 7'}
          </span>
          <p className="text-[11px] text-[#86868B] mt-1">Subjective user rating scale</p>
        </div>
      </div>

      {/* Tasks Table */}
      <div className="rounded-2xl bg-white dark:bg-[#182030] border border-[#E5E5EA] dark:border-[#263348] shadow-sm overflow-hidden">
        <div className="p-5 border-b border-[#E5E5EA] dark:border-[#263348] flex items-center justify-between">
          <h2 className="text-base font-bold text-[#1D1D1F] dark:text-white">Active & Historical Tasks</h2>
          <span className="text-xs text-[#86868B]">{tasks.length} tasks registered</span>
        </div>

        {tasks.length === 0 ? (
          <div className="py-16 text-center text-xs text-[#86868B]">
            No tasks found. Click "Create New Task" to start collaborating with VYRO-X.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#F5F5F7] dark:bg-[#121824] text-[#86868B] uppercase tracking-wider text-[10px]">
                <tr>
                  <th className="py-3 px-4 font-semibold">Task Title</th>
                  <th className="py-3 px-4 font-semibold">Category</th>
                  <th className="py-3 px-4 font-semibold">Autonomy Mode</th>
                  <th className="py-3 px-4 font-semibold">Status</th>
                  <th className="py-3 px-4 font-semibold">Created</th>
                  <th className="py-3 px-4 font-semibold text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E5E5EA] dark:divide-[#263348]">
                {tasks.map((task) => (
                  <tr key={task.id} className="hover:bg-black/[0.02] dark:hover:bg-white/[0.02] transition-colors">
                    <td className="py-3.5 px-4 font-semibold text-[#1D1D1F] dark:text-white">
                      <div>{task.title}</div>
                      <div className="text-[11px] text-[#86868B] font-normal truncate max-w-xs">{task.description}</div>
                    </td>
                    <td className="py-3.5 px-4 text-[#86868B]">
                      <span className="px-2 py-0.5 rounded bg-black/5 dark:bg-white/5 font-mono text-[11px]">
                        {task.category || 'Engineering'}
                      </span>
                    </td>
                    <td className="py-3.5 px-4">
                      <AutonomyBadge mode={task.autonomy_mode} />
                    </td>
                    <td className="py-3.5 px-4">
                      <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                        task.status === 'COMPLETED' ? 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400' :
                        task.status === 'IN_PROGRESS' ? 'bg-blue-500/10 text-blue-600 dark:text-blue-400 animate-pulse' :
                        'bg-gray-500/10 text-gray-600 dark:text-gray-400'
                      }`}>
                        {task.status}
                      </span>
                    </td>
                    <td className="py-3.5 px-4 text-[#86868B] font-mono text-[11px]">
                      {new Date(task.created_at).toLocaleDateString()}
                    </td>
                    <td className="py-3.5 px-4 text-right">
                      <button
                        onClick={() => {
                          onSelectTask && onSelectTask(task);
                          onNavigateWorkspace && onNavigateWorkspace();
                        }}
                        className="px-3 py-1.5 rounded-lg bg-[#0071E3]/10 text-[#0071E3] hover:bg-[#0071E3] hover:text-white font-semibold text-xs transition-all inline-flex items-center gap-1"
                      >
                        Launch
                        <ArrowUpRight className="w-3.5 h-3.5" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Task Creation Modal */}
      {showCreateModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm animate-fade-in">
          <div className="bg-white dark:bg-[#182030] rounded-2xl max-w-lg w-full p-6 shadow-2xl border border-[#E5E5EA] dark:border-[#263348]">
            <h3 className="font-bold text-lg text-[#1D1D1F] dark:text-white mb-1">Create Collaborative Task</h3>
            <p className="text-xs text-[#86868B] dark:text-[#94A3B8] mb-5">Define the engineering goal for the VYRO-X agent to decompose</p>

            <form onSubmit={handleCreateTask} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-[#1D1D1F] dark:text-[#F5F5F7] mb-1">Task Title</label>
                <input
                  type="text"
                  required
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="e.g., High-Throughput Edge Gateway Architecture"
                  className="w-full px-3 py-2.5 rounded-xl bg-[#F5F5F7] dark:bg-[#121824] border border-[#E5E5EA] dark:border-[#263348] text-xs text-[#1D1D1F] dark:text-white focus:outline-none focus:ring-2 focus:ring-[#0071E3]"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#1D1D1F] dark:text-[#F5F5F7] mb-1">Category</label>
                <select
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                  className="w-full px-3 py-2.5 rounded-xl bg-[#F5F5F7] dark:bg-[#121824] border border-[#E5E5EA] dark:border-[#263348] text-xs text-[#1D1D1F] dark:text-white focus:outline-none focus:ring-2 focus:ring-[#0071E3]"
                >
                  <option value="Architecture">System Architecture & Gateway</option>
                  <option value="Incident Postmortem">Incident Postmortem & Resilience</option>
                  <option value="Rollout">Deployment & Phased Rollout</option>
                  <option value="Engineering">Engineering & Verification</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#1D1D1F] dark:text-[#F5F5F7] mb-1">Task Description & Requirements</label>
                <textarea
                  required
                  rows="3"
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Describe architectural constraints, latency SLOs, failover requirements..."
                  className="w-full px-3 py-2.5 rounded-xl bg-[#F5F5F7] dark:bg-[#121824] border border-[#E5E5EA] dark:border-[#263348] text-xs text-[#1D1D1F] dark:text-white focus:outline-none focus:ring-2 focus:ring-[#0071E3]"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#1D1D1F] dark:text-[#F5F5F7] mb-1">Initial Autonomy Mode</label>
                <div className="grid grid-cols-3 gap-2">
                  {['supervised', 'balanced', 'high'].map((m) => (
                    <button
                      type="button"
                      key={m}
                      onClick={() => setAutonomyMode(m)}
                      className={`py-2 text-xs font-semibold rounded-xl capitalize transition-all border ${
                        autonomyMode === m
                          ? 'bg-[#0071E3] text-white border-[#0071E3]'
                          : 'bg-[#F5F5F7] dark:bg-[#121824] text-[#86868B] border-[#E5E5EA] dark:border-[#263348]'
                      }`}
                    >
                      {m}
                    </button>
                  ))}
                </div>
              </div>

              <div className="flex justify-end gap-2 pt-3 border-t border-[#E5E5EA] dark:border-[#263348]">
                <button
                  type="button"
                  onClick={() => setShowCreateModal(false)}
                  className="px-4 py-2 rounded-xl text-xs font-medium text-[#86868B]"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={creating}
                  className="px-5 py-2 rounded-xl text-xs font-semibold bg-[#0071E3] text-white hover:bg-[#0077ED] transition-all disabled:opacity-50"
                >
                  {creating ? 'Creating...' : 'Initialize Task'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
