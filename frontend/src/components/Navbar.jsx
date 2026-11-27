import React from 'react';
import { Layers, Activity, BarChart2, Shield, User, LogOut, Sun, Moon } from 'lucide-react';
import { authStorage } from '../api/client';

export default function Navbar({ activePage, setActivePage, isDark, setIsDark, user, onLogout }) {
  return (
    <header className="sticky top-0 z-50 glass-nav border-b border-[#E5E5EA] dark:border-[#1E293B] bg-[#FBFBFD]/80 dark:bg-[#0B0F17]/85 transition-colors duration-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        {/* Brand */}
        <div className="flex items-center gap-3 cursor-pointer" onClick={() => setActivePage('landing')}>
          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-[#0071E3] to-[#38BDF8] flex items-center justify-center text-white shadow-md shadow-[#0071E3]/20">
            <Layers className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="font-bold text-lg tracking-tight text-[#1D1D1F] dark:text-white">VYRO-X</span>
              <span className="text-[10px] font-semibold tracking-wider uppercase px-1.5 py-0.5 rounded-full bg-[#0071E3]/10 text-[#0071E3] dark:bg-[#0071E3]/25 dark:text-[#38BDF8]">
                Enterprise
              </span>
            </div>
            <p className="text-[11px] text-[#86868B] dark:text-[#94A3B8] hidden sm:block">Human Intelligence. Agent Evolution.</p>
          </div>
        </div>

        {/* Navigation Tabs */}
        <nav className="flex items-center gap-1 sm:gap-2">
          <button
            onClick={() => setActivePage('landing')}
            className={`px-3 py-1.5 rounded-lg text-xs sm:text-sm font-medium transition-all ${
              activePage === 'landing'
                ? 'bg-[#0071E3] text-white shadow-sm'
                : 'text-[#515154] dark:text-[#94A3B8] hover:text-[#1D1D1F] dark:hover:text-white hover:bg-black/5 dark:hover:bg-white/5'
            }`}
          >
            Overview
          </button>
          <button
            onClick={() => setActivePage('workspace')}
            className={`px-3 py-1.5 rounded-lg text-xs sm:text-sm font-medium transition-all flex items-center gap-1.5 ${
              activePage === 'workspace'
                ? 'bg-[#0071E3] text-white shadow-sm'
                : 'text-[#515154] dark:text-[#94A3B8] hover:text-[#1D1D1F] dark:hover:text-white hover:bg-black/5 dark:hover:bg-white/5'
            }`}
          >
            <Activity className="w-3.5 h-3.5" />
            Workspace
          </button>
          <button
            onClick={() => setActivePage('dashboard')}
            className={`px-3 py-1.5 rounded-lg text-xs sm:text-sm font-medium transition-all ${
              activePage === 'dashboard'
                ? 'bg-[#0071E3] text-white shadow-sm'
                : 'text-[#515154] dark:text-[#94A3B8] hover:text-[#1D1D1F] dark:hover:text-white hover:bg-black/5 dark:hover:bg-white/5'
            }`}
          >
            Dashboard
          </button>
          <button
            onClick={() => setActivePage('analytics')}
            className={`px-3 py-1.5 rounded-lg text-xs sm:text-sm font-medium transition-all flex items-center gap-1.5 ${
              activePage === 'analytics'
                ? 'bg-[#0071E3] text-white shadow-sm'
                : 'text-[#515154] dark:text-[#94A3B8] hover:text-[#1D1D1F] dark:hover:text-white hover:bg-black/5 dark:hover:bg-white/5'
            }`}
          >
            <BarChart2 className="w-3.5 h-3.5" />
            Analytics
          </button>
        </nav>

        {/* Right side: Theme toggle & Auth */}
        <div className="flex items-center gap-2.5">
          <button
            onClick={() => setIsDark(!isDark)}
            className="p-2 rounded-xl text-[#86868B] hover:text-[#1D1D1F] dark:text-[#94A3B8] dark:hover:text-white hover:bg-black/5 dark:hover:bg-white/5 transition-colors"
            title="Toggle Theme"
          >
            {isDark ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
          </button>

          {user ? (
            <div className="flex items-center gap-2 pl-2 border-l border-[#E5E5EA] dark:border-[#1E293B]">
              <div className="w-7 h-7 rounded-full bg-[#0071E3]/15 text-[#0071E3] dark:text-[#38BDF8] flex items-center justify-center font-semibold text-xs">
                {user.full_name ? user.full_name.charAt(0).toUpperCase() : 'U'}
              </div>
              <span className="text-xs font-medium text-[#1D1D1F] dark:text-[#F5F5F7] hidden md:inline">
                {user.full_name}
              </span>
              <button
                onClick={onLogout}
                className="p-1.5 text-[#86868B] hover:text-red-500 transition-colors"
                title="Log out"
              >
                <LogOut className="w-4 h-4" />
              </button>
            </div>
          ) : (
            <button
              onClick={() => setActivePage('auth')}
              className="px-3.5 py-1.5 text-xs font-semibold rounded-lg bg-[#0071E3] text-white hover:bg-[#0077ED] transition-all shadow-sm"
            >
              Sign In
            </button>
          )}
        </div>
      </div>
    </header>
  );
}
