import React from 'react';
import { ArrowRight, ShieldCheck, Cpu, Sliders, GitBranch, History, FileText, CheckCircle2, Lock, Zap } from 'lucide-react';

export default function LandingPage({ onGetStarted, onOpenWorkspace }) {
  return (
    <div className="min-h-screen bg-[#FBFBFD] dark:bg-[#0B0F17] text-[#1D1D1F] dark:text-[#F5F5F7] transition-colors duration-200">
      {/* Hero Section */}
      <section className="relative pt-20 pb-24 overflow-hidden text-center px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-[#0071E3]/10 text-[#0071E3] dark:bg-[#0071E3]/20 dark:text-[#38BDF8] mb-6">
          <Zap className="w-3.5 h-3.5" />
          The Next Generation Collaborative Agent Workspace
        </div>
        
        <h1 className="text-4xl sm:text-6xl lg:text-7xl font-extrabold tracking-tight leading-[1.08] mb-6">
          Work with AI. <br className="hidden sm:inline" />
          <span className="bg-gradient-to-r from-[#0071E3] via-[#0EA5E9] to-[#6366F1] bg-clip-text text-transparent">
            Stay in Control.
          </span>
        </h1>
        
        <p className="text-lg sm:text-xl text-[#86868B] dark:text-[#94A3B8] font-normal max-w-2xl mx-auto mb-10 leading-relaxed">
          <strong>VYRO-X</strong> transforms traditional prompt-and-response AI interactions into an interactive, transparent, adaptive, and human-controlled execution environment.
        </p>

        <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
          <button
            onClick={onOpenWorkspace}
            className="w-full sm:w-auto px-7 py-3.5 rounded-full bg-[#0071E3] text-white font-semibold text-sm hover:bg-[#0077ED] transition-all shadow-lg shadow-[#0071E3]/25 flex items-center justify-center gap-2 group"
          >
            Launch Collaborative Workspace
            <ArrowRight className="w-4 h-4 group-hover:translate-x-0.5 transition-transform" />
          </button>
          <button
            onClick={onGetStarted}
            className="w-full sm:w-auto px-7 py-3.5 rounded-full bg-black/5 dark:bg-white/10 hover:bg-black/10 dark:hover:bg-white/15 text-sm font-semibold transition-all border border-[#E5E5EA] dark:border-[#1E293B]"
          >
            Create Free Account
          </button>
        </div>

        {/* Tagline Badge */}
        <p className="mt-8 text-xs font-medium tracking-wide uppercase text-[#86868B] dark:text-[#64748B]">
          Official Tagline: Human Intelligence. Agent Evolution.
        </p>
      </section>

      {/* Interactive Product Preview Mockup */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 pb-24">
        <div className="rounded-3xl p-2 sm:p-3 bg-gradient-to-b from-[#E5E5EA] to-[#D1D1D6] dark:from-[#1E293B] dark:to-[#0F172A] shadow-2xl">
          <div className="rounded-2xl bg-white dark:bg-[#0B0F17] overflow-hidden border border-black/5 dark:border-white/5">
            {/* Header bar */}
            <div className="h-10 px-4 bg-[#F5F5F7] dark:bg-[#121824] border-b border-[#E5E5EA] dark:border-[#1E293B] flex items-center justify-between text-xs text-[#86868B]">
              <div className="flex items-center gap-2">
                <div className="w-3 h-3 rounded-full bg-red-400"></div>
                <div className="w-3 h-3 rounded-full bg-amber-400"></div>
                <div className="w-3 h-3 rounded-full bg-emerald-400"></div>
                <span className="ml-2 font-mono text-[11px] font-medium text-[#1D1D1F] dark:text-[#94A3B8]">vyrox://workspace/T1-architecture</span>
              </div>
              <span className="px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 font-semibold text-[10px]">
                LIVE AGENT CONNECTED
              </span>
            </div>

            {/* Split pane preview */}
            <div className="grid grid-cols-1 md:grid-cols-12 min-h-[380px]">
              {/* Left Pane (40%) */}
              <div className="md:col-span-5 p-5 border-r border-[#E5E5EA] dark:border-[#1E293B] bg-[#FAFAFC] dark:bg-[#0E1420] flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between mb-3">
                    <span className="text-xs font-bold text-[#1D1D1F] dark:text-white uppercase tracking-wider">Live Agent Plan</span>
                    <span className="text-[10px] px-2 py-0.5 rounded-full bg-[#0071E3]/15 text-[#0071E3] font-bold">5 Steps</span>
                  </div>
                  <div className="space-y-2">
                    <div className="p-3 rounded-xl bg-white dark:bg-[#182030] border border-[#0071E3] shadow-sm">
                      <div className="flex justify-between items-center text-xs font-bold text-[#1D1D1F] dark:text-white mb-1">
                        <span>1. Ingress & Edge Topology</span>
                        <span className="text-[10px] text-emerald-500 font-semibold">94% High</span>
                      </div>
                      <p className="text-[11px] text-[#86868B]">Envoy edge proxies, TLS 1.3 termination, rate limiting.</p>
                    </div>
                    <div className="p-3 rounded-xl bg-white dark:bg-[#182030] border border-amber-500/40">
                      <div className="flex justify-between items-center text-xs font-bold text-[#1D1D1F] dark:text-white mb-1">
                        <span>2. Stateful Session Protocol</span>
                        <span className="text-[10px] text-amber-500 font-semibold">76% Review</span>
                      </div>
                      <p className="text-[11px] text-[#86868B]">SSE streaming, zero-copy buffer pools, async queues.</p>
                    </div>
                    <div className="p-3 rounded-xl bg-white dark:bg-[#182030] border border-[#E5E5EA] dark:border-[#263348] opacity-60">
                      <div className="flex justify-between items-center text-xs font-medium text-[#1D1D1F] dark:text-white mb-1">
                        <span>3. Distributed Caching</span>
                        <span className="text-[10px] text-[#86868B]">Pending</span>
                      </div>
                    </div>
                  </div>
                </div>
                <div className="pt-3 border-t border-[#E5E5EA] dark:border-[#1E293B] flex items-center justify-between text-[11px] text-[#86868B]">
                  <span>Autonomy: <strong>Balanced</strong></span>
                  <span className="text-emerald-500 font-semibold">Approval Gated</span>
                </div>
              </div>

              {/* Right Pane (60%) */}
              <div className="md:col-span-7 p-6 bg-white dark:bg-[#0B0F17] flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between pb-3 mb-4 border-b border-[#E5E5EA] dark:border-[#1E293B]">
                    <span className="text-xs font-bold text-[#1D1D1F] dark:text-white uppercase tracking-wider">Shared Living Artifact</span>
                    <span className="text-[10px] px-2 py-0.5 rounded bg-blue-500/10 text-blue-600 dark:text-blue-400 font-semibold">
                      Jointly Modified (v3)
                    </span>
                  </div>
                  <h3 className="text-lg font-bold text-[#1D1D1F] dark:text-white mb-2">High-Throughput Edge Gateway Spec</h3>
                  <p className="text-xs text-[#515154] dark:text-[#94A3B8] leading-relaxed mb-4">
                    The edge ingress layer terminates incoming client TLS 1.3 handshakes using eBPF packet acceleration. Requests are throttled using token-bucket rate limiting backed by Redis cluster state.
                  </p>
                  <div className="p-3 rounded-xl bg-[#F5F5F7] dark:bg-[#121824] border border-[#E5E5EA] dark:border-[#1E293B] text-xs font-mono text-[#0071E3] dark:text-[#38BDF8]">
                    ✔ Checkpoint #2 auto-saved • Reversible with zero state corruption
                  </div>
                </div>
                <div className="pt-4 flex items-center justify-between">
                  <span className="text-xs text-[#86868B]">Agent generating Step 2...</span>
                  <span className="px-3 py-1 rounded-lg bg-[#0071E3] text-white text-xs font-semibold cursor-pointer" onClick={onOpenWorkspace}>
                    Open Interactive Workspace
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Core Principles & Features */}
      <section className="py-20 bg-[#F5F5F7] dark:bg-[#121824] transition-colors duration-200">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto mb-16">
            <h2 className="text-3xl sm:text-4xl font-bold tracking-tight mb-4">
              Human-Agent Collaboration, Perfected.
            </h2>
            <p className="text-sm sm:text-base text-[#86868B] dark:text-[#94A3B8]">
              Replace rigid prompt-and-wait silos with real-time dynamic intervention, transparent reasoning, and full rollback control.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="p-7 rounded-3xl bg-white dark:bg-[#182030] border border-[#E5E5EA] dark:border-[#263348] shadow-sm hover:shadow-md transition-shadow">
              <div className="w-12 h-12 rounded-2xl bg-[#0071E3]/10 text-[#0071E3] flex items-center justify-center mb-5">
                <Sliders className="w-6 h-6" />
              </div>
              <h3 className="text-lg font-bold text-[#1D1D1F] dark:text-white mb-2">Live Plan Decomposition</h3>
              <p className="text-xs sm:text-sm text-[#86868B] dark:text-[#94A3B8] leading-relaxed">
                Watch tasks decompose into concrete, confidence-scored steps. Expand, reorder, lock, or edit plan instructions on the fly.
              </p>
            </div>

            <div className="p-7 rounded-3xl bg-white dark:bg-[#182030] border border-[#E5E5EA] dark:border-[#263348] shadow-sm hover:shadow-md transition-shadow">
              <div className="w-12 h-12 rounded-2xl bg-emerald-500/10 text-emerald-600 flex items-center justify-center mb-5">
                <History className="w-6 h-6" />
              </div>
              <h3 className="text-lg font-bold text-[#1D1D1F] dark:text-white mb-2">Checkpoints & Rollback</h3>
              <p className="text-xs sm:text-sm text-[#86868B] dark:text-[#94A3B8] leading-relaxed">
                Every step generates immutable snapshots. Roll back to any prior checkpoint to preserve completed work and safely branch ideas.
              </p>
            </div>

            <div className="p-7 rounded-3xl bg-white dark:bg-[#182030] border border-[#E5E5EA] dark:border-[#263348] shadow-sm hover:shadow-md transition-shadow">
              <div className="w-12 h-12 rounded-2xl bg-purple-500/10 text-purple-600 flex items-center justify-center mb-5">
                <ShieldCheck className="w-6 h-6" />
              </div>
              <h3 className="text-lg font-bold text-[#1D1D1F] dark:text-white mb-2">Adaptive Autonomy</h3>
              <p className="text-xs sm:text-sm text-[#86868B] dark:text-[#94A3B8] leading-relaxed">
                Configurable Supervised, Balanced, and High autonomy tiers. Machine learning analyzes interaction frequency to calibrate oversight.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Trust & Transparency Section */}
      <section className="py-20 max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
        <h2 className="text-2xl sm:text-3xl font-bold mb-4">Complete Transparency. Zero Black Boxes.</h2>
        <p className="text-sm text-[#86868B] dark:text-[#94A3B8] max-w-xl mx-auto mb-10">
          VYRO-X never overrides human decisions. Locked steps remain locked, sensitive actions require approval, and all telemetry is stored persistently.
        </p>

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-left">
          <div className="p-4 rounded-2xl bg-[#F5F5F7] dark:bg-[#121824] border border-[#E5E5EA] dark:border-[#1E293B]">
            <CheckCircle2 className="w-5 h-5 text-emerald-500 mb-2" />
            <h4 className="font-bold text-xs">Deterministic Fallbacks</h4>
            <p className="text-[11px] text-[#86868B]">Guaranteed uptime with simulated engine fallback.</p>
          </div>
          <div className="p-4 rounded-2xl bg-[#F5F5F7] dark:bg-[#121824] border border-[#E5E5EA] dark:border-[#1E293B]">
            <Lock className="w-5 h-5 text-[#0071E3] mb-2" />
            <h4 className="font-bold text-xs">User-Level Isolation</h4>
            <p className="text-[11px] text-[#86868B]">Strict relational database security and JWT auth.</p>
          </div>
          <div className="p-4 rounded-2xl bg-[#F5F5F7] dark:bg-[#121824] border border-[#E5E5EA] dark:border-[#1E293B]">
            <GitBranch className="w-5 h-5 text-purple-500 mb-2" />
            <h4 className="font-bold text-xs">Cooperative Interrupt</h4>
            <p className="text-[11px] text-[#86868B]">Pause and resume anytime without data loss.</p>
          </div>
          <div className="p-4 rounded-2xl bg-[#F5F5F7] dark:bg-[#121824] border border-[#E5E5EA] dark:border-[#1E293B]">
            <FileText className="w-5 h-5 text-amber-500 mb-2" />
            <h4 className="font-bold text-xs">Full Version Control</h4>
            <p className="text-[11px] text-[#86868B]">Audit trail of every agent and human contribution.</p>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-[#E5E5EA] dark:border-[#1E293B] py-12 text-center text-xs text-[#86868B]">
        <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-4">
          <span className="font-bold text-sm text-[#1D1D1F] dark:text-white">VYRO-X</span>
          <p>© 2026 VYRO-X. All rights reserved. Human Intelligence. Agent Evolution.</p>
          <div className="flex gap-4">
            <span className="hover:underline cursor-pointer" onClick={onOpenWorkspace}>Workspace</span>
            <span className="hover:underline cursor-pointer" onClick={onGetStarted}>Account</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
