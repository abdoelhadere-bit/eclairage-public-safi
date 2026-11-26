from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

class AppSettingsBase(BaseModel):
    supervisor_name: str = Field(..., max_length=100)
    supervisor_title: str = Field(..., max_length=100)
    organization_name: str = Field(..., max_length=150)
    default_electricity_tariff_mad: float = Field(..., gt=0.0)

class AppSettingsUpdate(AppSettingsBase):
    pass

class AppSettingsResponse(AppSettingsBase):
    id: int
    logo_path: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
