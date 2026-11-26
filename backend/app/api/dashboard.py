from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.project import Project
from app.models.daily_report import DailyReport
from app.models.user import User
from app.schemas.dashboard import DashboardMetrics
from app.schemas.report import DailyReportSummaryResponse
from app.schemas.project import ProjectResponse
from app.services.cumulative import calculate_project_work_items_progress
from app.api.deps import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Tableau de Bord"])

@router.get("", response_model=DashboardMetrics)
def get_dashboard_metrics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    total_projects = db.query(Project).filter(Project.is_archived == False).count()
    active_projects = db.query(Project).filter(Project.is_archived == False, Project.status == "EN_COURS").count()
    completed_projects = db.query(Project).filter(Project.is_archived == False, Project.status == "TERMINE").count()
    total_reports = db.query(DailyReport).count()

    recent_reports_raw = db.query(DailyReport).order_by(DailyReport.report_date.desc(), DailyReport.id.desc()).limit(5).all()
    recent_reports = []
    for r in recent_reports_raw:
        s = DailyReportSummaryResponse.model_validate(r)
        s.project_name = r.project.name if r.project else "Inconnu"
        s.photos_count = len(r.photos)
        recent_reports.append(s)

    active_projects_raw = db.query(Project).filter(Project.is_archived == False, Project.status == "EN_COURS").order_by(Project.created_at.desc()).limit(6).all()
    active_projects_list = []
    for p in active_projects_raw:
        reports_count = db.query(DailyReport).filter(DailyReport.project_id == p.id).count()
        _, weighted_pct = calculate_project_work_items_progress(p, db)
        p_resp = ProjectResponse.model_validate(p)
        p_resp.total_reports_count = reports_count
        p_resp.weighted_progress_percentage = weighted_pct
        active_projects_list.append(p_resp)

    return DashboardMetrics(
        total_projects=total_projects,
        active_projects=active_projects,
        completed_projects=completed_projects,
        total_reports=total_reports,
        recent_reports=recent_reports,
        active_projects_list=active_projects_list
    )

