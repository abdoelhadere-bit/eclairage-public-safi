from pydantic import BaseModel
from typing import List, Optional
from app.schemas.report import DailyReportSummaryResponse
from app.schemas.project import ProjectResponse

class DashboardMetrics(BaseModel):
    total_projects: int
    active_projects: int
    completed_projects: int
    total_reports: int
    recent_reports: List[DailyReportSummaryResponse]
    active_projects_list: List[ProjectResponse]

