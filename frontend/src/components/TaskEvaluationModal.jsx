import React, { useState } from 'react';
import { X, CheckCircle, Sliders, Shield, Heart } from 'lucide-react';
import { api } from '../api/client';

export default function TaskEvaluationModal({ isOpen, onClose, taskId, sessionId, onSubmitted }) {
  const [effortScore, setEffortScore] = useState(3.0);
  const [trustScore, setTrustScore] = useState(6.0);
  const [controlScore, setControlScore] = useState(6.0);
  const [comments, setComments] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [success, setSuccess] = useState(false);

  if (!isOpen) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsSubmitting(true);
    try {
      await api.submitFeedback({
        task_id: taskId || 'T1',
        agent_session_id: sessionId,
        effort_score: parseFloat(effortScore),
        trust_score: parseFloat(trustScore),
        control_score: parseFloat(controlScore),
        comments,
      });
      setSuccess(true);
      setTimeout(() => {
        setIsSubmitting(false);
        setSuccess(false);
        onSubmitted && onSubmitted();
        onClose();
      }, 1200);
    } catch (err) {
      alert(`Feedback submission failed: ${err.message}`);
      setIsSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm animate-fade-in">
      <div className="bg-white dark:bg-[#182030] rounded-2xl max-w-lg w-full p-6 shadow-2xl border border-[#E5E5EA] dark:border-[#263348]">
        <div className="flex items-center justify-between pb-4 border-b border-[#E5E5EA] dark:border-[#263348]">
          <div>
            <h3 className="font-bold text-lg text-[#1D1D1F] dark:text-white">Task Evaluation & Collaboration Metrics</h3>
            <p className="text-xs text-[#86868B] dark:text-[#94A3B8]">Rate your experience collaborating with VYRO-X</p>
          </div>
          <button onClick={onClose} className="p-1 rounded-lg text-[#86868B] hover:text-[#1D1D1F] dark:hover:text-white">
            <X className="w-5 h-5" />
          </button>
        </div>

        {success ? (
          <div className="py-12 flex flex-col items-center justify-center text-center">
            <CheckCircle className="w-12 h-12 text-emerald-500 mb-3 animate-bounce" />
            <h4 className="font-bold text-lg text-emerald-600 dark:text-emerald-400">Ratings Recorded Successfully</h4>
            <p className="text-xs text-[#86868B] dark:text-[#94A3B8]">Your feedback feeds the adaptive evaluation framework.</p>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="mt-5 space-y-5">
            {/* User Effort (1-7) */}
            <div>
              <div className="flex justify-between items-center mb-1.5">
                <label className="text-xs font-semibold text-[#1D1D1F] dark:text-[#F5F5F7] flex items-center gap-1.5">
                  <Sliders className="w-3.5 h-3.5 text-[#0071E3]" />
                  Human Effort (1: Minimal &rarr; 7: Exhaustive)
                </label>
                <span className="text-xs font-bold text-[#0071E3] bg-[#0071E3]/10 dark:bg-[#0071E3]/20 px-2 py-0.5 rounded">
                  {effortScore} / 7
                </span>
              </div>
              <input
                type="range"
                min="1"
                max="7"
                step="0.5"
                value={effortScore}
                onChange={(e) => setEffortScore(e.target.value)}
                className="w-full accent-[#0071E3]"
              />
            </div>

            {/* Subjective Trust (1-7) */}
            <div>
              <div className="flex justify-between items-center mb-1.5">
                <label className="text-xs font-semibold text-[#1D1D1F] dark:text-[#F5F5F7] flex items-center gap-1.5">
                  <Shield className="w-3.5 h-3.5 text-emerald-500" />
                  Subjective Trust (1: Skeptical &rarr; 7: Complete Trust)
                </label>
                <span className="text-xs font-bold text-emerald-600 bg-emerald-500/10 px-2 py-0.5 rounded">
                  {trustScore} / 7
                </span>
              </div>
              <input
                type="range"
                min="1"
                max="7"
                step="0.5"
                value={trustScore}
                onChange={(e) => setTrustScore(e.target.value)}
                className="w-full accent-emerald-500"
              />
            </div>

            {/* Perceived Control (1-7) */}
            <div>
              <div className="flex justify-between items-center mb-1.5">
                <label className="text-xs font-semibold text-[#1D1D1F] dark:text-[#F5F5F7] flex items-center gap-1.5">
                  <Heart className="w-3.5 h-3.5 text-purple-500" />
                  Perceived Control (1: No Control &rarr; 7: Absolute Control)
                </label>
                <span className="text-xs font-bold text-purple-600 bg-purple-500/10 px-2 py-0.5 rounded">
                  {controlScore} / 7
                </span>
              </div>
              <input
                type="range"
                min="1"
                max="7"
                step="0.5"
                value={controlScore}
                onChange={(e) => setControlScore(e.target.value)}
                className="w-full accent-purple-500"
              />
            </div>

            {/* Qualitative Comments */}
            <div>
              <label className="block text-xs font-medium text-[#86868B] dark:text-[#94A3B8] mb-1">
                Collaboration Notes & Observations (Optional)
              </label>
              <textarea
                rows="3"
                value={comments}
                onChange={(e) => setComments(e.target.value)}
                placeholder="Describe interventions, confidence calibration, or suggestions..."
                className="w-full rounded-xl p-2.5 text-xs bg-[#F5F5F7] dark:bg-[#121824] border border-[#E5E5EA] dark:border-[#263348] text-[#1D1D1F] dark:text-white focus:outline-none focus:ring-2 focus:ring-[#0071E3]"
              />
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={onClose}
                className="px-4 py-2 rounded-xl text-xs font-medium text-[#86868B] hover:bg-black/5 dark:hover:bg-white/5"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={isSubmitting}
                className="px-5 py-2 rounded-xl text-xs font-semibold bg-[#0071E3] text-white hover:bg-[#0077ED] transition-all disabled:opacity-50"
              >
                {isSubmitting ? 'Recording...' : 'Submit Evaluation'}
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}
