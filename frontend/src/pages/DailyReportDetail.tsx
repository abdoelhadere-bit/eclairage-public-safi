import React, { useState, useEffect } from 'react';
import {
  ArrowLeft, Download, Edit3, Trash2, AlertTriangle, Image as ImageIcon
} from 'lucide-react';
import { api } from '../services/api';
import type { DailyReportDetail } from '../types';

interface DailyReportDetailProps {
  reportId: number;
  onBack: () => void;
  onEdit: (reportId: number) => void;
}

export const DailyReportDetailPage: React.FC<DailyReportDetailProps> = ({
  reportId,
  onBack,
  onEdit,
}) => {
  const [report, setReport] = useState<DailyReportDetail | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadReport();
  }, [reportId]);

  const loadReport = async () => {
    try {
      setLoading(true);
      const data = await api.getReport(reportId);
      setReport(data);
    } catch (err: any) {
      alert(err.message || 'Erreur lors du chargement du rapport.');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!window.confirm('Voulez-vous vraiment supprimer ce rapport journalier ? Les cumuls des rapports ultérieurs seront recalculés.')) return;
    try {
      await api.deleteReport(reportId);
      onBack();
    } catch (err: any) {
      alert(err.message || 'Erreur lors de la suppression.');
    }
  };

  if (loading || !report) {
    return (
      <div className="py-20 text-center text-sm text-slate-500">
        Chargement du rapport journalier...
      </div>
    );
  }

  const isValidated = report.status === 'VALIDE';

  return (
    <div className="space-y-6 max-w-5xl mx-auto">
      {/* En-tête Navigation & Actions */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <button
          onClick={onBack}
          className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600 hover:text-blue-600 transition"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Retour au chantier</span>
        </button>

        <div className="flex items-center gap-2">
          <button
            onClick={() => onEdit(report.id)}
            className="px-3 py-2 bg-white border border-slate-300 hover:bg-slate-50 text-slate-700 rounded-xl text-xs font-semibold flex items-center gap-1.5 shadow-xs"
          >
            <Edit3 className="w-3.5 h-3.5" />
            <span>Modifier</span>
          </button>

          <button
            onClick={handleDelete}
            className="px-3 py-2 bg-white border border-red-200 hover:bg-red-50 text-red-600 rounded-xl text-xs font-semibold flex items-center gap-1.5 shadow-xs"
          >
            <Trash2 className="w-3.5 h-3.5" />
            <span>Supprimer</span>
          </button>

          <a
            href={api.getReportPdfUrl(report.id)}
            target="_blank"
            rel="noopener noreferrer"
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-bold flex items-center gap-2 shadow-sm transition"
          >
            <Download className="w-4 h-4" />
            <span>Télécharger PDF A4 Officiel</span>
          </a>
        </div>
      </div>

      {/* Fiche d'en-tête du Rapport */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 shadow-sm space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-4">
          <div>
            <div className="flex items-center gap-2">
              <span className="text-xs uppercase font-extrabold text-blue-600 tracking-wider">
                Commune de Safi • Éclairage Public
              </span>
              <span
                className={`text-[10px] uppercase font-bold px-2.5 py-0.5 rounded-full border ${
                  isValidated
                    ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                    : 'bg-amber-50 text-amber-700 border-amber-200'
                }`}
              >
                {isValidated ? 'Rapport Validé' : 'Brouillon'}
              </span>
            </div>
            <h1 className="text-xl sm:text-2xl font-black text-slate-900 mt-1">
              Rapport Journalier du {new Date(report.report_date).toLocaleDateString('fr-FR', {
                weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'
              })}
            </h1>
            <p className="text-xs text-slate-500 mt-0.5">
              Lotissement / Projet : <strong className="text-slate-800">{report.project_name}</strong>
            </p>
          </div>
        </div>

        {/* Méta-données */}
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-4 text-xs bg-slate-50 p-4 rounded-xl border border-slate-200">
          <div>
            <span className="text-slate-400 block font-medium">Entreprise :</span>
            <span className="text-slate-900 font-bold mt-0.5 block">{report.company}</span>
          </div>

          <div>
            <span className="text-slate-400 block font-medium">Conditions Météorologiques :</span>
            <span className="text-slate-900 font-semibold mt-0.5 block">
              {report.weather || 'Non spécifiée'}
            </span>
          </div>

          <div>
            <span className="text-slate-400 block font-medium">Photos Jointes :</span>
            <span className="text-slate-900 font-semibold mt-0.5 block">
              {report.photos.length} cliché(s)
            </span>
          </div>
        </div>

        {/* Tableau des Métrés Cumulatifs */}
        <div className="space-y-3">
          <h2 className="text-sm font-bold text-slate-900">
            1. État Quantitatif & Métré d'Avancement (Conforme modèle officiel)
          </h2>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs border border-slate-200 rounded-xl overflow-hidden">
              <thead className="bg-slate-900 text-white uppercase font-bold text-[11px]">
                <tr>
                  <th className="py-3 px-3">Désignation du Poste</th>
                  <th className="py-3 px-2 text-center">Unité</th>
                  <th className="py-3 px-3 text-right">Prévu</th>
                  <th className="py-3 px-3 text-right">Cumul Antérieur</th>
                  <th className="py-3 px-3 text-right text-amber-300">Du Jour</th>
                  <th className="py-3 px-3 text-right text-emerald-300">Nouv. Cumul</th>
                  <th className="py-3 px-3 text-right">Reste</th>
                  <th className="py-3 px-3 text-center">% Av.</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {report.items.map((item) => (
                  <tr key={item.work_item_id} className="hover:bg-slate-50/70 transition">
                    <td className="py-3 px-3 font-semibold text-slate-900">
                      {item.designation}
                      {item.notes && (
                        <span className="block text-[11px] text-slate-400 font-normal">
                          {item.notes}
                        </span>
                      )}
                    </td>
                    <td className="py-3 px-2 text-center text-slate-500">{item.unit}</td>
                    <td className="py-3 px-3 text-right font-medium">{item.planned_quantity}</td>
                    <td className="py-3 px-3 text-right text-slate-500 font-medium">
                      {item.previous_cumulative_quantity}
                    </td>
                    <td className="py-3 px-3 text-right font-bold text-blue-700 bg-blue-50/50">
                      {item.quantity_today}
                    </td>
                    <td className="py-3 px-3 text-right font-bold text-slate-900">
                      {item.new_cumulative_quantity}
                    </td>
                    <td className="py-3 px-3 text-right font-semibold">
                      {item.is_exceeded ? (
                        <span className="text-red-600 font-bold">
                          +{Math.abs(item.remaining_quantity)} (Dépassement)
                        </span>
                      ) : (
                        <span>{item.remaining_quantity}</span>
                      )}
                    </td>
                    <td className="py-3 px-3 text-center font-bold text-slate-800">
                      {item.progress_percentage}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Descriptions Narratives */}
        <div className="space-y-4 pt-2">
          {report.work_performed && (
            <div className="bg-slate-50 p-4 rounded-xl border border-slate-200">
              <h3 className="text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5">
                2. Description des Travaux Réalisés
              </h3>
              <p className="text-xs text-slate-800 whitespace-pre-line leading-relaxed">
                {report.work_performed}
              </p>
            </div>
          )}

          {report.observations && (
            <div className="bg-slate-50 p-4 rounded-xl border border-slate-200">
              <h3 className="text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5">
                3. Remarques et Observations de Contrôle
              </h3>
              <p className="text-xs text-slate-800 whitespace-pre-line leading-relaxed">
                {report.observations}
              </p>
            </div>
          )}

          {report.problems_encountered && (
            <div className="bg-red-50 p-4 rounded-xl border border-red-200">
              <h3 className="text-xs font-bold text-red-800 uppercase tracking-wider mb-1.5 flex items-center gap-1.5">
                <AlertTriangle className="w-3.5 h-3.5" />
                <span>4. Contraintes & Difficultés Rencontrées</span>
              </h3>
              <p className="text-xs text-red-900 whitespace-pre-line leading-relaxed">
                {report.problems_encountered}
              </p>
            </div>
          )}

          {report.recommendations && (
            <div className="bg-blue-50 p-4 rounded-xl border border-blue-200">
              <h3 className="text-xs font-bold text-blue-800 uppercase tracking-wider mb-1.5">
                5. Directives & Mesures à Prendre (Suivi Technique)
              </h3>
              <p className="text-xs text-blue-900 whitespace-pre-line leading-relaxed">
                {report.recommendations}
              </p>
            </div>
          )}
        </div>

        {/* Galerie Photos */}
        {report.photos.length > 0 && (
          <div className="space-y-3 pt-2">
            <h3 className="text-xs font-bold text-slate-700 uppercase tracking-wider flex items-center gap-1.5">
              <ImageIcon className="w-4 h-4 text-slate-500" />
              <span>6. Photos du Chantier ({report.photos.length})</span>
            </h3>

            <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
              {report.photos.map((photo) => (
                <div key={photo.id} className="bg-slate-50 border border-slate-200 rounded-xl overflow-hidden shadow-xs">
                  <img
                    src={`/api/media/photos/${photo.file_path}`}
                    alt={photo.caption || photo.original_filename}
                    className="w-full h-40 object-cover"
                  />
                  <div className="p-2.5">
                    <p className="text-[11px] font-semibold text-slate-800 line-clamp-2">
                      {photo.caption || photo.original_filename}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
