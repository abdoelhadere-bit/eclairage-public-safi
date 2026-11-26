import React, { useState, useEffect } from 'react';
import {
  FolderGit2, Plus, Search, Building2, Calendar, ChevronRight, X
} from 'lucide-react';
import { api } from '../services/api';
import type { Project } from '../types';

interface ProjectsListProps {
  onSelectProject: (projectId: number) => void;
}

export const ProjectsList: React.FC<ProjectsListProps> = ({ onSelectProject }) => {
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('');
  const [includeArchived, setIncludeArchived] = useState(false);
  const [showModal, setShowModal] = useState(false);

  // Formulaire de création de nouveau projet
  const [formData, setFormData] = useState({
    name: '',
    neighborhood: '',
    address_description: '',
    company: '',
    start_date: new Date().toISOString().split('T')[0],
    planned_end_date: '',
    status: 'EN_COURS',
    notes: '',
    use_default_work_items: true,
  });
  const [formSubmitting, setFormSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchProjects();
  }, [statusFilter, includeArchived]);

  const fetchProjects = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await api.getProjects(statusFilter || undefined, includeArchived);
      setProjects(data);
    } catch (err: any) {
      setError(err.message || 'Erreur lors du chargement des chantiers.');
    } finally {
      setLoading(false);
    }
  };

  const handleCreateProject = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formData.name.trim() || !formData.company.trim() || !formData.start_date) {
      alert('Veuillez remplir au moins le nom du lotissement, l’entreprise et la date de démarrage.');
      return;
    }

    try {
      setFormSubmitting(true);
      const newProj = await api.createProject({
        ...formData,
        planned_end_date: formData.planned_end_date || null,
        neighborhood: formData.neighborhood.trim() || null,
        address_description: formData.address_description.trim() || null,
        notes: formData.notes.trim() || null,
      });
      setShowModal(false);
      setFormData({
        name: '',
        neighborhood: '',
        address_description: '',
        company: '',
        start_date: new Date().toISOString().split('T')[0],
        planned_end_date: '',
        status: 'EN_COURS',
        notes: '',
        use_default_work_items: true,
      });
      // Ouvrir directement la fiche du projet créé
      onSelectProject(newProj.id);
    } catch (err: any) {
      alert(err.message || 'Erreur lors de la création du projet.');
    } finally {
      setFormSubmitting(false);
    }
  };

  const filteredProjects = projects.filter((p) => {
    const q = search.toLowerCase();
    return (
      p.name.toLowerCase().includes(q) ||
      (p.neighborhood && p.neighborhood.toLowerCase().includes(q)) ||
      p.company.toLowerCase().includes(q)
    );
  });

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* En-tête de la page */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <FolderGit2 className="w-6 h-6 text-blue-600" />
            <span>Chantiers & Lotissements de Safi</span>
          </h1>
          <p className="text-sm text-slate-500 mt-1">
            Gestion des projets d'éclairage public, contrôle des postes et suivi des entreprises adjudicataires.
          </p>
        </div>

        <button
          onClick={() => setShowModal(true)}
          className="inline-flex items-center gap-2 px-4 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-sm font-semibold shadow-sm transition"
        >
          <Plus className="w-4 h-4" />
          <span>Nouveau Projet</span>
        </button>
      </div>

      {error && (
        <div className="p-4 bg-red-50 border border-red-200 text-red-700 text-xs rounded-xl">
          {error}
        </div>
      )}

      {/* Barre de Recherche et Filtres */}
      <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm flex flex-col md:flex-row gap-4 justify-between items-center">
        {/* Recherche */}
        <div className="relative w-full md:w-96">
          <Search className="w-4 h-4 absolute left-3.5 top-3 text-slate-400" />
          <input
            type="text"
            placeholder="Rechercher par lotissement, quartier ou entreprise..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-10 pr-4 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        {/* Filtres de statut */}
        <div className="flex flex-wrap items-center gap-2 w-full md:w-auto">
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-xs font-semibold text-slate-700 focus:outline-none"
          >
            <option value="">Tous les statuts</option>
            <option value="EN_COURS">En cours</option>
            <option value="TERMINE">Terminés</option>
            <option value="EN_ATTENTE">En attente</option>
          </select>

          <label className="flex items-center gap-2 text-xs text-slate-600 cursor-pointer select-none bg-slate-50 border border-slate-300 px-3 py-2 rounded-lg">
            <input
              type="checkbox"
              checked={includeArchived}
              onChange={(e) => setIncludeArchived(e.target.checked)}
              className="rounded text-blue-600"
            />
            <span>Inclure les archivés</span>
          </label>
        </div>
      </div>

      {/* Liste des Chantiers */}
      {loading ? (
        <div className="py-20 text-center text-sm text-slate-400">
          Chargement de la liste des projets...
        </div>
      ) : filteredProjects.length === 0 ? (
        <div className="bg-white p-12 rounded-2xl border border-slate-200 text-center">
          <Building2 className="w-12 h-12 text-slate-300 mx-auto mb-3" />
          <h3 className="text-base font-semibold text-slate-800">Aucun projet trouvé</h3>
          <p className="text-xs text-slate-500 mt-1 max-w-sm mx-auto">
            Aucun projet ne correspond à vos critères de recherche. Créez un nouveau chantier pour démarrer.
          </p>
          <button
            onClick={() => setShowModal(true)}
            className="mt-4 inline-flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg text-xs font-semibold hover:bg-blue-700"
          >
            <Plus className="w-4 h-4" />
            <span>Créer un Projet</span>
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {filteredProjects.map((p) => {
            const isCompleted = p.status === 'TERMINE';
            return (
              <div
                key={p.id}
                onClick={() => onSelectProject(p.id)}
                className="bg-white rounded-2xl border border-slate-200 hover:border-blue-400 hover:shadow-md transition-all cursor-pointer p-5 flex flex-col justify-between group"
              >
                <div>
                  <div className="flex items-start justify-between gap-2">
                    <span
                      className={`text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full border ${
                        p.is_archived
                          ? 'bg-slate-100 text-slate-600 border-slate-300'
                          : isCompleted
                          ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                          : 'bg-amber-50 text-amber-700 border-amber-200'
                      }`}
                    >
                      {p.is_archived ? 'Archivé' : isCompleted ? 'Achevé' : 'En Cours'}
                    </span>

                    <span className="text-xs font-semibold text-slate-400">
                      {p.total_reports_count} rapport(s)
                    </span>
                  </div>

                  <h3 className="font-bold text-slate-900 text-base mt-2.5 group-hover:text-blue-600 transition-colors">
                    {p.name}
                  </h3>

                  {p.neighborhood && (
                    <p className="text-xs text-blue-600 font-semibold mt-0.5">
                      Quartier : {p.neighborhood}
                    </p>
                  )}

                  <div className="mt-3 text-xs text-slate-500 space-y-1">
                    <p>
                      Entreprise : <strong className="text-slate-800">{p.company}</strong>
                    </p>
                    <p className="flex items-center gap-1.5 text-slate-400">
                      <Calendar className="w-3.5 h-3.5" />
                      <span>
                        Démarré le {new Date(p.start_date).toLocaleDateString('fr-FR')}
                      </span>
                    </p>
                  </div>
                </div>

                <div className="mt-5 pt-3 border-t border-slate-100 flex items-center justify-between">
                  <span className="text-xs font-semibold text-blue-600 group-hover:underline">
                    Ouvrir le suivi de chantier
                  </span>
                  <ChevronRight className="w-4 h-4 text-slate-400 group-hover:translate-x-1 transition-transform" />
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Modal Création de Projet */}
      {showModal && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-lg w-full p-6 shadow-2xl border border-slate-100 max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3 mb-4">
              <h3 className="font-bold text-lg text-slate-900">Nouveau Projet / Lotissement</h3>
              <button
                onClick={() => setShowModal(false)}
                className="p-1 text-slate-400 hover:text-slate-600 rounded-lg"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleCreateProject} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Nom du Lotissement / Projet *
                </label>
                <input
                  type="text"
                  required
                  placeholder="ex: Lotissement Al Bassatine"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Quartier / Emplacement
                  </label>
                  <input
                    type="text"
                    placeholder="ex: Sidi Bouzid"
                    value={formData.neighborhood}
                    onChange={(e) => setFormData({ ...formData, neighborhood: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Entreprise Adjudicataire *
                  </label>
                  <input
                    type="text"
                    required
                    placeholder="ex: Électro-Safi SARL"
                    value={formData.company}
                    onChange={(e) => setFormData({ ...formData, company: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Date de démarrage *
                  </label>
                  <input
                    type="date"
                    required
                    value={formData.start_date}
                    onChange={(e) => setFormData({ ...formData, start_date: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Date de fin prévisionnelle
                  </label>
                  <input
                    type="date"
                    value={formData.planned_end_date}
                    onChange={(e) => setFormData({ ...formData, planned_end_date: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Description / Situation
                </label>
                <input
                  type="text"
                  placeholder="ex: Tranches 1 et 2 - Près du rond-point"
                  value={formData.address_description}
                  onChange={(e) => setFormData({ ...formData, address_description: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Notes & Contraintes particulières
                </label>
                <textarea
                  rows={2}
                  placeholder="ex: Spécifications anti-corrosion marine exigées..."
                  value={formData.notes}
                  onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              {/* Case à cocher des 6 postes de travail par défaut */}
              <div className="p-3 bg-blue-50/60 rounded-xl border border-blue-200/80">
                <label className="flex items-start gap-2.5 cursor-pointer select-none">
                  <input
                    type="checkbox"
                    checked={formData.use_default_work_items}
                    onChange={(e) => setFormData({ ...formData, use_default_work_items: e.target.checked })}
                    className="rounded text-blue-600 mt-0.5"
                  />
                  <div className="text-xs">
                    <strong className="text-blue-900 block font-semibold">
                      Créer automatiquement les 6 postes de travail standards :
                    </strong>
                    <span className="text-blue-700">
                      Candélabres (U), Luminaires LED (U), Câbles (ml), Tranchées (ml), Massifs (U), Armoires (U).
                    </span>
                  </div>
                </label>
              </div>

              <div className="flex justify-end gap-3 pt-3 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-4 py-2 border border-slate-300 rounded-lg text-xs font-semibold text-slate-700 hover:bg-slate-50"
                >
                  Annuler
                </button>
                <button
                  type="submit"
                  disabled={formSubmitting}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-xs font-semibold shadow"
                >
                  {formSubmitting ? 'Création en cours...' : 'Créer et configurer'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
