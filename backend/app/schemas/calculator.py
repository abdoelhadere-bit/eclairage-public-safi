from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime

DISCLAIMER_TEXT = (
    "Avertissement technique : Ce calcul d'implantation et l'estimation en Lux sont donnés à titre indicatif "
    "(méthode des flux avec utilance LED η_util ≈ 0.42 et facteur de maintenance côtier MF = 0.80 pour Safi). "
    "Il ne certifie pas formellement la conformité aux normes d'éclairage (NM EN 13201). "
    "Seule une étude photométrique détaillée (DIALux / Relux avec fichiers .IES ou .LDT) fait foi pour la réception finale."
)

class CalculationInput(BaseModel):
    title: Optional[str] = "Calcul de dimensionnement"
    project_id: Optional[int] = None
    road_type: Optional[str] = Field("distribution", description="Type de voie / Usage selon NM EN 13201")
    road_width_m: float = Field(..., gt=0.0, description="Largeur de la chaussée (m)")
    road_length_m: float = Field(..., gt=0.0, description="Longueur du tronçon (m)")
    pole_height_m: float = Field(..., gt=0.0, description="Hauteur du mât (m)")
    pole_spacing_m: float = Field(..., gt=0.0, description="Espacement entre mâts (m)")
    luminaire_power_w: float = Field(..., gt=0.0, description="Puissance électrique unitaire du luminaire (W)")
    luminaire_flux_lm: float = Field(..., gt=0.0, description="Flux lumineux unitaire du luminaire (Lumens)")
    number_of_rows: int = Field(1, ge=1, le=4, description="Nombre de rangées de candélabres (1=unilatéral, 2=bilatéral/quinconce)")
    operating_hours_per_day: float = Field(11.0, gt=0.0, le=24.0, description="Heures de fonctionnement journalières")
    electricity_tariff_mad: float = Field(1.30, gt=0.0, description="Tarif d'électricité (MAD/kWh)")
    notes: Optional[str] = None

class CalculationResult(BaseModel):
    luminous_efficacy_lm_w: float
    spacing_height_ratio: float
    estimated_poles_count: int
    daily_consumption_kwh: float
    annual_consumption_kwh: float
    annual_cost_mad: float
    
    # Norme NM EN 13201 & Éclairement
    normative_class: str = "M4 / C3 (Voie de distribution / Lotissement)"
    target_lux_min: float = 15.0
    target_lux_max: float = 20.0
    estimated_lux: float = 0.0
    compliance_status: str = "CONFORME" # CONFORME, SOUS_DIMENSIONNE, SUR_ECLAIRE
    recommended_height_m: str = "8.0 à 9.0 m"
    recommended_spacing_m: str = "28 à 32 m"
    recommended_arrangement: str = "Quinconce alterné des 2 côtés"
    recommended_power_w: str = "70 W - 80 W (10 000 - 12 000 lm)"

    disclaimer: str = DISCLAIMER_TEXT

class CalculationSaveRequest(CalculationInput):
    title: str = Field(..., min_length=3, max_length=150)

class TechnicalCalculationResponse(CalculationInput, CalculationResult):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
