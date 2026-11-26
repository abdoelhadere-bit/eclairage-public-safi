from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import date, datetime

class WorkItemBase(BaseModel):
    designation: str = Field(..., min_length=2, max_length=150)
    unit: str = Field(..., max_length=20)
    planned_quantity: float = Field(..., ge=0.0)
    display_order: int = Field(0, ge=0)
    weight: Optional[float] = Field(None, ge=0.0, description="Pondération pour calcul global optionnel")

class WorkItemCreate(WorkItemBase):
    pass

class WorkItemUpdate(BaseModel):
    designation: Optional[str] = None
    unit: Optional[str] = None
    planned_quantity: Optional[float] = Field(None, ge=0.0)
    display_order: Optional[int] = None
    weight: Optional[float] = None

class WorkItemProgress(WorkItemBase):
    id: int
    project_id: int
    completed_quantity: float = 0.0
    remaining_quantity: float = 0.0
    progress_percentage: float = 0.0
    is_exceeded: bool = False

    model_config = ConfigDict(from_attributes=True)

class ProjectBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=150)
    neighborhood: Optional[str] = Field(None, max_length=100)
    address_description: Optional[str] = None
    company: str = Field(..., min_length=2, max_length=150)
    start_date: date
    planned_end_date: Optional[date] = None
    status: str = Field("EN_COURS", pattern="^(EN_COURS|TERMINE|EN_ATTENTE|ARCHIVE)$")
    notes: Optional[str] = None

class ProjectCreate(ProjectBase):
    custom_work_items: Optional[List[WorkItemCreate]] = None
    use_default_work_items: bool = True

class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=3, max_length=150)
    neighborhood: Optional[str] = None
    address_description: Optional[str] = None
    company: Optional[str] = None
    start_date: Optional[date] = None
    planned_end_date: Optional[date] = None
    status: Optional[str] = Field(None, pattern="^(EN_COURS|TERMINE|EN_ATTENTE|ARCHIVE)$")
    is_archived: Optional[bool] = None
    notes: Optional[str] = None

class ProjectResponse(ProjectBase):
    id: int
    is_archived: bool
    created_at: datetime
    updated_at: datetime
    total_reports_count: int = 0
    weighted_progress_percentage: Optional[float] = None

    model_config = ConfigDict(from_attributes=True)

class ProjectDetailResponse(ProjectResponse):
    work_items: List[WorkItemProgress] = []
