from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import date, datetime

class ReportItemEntry(BaseModel):
    work_item_id: int
    quantity_today: float = Field(..., ge=0.0, description="Quantité réalisée aujourd'hui (doit être ≥ 0)")
    notes: Optional[str] = Field(None, max_length=255)

class ReportItemProgress(ReportItemEntry):
    designation: str
    unit: str
    planned_quantity: float
    previous_cumulative_quantity: float
    new_cumulative_quantity: float
    remaining_quantity: float
    progress_percentage: float
    is_exceeded: bool = False

class PhotoResponse(BaseModel):
    id: int
    daily_report_id: int
    file_path: str
    original_filename: str
    caption: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class DailyReportBase(BaseModel):
    report_date: date
    company: str = Field(..., min_length=2, max_length=150)
    weather: Optional[str] = Field(None, max_length=100)
    status: str = Field("BROUILLON", pattern="^(BROUILLON|VALIDE)$")
    work_performed: Optional[str] = None
    observations: Optional[str] = None
    problems_encountered: Optional[str] = None
    recommendations: Optional[str] = None

class DailyReportCreate(DailyReportBase):
    project_id: int
    items: List[ReportItemEntry] = []

class DailyReportUpdate(BaseModel):
    report_date: Optional[date] = None
    company: Optional[str] = None
    weather: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(BROUILLON|VALIDE)$")
    work_performed: Optional[str] = None
    observations: Optional[str] = None
    problems_encountered: Optional[str] = None
    recommendations: Optional[str] = None
    items: Optional[List[ReportItemEntry]] = None

class DailyReportSummaryResponse(DailyReportBase):
    id: int
    project_id: int
    project_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    photos_count: int = 0

    model_config = ConfigDict(from_attributes=True)

class DailyReportDetailResponse(DailyReportSummaryResponse):
    items: List[ReportItemProgress] = []
    photos: List[PhotoResponse] = []
