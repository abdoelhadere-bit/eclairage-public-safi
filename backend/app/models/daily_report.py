from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, Date, DateTime, Float, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.core.database import Base

class DailyReport(Base):
    __tablename__ = "daily_reports"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    report_date = Column(Date, nullable=False, index=True)
    company = Column(String(150), nullable=False) # Entreprise présente sur le chantier
    weather = Column(String(100), nullable=True) # Météo optionnelle
    status = Column(String(20), default="BROUILLON", nullable=False) # BROUILLON, VALIDE
    work_performed = Column(Text, nullable=True) # Travaux réalisés
    observations = Column(Text, nullable=True) # Remarques et observations
    problems_encountered = Column(Text, nullable=True) # Contraintes et blocages
    recommendations = Column(Text, nullable=True) # Directives et mesures à prendre
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    __table_args__ = (
        UniqueConstraint("project_id", "report_date", name="uq_project_report_date"),
    )

    # Relations
    project = relationship("Project", back_populates="daily_reports")
    items = relationship("DailyReportItem", back_populates="report", cascade="all, delete-orphan")
    photos = relationship("ReportPhoto", back_populates="report", cascade="all, delete-orphan")

class DailyReportItem(Base):
    __tablename__ = "daily_report_items"

    id = Column(Integer, primary_key=True, index=True)
    daily_report_id = Column(Integer, ForeignKey("daily_reports.id", ondelete="CASCADE"), nullable=False, index=True)
    work_item_id = Column(Integer, ForeignKey("work_items.id", ondelete="CASCADE"), nullable=False, index=True)
    quantity_today = Column(Float, nullable=False, default=0.0)
    notes = Column(String(255), nullable=True)

    __table_args__ = (
        UniqueConstraint("daily_report_id", "work_item_id", name="uq_report_work_item"),
    )

    # Relations
    report = relationship("DailyReport", back_populates="items")
    work_item = relationship("WorkItem", back_populates="report_items")

