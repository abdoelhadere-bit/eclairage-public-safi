from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from sqlalchemy.orm import Session
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.core.database import get_db
from app.core.config import settings
from app.core.security import (
    verify_password, hash_password, create_access_token, generate_csrf_token
)
from app.models.user import User
from app.schemas.auth import (
    LoginRequest, ChangePasswordRequest, UserResponse, AuthStatusResponse
)
from app.api.deps import get_current_user

limiter = Limiter(key_func=get_remote_address)
router = APIRouter(prefix="/auth", tags=["Authentification"])

@router.post("/login", response_model=AuthStatusResponse)
@limiter.limit(settings.LOGIN_RATE_LIMIT)
def login(
    request: Request,
    response: Response,
    payload: LoginRequest,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.username == payload.username.strip()).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Identifiants incorrects. Accès strictement réservé à l'administrateur.",
        )

    # Mise à jour de la dernière connexion
    user.last_login = datetime.now(timezone.utc)
    db.commit()

    token = create_access_token(subject=user.id)
    csrf_token = generate_csrf_token()

    # Définition du cookie HttpOnly sécurisé
    cookie_kwargs = {
        "key": settings.SESSION_COOKIE_NAME,
        "value": token,
        "httponly": True,
        "max_age": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "expires": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "samesite": "lax",
        "secure": settings.is_production, # True en production HTTPS
    }
    response.set_cookie(**cookie_kwargs)

    # Définition du cookie CSRF accessible par le frontend
    response.set_cookie(
        key=settings.CSRF_COOKIE_NAME,
        value=csrf_token,
        httponly=False,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        samesite="lax",
        secure=settings.is_production,
    )

    return AuthStatusResponse(
        authenticated=True,
        user=UserResponse.model_validate(user),
        csrf_token=csrf_token
    )

@router.post("/logout")
def logout(response: Response, current_user: User = Depends(get_current_user)):
    response.delete_cookie(settings.SESSION_COOKIE_NAME)
    response.delete_cookie(settings.CSRF_COOKIE_NAME)
    return {"message": "Déconnexion réussie."}

@router.get("/me", response_model=AuthStatusResponse)
def get_me(request: Request, current_user: User = Depends(get_current_user)):
    csrf_token = request.cookies.get(settings.CSRF_COOKIE_NAME) or generate_csrf_token()
    return AuthStatusResponse(
        authenticated=True,
        user=UserResponse.model_validate(current_user),
        csrf_token=csrf_token
    )

@router.post("/change-password")
def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Le mot de passe actuel est incorrect."
        )
    
    if len(payload.new_password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Le nouveau mot de passe doit comporter au moins 8 caractères."
        )

    current_user.hashed_password = hash_password(payload.new_password)
    db.commit()
    return {"message": "Mot de passe modifié avec succès."}

