from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.project import Project
from app.models.work_item import WorkItem
from app.models.daily_report import DailyReport
from app.models.user import User
from app.schemas.project import (
    ProjectCreate, ProjectUpdate, ProjectResponse, ProjectDetailResponse,
    WorkItemCreate, WorkItemUpdate, WorkItemProgress
)
from app.services.cumulative import calculate_project_work_items_progress
from app.api.deps import get_current_user

router = APIRouter(prefix="/projects", tags=["Projets & Chantiers"])

DEFAULT_WORK_ITEMS = [
    {"designation": "Candélabres / Mâts métalliques", "unit": "U", "planned_quantity": 0.0, "display_order": 1},
    {"designation": "Luminaires LED", "unit": "U", "planned_quantity": 0.0, "display_order": 2},
    {"designation": "Câbles armés basse tension", "unit": "ml", "planned_quantity": 0.0, "display_order": 3},
    {"designation": "Fouilles en tranchée & Fourreaux", "unit": "ml", "planned_quantity": 0.0, "display_order": 4},
    {"designation": "Massifs d'ancrage en béton", "unit": "U", "planned_quantity": 0.0, "display_order": 5},
    {"designation": "Armoires de commande & Protection", "unit": "U", "planned_quantity": 0.0, "display_order": 6},
]

@router.get("", response_model=List[ProjectResponse])
def list_projects(
    status_filter: Optional[str] = Query(None, alias="status"),
    include_archived: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Project)
    if not include_archived:
        query = query.filter(Project.is_archived == False)
    if status_filter:
        query = query.filter(Project.status == status_filter)
    
    projects = query.order_by(Project.created_at.desc()).all()
    results = []
    for p in projects:
        reports_count = db.query(DailyReport).filter(DailyReport.project_id == p.id).count()
        _, weighted_pct = calculate_project_work_items_progress(p, db)
        p_resp = ProjectResponse.model_validate(p)
        p_resp.total_reports_count = reports_count
        p_resp.weighted_progress_percentage = weighted_pct
        results.append(p_resp)
    return results

@router.post("", response_model=ProjectDetailResponse)
def create_project(
    payload: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = Project(
        name=payload.name.strip(),
        neighborhood=payload.neighborhood.strip() if payload.neighborhood else None,
        address_description=payload.address_description,
        company=payload.company.strip(),
        start_date=payload.start_date,
        planned_end_date=payload.planned_end_date,
        status=payload.status,
        notes=payload.notes
    )
    db.add(project)
    db.flush()

    # Postes de travail par défaut
    if payload.use_default_work_items:
        for item_data in DEFAULT_WORK_ITEMS:
            db.add(WorkItem(
                project_id=project.id,
                designation=item_data["designation"],
                unit=item_data["unit"],
                planned_quantity=item_data["planned_quantity"],
                display_order=item_data["display_order"]
            ))

    # Postes personnalisés supplémentaires
    if payload.custom_work_items:
        current_max_order = len(DEFAULT_WORK_ITEMS) if payload.use_default_work_items else 0
        for idx, item in enumerate(payload.custom_work_items):
            db.add(WorkItem(
                project_id=project.id,
                designation=item.designation.strip(),
                unit=item.unit.strip(),
                planned_quantity=item.planned_quantity,
                display_order=current_max_order + idx + 1,
                weight=item.weight
            ))

    db.commit()
    db.refresh(project)

    items_progress, weighted_pct = calculate_project_work_items_progress(project, db)
    resp = ProjectDetailResponse.model_validate(project)
    resp.work_items = items_progress
    resp.weighted_progress_percentage = weighted_pct
    resp.total_reports_count = 0
    return resp

@router.get("/{project_id}", response_model=ProjectDetailResponse)
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Projet introuvable.")

    items_progress, weighted_pct = calculate_project_work_items_progress(project, db)
    reports_count = db.query(DailyReport).filter(DailyReport.project_id == project.id).count()

    resp = ProjectDetailResponse.model_validate(project)
    resp.work_items = items_progress
    resp.weighted_progress_percentage = weighted_pct
    resp.total_reports_count = reports_count
    return resp

@router.put("/{project_id}", response_model=ProjectDetailResponse)
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Projet introuvable.")

    update_data = payload.model_dump(exclude_unset=True)
    for field, val in update_data.items():
        setattr(project, field, val)

    db.commit()
    db.refresh(project)

    items_progress, weighted_pct = calculate_project_work_items_progress(project, db)
    reports_count = db.query(DailyReport).filter(DailyReport.project_id == project.id).count()

    resp = ProjectDetailResponse.model_validate(project)
    resp.work_items = items_progress
    resp.weighted_progress_percentage = weighted_pct
    resp.total_reports_count = reports_count
    return resp

@router.delete("/{project_id}")
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Projet introuvable.")
    db.delete(project)
    db.commit()
    return {"message": "Projet supprimé avec succès."}

# Postes de travail (Work Items) CRUD
@router.post("/{project_id}/work-items", response_model=WorkItemProgress)
def add_work_item(
    project_id: int,
    payload: WorkItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Projet introuvable.")

    wi = WorkItem(
        project_id=project_id,
        designation=payload.designation.strip(),
        unit=payload.unit.strip(),
        planned_quantity=payload.planned_quantity,
        display_order=payload.display_order,
        weight=payload.weight
    )
    db.add(wi)
    db.commit()
    db.refresh(wi)

    return WorkItemProgress(
        id=wi.id,
        project_id=wi.project_id,
        designation=wi.designation,
        unit=wi.unit,
        planned_quantity=wi.planned_quantity,
        display_order=wi.display_order,
        weight=wi.weight,
        completed_quantity=0.0,
        remaining_quantity=wi.planned_quantity,
        progress_percentage=0.0,
        is_exceeded=False
    )

@router.put("/{project_id}/work-items/{work_item_id}", response_model=WorkItemProgress)
def update_work_item(
    project_id: int,
    work_item_id: int,
    payload: WorkItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    wi = db.query(WorkItem).filter(WorkItem.id == work_item_id, WorkItem.project_id == project_id).first()
    if not wi:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Poste de travail introuvable.")

    update_data = payload.model_dump(exclude_unset=True)
    for field, val in update_data.items():
        setattr(wi, field, val)

    db.commit()
    db.refresh(wi)

    project = db.query(Project).filter(Project.id == project_id).first()
    items_progress, _ = calculate_project_work_items_progress(project, db)
    matching = next((item for item in items_progress if item.id == work_item_id), None)
    return matching

@router.delete("/{project_id}/work-items/{work_item_id}")
def delete_work_item(
    project_id: int,
    work_item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    wi = db.query(WorkItem).filter(WorkItem.id == work_item_id, WorkItem.project_id == project_id).first()
    if not wi:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Poste de travail introuvable.")
    db.delete(wi)
    db.commit()
    return {"message": "Poste de travail supprimé avec succès."}

