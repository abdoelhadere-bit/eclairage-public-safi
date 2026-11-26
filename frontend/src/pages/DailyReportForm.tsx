import React, { useState, useEffect } from 'react';
import {
  ArrowLeft, Save, Upload, X, AlertCircle
} from 'lucide-react';
import { api } from '../services/api';
import type { ProjectDetail } from '../types';

interface DailyReportFormProps {
  projectId: number;
  reportId?: number; // Si présent, mode édition
  onBack: () => void;
  onSuccess: (reportId: number) => void;
}

export const DailyReportForm: React.FC<DailyReportFormProps> = ({
  projectId,
  reportId,
  onBack,
  onSuccess,
}) => {
  const [project, setProject] = useState<ProjectDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Données du rapport
  const [reportDate, setReportDate] = useState(new Date().toISOString().split('T')[0]);
  const [company, setCompany] = useState('');
  const [weather, setWeather] = useState('Ensoleillé / Beau temps');
  const [status, setStatus] = useState<'BROUILLON' | 'VALIDE'>('BROUILLON');
  const [workPerformed, setWorkPerformed] = useState('');
  const [observations, setObservations] = useState('');
  const [problemsEncountered, setProblemsEncountered] = useState('');
  const [recommendations, setRecommendations] = useState('');

  // Quantités du jour par poste : { [work_item_id]: { qty: number, notes: string } }
  const [quantities, setQuantities] = useState<Record<number, { qty: number; notes: string }>>({});

  // Photos à uploader après sauvegarde
  const [selectedPhotos, setSelectedPhotos] = useState<Array<{ file: File; caption: string; preview: string }>>([]);

  useEffect(() => {
    loadData();
  }, [projectId, reportId]);

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);
      const proj = await api.getProject(projectId);
      setProject(proj);
      setCompany(proj.company);

      // Initialiser les quantités à 0 pour chaque poste
      const initialQty: Record<number, { qty: number; notes: string }> = {};
      proj.work_items.forEach((wi) => {
        initialQty[wi.id] = { qty: 0, notes: '' };
      });

      // Si mode édition, charger le rapport existant
      if (reportId) {
        const rep = await api.getReport(reportId);
        setReportDate(rep.report_date);
        setCompany(rep.company);
        setWeather(rep.weather || '');
        setStatus(rep.status);
        setWorkPerformed(rep.work_performed || '');
        setObservations(rep.observations || '');
        setProblemsEncountered(rep.problems_encountered || '');
        setRecommendations(rep.recommendations || '');

        rep.items.forEach((it) => {
          initialQty[it.work_item_id] = {
            qty: it.quantity_today,
            notes: it.notes || '',
          };
        });
      }

      setQuantities(initialQty);
    } catch (err: any) {
      setError(err.message || 'Erreur lors du chargement des données.');
    } finally {
      setLoading(false);
    }
  };

  const handleQtyChange = (itemId: number, qty: number) => {
    const safeQty = Math.max(0, qty);
    setQuantities((prev) => ({
      ...prev,
      [itemId]: { ...prev[itemId], qty: safeQty },
    }));
  };

  const handleNotesChange = (itemId: number, notes: string) => {
    setQuantities((prev) => ({
      ...prev,
      [itemId]: { ...prev[itemId], notes },
    }));
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      const files = Array.from(e.target.files);
      const newItems = files.map((file) => ({
        file,
        caption: '',
        preview: URL.createObjectURL(file),
      }));
      setSelectedPhotos((prev) => [...prev, ...newItems]);
    }
  };

  const removePhoto = (index: number) => {
    setSelectedPhotos((prev) => {
      const copy = [...prev];
      URL.revokeObjectURL(copy[index].preview);
      copy.splice(index, 1);
      return copy;
    });
  };

  const handlePhotoCaptionChange = (index: number, caption: string) => {
    setSelectedPhotos((prev) => {
      const copy = [...prev];
      copy[index].caption = caption;
      return copy;
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!company.trim() || !reportDate) {
      setError('Veuillez renseigner la date et l’entreprise présente sur le chantier.');
      return;
    }

    try {
      setSaving(true);
      setError(null);

      const itemsPayload = Object.entries(quantities).map(([wiId, data]) => ({
        work_item_id: parseInt(wiId, 10),
        quantity_today: data.qty,
        notes: data.notes.trim() || undefined,
      }));

      const payload = {
        project_id: projectId,
        report_date: reportDate,
        company: company.trim(),
        weather: weather.trim() || undefined,
        status,
        work_performed: workPerformed.trim() || undefined,
        observations: observations.trim() || undefined,
        problems_encountered: problemsEncountered.trim() || undefined,
        recommendations: recommendations.trim() || undefined,
        items: itemsPayload,
      };

      let savedRepId = reportId;
      if (reportId) {
        await api.updateReport(reportId, payload);
      } else {
        const created = await api.createReport(projectId, payload);
        savedRepId = created.id;
      }

      // Uploader les photos sélectionnées s'il y en a
      if (savedRepId && selectedPhotos.length > 0) {
        for (const photo of selectedPhotos) {
          try {
            await api.uploadReportPhoto(savedRepId, photo.file, photo.caption);
          } catch (uploadErr) {
            console.error('Erreur upload photo:', uploadErr);
          }
        }
      }

      onSuccess(savedRepId!);
    } catch (err: any) {
      setError(err.message || "Erreur lors de l'enregistrement du rapport.");
    } finally {
      setSaving(false);
    }
  };

  if (loading || !project) {
    return (
      <div className="py-20 text-center text-sm text-slate-500">
        Chargement du formulaire de rapport...
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      {/* En-tête */}
      <div className="flex items-center justify-between">
        <button
          onClick={onBack}
          className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600 hover:text-blue-600 transition"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Retour au chantier</span>
        </button>

        <span className="text-xs font-bold text-slate-500">
          Chantier : <strong className="text-slate-800">{project.name}</strong>
        </span>
      </div>

      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 sm:p-8 space-y-6">
        <div>
          <h1 className="text-xl font-bold text-slate-900">
            {reportId ? 'Modifier le Rapport Journalier' : 'Nouveau Rapport Journalier de Chantier'}
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Enregistrez les métrés du jour et les observations techniques pour la validation et l'export PDF officiel.
          </p>
        </div>

        {error && (
          <div className="p-4 rounded-xl bg-red-50 border border-red-200 text-red-700 text-xs flex items-center gap-2.5">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Métadonnées du rapport */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 p-4 bg-slate-50 rounded-xl border border-slate-200 text-xs">
            <div>
              <label className="block font-semibold text-slate-700 mb-1">
                Date du rapport *
              </label>
              <input
                type="date"
                required
                value={reportDate}
                onChange={(e) => setReportDate(e.target.value)}
                className="w-full px-3 py-2 bg-white border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-blue-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="block font-semibold text-slate-700 mb-1">
                Entreprise présente *
              </label>
              <input
                type="text"
                required
                value={company}
                onChange={(e) => setCompany(e.target.value)}
                className="w-full px-3 py-2 bg-white border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-blue-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="block font-semibold text-slate-700 mb-1">
                Conditions Météo
              </label>
              <select
                value={weather}
                onChange={(e) => setWeather(e.target.value)}
                className="w-full px-3 py-2 bg-white border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-blue-500 focus:outline-none"
              >
                <option>Ensoleillé / Beau temps</option>
                <option>Nuageux</option>
                <option>Vent fort côtier / Humidité marine</option>
                <option>Pluvieux (Chantier interrompu)</option>
              </select>
            </div>
          </div>

          {/* Tableau de saisie des quantités réalisées aujourd'hui */}
          <div className="space-y-3">
            <h2 className="text-sm font-bold text-slate-900 flex items-center justify-between border-b border-slate-100 pb-2">
              <span>Métré Réalisé Aujourd'hui (Par Poste)</span>
              <span className="text-[11px] font-normal text-slate-400">
                Saisissez les quantités exécutées ce jour (valeurs positives)
              </span>
            </h2>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase font-semibold">
                  <tr>
                    <th className="py-2.5 px-3">Poste de Travail</th>
                    <th className="py-2.5 px-3 text-center">Unité</th>
                    <th className="py-2.5 px-3 text-right">Prévu</th>
                    <th className="py-2.5 px-3 text-right" style={{ width: 140 }}>
                      Quantité du Jour *
                    </th>
                    <th className="py-2.5 px-3" style={{ width: 220 }}>
                      Remarque / Localisation
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-slate-700">
                  {project.work_items.map((wi) => {
                    const currentEntry = quantities[wi.id] || { qty: 0, notes: '' };
                    return (
                      <tr key={wi.id} className="hover:bg-slate-50/50">
                        <td className="py-2.5 px-3 font-semibold text-slate-900">{wi.designation}</td>
                        <td className="py-2.5 px-3 text-center text-slate-500">{wi.unit}</td>
                        <td className="py-2.5 px-3 text-right text-slate-500">{wi.planned_quantity}</td>
                        <td className="py-2.5 px-3 text-right">
                          <input
                            type="number"
                            step="0.1"
                            min="0"
                            value={currentEntry.qty}
                            onChange={(e) => handleQtyChange(wi.id, parseFloat(e.target.value) || 0)}
                            className="w-full px-2.5 py-1.5 text-right font-bold text-blue-700 bg-white border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-blue-500 focus:outline-none"
                          />
                        </td>
                        <td className="py-2.5 px-3">
                          <input
                            type="text"
                            placeholder="ex: Rue 3, Tranche 1"
                            value={currentEntry.notes}
                            onChange={(e) => handleNotesChange(wi.id, e.target.value)}
                            className="w-full px-2.5 py-1.5 bg-white border border-slate-300 rounded-lg text-xs focus:outline-none"
                          />
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>

          {/* Sections Narratives */}
          <div className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Description des Travaux Réalisés
              </label>
              <textarea
                rows={3}
                placeholder="Décrivez les opérations menées par les équipes aujourd'hui (fouilles, déroulage, scellement, câblage...)"
                value={workPerformed}
                onChange={(e) => setWorkPerformed(e.target.value)}
                className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-none"
              />
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Remarques & Observations de Contrôle
                </label>
                <textarea
                  rows={2}
                  placeholder="ex: Profondeur de tranchée vérifiée à 85 cm. Alignement des mâts conforme."
                  value={observations}
                  onChange={(e) => setObservations(e.target.value)}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Contraintes & Blocages Rencontrés
                </label>
                <textarea
                  rows={2}
                  placeholder="ex: Croisement réseau RADEES, retard livraison luminaires..."
                  value={problemsEncountered}
                  onChange={(e) => setProblemsEncountered(e.target.value)}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-none text-red-800"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Directives & Mesures à Prendre (Recommandations du Responsable)
              </label>
              <textarea
                rows={2}
                placeholder="ex: Préparer les essais d'allumage pour vendredi. Renforcer le compactage."
                value={recommendations}
                onChange={(e) => setRecommendations(e.target.value)}
                className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-none"
              />
            </div>
          </div>

          {/* Upload de Photos */}
          <div className="space-y-3 pt-2">
            <label className="block text-xs font-semibold text-slate-700">
              Photos de Chantier (Optionnel)
            </label>

            <div className="flex items-center gap-3">
              <label className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-lg text-xs font-semibold cursor-pointer flex items-center gap-1.5 transition">
                <Upload className="w-3.5 h-3.5" />
                <span>Sélectionner des photos</span>
                <input
                  type="file"
                  multiple
                  accept="image/png, image/jpeg, image/webp"
                  onChange={handleFileChange}
                  className="hidden"
                />
              </label>
              <span className="text-[11px] text-slate-400">
                Formats JPG, PNG, WEBP (Max 10 Mo par photo)
              </span>
            </div>

            {selectedPhotos.length > 0 && (
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-2">
                {selectedPhotos.map((item, idx) => (
                  <div key={idx} className="relative bg-slate-50 border border-slate-200 rounded-xl p-2 space-y-2">
                    <img
                      src={item.preview}
                      alt="Aperçu"
                      className="w-full h-24 object-cover rounded-lg"
                    />
                    <input
                      type="text"
                      placeholder="Légende..."
                      value={item.caption}
                      onChange={(e) => handlePhotoCaptionChange(idx, e.target.value)}
                      className="w-full px-2 py-1 text-[11px] bg-white border border-slate-300 rounded"
                    />
                    <button
                      type="button"
                      onClick={() => removePhoto(idx)}
                      className="absolute top-1 right-1 bg-red-600 text-white rounded-full p-1 shadow"
                    >
                      <X className="w-3 h-3" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Statut & Soumission */}
          <div className="pt-4 border-t border-slate-200 flex flex-col sm:flex-row items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <span className="text-xs font-semibold text-slate-700">Statut du Rapport :</span>
              <label className="flex items-center gap-1.5 text-xs cursor-pointer">
                <input
                  type="radio"
                  name="status"
                  value="BROUILLON"
                  checked={status === 'BROUILLON'}
                  onChange={() => setStatus('BROUILLON')}
                  className="text-blue-600"
                />
                <span>Brouillon</span>
              </label>
              <label className="flex items-center gap-1.5 text-xs cursor-pointer">
                <input
                  type="radio"
                  name="status"
                  value="VALIDE"
                  checked={status === 'VALIDE'}
                  onChange={() => setStatus('VALIDE')}
                  className="text-emerald-600"
                />
                <span className="text-emerald-700 font-bold">Validé & Signable</span>
              </label>
            </div>

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={onBack}
                className="px-4 py-2 border border-slate-300 text-slate-700 rounded-xl text-xs font-semibold hover:bg-slate-50"
              >
                Annuler
              </button>
              <button
                type="submit"
                disabled={saving}
                className="px-5 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-semibold shadow flex items-center gap-2 disabled:opacity-50"
              >
                <Save className="w-4 h-4" />
                <span>{saving ? 'Enregistrement en cours...' : 'Enregistrer le Rapport'}</span>
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
};
