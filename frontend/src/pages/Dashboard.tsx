import React, { useEffect, useState } from 'react';
import {
  FolderGit2, Clock, CheckCircle2, FileText, ArrowRight, Download, Plus, AlertCircle, Building2
} from 'lucide-react';
import { api } from '../services/api';
import type { DashboardMetrics } from '../types';

interface DashboardProps {
  onNavigateToProjects: () => void;
  onNavigateToProjectDetail: (projectId: number) => void;
  onNavigateToCalculator: () => void;
  onNavigateToReportDetail: (reportId: number) => void;
}

export const Dashboard: React.FC<DashboardProps> = ({
  onNavigateToProjects,
  onNavigateToProjectDetail,
  onNavigateToCalculator,
  onNavigateToReportDetail,
}) => {
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadDashboard();
  }, []);

  const loadDashboard = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await api.getDashboard();
      setMetrics(data);
    } catch (err: any) {
      setError(err.message || 'Erreur lors du chargement des statistiques du tableau de bord.');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="py-20 flex flex-col items-center justify-center">
        <div className="w-10 h-10 border-4 border-blue-600/20 border-t-blue-600 rounded-full animate-spin mb-4" />
        <p className="text-sm text-slate-500 font-medium">Chargement des données de Safi...</p>
      </div>
    );
  }

  if (error || !metrics) {
    return (
      <div className="max-w-4xl mx-auto my-8 p-6 bg-red-50 border border-red-200 rounded-xl text-red-800 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <AlertCircle className="w-6 h-6 text-red-600 shrink-0" />
          <span>{error || 'Impossible de charger le tableau de bord.'}</span>
        </div>
        <button
          onClick={loadDashboard}
          className="px-4 py-2 bg-red-600 text-white rounded-lg text-sm font-semibold hover:bg-red-700 transition"
        >
          Réessayer
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* En-tête de bienvenue & Raccourcis */}
      <div className="bg-gradient-to-r from-blue-900 to-indigo-900 rounded-2xl p-6 sm:p-8 text-white shadow-lg">
        <div className="max-w-3xl">
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-blue-800/80 text-blue-200 border border-blue-700/60 mb-3">
            Ville de Safi • Espace Responsable Éclairage Public
          </span>
          <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight">
            Suivi des Chantiers & Lotissements
          </h1>
          <p className="mt-2 text-sm sm:text-base text-blue-100/90 leading-relaxed">
            Consultez les métrés d'avancement réels, générez vos rapports journaliers au format officiel A4 et vérifiez la conformité des luminaires LED.
          </p>
          <div className="mt-6 flex flex-wrap gap-3">
            <button
              onClick={onNavigateToProjects}
              className="px-4 py-2.5 bg-white text-blue-900 font-semibold rounded-xl text-sm shadow hover:bg-blue-50 transition flex items-center gap-2"
            >
              <FolderGit2 className="w-4 h-4 text-blue-700" />
              <span>Gérer les Chantiers</span>
            </button>
            <button
              onClick={onNavigateToCalculator}
              className="px-4 py-2.5 bg-blue-800/80 text-white font-semibold rounded-xl text-sm border border-blue-600/60 hover:bg-blue-700 transition flex items-center gap-2"
            >
              <span>Calculateur de Dimensionnement</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Cartes Métriques (4 indicateurs clés) */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-6">
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Total Chantiers</span>
            <div className="w-9 h-9 rounded-lg bg-blue-50 flex items-center justify-center text-blue-600">
              <FolderGit2 className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3 text-2xl sm:text-3xl font-bold text-slate-900">{metrics.total_projects}</div>
          <p className="mt-1 text-xs text-slate-400">Projets enregistrés</p>
        </div>

        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">En Cours</span>
            <div className="w-9 h-9 rounded-lg bg-amber-50 flex items-center justify-center text-amber-600">
              <Clock className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3 text-2xl sm:text-3xl font-bold text-amber-600">{metrics.active_projects}</div>
          <p className="mt-1 text-xs text-slate-400">Chantiers actifs sur le terrain</p>
        </div>

        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Achevés</span>
            <div className="w-9 h-9 rounded-lg bg-emerald-50 flex items-center justify-center text-emerald-600">
              <CheckCircle2 className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3 text-2xl sm:text-3xl font-bold text-emerald-600">{metrics.completed_projects}</div>
          <p className="mt-1 text-xs text-slate-400">Réceptionnés provisoirement</p>
        </div>

        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Rapports Rédigés</span>
            <div className="w-9 h-9 rounded-lg bg-indigo-50 flex items-center justify-center text-indigo-600">
              <FileText className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3 text-2xl sm:text-3xl font-bold text-indigo-600">{metrics.total_reports}</div>
          <p className="mt-1 text-xs text-slate-400">Journaux de chantier sauvegardés</p>
        </div>
      </div>

      {/* Section Principale : Chantiers Actifs & Derniers Rapports */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Colonne Gauche : Chantiers en cours */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
              <Building2 className="w-5 h-5 text-blue-600" />
              <span>Chantiers Actifs en Cours</span>
            </h2>
            <button
              onClick={onNavigateToProjects}
              className="text-xs font-semibold text-blue-600 hover:text-blue-800 flex items-center gap-1"
            >
              <span>Voir tous</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>

          {metrics.active_projects_list.length === 0 ? (
            <div className="bg-white p-8 rounded-xl border border-slate-200 text-center">
              <FolderGit2 className="w-12 h-12 text-slate-300 mx-auto mb-3" />
              <h3 className="text-sm font-semibold text-slate-700">Aucun chantier actif actuellement</h3>
              <p className="text-xs text-slate-400 mt-1 max-w-sm mx-auto">
                Tous les chantiers sont achevés ou archivés. Créez un nouveau projet pour démarrer un suivi.
              </p>
              <button
                onClick={onNavigateToProjects}
                className="mt-4 inline-flex items-center gap-2 px-3.5 py-2 bg-blue-600 text-white rounded-lg text-xs font-semibold hover:bg-blue-700"
              >
                <Plus className="w-4 h-4" />
                <span>Nouveau Chantier</span>
              </button>
            </div>
          ) : (
            <div className="space-y-3">
              {metrics.active_projects_list.map((proj) => (
                <div
                  key={proj.id}
                  onClick={() => onNavigateToProjectDetail(proj.id)}
                  className="bg-white p-5 rounded-xl border border-slate-200 hover:border-blue-400 hover:shadow-md transition-all cursor-pointer group"
                >
                  <div className="flex items-start justify-between gap-4">
                    <div>
                      <div className="flex items-center gap-2 flex-wrap">
                        <h3 className="font-bold text-slate-900 group-hover:text-blue-600 transition-colors">
                          {proj.name}
                        </h3>
                        {proj.neighborhood && (
                          <span className="text-xs bg-slate-100 text-slate-600 px-2 py-0.5 rounded font-medium">
                            {proj.neighborhood}
                          </span>
                        )}
                      </div>
                      <p className="text-xs text-slate-500 mt-1">
                        Entreprise : <strong className="text-slate-700">{proj.company}</strong> • Démarré le {new Date(proj.start_date).toLocaleDateString('fr-FR')}
                      </p>
                    </div>

                    <div className="text-right shrink-0">
                      <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-50 text-amber-700 border border-amber-200">
                        En Cours
                      </span>
                      <div className="text-[11px] text-slate-400 mt-1">
                        {proj.total_reports_count} rapport(s)
                      </div>
                    </div>
                  </div>

                  {/* Avancement global explicite si configuré */}
                  {proj.weighted_progress_percentage !== null && proj.weighted_progress_percentage !== undefined && (
                    <div className="mt-4 pt-3 border-t border-slate-100">
                      <div className="flex justify-between items-center text-xs mb-1.5">
                        <span className="font-semibold text-slate-600">Avancement Global Pondéré :</span>
                        <span className="font-bold text-blue-700">{proj.weighted_progress_percentage}%</span>
                      </div>
                      <div className="w-full bg-slate-100 h-2 rounded-full overflow-hidden">
                        <div
                          className="bg-blue-600 h-2 rounded-full transition-all duration-500"
                          style={{ width: `${Math.min(100, proj.weighted_progress_percentage)}%` }}
                        />
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Colonne Droite : Derniers Rapports Journaliers */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
              <FileText className="w-5 h-5 text-indigo-600" />
              <span>Derniers Rapports</span>
            </h2>
          </div>

          {metrics.recent_reports.length === 0 ? (
            <div className="bg-white p-6 rounded-xl border border-slate-200 text-center">
              <FileText className="w-10 h-10 text-slate-300 mx-auto mb-2" />
              <p className="text-xs text-slate-500">Aucun rapport journalier rédigé pour le moment.</p>
            </div>
          ) : (
            <div className="space-y-3">
              {metrics.recent_reports.map((rep) => (
                <div
                  key={rep.id}
                  className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm hover:border-slate-300 transition"
                >
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <span className="text-xs font-semibold text-blue-700">
                        {new Date(rep.report_date).toLocaleDateString('fr-FR', {
                          weekday: 'short', day: 'numeric', month: 'short', year: 'numeric'
                        })}
                      </span>
                      <h4 className="font-bold text-sm text-slate-900 mt-0.5">
                        {rep.project_name || 'Chantier'}
                      </h4>
                      <p className="text-xs text-slate-500 mt-1 line-clamp-1">
                        {rep.work_performed || 'Travaux de voirie et réseaux'}
                      </p>
                    </div>

                    <span
                      className={`text-[10px] uppercase font-bold px-2 py-0.5 rounded ${
                        rep.status === 'VALIDE'
                          ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                          : 'bg-amber-50 text-amber-700 border border-amber-200'
                      }`}
                    >
                      {rep.status === 'VALIDE' ? 'Validé' : 'Brouillon'}
                    </span>
                  </div>

                  <div className="mt-3 pt-2.5 border-t border-slate-100 flex items-center justify-between">
                    <button
                      onClick={() => onNavigateToReportDetail(rep.id)}
                      className="text-xs font-semibold text-slate-600 hover:text-blue-600"
                    >
                      Consulter les détails →
                    </button>
                    <a
                      href={api.getReportPdfUrl(rep.id)}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="p-1.5 text-slate-400 hover:text-blue-600 hover:bg-blue-50 rounded transition"
                      title="Télécharger le PDF A4"
                    >
                      <Download className="w-4 h-4" />
                    </a>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
