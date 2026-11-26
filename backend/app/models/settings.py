from sqlalchemy import Column, Integer, String, Float
from app.core.database import Base

class AppSettings(Base):
    __tablename__ = "app_settings"

    id = Column(Integer, primary_key=True, index=True)
    supervisor_name = Column(String(100), default="Responsable Éclairage Public", nullable=False)
    supervisor_title = Column(String(100), default="Ingénieur / Chef de Service", nullable=False)
    organization_name = Column(String(150), default="Commune de Safi - Service Éclairage Public", nullable=False)
    logo_path = Column(String(255), nullable=True)
    default_electricity_tariff_mad = Column(Float, default=1.30, nullable=False)

