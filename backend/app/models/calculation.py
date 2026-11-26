from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class TechnicalCalculation(Base):
    __tablename__ = "technical_calculations"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True, index=True)
    title = Column(String(150), nullable=False)
    
    # Inputs
    road_width_m = Column(Float, nullable=False)
    road_length_m = Column(Float, nullable=False)
    pole_height_m = Column(Float, nullable=False)
    pole_spacing_m = Column(Float, nullable=False)
    luminaire_power_w = Column(Float, nullable=False)
    luminaire_flux_lm = Column(Float, nullable=False)
    number_of_rows = Column(Integer, default=1, nullable=False) # 1=unilatéral, 2=bilatéral/quinconce
    operating_hours_per_day = Column(Float, default=11.0, nullable=False)
    electricity_tariff_mad = Column(Float, default=1.30, nullable=False)

    # Outputs calculated
    luminous_efficacy_lm_w = Column(Float, nullable=False)
    spacing_height_ratio = Column(Float, nullable=False) # S/H
    estimated_poles_count = Column(Integer, nullable=False) # Nombre préliminaire
    daily_consumption_kwh = Column(Float, nullable=False)
    annual_consumption_kwh = Column(Float, nullable=False)
    annual_cost_mad = Column(Float, nullable=False)

    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    # Relations
    project = relationship("Project", back_populates="calculations")

