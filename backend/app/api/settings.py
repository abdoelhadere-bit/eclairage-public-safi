import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.config import settings
from app.models.settings import AppSettings
from app.models.user import User
from app.schemas.settings import AppSettingsResponse, AppSettingsUpdate
from app.api.deps import get_current_user

router = APIRouter(prefix="/settings", tags=["Paramètres"])

@router.get("", response_model=AppSettingsResponse)
def get_settings(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    app_settings = db.query(AppSettings).first()
    if not app_settings:
        app_settings = AppSettings()
        db.add(app_settings)
        db.commit()
        db.refresh(app_settings)
    return app_settings

@router.put("", response_model=AppSettingsResponse)
def update_settings(
    payload: AppSettingsUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    app_settings = db.query(AppSettings).first()
    if not app_settings:
        app_settings = AppSettings()
        db.add(app_settings)

    app_settings.supervisor_name = payload.supervisor_name.strip()
    app_settings.supervisor_title = payload.supervisor_title.strip()
    app_settings.organization_name = payload.organization_name.strip()
    app_settings.default_electricity_tariff_mad = float(payload.default_electricity_tariff_mad)

    db.commit()
    db.refresh(app_settings)
    return app_settings

@router.post("/logo", response_model=AppSettingsResponse)
def upload_logo(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    app_settings = db.query(AppSettings).first()
    if not app_settings:
        app_settings = AppSettings()
        db.add(app_settings)

    # Validation de l'extension
    ext = file.filename.split(".")[-1].lower() if "." in file.filename else ""
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Format de fichier non autorisé. Formats acceptés : {', '.join(settings.ALLOWED_EXTENSIONS)}"
        )

    # Validation de la taille (max MAX_UPLOAD_SIZE_MB)
    content = file.file.read()
    if len(content) > settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Le fichier dépasse la taille maximale autorisée de {settings.MAX_UPLOAD_SIZE_MB} Mo."
        )

    logos_dir = os.path.join(settings.STORAGE_DIR, "logos")
    os.makedirs(logos_dir, exist_ok=True)

    filename = f"logo_{uuid.uuid4().hex[:10]}.{ext}"
    file_path = os.path.join(logos_dir, filename)

    with open(file_path, "wb") as f:
        f.write(content)

    # Supprimer l'ancien logo si existant
    if app_settings.logo_path:
        old_file = os.path.join(logos_dir, app_settings.logo_path)
        if os.path.exists(old_file):
            try:
                os.remove(old_file)
            except OSError:
                pass

    app_settings.logo_path = filename
    db.commit()
    db.refresh(app_settings)
    return app_settings

