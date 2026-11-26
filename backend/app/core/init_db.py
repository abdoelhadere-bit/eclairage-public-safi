from sqlalchemy.orm import Session
from app.models.user import User
from app.models.settings import AppSettings
from app.core.config import settings
from app.core.security import hash_password

def init_db(db: Session) -> None:
    # 1. Vérifier si un compte administrateur existe
    existing_user = db.query(User).first()
    if not existing_user:
        admin_user = User(
            username=settings.ADMIN_INITIAL_USERNAME,
            email=settings.ADMIN_INITIAL_EMAIL,
            hashed_password=hash_password(settings.ADMIN_INITIAL_PASSWORD)
        )
        db.add(admin_user)
        db.commit()

    # 2. Vérifier si les paramètres de l'application existent
    existing_settings = db.query(AppSettings).first()
    if not existing_settings:
        default_settings = AppSettings(
            supervisor_name="Responsable Technique",
            supervisor_title="Chef de Service Éclairage Public",
            organization_name="Commune de Safi - Division des Réseaux & Éclairage Public",
            default_electricity_tariff_mad=1.30
        )
        db.add(default_settings)
        db.commit()

