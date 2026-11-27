import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import LandingPage from './pages/LandingPage';
import AuthPage from './pages/AuthPage';
import DashboardPage from './pages/DashboardPage';
import WorkspacePage from './pages/WorkspacePage';
import AnalyticsPage from './pages/AnalyticsPage';
import { authStorage, api } from './api/client';

export default function App() {
  const [activePage, setActivePage] = useState('landing'); // landing, auth, dashboard, workspace, analytics
  const [isDark, setIsDark] = useState(true);
  const [user, setUser] = useState(null);
  const [selectedTask, setSelectedTask] = useState(null);

  useEffect(() => {
    // Check saved theme
    if (isDark) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, [isDark]);

  useEffect(() => {
    // Check saved user session
    const savedUser = authStorage.getUser();
    if (savedUser) {
      setUser(savedUser);
    }
  }, []);

  const handleLogout = () => {
    api.logout();
    setUser(null);
    setActivePage('landing');
  };

  const handleAuthSuccess = (authenticatedUser) => {
    setUser(authenticatedUser);
    setActivePage('dashboard');
  };

  return (
    <div className="min-h-screen bg-[#FBFBFD] dark:bg-[#0B0F17] text-[#1D1D1F] dark:text-[#F5F5F7] font-['Inter',-apple-system,BlinkMacSystemFont,sans-serif] transition-colors duration-200">
      {/* Universal Navigation */}
      <Navbar
        activePage={activePage}
        setActivePage={setActivePage}
        isDark={isDark}
        setIsDark={setIsDark}
        user={user}
        onLogout={handleLogout}
      />

      {/* Pages Router */}
      <main>
        {activePage === 'landing' && (
          <LandingPage
            onGetStarted={() => setActivePage(user ? 'dashboard' : 'auth')}
            onOpenWorkspace={() => setActivePage('workspace')}
          />
        )}

        {activePage === 'auth' && (
          <AuthPage
            onAuthSuccess={handleAuthSuccess}
            onSwitchToLanding={() => setActivePage('landing')}
          />
        )}

        {activePage === 'dashboard' && (
          <DashboardPage
            user={user}
            onSelectTask={(task) => setSelectedTask(task)}
            onNavigateWorkspace={() => setActivePage('workspace')}
          />
        )}

        {activePage === 'workspace' && (
          <WorkspacePage
            selectedTask={selectedTask}
            user={user}
          />
        )}

        {activePage === 'analytics' && (
          <AnalyticsPage />
        )}
      </main>
    </div>
  );
}
