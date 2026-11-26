import React, { useState, useEffect } from 'react';
import {
  ArrowLeft, FileText, Plus, Download, Edit3, Trash2, Layers
} from 'lucide-react';
import { api } from '../services/api';
import type { ProjectDetail, WorkItem, DailyReportSummary } from '../types';

interface ProjectDetailProps {
  projectId: number;
  onBack: () => void;
  onCreateReport: (projectId: number) => void;
  onViewReport: (reportId: number) => void;
}

export const ProjectDetailPage: React.FC<ProjectDetailProps> = ({
  projectId,
  onBack,
  onCreateReport,
  onViewReport,
}) => {
  const [project, setProject] = useState<ProjectDetail | null>(null);
  const [reports, setReports] = useState<DailyReportSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'work-items' | 'reports'>('work-items');

  // Modals state
  const [showItemModal, setShowItemModal] = useState(false);
  const [editingItem, setEditingItem] = useState<WorkItem | null>(null);
  const [itemDesignation, setItemDesignation] = useState('');
  const [itemUnit, setItemUnit] = useState('U');
  const [itemPlanned, setItemPlanned] = useState<number>(0);
  const [itemWeight, setItemWeight] = useState<number | undefined>(undefined);

  const [showEditProjectModal, setShowEditProjectModal] = useState(false);
  const [editProjectData, setEditProjectData] = useState<any>({});

  useEffect(() => {
    loadData();
  }, [projectId]);

  const loadData = async () => {
    try {
      setLoading(true);
      const [projData, reportsData] = await Promise.all([
        api.getProject(projectId),
        api.getProjectReports(projectId),
      ]);
      setProject(projData);
      setReports(reportsData);
      setEditProjectData({
        name: projData.name,
        neighborhood: projData.neighborhood || '',
        company: projData.company,
        start_date: projData.start_date,
        planned_end_date: projData.planned_end_date || '',
        status: projData.status,
        notes: projData.notes || '',
        is_archived: projData.is_archived,
      });
    } catch (err: any) {
      alert(err.message || 'Erreur lors du chargement du projet.');
    } finally {
      setLoading(false);
    }
  };

  const handleSaveItem = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!itemDesignation.trim()) return;

    try {
      if (editingItem) {
        await api.updateWorkItem(projectId, editingItem.id, {
          designation: itemDesignation.trim(),
          unit: itemUnit.trim(),
          planned_quantity: itemPlanned,
          weight: itemWeight,
        });
      } else {
        await api.addWorkItem(projectId, {
          designation: itemDesignation.trim(),
          unit: itemUnit.trim(),
          planned_quantity: itemPlanned,
          weight: itemWeight,
          display_order: (project?.work_items.length || 0) + 1,
        });
      }
      setShowItemModal(false);
      setEditingItem(null);
      loadData();
    } catch (err: any) {
      alert(err.message || "Erreur lors de l'enregistrement du poste.");
    }
  };

  const handleDeleteItem = async (itemId: number) => {
    if (!window.confirm('Voulez-vous supprimer ce poste de travail ? Les métrés associés seront supprimés.')) return;
    try {
      await api.deleteWorkItem(projectId, itemId);
      loadData();
    } catch (err: any) {
      alert(err.message || 'Erreur lors de la suppression.');
    }
  };

  const handleUpdateProject = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.updateProject(projectId, editProjectData);
      setShowEditProjectModal(false);
      loadData();
    } catch (err: any) {
      alert(err.message || 'Erreur lors de la modification du projet.');
    }
  };

  const openAddItemModal = () => {
    setEditingItem(null);
    setItemDesignation('');
    setItemUnit('U');
    setItemPlanned(0);
    setItemWeight(undefined);
    setShowItemModal(true);
  };

  const openEditItemModal = (item: WorkItem) => {
    setEditingItem(item);
    setItemDesignation(item.designation);
    setItemUnit(item.unit);
    setItemPlanned(item.planned_quantity);
    setItemWeight(item.weight);
    setShowItemModal(true);
  };

  if (loading || !project) {
    return (
      <div className="py-20 text-center text-sm text-slate-500">
        Chargement des détails du chantier...
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Bouton Retour & Actions */}
      <div className="flex items-center justify-between">
        <button
          onClick={onBack}
          className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600 hover:text-blue-600 transition"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Retour à la liste des chantiers</span>
        </button>

        <div className="flex items-center gap-2">
          <button
            onClick={() => setShowEditProjectModal(true)}
            className="px-3 py-1.5 bg-white border border-slate-300 text-slate-700 hover:bg-slate-50 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition"
          >
            <Edit3 className="w-3.5 h-3.5" />
            <span>Modifier</span>
          </button>
          <button
            onClick={() => onCreateReport(project.id)}
            className="px-3.5 py-1.5 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-xs font-semibold flex items-center gap-1.5 shadow transition"
          >
            <Plus className="w-4 h-4" />
            <span>Rédiger un Rapport Journalier</span>
          </button>
        </div>
      </div>

      {/* Fiche Synthétique du Projet */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <div className="flex items-center gap-2 flex-wrap">
              <h1 className="text-2xl font-extrabold text-slate-900">{project.name}</h1>
              {project.neighborhood && (
                <span className="text-xs bg-blue-50 text-blue-700 border border-blue-200 px-2.5 py-0.5 rounded-full font-semibold">
                  {project.neighborhood}
                </span>
              )}
            </div>
            <p className="text-xs text-slate-500 mt-1">
              Entreprise adjudicataire : <strong className="text-slate-800">{project.company}</strong>
            </p>
          </div>

          <span
            className={`px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider self-start sm:self-auto border ${
              project.is_archived
                ? 'bg-slate-100 text-slate-600 border-slate-300'
                : project.status === 'TERMINE'
                ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                : 'bg-amber-50 text-amber-700 border-amber-200'
            }`}
          >
            {project.is_archived ? 'Archivé' : project.status === 'TERMINE' ? 'Achevé' : 'En Cours'}
          </span>
        </div>

        {/* Détails contractuels */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 pt-3 border-t border-slate-100 text-xs">
          <div>
            <span className="text-slate-400 block font-medium">Période d'exécution :</span>
            <span className="text-slate-800 font-semibold mt-0.5 block">
              Du {new Date(project.start_date).toLocaleDateString('fr-FR')} au{' '}
              {project.planned_end_date ? new Date(project.planned_end_date).toLocaleDateString('fr-FR') : 'Non définie'}
            </span>
          </div>

          <div>
            <span className="text-slate-400 block font-medium">Situation / Adresse :</span>
            <span className="text-slate-800 font-semibold mt-0.5 block truncate">
              {project.address_description || 'Safi'}
            </span>
          </div>

          <div>
            <span className="text-slate-400 block font-medium">Rapports Enregistrés :</span>
            <span className="text-blue-700 font-bold mt-0.5 block">
              {project.total_reports_count} journal/journaux de chantier
            </span>
          </div>
        </div>

        {project.notes && (
          <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 text-xs text-slate-600">
            <strong>Notes techniques :</strong> {project.notes}
          </div>
        )}
      </div>

      {/* Onglets : Postes de Travail vs Rapports */}
      <div className="flex border-b border-slate-200 gap-6">
        <button
          onClick={() => setActiveTab('work-items')}
          className={`pb-3 text-sm font-bold flex items-center gap-2 border-b-2 transition-all ${
            activeTab === 'work-items'
              ? 'border-blue-600 text-blue-600'
              : 'border-transparent text-slate-500 hover:text-slate-700'
          }`}
        >
          <Layers className="w-4 h-4" />
          <span>État des Postes de Travail & Métrés ({project.work_items.length})</span>
        </button>

        <button
          onClick={() => setActiveTab('reports')}
          className={`pb-3 text-sm font-bold flex items-center gap-2 border-b-2 transition-all ${
            activeTab === 'reports'
              ? 'border-blue-600 text-blue-600'
              : 'border-transparent text-slate-500 hover:text-slate-700'
          }`}
        >
          <FileText className="w-4 h-4" />
          <span>Rapports Journaliers ({reports.length})</span>
        </button>
      </div>

      {/* CONTENU ONGLET 1 : POSTES DE TRAVAIL */}
      {activeTab === 'work-items' && (
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-slate-900">Métré Quantitatif d'Avancement</h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Quantités prévues au marché, cumuls réels réalisés et restes à exécuter.
              </p>
            </div>
            <button
              onClick={openAddItemModal}
              className="px-3 py-1.5 bg-slate-100 hover:bg-slate-200 text-slate-800 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>Ajouter un poste</span>
            </button>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase font-semibold">
                <tr>
                  <th className="py-3 px-3">Poste de Travaux</th>
                  <th className="py-3 px-3 text-center">Unité</th>
                  <th className="py-3 px-3 text-right">Prévu</th>
                  <th className="py-3 px-3 text-right">Réalisé (Cumul)</th>
                  <th className="py-3 px-3 text-right">Reste</th>
                  <th className="py-3 px-4" style={{ minWidth: 160 }}>Avancement</th>
                  <th className="py-3 px-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {project.work_items.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-50/70 transition">
                    <td className="py-3 px-3 font-semibold text-slate-900">
                      {item.designation}
                      {item.weight && (
                        <span className="ml-2 text-[10px] text-slate-400 font-normal">
                          (Poids : {item.weight})
                        </span>
                      )}
                    </td>
                    <td className="py-3 px-3 text-center text-slate-500">{item.unit}</td>
                    <td className="py-3 px-3 text-right font-medium">{item.planned_quantity}</td>
                    <td className="py-3 px-3 text-right font-bold text-blue-700">
                      {item.completed_quantity}
                    </td>
                    <td className="py-3 px-3 text-right font-medium">
                      {item.is_exceeded ? (
                        <span className="text-red-600 font-bold">
                          +{Math.abs(item.remaining_quantity)} (Dépassement !)
                        </span>
                      ) : (
                        <span>{item.remaining_quantity}</span>
                      )}
                    </td>
                    <td className="py-3 px-4">
                      <div className="flex items-center gap-2">
                        <div className="flex-1 bg-slate-100 h-2 rounded-full overflow-hidden">
                          <div
                            className={`h-2 rounded-full transition-all ${
                              item.is_exceeded ? 'bg-red-500' : 'bg-blue-600'
                            }`}
                            style={{ width: `${Math.min(100, item.progress_percentage)}%` }}
                          />
                        </div>
                        <span className="text-[11px] font-bold text-slate-600 w-10 text-right">
                          {item.progress_percentage}%
                        </span>
                      </div>
                    </td>
                    <td className="py-3 px-3 text-right">
                      <div className="flex items-center justify-end gap-1">
                        <button
                          onClick={() => openEditItemModal(item)}
                          title="Modifier les quantités"
                          className="p-1 text-slate-400 hover:text-blue-600 hover:bg-blue-50 rounded"
                        >
                          <Edit3 className="w-3.5 h-3.5" />
                        </button>
                        <button
                          onClick={() => handleDeleteItem(item.id)}
                          title="Supprimer ce poste"
                          className="p-1 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* CONTENU ONGLET 2 : RAPPORTS JOURNALIERS */}
      {activeTab === 'reports' && (
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-slate-900">Journaux de Chantier & Visas</h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Rapports quotidiens téléchargeables en PDF A4 conforme aux exigences administratives de Safi.
              </p>
            </div>
            <button
              onClick={() => onCreateReport(project.id)}
              className="px-3.5 py-1.5 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-xs font-semibold flex items-center gap-1.5 shadow"
            >
              <Plus className="w-4 h-4" />
              <span>Nouveau Rapport</span>
            </button>
          </div>

          {reports.length === 0 ? (
            <div className="py-12 text-center text-slate-400 text-xs">
              Aucun rapport journalier rédigé pour ce chantier. Cliquez sur "Nouveau Rapport" pour commencer.
            </div>
          ) : (
            <div className="divide-y divide-slate-100">
              {reports.map((rep) => (
                <div key={rep.id} className="py-3.5 flex items-center justify-between gap-4">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="font-bold text-sm text-slate-900">
                        {new Date(rep.report_date).toLocaleDateString('fr-FR', {
                          weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'
                        })}
                      </span>
                      <span
                        className={`text-[10px] font-bold uppercase px-2 py-0.5 rounded ${
                          rep.status === 'VALIDE'
                            ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                            : 'bg-amber-50 text-amber-700 border border-amber-200'
                        }`}
                      >
                        {rep.status === 'VALIDE' ? 'Validé' : 'Brouillon'}
                      </span>
                      {rep.photos_count > 0 && (
                        <span className="text-[11px] text-slate-400 font-medium">
                          • {rep.photos_count} photo(s)
                        </span>
                      )}
                    </div>
                    <p className="text-xs text-slate-500 mt-1 line-clamp-1">
                      {rep.work_performed || 'Aucune description rédigée.'}
                    </p>
                  </div>

                  <div className="flex items-center gap-2 shrink-0">
                    <button
                      onClick={() => onViewReport(rep.id)}
                      className="px-3 py-1.5 bg-slate-50 hover:bg-slate-100 text-slate-700 border border-slate-300 rounded-lg text-xs font-semibold"
                    >
                      Consulter
                    </button>
                    <a
                      href={api.getReportPdfUrl(rep.id)}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="px-3 py-1.5 bg-blue-50 hover:bg-blue-100 text-blue-700 border border-blue-200 rounded-lg text-xs font-semibold flex items-center gap-1.5"
                    >
                      <Download className="w-3.5 h-3.5" />
                      <span>PDF A4</span>
                    </a>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Modal Ajout/Édition Poste de Travail */}
      {showItemModal && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-2xl">
            <h3 className="font-bold text-base text-slate-900 border-b border-slate-100 pb-3 mb-4">
              {editingItem ? 'Modifier le Poste de Travail' : 'Ajouter un Poste de Travail'}
            </h3>
            <form onSubmit={handleSaveItem} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Désignation du poste *
                </label>
                <input
                  type="text"
                  required
                  placeholder="ex: Projecteurs LED Stade"
                  value={itemDesignation}
                  onChange={(e) => setItemDesignation(e.target.value)}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Unité (U, ml, etc.) *
                  </label>
                  <input
                    type="text"
                    required
                    placeholder="U"
                    value={itemUnit}
                    onChange={(e) => setItemUnit(e.target.value)}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Quantité Prévue au Marché *
                  </label>
                  <input
                    type="number"
                    step="0.1"
                    min="0"
                    required
                    value={itemPlanned}
                    onChange={(e) => setItemPlanned(parseFloat(e.target.value) || 0)}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Poids pour calcul global (Optionnel)
                </label>
                <input
                  type="number"
                  step="1"
                  min="0"
                  placeholder="ex: 20"
                  value={itemWeight !== undefined ? itemWeight : ''}
                  onChange={(e) => setItemWeight(e.target.value ? parseFloat(e.target.value) : undefined)}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
                <p className="text-[11px] text-slate-400 mt-1">
                  L'avancement global n'est calculé que si tous les postes ont un poids explicite.
                </p>
              </div>

              <div className="flex justify-end gap-2 pt-3 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setShowItemModal(false)}
                  className="px-3 py-1.5 border border-slate-300 rounded-lg text-xs font-semibold text-slate-700 hover:bg-slate-50"
                >
                  Annuler
                </button>
                <button
                  type="submit"
                  className="px-4 py-1.5 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-xs font-semibold shadow"
                >
                  Enregistrer
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal Modification du Projet */}
      {showEditProjectModal && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-lg w-full p-6 shadow-2xl max-h-[90vh] overflow-y-auto">
            <h3 className="font-bold text-base text-slate-900 border-b border-slate-100 pb-3 mb-4">
              Modifier les Informations du Chantier
            </h3>
            <form onSubmit={handleUpdateProject} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Nom du projet *</label>
                <input
                  type="text"
                  required
                  value={editProjectData.name}
                  onChange={(e) => setEditProjectData({ ...editProjectData, name: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Quartier</label>
                  <input
                    type="text"
                    value={editProjectData.neighborhood}
                    onChange={(e) => setEditProjectData({ ...editProjectData, neighborhood: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Entreprise *</label>
                  <input
                    type="text"
                    required
                    value={editProjectData.company}
                    onChange={(e) => setEditProjectData({ ...editProjectData, company: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Statut</label>
                  <select
                    value={editProjectData.status}
                    onChange={(e) => setEditProjectData({ ...editProjectData, status: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm"
                  >
                    <option value="EN_COURS">En cours</option>
                    <option value="TERMINE">Achevé / Terminé</option>
                    <option value="EN_ATTENTE">En attente</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Archivage</label>
                  <label className="flex items-center gap-2 pt-2 text-xs text-slate-700 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={editProjectData.is_archived}
                      onChange={(e) => setEditProjectData({ ...editProjectData, is_archived: e.target.checked })}
                      className="rounded text-blue-600"
                    />
                    <span>Archiver ce chantier</span>
                  </label>
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Notes & Remarques</label>
                <textarea
                  rows={2}
                  value={editProjectData.notes}
                  onChange={(e) => setEditProjectData({ ...editProjectData, notes: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm"
                />
              </div>

              <div className="flex justify-end gap-2 pt-3 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setShowEditProjectModal(false)}
                  className="px-3 py-1.5 border border-slate-300 rounded-lg text-xs font-semibold text-slate-700 hover:bg-slate-50"
                >
                  Annuler
                </button>
                <button
                  type="submit"
                  className="px-4 py-1.5 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-xs font-semibold shadow"
                >
                  Mettre à jour
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
