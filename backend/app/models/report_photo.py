from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class ReportPhoto(Base):
    __tablename__ = "report_photos"

    id = Column(Integer, primary_key=True, index=True)
    daily_report_id = Column(Integer, ForeignKey("daily_reports.id", ondelete="CASCADE"), nullable=False, index=True)
    file_path = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    caption = Column(String(255), nullable=True) # Légende optionnelle
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    # Relations
    report = relationship("DailyReport", back_populates="photos")

