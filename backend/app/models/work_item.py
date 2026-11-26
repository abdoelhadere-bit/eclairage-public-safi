from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class WorkItem(Base):
    __tablename__ = "work_items"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    designation = Column(String(150), nullable=False) # e.g. Candélabres, Luminaires LED, etc.
    unit = Column(String(20), nullable=False) # e.g. U, ml, m², etc.
    planned_quantity = Column(Float, nullable=False, default=0.0)
    display_order = Column(Integer, default=0, nullable=False)
    weight = Column(Float, nullable=True) # Pondération optionnelle pour % global explicite

    # Relations
    project = relationship("Project", back_populates="work_items")
    report_items = relationship("DailyReportItem", back_populates="work_item", cascade="all, delete-orphan")

