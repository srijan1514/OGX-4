import React from 'react';
import { Shield, Sliders, Zap } from 'lucide-react';

export default function AutonomyBadge({ mode }) {
  const current = (mode || 'balanced').toLowerCase();

  if (current === 'supervised') {
    return (
      <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-blue-500/10 text-blue-600 dark:bg-blue-500/20 dark:text-blue-400 border border-blue-500/20">
        <Shield className="w-3.5 h-3.5" />
        Supervised Mode
      </span>
    );
  }
  if (current === 'high') {
    return (
      <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-purple-500/10 text-purple-600 dark:bg-purple-500/20 dark:text-purple-400 border border-purple-500/20">
        <Zap className="w-3.5 h-3.5" />
        Higher Autonomy
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-600 dark:bg-emerald-500/20 dark:text-emerald-400 border border-emerald-500/20">
      <Sliders className="w-3.5 h-3.5" />
      Balanced Mode
    </span>
  );
}
