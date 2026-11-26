import os
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from app.core.config import settings
from app.models.user import User
from app.api.deps import get_current_user

router = APIRouter(prefix="/media", tags=["Médias Protégés"])

@router.get("/photos/{filename}")
def get_protected_photo(
    filename: str,
    current_user: User = Depends(get_current_user)
):
    # Sécuriser contre le path traversal
    safe_filename = os.path.basename(filename)
    photo_path = os.path.join(settings.STORAGE_DIR, "photos", safe_filename)

    if not os.path.exists(photo_path) or not os.path.isfile(photo_path):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Photo introuvable.")

    return FileResponse(photo_path)

@router.get("/logos/{filename}")
def get_protected_logo(
    filename: str,
    current_user: User = Depends(get_current_user)
):
    safe_filename = os.path.basename(filename)
    logo_path = os.path.join(settings.STORAGE_DIR, "logos", safe_filename)

    if not os.path.exists(logo_path) or not os.path.isfile(logo_path):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Logo introuvable.")

    return FileResponse(logo_path)

