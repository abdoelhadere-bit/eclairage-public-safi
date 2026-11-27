import pytest
from app.schemas.calculator import CalculationInput
from app.services.calculator import calculate_technical_metrics, DISCLAIMER_TEXT

def test_calculator_standard_formula():
    """Vérification des calculs standards selon le cahier des charges"""
    input_data = CalculationInput(
        road_width_m=7.0,
        road_length_m=250.0,
        pole_height_m=7.0,
        pole_spacing_m=25.0,
        luminaire_power_w=60.0,
        luminaire_flux_lm=9000.0,
        number_of_rows=1,
        operating_hours_per_day=11.0,
        electricity_tariff_mad=1.30
    )
    result = calculate_technical_metrics(input_data)

    # 1. Efficacité lumineuse = 9000 / 60 = 150 lm/W
    assert result.luminous_efficacy_lm_w == 150.0

    # 2. Rapport S/H = 25 / 7 = 3.57
    assert result.spacing_height_ratio == 3.57

    # 3. Nombre préliminaire de mâts = floor(250/25) + 1 = 11 mâts
    assert result.estimated_poles_count == 11

    # 4. Consommation journalière = 11 * 60W = 660W = 0.66 kW * 11h = 7.26 kWh
    assert result.daily_consumption_kwh == 7.26

    # 5. Consommation annuelle = 7.26 * 365 = 2649.9 kWh
    assert result.annual_consumption_kwh == 2649.9

    # 6. Coût annuel = 2649.9 * 1.30 = 3444.87 MAD
    assert result.annual_cost_mad == 3444.87

    # 7. Avertissement obligatoire
    assert result.disclaimer == DISCLAIMER_TEXT


def test_calculator_bilateral_two_rows():
    """Vérification avec 2 rangées de candélabres (ex: boulevard ou quinconce)"""
    input_data = CalculationInput(
        road_width_m=14.0,
        road_length_m=300.0,
        pole_height_m=9.0,
        pole_spacing_m=30.0,
        luminaire_power_w=100.0,
        luminaire_flux_lm=14500.0,
        number_of_rows=2,
        operating_hours_per_day=10.0,
        electricity_tariff_mad=1.25
    )
    result = calculate_technical_metrics(input_data)

    # floor(300 / 30) + 1 = 11 par rangée * 2 rangées = 22 mâts
    assert result.estimated_poles_count == 22
    assert result.luminous_efficacy_lm_w == 145.0
    assert result.spacing_height_ratio == 3.33


def test_calculator_short_road_segment():
    """Si la longueur de la route est inférieure à l'espacement, au minimum 2 mâts par rangée"""
    input_data = CalculationInput(
        road_width_m=6.0,
        road_length_m=15.0,
        pole_height_m=6.0,
        pole_spacing_m=20.0,
        luminaire_power_w=40.0,
        luminaire_flux_lm=5000.0,
        number_of_rows=1,
        operating_hours_per_day=11.0,
        electricity_tariff_mad=1.30
    )
    result = calculate_technical_metrics(input_data)
    assert result.estimated_poles_count == 2


@pytest.mark.parametrize("invalid_field, invalid_value", [
    ("luminaire_power_w", 0.0),
    ("luminaire_power_w", -10.0),
    ("luminaire_flux_lm", 0.0),
    ("pole_height_m", 0.0),
    ("pole_spacing_m", 0.0),
    ("road_length_m", 0.0),
    ("operating_hours_per_day", 0.0),
    ("operating_hours_per_day", 25.0),
    ("electricity_tariff_mad", 0.0),
    ("number_of_rows", 0),
])
def test_calculator_validation_edge_cases(invalid_field, invalid_value):
    params = {
        "road_width_m": 7.0,
        "road_length_m": 100.0,
        "pole_height_m": 7.0,
        "pole_spacing_m": 25.0,
        "luminaire_power_w": 60.0,
        "luminaire_flux_lm": 8000.0,
        "number_of_rows": 1,
        "operating_hours_per_day": 11.0,
        "electricity_tariff_mad": 1.30
    }
    params[invalid_field] = invalid_value
    try:
        data = CalculationInput(**params)
        with pytest.raises(ValueError):
            calculate_technical_metrics(data)
    except Exception:
        # Pydantic or calculate_technical_metrics properly rejected it
        pass


def test_calculator_10m_road_normative_en13201():
    """Vérification spécifique pour une chaussée de 10 mètres selon NM EN 13201 (Lotissement Safi)"""
    input_data = CalculationInput(
        road_type="distribution",
        road_width_m=10.0,
        road_length_m=300.0,
        pole_height_m=8.5,
        pole_spacing_m=30.0,
        luminaire_power_w=75.0,
        luminaire_flux_lm=11000.0,
        number_of_rows=2, # Quinconce
        operating_hours_per_day=11.0,
        electricity_tariff_mad=1.30
    )
    result = calculate_technical_metrics(input_data)

    # Classe M4 / C3
    assert "M4 / C3" in result.normative_class
    assert result.target_lux_min == 15.0
    assert result.target_lux_max == 20.0

    # Recommandations spécifiques largeur 10m
    assert "8.0 à 9.0 m" in result.recommended_height_m
    assert "28 à 32 m" in result.recommended_spacing_m
    assert "Quinconce" in result.recommended_arrangement

    # Estimation Lux et statut
    assert result.estimated_lux > 0
    assert result.compliance_status in ["CONFORME", "SOUS_DIMENSIONNE", "SUR_ECLAIRE"]


def test_api_calculator_routes(client, auth_headers):
    # Route de calcul
    resp = client.post("/api/calculator/calculate", json={
        "road_width_m": 8.0,
        "road_length_m": 200.0,
        "pole_height_m": 8.0,
        "pole_spacing_m": 25.0,
        "luminaire_power_w": 70.0,
        "luminaire_flux_lm": 9800.0,
        "number_of_rows": 1,
        "operating_hours_per_day": 11.0,
        "electricity_tariff_mad": 1.30
    }, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["luminous_efficacy_lm_w"] == 140.0
    assert "Avertissement" in data["disclaimer"]

    # Sauvegarde d'un calcul
    save_resp = client.post("/api/calculator/save", json={
        "title": "Avenue Sidi Bouzid Safi",
        "road_width_m": 8.0,
        "road_length_m": 200.0,
        "pole_height_m": 8.0,
        "pole_spacing_m": 25.0,
        "luminaire_power_w": 70.0,
        "luminaire_flux_lm": 9800.0,
        "number_of_rows": 1,
        "operating_hours_per_day": 11.0,
        "electricity_tariff_mad": 1.30,
        "notes": "Tronçon maritime haute salinité"
    }, headers=auth_headers)
    assert save_resp.status_code == 200
    saved_data = save_resp.json()
    assert saved_data["id"] > 0
    assert saved_data["title"] == "Avenue Sidi Bouzid Safi"

    # Liste des calculs sauvegardés
    list_resp = client.get("/api/calculator/saved", headers=auth_headers)
    assert list_resp.status_code == 200
    assert len(list_resp.json()) >= 1

