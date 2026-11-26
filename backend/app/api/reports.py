import os
import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.config import settings
from app.models.project import Project
from app.models.daily_report import DailyReport, DailyReportItem
from app.models.report_photo import ReportPhoto
from app.models.settings import AppSettings
from app.models.user import User
from app.schemas.report import (
    DailyReportCreate, DailyReportUpdate, DailyReportSummaryResponse, DailyReportDetailResponse, PhotoResponse
)
from app.services.cumulative import calculate_daily_report_items_progress
from app.services.pdf_generator import generate_daily_report_pdf
from app.api.deps import get_current_user

router = APIRouter(prefix="", tags=["Rapports Journaliers"])

@router.get("/projects/{project_id}/reports", response_model=List[DailyReportSummaryResponse])
def list_project_reports(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Projet introuvable.")

    reports = db.query(DailyReport).filter(DailyReport.project_id == project_id).order_by(DailyReport.report_date.desc()).all()
    results = []
    for r in reports:
        summary = DailyReportSummaryResponse.model_validate(r)
        summary.project_name = project.name
        summary.photos_count = len(r.photos)
        results.append(summary)
    return results

@router.post("/projects/{project_id}/reports", response_model=DailyReportDetailResponse)
def create_daily_report(
    project_id: int,
    payload: DailyReportCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Projet introuvable.")

    # Vérifier l'unicité de la date pour ce projet
    existing = db.query(DailyReport).filter(
        DailyReport.project_id == project_id,
        DailyReport.report_date == payload.report_date
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Un rapport existe déjà pour la date du {payload.report_date.strftime('%d/%m/%Y')}. Veuillez modifier le rapport existant."
        )

    report = DailyReport(
        project_id=project_id,
        report_date=payload.report_date,
        company=payload.company.strip(),
        weather=payload.weather.strip() if payload.weather else None,
        status=payload.status,
        work_performed=payload.work_performed,
        observations=payload.observations,
        problems_encountered=payload.problems_encountered,
        recommendations=payload.recommendations
    )
    db.add(report)
    db.flush()

    for item in payload.items:
        if item.quantity_today < 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Une quantité réalisée ne peut pas être négative.")
        
        db.add(DailyReportItem(
            daily_report_id=report.id,
            work_item_id=item.work_item_id,
            quantity_today=item.quantity_today,
            notes=item.notes
        ))

    db.commit()
    db.refresh(report)

    items_progress = calculate_daily_report_items_progress(report, db)
    summary = DailyReportSummaryResponse.model_validate(report)
    summary.project_name = project.name
    summary.photos_count = 0

    return DailyReportDetailResponse(
        **summary.model_dump(),
        items=items_progress,
        photos=[]
    )

@router.get("/reports/{report_id}", response_model=DailyReportDetailResponse)
def get_daily_report(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    report = db.query(DailyReport).filter(DailyReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rapport journalier introuvable.")

    items_progress = calculate_daily_report_items_progress(report, db)
    summary = DailyReportSummaryResponse.model_validate(report)
    summary.project_name = report.project.name if report.project else None
    summary.photos_count = len(report.photos)

    return DailyReportDetailResponse(
        **summary.model_dump(),
        items=items_progress,
        photos=[PhotoResponse.model_validate(p) for p in report.photos]
    )

@router.put("/reports/{report_id}", response_model=DailyReportDetailResponse)
def update_daily_report(
    report_id: int,
    payload: DailyReportUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    report = db.query(DailyReport).filter(DailyReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rapport journalier introuvable.")

    # Vérification si la date change
    if payload.report_date and payload.report_date != report.report_date:
        existing = db.query(DailyReport).filter(
            DailyReport.project_id == report.project_id,
            DailyReport.report_date == payload.report_date,
            DailyReport.id != report_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Un autre rapport existe déjà pour la date du {payload.report_date.strftime('%d/%m/%Y')}."
            )
        report.report_date = payload.report_date

    if payload.company is not None:
        report.company = payload.company.strip()
    if payload.weather is not None:
        report.weather = payload.weather.strip()
    if payload.status is not None:
        report.status = payload.status
    if payload.work_performed is not None:
        report.work_performed = payload.work_performed
    if payload.observations is not None:
        report.observations = payload.observations
    if payload.problems_encountered is not None:
        report.problems_encountered = payload.problems_encountered
    if payload.recommendations is not None:
        report.recommendations = payload.recommendations

    # Mise à jour des quantités par poste
    if payload.items is not None:
        # Supprimer les anciens items du rapport
        db.query(DailyReportItem).filter(DailyReportItem.daily_report_id == report.id).delete()
        for item in payload.items:
            if item.quantity_today < 0:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Une quantité ne peut pas être négative.")
            db.add(DailyReportItem(
                daily_report_id=report.id,
                work_item_id=item.work_item_id,
                quantity_today=item.quantity_today,
                notes=item.notes
            ))

    db.commit()
    db.refresh(report)

    items_progress = calculate_daily_report_items_progress(report, db)
    summary = DailyReportSummaryResponse.model_validate(report)
    summary.project_name = report.project.name if report.project else None
    summary.photos_count = len(report.photos)

    return DailyReportDetailResponse(
        **summary.model_dump(),
        items=items_progress,
        photos=[PhotoResponse.model_validate(p) for p in report.photos]
    )

@router.delete("/reports/{report_id}")
def delete_daily_report(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    report = db.query(DailyReport).filter(DailyReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rapport journalier introuvable.")

    # Supprimer les fichiers physiques des photos associées
    for photo in report.photos:
        photo_path = os.path.join(settings.STORAGE_DIR, "photos", photo.file_path)
        if os.path.exists(photo_path):
            try:
                os.remove(photo_path)
            except OSError:
                pass

    db.delete(report)
    db.commit()
    return {"message": "Rapport journalier supprimé avec succès."}

@router.post("/reports/{report_id}/photos", response_model=PhotoResponse)
def upload_report_photo(
    report_id: int,
    file: UploadFile = File(...),
    caption: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    report = db.query(DailyReport).filter(DailyReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rapport journalier introuvable.")

    ext = file.filename.split(".")[-1].lower() if "." in file.filename else ""
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Format d'image non autorisé. Formats acceptés : {', '.join(settings.ALLOWED_EXTENSIONS)}"
        )

    content = file.file.read()
    if len(content) > settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"L'image dépasse la taille maximale autorisée de {settings.MAX_UPLOAD_SIZE_MB} Mo."
        )

    photos_dir = os.path.join(settings.STORAGE_DIR, "photos")
    os.makedirs(photos_dir, exist_ok=True)

    saved_filename = f"rep_{report_id}_{uuid.uuid4().hex[:10]}.{ext}"
    full_path = os.path.join(photos_dir, saved_filename)

    with open(full_path, "wb") as f:
        f.write(content)

    photo = ReportPhoto(
        daily_report_id=report_id,
        file_path=saved_filename,
        original_filename=file.filename,
        caption=caption.strip() if caption else None
    )
    db.add(photo)
    db.commit()
    db.refresh(photo)

    return PhotoResponse.model_validate(photo)

@router.delete("/reports/{report_id}/photos/{photo_id}")
def delete_report_photo(
    report_id: int,
    photo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    photo = db.query(ReportPhoto).filter(
        ReportPhoto.id == photo_id,
        ReportPhoto.daily_report_id == report_id
    ).first()
    if not photo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Photo introuvable.")

    photo_path = os.path.join(settings.STORAGE_DIR, "photos", photo.file_path)
    if os.path.exists(photo_path):
        try:
            os.remove(photo_path)
        except OSError:
            pass

    db.delete(photo)
    db.commit()
    return {"message": "Photo supprimée avec succès."}

@router.get("/reports/{report_id}/pdf")
def download_daily_report_pdf(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    report = db.query(DailyReport).filter(DailyReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rapport journalier introuvable.")

    items_progress = calculate_daily_report_items_progress(report, db)
    app_settings = db.query(AppSettings).first() or AppSettings()

    pdf_bytes = generate_daily_report_pdf(
        report=report,
        items_progress=items_progress,
        settings=app_settings,
        storage_dir=settings.STORAGE_DIR
    )

    clean_project_name = "".join(c for c in report.project.name if c.isalnum() or c in (' ', '_', '-')).strip().replace(' ', '_')
    filename = f"Rapport_{clean_project_name}_{report.report_date.strftime('%Y%m%d')}.pdf"

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )
