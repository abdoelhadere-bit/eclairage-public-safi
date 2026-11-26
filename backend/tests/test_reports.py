def test_daily_report_creation_and_cumulative_totals(client, auth_headers):
    # 1. Créer un projet avec des postes prévus
    p_resp = client.post("/api/projects", json={
        "name": "Lotissement Al Firdaous Safi",
        "company": "Société Travaux Électriques Safi",
        "start_date": "2026-07-01",
        "use_default_work_items": True
    }, headers=auth_headers)
    project = p_resp.json()
    project_id = project["id"]
    
    candélabre_item = next(wi for wi in project["work_items"] if "Candélabres" in wi["designation"])
    candelabre_id = candélabre_item["id"]

    # Mettre à jour la quantité prévue à 10 candélabres
    client.put(f"/api/projects/{project_id}/work-items/{candelabre_id}", json={
        "planned_quantity": 10.0
    }, headers=auth_headers)

    # 2. Créer le Rapport du Jour 1 (2026-07-05) : 4 candélabres
    rep1_resp = client.post(f"/api/projects/{project_id}/reports", json={
        "project_id": project_id,
        "report_date": "2026-07-05",
        "company": "Société Travaux Électriques Safi",
        "weather": "Ensoleillé",
        "status": "VALIDE",
        "work_performed": "Levage et scellement des candélabres 1 à 4",
        "items": [
            {"work_item_id": candelabre_id, "quantity_today": 4.0}
        ]
    }, headers=auth_headers)
    assert rep1_resp.status_code == 200
    rep1 = rep1_resp.json()
    item1 = next(it for it in rep1["items"] if it["work_item_id"] == candelabre_id)
    assert item1["previous_cumulative_quantity"] == 0.0
    assert item1["quantity_today"] == 4.0
    assert item1["new_cumulative_quantity"] == 4.0
    assert item1["remaining_quantity"] == 6.0
    assert item1["progress_percentage"] == 40.0
    assert item1["is_exceeded"] is False

    # 3. Créer le Rapport du Jour 2 (2026-07-06) : 5 candélabres
    rep2_resp = client.post(f"/api/projects/{project_id}/reports", json={
        "project_id": project_id,
        "report_date": "2026-07-06",
        "company": "Société Travaux Électriques Safi",
        "status": "VALIDE",
        "work_performed": "Levage des candélabres 5 à 9",
        "items": [
            {"work_item_id": candelabre_id, "quantity_today": 5.0}
        ]
    }, headers=auth_headers)
    assert rep2_resp.status_code == 200
    rep2 = rep2_resp.json()
    item2 = next(it for it in rep2["items"] if it["work_item_id"] == candelabre_id)
    assert item2["previous_cumulative_quantity"] == 4.0
    assert item2["quantity_today"] == 5.0
    assert item2["new_cumulative_quantity"] == 9.0
    assert item2["remaining_quantity"] == 1.0
    assert item2["progress_percentage"] == 90.0

    # 4. Modification rétroactive du Rapport 1 (Passage de 4 à 6 candélabres)
    client.put(f"/api/reports/{rep1['id']}", json={
        "items": [
            {"work_item_id": candelabre_id, "quantity_today": 6.0}
        ]
    }, headers=auth_headers)

    # 5. Vérifier que le Rapport 2 a automatiquement recalculé son cumul antérieur et son nouveau cumul
    rep2_updated = client.get(f"/api/reports/{rep2['id']}", headers=auth_headers).json()
    item2_updated = next(it for it in rep2_updated["items"] if it["work_item_id"] == candelabre_id)
    assert item2_updated["previous_cumulative_quantity"] == 6.0
    assert item2_updated["quantity_today"] == 5.0
    assert item2_updated["new_cumulative_quantity"] == 11.0 # 6 + 5 = 11
    assert item2_updated["remaining_quantity"] == -1.0
    assert item2_updated["is_exceeded"] is True # Dépassement détecté car prévu = 10


def test_daily_report_negative_quantity_rejected(client, auth_headers):
    p_resp = client.post("/api/projects", json={
        "name": "Test Projet Quantité",
        "company": "Entreprise X",
        "start_date": "2026-08-01"
    }, headers=auth_headers)
    project_id = p_resp.json()["id"]
    wi_id = p_resp.json()["work_items"][0]["id"]

    # Tentative d'envoyer une quantité négative
    resp = client.post(f"/api/projects/{project_id}/reports", json={
        "project_id": project_id,
        "report_date": "2026-08-02",
        "company": "Entreprise X",
        "items": [
            {"work_item_id": wi_id, "quantity_today": -5.0}
        ]
    }, headers=auth_headers)
    assert resp.status_code == 400 or resp.status_code == 422


def test_daily_report_duplicate_date_rejected(client, auth_headers):
    p_resp = client.post("/api/projects", json={
        "name": "Test Date Doublon",
        "company": "Entreprise X",
        "start_date": "2026-08-01"
    }, headers=auth_headers)
    project_id = p_resp.json()["id"]

    client.post(f"/api/projects/{project_id}/reports", json={
        "project_id": project_id,
        "report_date": "2026-08-05",
        "company": "Entreprise X"
    }, headers=auth_headers)

    # 2ème rapport avec la même date sur le même projet
    dup_resp = client.post(f"/api/projects/{project_id}/reports", json={
        "project_id": project_id,
        "report_date": "2026-08-05",
        "company": "Entreprise X"
    }, headers=auth_headers)
    assert dup_resp.status_code == 400
    assert "existe déjà" in dup_resp.json()["detail"]

