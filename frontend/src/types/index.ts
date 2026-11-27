export interface User {
  id: number;
  username: string;
  email: string;
  created_at: string;
  last_login?: string;
}

export interface AuthStatus {
  authenticated: boolean;
  user?: User;
  csrf_token?: string;
}

export interface AppSettings {
  id: number;
  supervisor_name: string;
  supervisor_title: string;
  organization_name: string;
  logo_path?: string;
  default_electricity_tariff_mad: number;
}

export interface WorkItem {
  id: number;
  project_id: number;
  designation: string;
  unit: string;
  planned_quantity: number;
  display_order: number;
  weight?: number;
  completed_quantity: number;
  remaining_quantity: number;
  progress_percentage: number;
  is_exceeded: boolean;
}

export interface Project {
  id: number;
  name: string;
  neighborhood?: string;
  address_description?: string;
  company: string;
  start_date: string;
  planned_end_date?: string;
  status: 'EN_COURS' | 'TERMINE' | 'EN_ATTENTE' | 'ARCHIVE';
  is_archived: boolean;
  notes?: string;
  created_at: string;
  updated_at: string;
  total_reports_count: number;
  weighted_progress_percentage?: number;
}

export interface ProjectDetail extends Project {
  work_items: WorkItem[];
}

export interface ReportItemEntry {
  work_item_id: number;
  quantity_today: number;
  notes?: string;
}

export interface ReportItemProgress extends ReportItemEntry {
  designation: string;
  unit: string;
  planned_quantity: number;
  previous_cumulative_quantity: number;
  new_cumulative_quantity: number;
  remaining_quantity: number;
  progress_percentage: number;
  is_exceeded: boolean;
}

export interface ReportPhoto {
  id: number;
  daily_report_id: number;
  file_path: string;
  original_filename: string;
  caption?: string;
  created_at: string;
}

export interface DailyReportSummary {
  id: number;
  project_id: number;
  project_name?: string;
  report_date: string;
  company: string;
  weather?: string;
  status: 'BROUILLON' | 'VALIDE';
  work_performed?: string;
  observations?: string;
  problems_encountered?: string;
  recommendations?: string;
  photos_count: number;
  created_at: string;
  updated_at: string;
}

export interface DailyReportDetail extends DailyReportSummary {
  items: ReportItemProgress[];
  photos: ReportPhoto[];
}

export interface CalculationInput {
  title?: string;
  project_id?: number;
  road_type?: string;
  road_width_m: number;
  road_length_m: number;
  pole_height_m: number;
  pole_spacing_m: number;
  luminaire_power_w: number;
  luminaire_flux_lm: number;
  number_of_rows: number;
  operating_hours_per_day: number;
  electricity_tariff_mad: number;
  notes?: string;
}

export interface CalculationResult {
  luminous_efficacy_lm_w: number;
  spacing_height_ratio: number;
  estimated_poles_count: number;
  daily_consumption_kwh: number;
  annual_consumption_kwh: number;
  annual_cost_mad: number;
  normative_class?: string;
  target_lux_min?: number;
  target_lux_max?: number;
  estimated_lux?: number;
  compliance_status?: string;
  recommended_height_m?: string;
  recommended_spacing_m?: string;
  recommended_arrangement?: string;
  recommended_power_w?: string;
  disclaimer: string;
}

export interface TechnicalCalculation extends CalculationInput, CalculationResult {
  id: number;
  created_at: string;
}

export interface DashboardMetrics {
  total_projects: number;
  active_projects: number;
  completed_projects: number;
  total_reports: number;
  recent_reports: DailyReportSummary[];
  active_projects_list: Project[];
}
