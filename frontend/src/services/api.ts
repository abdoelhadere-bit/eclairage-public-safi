import type {
  AuthStatus, AppSettings, Project, ProjectDetail, DailyReportSummary,
  DailyReportDetail, CalculationInput, CalculationResult, TechnicalCalculation,
  DashboardMetrics, WorkItem
} from '../types';

const API_BASE = '/api';

function getCsrfToken(): string | null {
  const match = document.cookie.match(new RegExp('(^| )safi_ep_csrf=([^;]+)'));
  return match ? decodeURIComponent(match[2]) : null;
}

async function request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers || {});
  
  // Ajouter le header CSRF pour les méthodes modificatrices
  const method = (options.method || 'GET').toUpperCase();
  if (['POST', 'PUT', 'DELETE', 'PATCH'].includes(method)) {
    const csrf = getCsrfToken();
    if (csrf) {
      headers.set('X-CSRF-Token', csrf);
    }
  }

  // Ne pas écraser Content-Type si on envoie du FormData (ex: upload fichier)
  if (!(options.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers,
    credentials: 'include', // Envoi et réception automatique des cookies HttpOnly
  });

  if (response.status === 401) {
    if (window.location.pathname !== '/login') {
      window.dispatchEvent(new CustomEvent('auth:unauthorized'));
    }
    const errData = await response.json().catch(() => ({}));
    throw new Error(errData.detail || 'Session expirée. Veuillez vous reconnecter.');
  }

  if (!response.ok) {
    const errData = await response.json().catch(() => ({}));
    throw new Error(errData.detail || `Erreur serveur (${response.status})`);
  }

  // Gérer les réponses vides (ex: DELETE 204 ou JSON vide)
  const contentType = response.headers.get('content-type');
  if (contentType && contentType.includes('application/json')) {
    return response.json();
  }
  return response.blob() as unknown as T;
}

export const api = {
  // --- AUTHENTIFICATION ---
  login: (username: string, password: string) =>
    request<AuthStatus>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    }),

  logout: () =>
    request<{ message: string }>('/auth/logout', { method: 'POST' }),

  getMe: () =>
    request<AuthStatus>('/auth/me'),

  changePassword: (current_password: string, new_password: string) =>
    request<{ message: string }>('/auth/change-password', {
      method: 'POST',
      body: JSON.stringify({ current_password, new_password }),
    }),

  // --- TABLEAU DE BORD ---
  getDashboard: () =>
    request<DashboardMetrics>('/dashboard'),

  // --- PARAMÈTRES ---
  getSettings: () =>
    request<AppSettings>('/settings'),

  updateSettings: (data: Partial<AppSettings>) =>
    request<AppSettings>('/settings', {
      method: 'PUT',
      body: JSON.stringify(data),
    }),

  uploadLogo: (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    return request<AppSettings>('/settings/logo', {
      method: 'POST',
      body: formData,
    });
  },

  // --- PROJETS ---
  getProjects: (status?: string, includeArchived = false) => {
    const params = new URLSearchParams();
    if (status) params.append('status', status);
    if (includeArchived) params.append('include_archived', 'true');
    const query = params.toString() ? `?${params.toString()}` : '';
    return request<Project[]>(`/projects${query}`);
  },

  getProject: (id: number) =>
    request<ProjectDetail>(`/projects/${id}`),

  createProject: (data: any) =>
    request<ProjectDetail>('/projects', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  updateProject: (id: number, data: any) =>
    request<ProjectDetail>(`/projects/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),

  deleteProject: (id: number) =>
    request<{ message: string }>(`/projects/${id}`, { method: 'DELETE' }),

  addWorkItem: (projectId: number, item: any) =>
    request<WorkItem>(`/projects/${projectId}/work-items`, {
      method: 'POST',
      body: JSON.stringify(item),
    }),

  updateWorkItem: (projectId: number, itemId: number, item: any) =>
    request<WorkItem>(`/projects/${projectId}/work-items/${itemId}`, {
      method: 'PUT',
      body: JSON.stringify(item),
    }),

  deleteWorkItem: (projectId: number, itemId: number) =>
    request<{ message: string }>(`/projects/${projectId}/work-items/${itemId}`, { method: 'DELETE' }),

  // --- RAPPORTS JOURNALIERS ---
  getProjectReports: (projectId: number) =>
    request<DailyReportSummary[]>(`/projects/${projectId}/reports`),

  getReport: (reportId: number) =>
    request<DailyReportDetail>(`/reports/${reportId}`),

  createReport: (projectId: number, reportData: any) =>
    request<DailyReportDetail>(`/projects/${projectId}/reports`, {
      method: 'POST',
      body: JSON.stringify(reportData),
    }),

  updateReport: (reportId: number, reportData: any) =>
    request<DailyReportDetail>(`/reports/${reportId}`, {
      method: 'PUT',
      body: JSON.stringify(reportData),
    }),

  deleteReport: (reportId: number) =>
    request<{ message: string }>(`/reports/${reportId}`, { method: 'DELETE' }),

  uploadReportPhoto: (reportId: number, file: File, caption?: string) => {
    const formData = new FormData();
    formData.append('file', file);
    if (caption) formData.append('caption', caption);
    return request<any>(`/reports/${reportId}/photos`, {
      method: 'POST',
      body: formData,
    });
  },

  deleteReportPhoto: (reportId: number, photoId: number) =>
    request<{ message: string }>(`/reports/${reportId}/photos/${photoId}`, { method: 'DELETE' }),

  getReportPdfUrl: (reportId: number) =>
    `${API_BASE}/reports/${reportId}/pdf`,

  // --- CALCULATEUR TECHNIQUE ---
  calculate: (data: CalculationInput) =>
    request<CalculationResult>('/calculator/calculate', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  saveCalculation: (data: CalculationInput & { title: string }) =>
    request<TechnicalCalculation>('/calculator/save', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  getSavedCalculations: (projectId?: number) => {
    const query = projectId ? `?project_id=${projectId}` : '';
    return request<TechnicalCalculation[]>(`/calculator/saved${query}`);
  },

  deleteCalculation: (id: number) =>
    request<{ message: string }>(`/calculator/saved/${id}`, { method: 'DELETE' }),

  getCalculationPdfUrl: (id: number) =>
    `${API_BASE}/calculator/saved/${id}/pdf`,
};
