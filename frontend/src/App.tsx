import React, { useState, useEffect } from 'react';
import { api } from './services/api';
import type { User, AppSettings, AuthStatus } from './types';
import { Navbar } from './components/Navbar';
import { Login } from './pages/Login';
import { Dashboard } from './pages/Dashboard';
import { Calculator } from './pages/Calculator';
import { ProjectsList } from './pages/ProjectsList';
import { ProjectDetailPage } from './pages/ProjectDetail';
import { DailyReportForm } from './pages/DailyReportForm';
import { DailyReportDetailPage } from './pages/DailyReportDetail';
import { SettingsPage } from './pages/Settings';

export const App: React.FC = () => {
  const [currentUser, setCurrentUser] = useState<User | undefined>(undefined);
  const [appSettings, setAppSettings] = useState<AppSettings | undefined>(undefined);
  const [authChecking, setAuthChecking] = useState(true);

  // Vue courante : 'dashboard', 'projects', 'calculator', 'settings', 'project-detail', 'report-form', 'report-detail'
  const [currentView, setCurrentView] = useState<string>('dashboard');
  const [selectedProjectId, setSelectedProjectId] = useState<number | null>(null);
  const [selectedReportId, setSelectedReportId] = useState<number | null>(null);
  const [editingReportId, setEditingReportId] = useState<number | undefined>(undefined);

  useEffect(() => {
    checkAuth();

    const handleUnauthorized = () => {
      setCurrentUser(undefined);
    };
    window.addEventListener('auth:unauthorized', handleUnauthorized);
    return () => window.removeEventListener('auth:unauthorized', handleUnauthorized);
  }, []);

  const checkAuth = async () => {
    try {
      setAuthChecking(true);
      const res = await api.getMe();
      if (res.authenticated && res.user) {
        setCurrentUser(res.user);
        const settings = await api.getSettings().catch(() => undefined);
        setAppSettings(settings);
      } else {
        setCurrentUser(undefined);
      }
    } catch (err) {
      setCurrentUser(undefined);
    } finally {
      setAuthChecking(false);
    }
  };

  const handleLoginSuccess = async (status: AuthStatus) => {
    if (status.user) {
      setCurrentUser(status.user);
      const settings = await api.getSettings().catch(() => undefined);
      setAppSettings(settings);
      setCurrentView('dashboard');
    }
  };

  const handleLogout = async () => {
    try {
      await api.logout();
    } catch (e) {
      // Ignorer
    }
    setCurrentUser(undefined);
    setCurrentView('dashboard');
  };

  // Gestion des navigations
  const handleSelectTab = (tab: string) => {
    setCurrentView(tab);
    setSelectedProjectId(null);
    setSelectedReportId(null);
    setEditingReportId(undefined);
  };

  const handleOpenProjectDetail = (projId: number) => {
    setSelectedProjectId(projId);
    setCurrentView('project-detail');
  };

  const handleCreateReport = (projId: number) => {
    setSelectedProjectId(projId);
    setEditingReportId(undefined);
    setCurrentView('report-form');
  };

  const handleEditReport = (repId: number) => {
    setEditingReportId(repId);
    setCurrentView('report-form');
  };

  const handleViewReport = (repId: number) => {
    setSelectedReportId(repId);
    setCurrentView('report-detail');
  };

  if (authChecking) {
    return (
      <div className="min-h-screen bg-slate-950 flex flex-col items-center justify-center text-white">
        <div className="w-12 h-12 border-4 border-blue-500/20 border-t-blue-500 rounded-full animate-spin mb-4" />
        <p className="text-sm text-slate-400 font-medium tracking-wide">
          Initialisation de la session sécurisée...
        </p>
      </div>
    );
  }

  // Écran de connexion si non authentifié
  if (!currentUser) {
    return <Login onLoginSuccess={handleLoginSuccess} />;
  }

  // Déterminer l'onglet actif pour la Navbar
  let activeTabForNav = currentView;
  if (currentView === 'project-detail' || currentView === 'report-form' || currentView === 'report-detail') {
    activeTabForNav = 'projects';
  }

  return (
    <div className="min-h-screen flex flex-col bg-slate-100/70 text-slate-900">
      <Navbar
        currentTab={activeTabForNav}
        onSelectTab={handleSelectTab}
        currentUser={currentUser}
        settings={appSettings}
        onLogout={handleLogout}
      />

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-8">
        {currentView === 'dashboard' && (
          <Dashboard
            onNavigateToProjects={() => handleSelectTab('projects')}
            onNavigateToProjectDetail={handleOpenProjectDetail}
            onNavigateToCalculator={() => handleSelectTab('calculator')}
            onNavigateToReportDetail={handleViewReport}
          />
        )}

        {currentView === 'projects' && (
          <ProjectsList onSelectProject={handleOpenProjectDetail} />
        )}

        {currentView === 'project-detail' && selectedProjectId && (
          <ProjectDetailPage
            projectId={selectedProjectId}
            onBack={() => setCurrentView('projects')}
            onCreateReport={handleCreateReport}
            onViewReport={handleViewReport}
          />
        )}

        {currentView === 'report-form' && selectedProjectId && (
          <DailyReportForm
            projectId={selectedProjectId}
            reportId={editingReportId}
            onBack={() => setCurrentView('project-detail')}
            onSuccess={(repId) => {
              setSelectedReportId(repId);
              setCurrentView('report-detail');
            }}
          />
        )}

        {currentView === 'report-detail' && selectedReportId && (
          <DailyReportDetailPage
            reportId={selectedReportId}
            onBack={() => {
              if (selectedProjectId) {
                setCurrentView('project-detail');
              } else {
                setCurrentView('projects');
              }
            }}
            onEdit={handleEditReport}
          />
        )}

        {currentView === 'calculator' && <Calculator />}

        {currentView === 'settings' && (
          <SettingsPage
            onSettingsUpdated={(updated) => setAppSettings(updated)}
          />
        )}
      </main>

      <footer className="bg-white border-t border-slate-200 py-4 text-center text-xs text-slate-500">
        <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-2">
          <span>© 2026 Ville de Safi — Division des Réseaux & Éclairage Public</span>
          <span className="text-[11px] text-slate-400">Système sécurisé à usage exclusif interne</span>
        </div>
      </footer>
    </div>
  );
};

export default App;
