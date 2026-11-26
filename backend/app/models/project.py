from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, Date, DateTime, Boolean
from sqlalchemy.orm import relationship
from app.core.database import Base

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    neighborhood = Column(String(100), nullable=True) # Quartier / Lotissement
    address_description = Column(Text, nullable=True)
    company = Column(String(150), nullable=False) # Entreprise adjudicataire
    start_date = Column(Date, nullable=False)
    planned_end_date = Column(Date, nullable=True)
    status = Column(String(30), default="EN_COURS", nullable=False) # EN_COURS, TERMINE, EN_ATTENTE
    is_archived = Column(Boolean, default=False, nullable=False, index=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relations
    work_items = relationship("WorkItem", back_populates="project", cascade="all, delete-orphan", order_by="WorkItem.display_order")
    daily_reports = relationship("DailyReport", back_populates="project", cascade="all, delete-orphan", order_by="DailyReport.report_date.desc()")
    calculations = relationship("TechnicalCalculation", back_populates="project")

