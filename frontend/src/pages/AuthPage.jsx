import React, { useState } from 'react';
import { Layers, Mail, Lock, User, ArrowRight, AlertCircle, CheckCircle2 } from 'lucide-react';
import { api } from '../api/client';

export default function AuthPage({ onAuthSuccess, onSwitchToLanding }) {
  const [isLogin, setIsLogin] = useState(true);
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  
  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');
  const [successMessage, setSuccessMessage] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrorMessage('');
    setSuccessMessage('');
    setLoading(true);

    try {
      if (isLogin) {
        const res = await api.login(email, password);
        setSuccessMessage('Login successful! Redirecting...');
        setTimeout(() => {
          onAuthSuccess(res.user);
        }, 600);
      } else {
        if (password !== confirmPassword) {
          throw new Error('Passwords do not match.');
        }
        if (password.length < 8) {
          throw new Error('Password must be at least 8 characters long.');
        }
        const res = await api.register(fullName, email, password, confirmPassword);
        setSuccessMessage('Registration successful! Welcome to VYRO-X.');
        setTimeout(() => {
          onAuthSuccess(res.user);
        }, 800);
      }
    } catch (err) {
      setErrorMessage(err.message || 'Authentication failed. Please check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-[#FBFBFD] dark:bg-[#0B0F17] transition-colors duration-200">
      <div className="max-w-md w-full p-8 rounded-3xl bg-white dark:bg-[#182030] shadow-xl border border-[#E5E5EA] dark:border-[#263348]">
        {/* Logo */}
        <div className="text-center mb-6">
          <div
            onClick={onSwitchToLanding}
            className="inline-flex w-12 h-12 rounded-2xl bg-gradient-to-tr from-[#0071E3] to-[#38BDF8] items-center justify-center text-white shadow-lg shadow-[#0071E3]/20 mb-3 cursor-pointer"
          >
            <Layers className="w-6 h-6" />
          </div>
          <h2 className="text-2xl font-bold tracking-tight text-[#1D1D1F] dark:text-white">
            {isLogin ? 'Sign in to VYRO-X' : 'Create your VYRO-X account'}
          </h2>
          <p className="text-xs text-[#86868B] dark:text-[#94A3B8] mt-1">
            Human Intelligence. Agent Evolution.
          </p>
        </div>

        {/* Mode Toggle */}
        <div className="flex p-1 mb-6 rounded-xl bg-[#F5F5F7] dark:bg-[#121824] border border-[#E5E5EA] dark:border-[#263348]">
          <button
            type="button"
            onClick={() => { setIsLogin(true); setErrorMessage(''); }}
            className={`flex-1 py-1.5 rounded-lg text-xs font-semibold transition-all ${
              isLogin
                ? 'bg-white dark:bg-[#1E293B] text-[#1D1D1F] dark:text-white shadow-sm'
                : 'text-[#86868B] hover:text-[#1D1D1F] dark:hover:text-white'
            }`}
          >
            Sign In
          </button>
          <button
            type="button"
            onClick={() => { setIsLogin(false); setErrorMessage(''); }}
            className={`flex-1 py-1.5 rounded-lg text-xs font-semibold transition-all ${
              !isLogin
                ? 'bg-white dark:bg-[#1E293B] text-[#1D1D1F] dark:text-white shadow-sm'
                : 'text-[#86868B] hover:text-[#1D1D1F] dark:hover:text-white'
            }`}
          >
            Register
          </button>
        </div>

        {/* Feedback Alert Messages */}
        {errorMessage && (
          <div className="mb-4 p-3 rounded-xl bg-red-500/10 border border-red-500/20 text-red-600 dark:text-red-400 text-xs flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{errorMessage}</span>
          </div>
        )}

        {successMessage && (
          <div className="mb-4 p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-600 dark:text-emerald-400 text-xs flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 shrink-0" />
            <span>{successMessage}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          {!isLogin && (
            <div>
              <label className="block text-xs font-semibold text-[#1D1D1F] dark:text-[#F5F5F7] mb-1">
                Full Name
              </label>
              <div className="relative">
                <User className="w-4 h-4 absolute left-3 top-3 text-[#86868B]" />
                <input
                  type="text"
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="e.g. Srijan Acharya"
                  className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-[#F5F5F7] dark:bg-[#121824] border border-[#E5E5EA] dark:border-[#263348] text-xs text-[#1D1D1F] dark:text-white focus:outline-none focus:ring-2 focus:ring-[#0071E3]"
                />
              </div>
            </div>
          )}

          <div>
            <label className="block text-xs font-semibold text-[#1D1D1F] dark:text-[#F5F5F7] mb-1">
              Email Address
            </label>
            <div className="relative">
              <Mail className="w-4 h-4 absolute left-3 top-3 text-[#86868B]" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="name@company.com"
                className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-[#F5F5F7] dark:bg-[#121824] border border-[#E5E5EA] dark:border-[#263348] text-xs text-[#1D1D1F] dark:text-white focus:outline-none focus:ring-2 focus:ring-[#0071E3]"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-[#1D1D1F] dark:text-[#F5F5F7] mb-1">
              Password {isLogin ? '' : '(Min. 8 characters)'}
            </label>
            <div className="relative">
              <Lock className="w-4 h-4 absolute left-3 top-3 text-[#86868B]" />
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-[#F5F5F7] dark:bg-[#121824] border border-[#E5E5EA] dark:border-[#263348] text-xs text-[#1D1D1F] dark:text-white focus:outline-none focus:ring-2 focus:ring-[#0071E3]"
              />
            </div>
          </div>

          {!isLogin && (
            <div>
              <label className="block text-xs font-semibold text-[#1D1D1F] dark:text-[#F5F5F7] mb-1">
                Confirm Password
              </label>
              <div className="relative">
                <Lock className="w-4 h-4 absolute left-3 top-3 text-[#86868B]" />
                <input
                  type="password"
                  required
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-[#F5F5F7] dark:bg-[#121824] border border-[#E5E5EA] dark:border-[#263348] text-xs text-[#1D1D1F] dark:text-white focus:outline-none focus:ring-2 focus:ring-[#0071E3]"
                />
              </div>
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full mt-2 py-3 rounded-xl bg-[#0071E3] text-white text-xs font-semibold hover:bg-[#0077ED] transition-all shadow-md shadow-[#0071E3]/20 disabled:opacity-50 flex items-center justify-center gap-1.5"
          >
            {loading ? 'Authenticating...' : isLogin ? 'Sign In' : 'Create Account'}
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </form>

        <p className="mt-6 text-center text-xs text-[#86868B]">
          By continuing, you agree to the VYRO-X collaborative security & isolation protocols.
        </p>
      </div>
    </div>
  );
}
