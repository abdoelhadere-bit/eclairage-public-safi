def test_create_project_with_default_work_items(client, auth_headers):
    payload = {
        "name": "Lotissement Al Bassatine Safi",
        "neighborhood": "Plateau",
        "company": "Entreprise Électro-Safi SARL",
        "start_date": "2026-05-01",
        "planned_end_date": "2026-10-31",
        "status": "EN_COURS",
        "use_default_work_items": True
    }
    resp = client.post("/api/projects", json=payload, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "Lotissement Al Bassatine Safi"
    assert len(data["work_items"]) == 6
    
    designations = [wi["designation"] for wi in data["work_items"]]
    assert any("candélabres" in d.lower() for d in designations)
    assert any("luminaires led" in d.lower() for d in designations)
    assert any("câbles" in d.lower() for d in designations)
    assert any("tranchée" in d.lower() for d in designations)

def test_add_custom_work_item_and_update(client, auth_headers):
    # Créer projet
    p_resp = client.post("/api/projects", json={
        "name": "Lotissement Kawki",
        "company": "Maroc Éclairage",
        "start_date": "2026-06-01",
        "use_default_work_items": False
    }, headers=auth_headers)
    project_id = p_resp.json()["id"]

    # Ajouter poste personnalisé
    wi_resp = client.post(f"/api/projects/{project_id}/work-items", json={
        "designation": "Projecteurs LED Stade de Proximité",
        "unit": "U",
        "planned_quantity": 8.0,
        "display_order": 1,
        "weight": 20.0
    }, headers=auth_headers)
    assert wi_resp.status_code == 200
    assert wi_resp.json()["designation"] == "Projecteurs LED Stade de Proximité"

    # Mettre à jour le poste
    wi_id = wi_resp.json()["id"]
    update_resp = client.put(f"/api/projects/{project_id}/work-items/{wi_id}", json={
        "planned_quantity": 12.0
    }, headers=auth_headers)
    assert update_resp.status_code == 200
    assert update_resp.json()["planned_quantity"] == 12.0

def test_archive_and_filter_projects(client, auth_headers):
    p_resp = client.post("/api/projects", json={
        "name": "Projet Ancien",
        "company": "Ancienne Entreprise",
        "start_date": "2025-01-01",
        "use_default_work_items": False
    }, headers=auth_headers)
    p_id = p_resp.json()["id"]

    # Archiver
    client.put(f"/api/projects/{p_id}", json={"is_archived": True}, headers=auth_headers)

    # Vérifier qu'il n'apparaît pas dans la liste active
    list_active = client.get("/api/projects", headers=auth_headers).json()
    assert not any(p["id"] == p_id for p in list_active)

    # Vérifier qu'il apparaît si include_archived=true
    list_all = client.get("/api/projects?include_archived=true", headers=auth_headers).json()
    assert any(p["id"] == p_id for p in list_all)
