import math
from app.schemas.calculator import CalculationInput, CalculationResult, DISCLAIMER_TEXT

def calculate_technical_metrics(data: CalculationInput) -> CalculationResult:
    """
    Effectue les calculs techniques d'éclairage public :
    - Efficacité lumineuse (lm/W)
    - Rapport espacement/hauteur (S/H)
    - Estimation préliminaire du nombre de candélabres avec hypothèse d'extrémités explicite
    - Consommations énergétiques journalière et annuelle (kWh)
    - Coût d'énergie annuel estimé (MAD)

    Règle stricte : Ne calcule aucun éclairement (lux) ni luminance (cd/m²) à partir
    des seuls Watts ou Lumens, et n'attribue aucun label de conformité normative sans étude photométrique.
    """
    if data.luminaire_power_w <= 0:
        raise ValueError("La puissance du luminaire doit être strictement positive.")
    if data.luminaire_flux_lm <= 0:
        raise ValueError("Le flux lumineux du luminaire doit être strictement positive.")
    if data.pole_height_m <= 0:
        raise ValueError("La hauteur du mât doit être strictement positive.")
    if data.pole_spacing_m <= 0:
        raise ValueError("L'espacement entre mâts doit être strictement positif.")
    if data.road_length_m <= 0:
        raise ValueError("La longueur de la chaussée doit être strictement positive.")
    if data.operating_hours_per_day <= 0 or data.operating_hours_per_day > 24:
        raise ValueError("Les heures de fonctionnement journalières doivent être comprises entre 0 et 24h.")
    if data.electricity_tariff_mad <= 0:
        raise ValueError("Le tarif d'électricité doit être strictement positif.")
    if data.number_of_rows < 1:
        raise ValueError("Le nombre de rangées doit être au minimum de 1.")

    # 1. Efficacité lumineuse (lm/W)
    efficacy = data.luminaire_flux_lm / data.luminaire_power_w

    # 2. Rapport Espacement / Hauteur (S/H)
    spacing_height_ratio = data.pole_spacing_m / data.pole_height_m

    # 3. Estimation préliminaire du nombre de mâts
    # Hypothèse explicite : Un candélabre est placé au point de départ (0m) et à l'arrivée (Lm).
    # Nombre d'intervalles = L / S.
    # Pour un tronçon avec candélabres aux deux extrémités : mâts par rangée = floor(L / S) + 1.
    if data.road_length_m < data.pole_spacing_m:
        poles_per_row = 2 # Au minimum début et fin de tronçon
    else:
        poles_per_row = math.floor(data.road_length_m / data.pole_spacing_m) + 1
    
    total_poles = poles_per_row * data.number_of_rows

    # 4. Consommation énergétique
    total_power_kw = (total_poles * data.luminaire_power_w) / 1000.0
    daily_kwh = total_power_kw * data.operating_hours_per_day
    annual_kwh = daily_kwh * 365.0

    # 5. Coût d'énergie annuel (MAD)
    annual_cost_mad = annual_kwh * data.electricity_tariff_mad

    return CalculationResult(
        luminous_efficacy_lm_w=round(efficacy, 2),
        spacing_height_ratio=round(spacing_height_ratio, 2),
        estimated_poles_count=total_poles,
        daily_consumption_kwh=round(daily_kwh, 2),
        annual_consumption_kwh=round(annual_kwh, 2),
        annual_cost_mad=round(annual_cost_mad, 2),
        disclaimer=DISCLAIMER_TEXT
    )

