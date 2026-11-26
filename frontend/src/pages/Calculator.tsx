import React, { useState, useEffect } from 'react';
import {
  Calculator as CalcIcon, Save, Download, Trash2, AlertTriangle
} from 'lucide-react';
import { api } from '../services/api';
import type { CalculationInput, CalculationResult, TechnicalCalculation, Project } from '../types';

export const Calculator: React.FC = () => {
  // Entrées
  const [inputs, setInputs] = useState<CalculationInput>({
    title: 'Dimensionnement Voie Safi',
    road_width_m: 7.0,
    road_length_m: 250.0,
    pole_height_m: 7.0,
    pole_spacing_m: 25.0,
    luminaire_power_w: 60.0,
    luminaire_flux_lm: 9000.0,
    number_of_rows: 1,
    operating_hours_per_day: 11.0,
    electricity_tariff_mad: 1.30,
    notes: '',
  });

  const [result, setResult] = useState<CalculationResult | null>(null);
  const [savedCalculations, setSavedCalculations] = useState<TechnicalCalculation[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState<number | undefined>(undefined);
  const [titleToSave, setTitleToSave] = useState('');
  const [isSaving, setIsSaving] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadSettingsAndData();
    calculateLive(inputs);
  }, []);

  const loadSettingsAndData = async () => {
    try {
      const [appSettings, savedList, projsList] = await Promise.all([
        api.getSettings().catch(() => null),
        api.getSavedCalculations().catch(() => []),
        api.getProjects('EN_COURS').catch(() => []),
      ]);

      if (appSettings?.default_electricity_tariff_mad) {
        setInputs((prev) => ({
          ...prev,
          electricity_tariff_mad: appSettings.default_electricity_tariff_mad,
        }));
      }
      setSavedCalculations(savedList);
      setProjects(projsList);
    } catch (e) {
      // Ignorer
    }
  };

  const calculateLive = async (currentInputs: CalculationInput) => {
    if (
      currentInputs.road_width_m <= 0 ||
      currentInputs.road_length_m <= 0 ||
      currentInputs.pole_height_m <= 0 ||
      currentInputs.pole_spacing_m <= 0 ||
      currentInputs.luminaire_power_w <= 0 ||
      currentInputs.luminaire_flux_lm <= 0
    ) {
      return;
    }

    try {
      setError(null);
      const res = await api.calculate(currentInputs);
      setResult(res);
    } catch (err: any) {
      setError(err.message);
    }
  };

  const handleInputChange = (field: keyof CalculationInput, val: any) => {
    const updated = { ...inputs, [field]: val };
    setInputs(updated);
    calculateLive(updated);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!titleToSave.trim()) {
      setError('Veuillez renseigner un titre pour le calcul à enregistrer.');
      return;
    }

    try {
      setIsSaving(true);
      setError(null);
      await api.saveCalculation({
        ...inputs,
        title: titleToSave.trim(),
        project_id: selectedProjectId,
      });
      setSaveSuccess(true);
      setTitleToSave('');
      const updatedList = await api.getSavedCalculations();
      setSavedCalculations(updatedList);
      setTimeout(() => setSaveSuccess(false), 3000);
    } catch (err: any) {
      setError(err.message || "Erreur lors de l'enregistrement.");
    } finally {
      setIsSaving(false);
    }
  };

  const handleDelete = async (id: number) => {
    if (!window.confirm('Voulez-vous vraiment supprimer ce calcul technique ?')) return;
    try {
      await api.deleteCalculation(id);
      setSavedCalculations((prev) => prev.filter((c) => c.id !== id));
    } catch (err: any) {
      alert(err.message || 'Erreur lors de la suppression.');
    }
  };

  // Évaluation de la qualité de la LED
  const getEfficacyBadge = (eff: number) => {
    if (eff >= 140) {
      return {
        label: 'Haute Efficacité (Excellente Qualité)',
        color: 'bg-emerald-50 text-emerald-700 border-emerald-300',
      };
    }
    if (eff >= 120) {
      return {
        label: 'Efficacité Standard (Qualité Moyenne)',
        color: 'bg-blue-50 text-blue-700 border-blue-300',
      };
    }
    return {
      label: 'Faible Efficacité (< 120 lm/W - Non conforme)',
      color: 'bg-red-50 text-red-700 border-red-300',
    };
  };

  return (
    <div className="space-y-8 max-w-7xl mx-auto">
      {/* En-tête */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
          <CalcIcon className="w-6 h-6 text-blue-600" />
          <span>Calculateur Technique & Dimensionnement LED</span>
        </h1>
        <p className="text-sm text-slate-500 mt-1">
          Outil d'aide à la décision pour le contrôle technique des voiries et l'estimation énergétique à Safi.
        </p>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-red-50 border border-red-200 text-red-700 text-sm flex items-center gap-3">
          <AlertTriangle className="w-5 h-5 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Grille Formulaire + Résultats */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Colonne Gauche : Saisie des Paramètres (7 cols) */}
        <div className="lg:col-span-7 bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-6">
          <h2 className="text-base font-bold text-slate-900 border-b border-slate-100 pb-3 flex items-center gap-2">
            <span>1. Caractéristiques de la Voie & du Matériel</span>
          </h2>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">
                Largeur de la chaussée (L)
              </label>
              <div className="relative">
                <input
                  type="number"
                  step="0.5"
                  min="2"
                  max="40"
                  value={inputs.road_width_m}
                  onChange={(e) => handleInputChange('road_width_m', parseFloat(e.target.value) || 0)}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:outline-none"
                />
                <span className="absolute right-3 top-2 text-xs text-slate-400 font-semibold">mètres</span>
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">
                Longueur du tronçon étudié
              </label>
              <div className="relative">
                <input
                  type="number"
                  step="5"
                  min="5"
                  max="10000"
                  value={inputs.road_length_m}
                  onChange={(e) => handleInputChange('road_length_m', parseFloat(e.target.value) || 0)}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:outline-none"
                />
                <span className="absolute right-3 top-2 text-xs text-slate-400 font-semibold">mètres</span>
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">
                Hauteur du mât / candélabre (H)
              </label>
              <div className="relative">
                <input
                  type="number"
                  step="0.5"
                  min="3"
                  max="20"
                  value={inputs.pole_height_m}
                  onChange={(e) => handleInputChange('pole_height_m', parseFloat(e.target.value) || 0)}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:outline-none"
                />
                <span className="absolute right-3 top-2 text-xs text-slate-400 font-semibold">mètres</span>
              </div>
              <p className="text-[11px] text-slate-400 mt-1">Recommandé : H ≈ L de la rue</p>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">
                Espacement entre mâts (S)
              </label>
              <div className="relative">
                <input
                  type="number"
                  step="1"
                  min="5"
                  max="60"
                  value={inputs.pole_spacing_m}
                  onChange={(e) => handleInputChange('pole_spacing_m', parseFloat(e.target.value) || 0)}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:outline-none"
                />
                <span className="absolute right-3 top-2 text-xs text-slate-400 font-semibold">mètres</span>
              </div>
              <p className="text-[11px] text-slate-400 mt-1">Recommandé : S ≈ 3.0 à 3.5 × H</p>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">
                Puissance unitaire du luminaire
              </label>
              <div className="relative">
                <input
                  type="number"
                  step="5"
                  min="10"
                  max="600"
                  value={inputs.luminaire_power_w}
                  onChange={(e) => handleInputChange('luminaire_power_w', parseFloat(e.target.value) || 0)}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:outline-none"
                />
                <span className="absolute right-3 top-2 text-xs text-slate-400 font-semibold">Watts (W)</span>
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">
                Flux lumineux unitaire du luminaire
              </label>
              <div className="relative">
                <input
                  type="number"
                  step="100"
                  min="500"
                  max="80000"
                  value={inputs.luminaire_flux_lm}
                  onChange={(e) => handleInputChange('luminaire_flux_lm', parseFloat(e.target.value) || 0)}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:outline-none"
                />
                <span className="absolute right-3 top-2 text-xs text-slate-400 font-semibold">Lumens (lm)</span>
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">
                Disposition / Nombre de rangées
              </label>
              <select
                value={inputs.number_of_rows}
                onChange={(e) => handleInputChange('number_of_rows', parseInt(e.target.value, 10))}
                className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:outline-none"
              >
                <option value={1}>1 Rangée (Unilatérale d'un seul côté)</option>
                <option value={2}>2 Rangées (Bilatérale / Quinconce ou Face-à-face)</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">
                Heures de fonctionnement / jour
              </label>
              <div className="relative">
                <input
                  type="number"
                  step="0.5"
                  min="1"
                  max="24"
                  value={inputs.operating_hours_per_day}
                  onChange={(e) => handleInputChange('operating_hours_per_day', parseFloat(e.target.value) || 0)}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:outline-none"
                />
                <span className="absolute right-3 top-2 text-xs text-slate-400 font-semibold">heures/j</span>
              </div>
            </div>

            <div className="sm:col-span-2">
              <label className="block text-xs font-semibold text-slate-600 mb-1">
                Tarif électricité appliqué
              </label>
              <div className="relative">
                <input
                  type="number"
                  step="0.05"
                  min="0.1"
                  max="10"
                  value={inputs.electricity_tariff_mad}
                  onChange={(e) => handleInputChange('electricity_tariff_mad', parseFloat(e.target.value) || 0)}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:outline-none"
                />
                <span className="absolute right-3 top-2 text-xs text-slate-400 font-semibold">MAD / kWh</span>
              </div>
            </div>
          </div>
        </div>

        {/* Colonne Droite : Résultats Calculés & Sauvegarde (5 cols) */}
        <div className="lg:col-span-5 space-y-6">
          <div className="bg-slate-900 text-white p-6 rounded-2xl border border-slate-800 shadow-xl space-y-5">
            <h2 className="text-base font-bold text-white border-b border-slate-800 pb-3 flex items-center justify-between">
              <span>2. Résultats Techniques Directs</span>
              <span className="text-xs font-normal text-blue-400 bg-blue-950 px-2 py-0.5 rounded border border-blue-900">
                Calcul Temps Réel
              </span>
            </h2>

            {result ? (
              <div className="space-y-4">
                {/* Efficacité Lumineuse */}
                <div className="bg-slate-950/60 p-4 rounded-xl border border-slate-800">
                  <div className="flex items-center justify-between">
                    <span className="text-xs text-slate-400">Efficacité Lumineuse LED :</span>
                    <span className="text-xl font-extrabold text-amber-300">
                      {result.luminous_efficacy_lm_w} lm/W
                    </span>
                  </div>
                  <div className="mt-2">
                    <span
                      className={`inline-block text-[11px] font-semibold px-2 py-0.5 rounded border ${
                        getEfficacyBadge(result.luminous_efficacy_lm_w).color
                      }`}
                    >
                      {getEfficacyBadge(result.luminous_efficacy_lm_w).label}
                    </span>
                  </div>
                </div>

                {/* S/H et Nombre de candélabres */}
                <div className="grid grid-cols-2 gap-3">
                  <div className="bg-slate-950/60 p-3 rounded-xl border border-slate-800">
                    <span className="text-xs text-slate-400 block">Rapport S / H :</span>
                    <span className="text-lg font-bold text-blue-300 mt-1 block">
                      {result.spacing_height_ratio}
                    </span>
                    <span className="text-[10px] text-slate-500">Optimum : 3.0 - 3.5</span>
                  </div>

                  <div className="bg-slate-950/60 p-3 rounded-xl border border-slate-800">
                    <span className="text-xs text-slate-400 block">Nombre de mâts :</span>
                    <span className="text-lg font-bold text-emerald-400 mt-1 block">
                      {result.estimated_poles_count} candélabres
                    </span>
                    <span className="text-[10px] text-slate-500">Départ + Arrivée inclus</span>
                  </div>
                </div>

                {/* Facture et Énergie */}
                <div className="bg-slate-950/60 p-4 rounded-xl border border-slate-800 space-y-2">
                  <div className="flex justify-between text-xs">
                    <span className="text-slate-400">Consommation journalière :</span>
                    <span className="font-semibold text-slate-200">{result.daily_consumption_kwh} kWh/j</span>
                  </div>
                  <div className="flex justify-between text-xs">
                    <span className="text-slate-400">Consommation annuelle :</span>
                    <span className="font-semibold text-slate-200">{result.annual_consumption_kwh} kWh/an</span>
                  </div>
                  <div className="pt-2 border-t border-slate-800/80 flex justify-between items-center">
                    <span className="text-xs font-bold text-slate-300">Facture Annuelle Estimée :</span>
                    <span className="text-lg font-extrabold text-emerald-400">
                      {result.annual_cost_mad.toLocaleString('fr-FR')} MAD / an
                    </span>
                  </div>
                </div>

                {/* Avertissement Technique */}
                <div className="p-3 rounded-xl bg-amber-950/40 border border-amber-900/60 text-amber-200/90 text-xs flex gap-2.5">
                  <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
                  <p className="leading-snug">{result.disclaimer}</p>
                </div>

                {/* Formulaire d'enregistrement */}
                <div className="pt-4 border-t border-slate-800 space-y-3">
                  <div className="flex gap-2">
                    <input
                      type="text"
                      placeholder="Intitulé du calcul (ex: Bd Sidi Bouzid)"
                      value={titleToSave}
                      onChange={(e) => setTitleToSave(e.target.value)}
                      className="flex-1 px-3 py-2 bg-slate-950 border border-slate-700 rounded-lg text-xs text-white placeholder-slate-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
                    />
                    <select
                      value={selectedProjectId || ''}
                      onChange={(e) => setSelectedProjectId(e.target.value ? parseInt(e.target.value, 10) : undefined)}
                      className="px-2 py-2 bg-slate-950 border border-slate-700 rounded-lg text-xs text-slate-300 focus:outline-none"
                    >
                      <option value="">Lier à un projet (Optionnel)</option>
                      {projects.map((p) => (
                        <option key={p.id} value={p.id}>
                          {p.name}
                        </option>
                      ))}
                    </select>
                  </div>

                  <button
                    onClick={handleSave}
                    disabled={isSaving}
                    className="w-full py-2.5 bg-blue-600 hover:bg-blue-500 text-white font-semibold rounded-lg text-xs transition flex items-center justify-center gap-1.5 shadow"
                  >
                    <Save className="w-3.5 h-3.5" />
                    <span>{isSaving ? 'Enregistrement...' : 'Sauvegarder ce Calcul Technique'}</span>
                  </button>

                  {saveSuccess && (
                    <p className="text-center text-xs text-emerald-400 font-medium">
                      ✓ Calcul sauvegardé avec succès dans l'historique !
                    </p>
                  )}
                </div>
              </div>
            ) : (
              <div className="py-12 text-center text-slate-500 text-xs">
                Saisissez des paramètres valides pour voir les résultats.
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Tableau des Calculs Sauvegardés */}
      <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-4">
        <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
          <span>Historique des Calculs Techniques Enregistrés</span>
          <span className="text-xs font-semibold bg-slate-100 text-slate-600 px-2 py-0.5 rounded-full">
            {savedCalculations.length}
          </span>
        </h2>

        {savedCalculations.length === 0 ? (
          <p className="text-xs text-slate-400 py-4 text-center">
            Aucun calcul technique enregistré pour le moment.
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase font-semibold">
                <tr>
                  <th className="py-2.5 px-3">Date</th>
                  <th className="py-2.5 px-3">Intitulé</th>
                  <th className="py-2.5 px-3">Chaussée (L x Long)</th>
                  <th className="py-2.5 px-3">Mâts (H x S)</th>
                  <th className="py-2.5 px-3">LED (W / lm)</th>
                  <th className="py-2.5 px-3">Efficacité</th>
                  <th className="py-2.5 px-3">Mâts Est.</th>
                  <th className="py-2.5 px-3">Facture/an</th>
                  <th className="py-2.5 px-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {savedCalculations.map((c) => (
                  <tr key={c.id} className="hover:bg-slate-50/80 transition">
                    <td className="py-2.5 px-3 text-slate-500 whitespace-nowrap">
                      {new Date(c.created_at).toLocaleDateString('fr-FR')}
                    </td>
                    <td className="py-2.5 px-3 font-semibold text-slate-900">{c.title}</td>
                    <td className="py-2.5 px-3 whitespace-nowrap">
                      {c.road_width_m}m × {c.road_length_m}m
                    </td>
                    <td className="py-2.5 px-3 whitespace-nowrap">
                      H: {c.pole_height_m}m | S: {c.pole_spacing_m}m
                    </td>
                    <td className="py-2.5 px-3 whitespace-nowrap">
                      {c.luminaire_power_w}W / {c.luminaire_flux_lm}lm
                    </td>
                    <td className="py-2.5 px-3 font-bold text-amber-700">
                      {c.luminous_efficacy_lm_w} lm/W
                    </td>
                    <td className="py-2.5 px-3 font-bold text-slate-900">
                      {c.estimated_poles_count} U
                    </td>
                    <td className="py-2.5 px-3 font-semibold text-emerald-700 whitespace-nowrap">
                      {c.annual_cost_mad.toLocaleString('fr-FR')} MAD
                    </td>
                    <td className="py-2.5 px-3 text-right whitespace-nowrap">
                      <div className="flex items-center justify-end gap-1">
                        <a
                          href={api.getCalculationPdfUrl(c.id)}
                          target="_blank"
                          rel="noopener noreferrer"
                          title="Télécharger la fiche PDF A4"
                          className="p-1.5 text-blue-600 hover:bg-blue-50 rounded transition"
                        >
                          <Download className="w-4 h-4" />
                        </a>
                        <button
                          onClick={() => handleDelete(c.id)}
                          title="Supprimer ce calcul"
                          className="p-1.5 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded transition"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
