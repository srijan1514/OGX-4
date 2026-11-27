import React from 'react';
import { ShieldCheck, AlertTriangle, AlertCircle } from 'lucide-react';

export default function ConfidenceBadge({ confidence }) {
  const conf = typeof confidence === 'number' ? confidence : 0.85;
  const pct = Math.round(conf * 100);

  if (conf >= 0.8) {
    return (
      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-medium bg-emerald-500/10 text-emerald-600 dark:bg-emerald-500/20 dark:text-emerald-400 border border-emerald-500/20">
        <ShieldCheck className="w-3 h-3" />
        {pct}% High
      </span>
    );
  }
  if (conf >= 0.5) {
    return (
      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-medium bg-amber-500/10 text-amber-600 dark:bg-amber-500/20 dark:text-amber-400 border border-amber-500/20">
        <AlertTriangle className="w-3 h-3" />
        {pct}% Medium
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-medium bg-rose-500/10 text-rose-600 dark:bg-rose-500/20 dark:text-rose-400 border border-rose-500/20">
      <AlertCircle className="w-3 h-3" />
      {pct}% Low
    </span>
  );
}
