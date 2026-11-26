def test_generate_daily_report_pdf(client, auth_headers):
    # Créer un projet et un rapport
    p_resp = client.post("/api/projects", json={
        "name": "Lotissement Annakhil Safi",
        "company": "Entreprise Générale de Safi",
        "start_date": "2026-09-01",
        "use_default_work_items": True
    }, headers=auth_headers)
    project_id = p_resp.json()["id"]

    r_resp = client.post(f"/api/projects/{project_id}/reports", json={
        "project_id": project_id,
        "report_date": "2026-09-10",
        "company": "Entreprise Générale de Safi",
        "weather": "Ciel dégagé, vent côtier",
        "status": "VALIDE",
        "work_performed": "Tirage du câble armé U1000 ARVFV sur 300 mètres linéaires.",
        "observations": "Profondeur de tranchée respectée (85 cm). Grillage avertisseur rouge posé.",
        "problems_encountered": "Croisement avec conduite d'eau potable RADEES signalé.",
        "recommendations": "Procéder au scellement des massifs avant mercredi.",
        "items": []
    }, headers=auth_headers)
    report_id = r_resp.json()["id"]

    # Télécharger le PDF
    pdf_resp = client.get(f"/api/reports/{report_id}/pdf", headers=auth_headers)
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF")
    assert len(pdf_resp.content) > 1000


def test_generate_calculation_pdf(client, auth_headers):
    save_resp = client.post("/api/calculator/save", json={
        "title": "Boulevard Hassan II Safi",
        "road_width_m": 12.0,
        "road_length_m": 450.0,
        "pole_height_m": 9.0,
        "pole_spacing_m": 28.0,
        "luminaire_power_w": 90.0,
        "luminaire_flux_lm": 13500.0,
        "number_of_rows": 2,
        "operating_hours_per_day": 11.0,
        "electricity_tariff_mad": 1.30,
        "notes": "Remplacement des anciennes lampes au sodium haute pression (SHP) par des LED"
    }, headers=auth_headers)
    calc_id = save_resp.json()["id"]

    pdf_resp = client.get(f"/api/calculator/saved/{calc_id}/pdf", headers=auth_headers)
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF")
    assert len(pdf_resp.content) > 1000

