import math
from app.schemas.calculator import CalculationInput, CalculationResult, DISCLAIMER_TEXT

def calculate_technical_metrics(data: CalculationInput) -> CalculationResult:
    """
    Effectue les calculs techniques d'éclairage public et l'analyse normative NM EN 13201 :
    - Efficacité lumineuse (lm/W)
    - Rapport espacement/hauteur (S/H)
    - Estimation préliminaire du nombre de candélabres avec hypothèse d'extrémités explicite
    - Consommations énergétiques journalière et annuelle (kWh)
    - Coût d'énergie annuel estimé (MAD)
    - Détermination de la classe d'éclairage et cible en Lux selon NM EN 13201
    - Estimation préliminaire de l'éclairement moyen en Lux (méthode des flux & utilance)
    - Recommandations d'implantation et d'agencement adaptées à la largeur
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
    if data.road_width_m <= 0:
        raise ValueError("La largeur de la chaussée doit être strictement positive.")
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
    if data.road_length_m < data.pole_spacing_m:
        poles_per_row = 2
    else:
        poles_per_row = math.floor(data.road_length_m / data.pole_spacing_m) + 1
    
    total_poles = poles_per_row * data.number_of_rows

    # 4. Consommation énergétique
    total_power_kw = (total_poles * data.luminaire_power_w) / 1000.0
    daily_kwh = total_power_kw * data.operating_hours_per_day
    annual_kwh = daily_kwh * 365.0

    # 5. Coût d'énergie annuel (MAD)
    annual_cost_mad = annual_kwh * data.electricity_tariff_mad

    # 6. Référentiel normatif NM EN 13201 & Cible Lux
    road_type = getattr(data, "road_type", "distribution") or "distribution"
    if road_type == "principale":
        normative_class = "M3 / C2 (Artère urbaine principale)"
        target_lux_min = 20.0
        target_lux_max = 30.0
    elif road_type == "residentielle":
        normative_class = "M5 / P2 (Voie résidentielle calme)"
        target_lux_min = 10.0
        target_lux_max = 15.0
    elif road_type == "conflit":
        normative_class = "C1 / C2 (Zone de conflit / Carrefour)"
        target_lux_min = 25.0
        target_lux_max = 35.0
    else: # distribution / lotissement
        normative_class = "M4 / C3 (Voie de distribution / Lotissement)"
        target_lux_min = 15.0
        target_lux_max = 20.0

    # Recommandations d'implantation basées sur la largeur
    w = data.road_width_m
    if w <= 6.5:
        recommended_height_m = "5.0 à 6.0 m"
        recommended_spacing_m = "18 à 22 m"
        recommended_arrangement = "Unilatérale (D'un seul côté)"
        recommended_power_w = "30 W - 40 W (4 000 - 5 500 lm)"
    elif w <= 8.5:
        recommended_height_m = "7.0 à 8.0 m"
        recommended_spacing_m = "24 à 28 m"
        recommended_arrangement = "Unilatérale (D'un seul côté)"
        recommended_power_w = "50 W - 70 W (7 000 - 10 000 lm)"
    elif w <= 11.5:
        recommended_height_m = "8.0 à 9.0 m"
        recommended_spacing_m = "28 à 32 m"
        recommended_arrangement = "Quinconce alterné des 2 côtés (ou Unilatérale avec crosse de 1.5m)"
        recommended_power_w = "70 W - 80 W (10 000 - 12 000 lm)"
    else:
        recommended_height_m = "9.0 à 11.0 m"
        recommended_spacing_m = "30 à 35 m"
        recommended_arrangement = "Bilatérale Face-à-face ou Terre-plein central"
        recommended_power_w = "90 W - 120 W (13 000 - 18 000 lm)"

    # Estimation préliminaire de l'éclairement moyen en Lux (Méthode des flux)
    # Formule : E = (Flux * Utilance * FacteurMaintenance * NbRangées) / (Espacement * Largeur)
    # Utilance LED moderne = 0.42, Facteur de maintenance marin Safi = 0.80
    utilance = 0.42
    maintenance_factor = 0.80
    estimated_lux = round(
        (data.luminaire_flux_lm * utilance * maintenance_factor * data.number_of_rows) /
        (data.pole_spacing_m * data.road_width_m),
        1
    )

    if estimated_lux < target_lux_min:
        compliance_status = "SOUS_DIMENSIONNE"
    elif estimated_lux > target_lux_max * 1.35:
        compliance_status = "SUR_ECLAIRE"
    else:
        compliance_status = "CONFORME"

    return CalculationResult(
        luminous_efficacy_lm_w=round(efficacy, 2),
        spacing_height_ratio=round(spacing_height_ratio, 2),
        estimated_poles_count=total_poles,
        daily_consumption_kwh=round(daily_kwh, 2),
        annual_consumption_kwh=round(annual_kwh, 2),
        annual_cost_mad=round(annual_cost_mad, 2),
        normative_class=normative_class,
        target_lux_min=target_lux_min,
        target_lux_max=target_lux_max,
        estimated_lux=estimated_lux,
        compliance_status=compliance_status,
        recommended_height_m=recommended_height_m,
        recommended_spacing_m=recommended_spacing_m,
        recommended_arrangement=recommended_arrangement,
        recommended_power_w=recommended_power_w,
        disclaimer=DISCLAIMER_TEXT
    )
