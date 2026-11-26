def test_unauthenticated_access_denied(client):
    resp = client.get("/api/dashboard")
    assert resp.status_code == 401
    assert "Session expirée ou non authentifiée" in resp.json()["detail"]

def test_login_success(client):
    resp = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "SafiEclairage2026!"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["authenticated"] is True
    assert data["user"]["username"] == "admin"
    assert "csrf_token" in data
    assert "safi_ep_session" in resp.cookies

def test_login_wrong_credentials(client):
    resp = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "WrongPassword123!"
    })
    assert resp.status_code == 401

def test_me_endpoint_with_cookie(client):
    # D'abord se connecter pour avoir le cookie
    login_resp = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "SafiEclairage2026!"
    })
    cookie_token = login_resp.cookies.get("safi_ep_session")

    # Appeler /me avec le cookie de session
    me_resp = client.get("/api/auth/me", cookies={"safi_ep_session": cookie_token})
    assert me_resp.status_code == 200
    data = me_resp.json()
    assert data["authenticated"] is True
    assert data["user"]["username"] == "admin"

def test_change_password(client, auth_headers):
    # 1. Échec avec mauvais mot de passe actuel
    bad_resp = client.post("/api/auth/change-password", json={
        "current_password": "WrongCurrentPassword",
        "new_password": "NewSecretPassword2026!"
    }, headers=auth_headers)
    assert bad_resp.status_code == 400

    # 2. Succès avec bon mot de passe
    good_resp = client.post("/api/auth/change-password", json={
        "current_password": "SafiEclairage2026!",
        "new_password": "NewSecretPassword2026!"
    }, headers=auth_headers)
    assert good_resp.status_code == 200

    # 3. Vérifier connexion avec le nouveau mot de passe
    login_new = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "NewSecretPassword2026!"
    })
    assert login_new.status_code == 200

    # Rétablir l'ancien mot de passe pour les autres tests
    token = login_new.cookies.get("safi_ep_session")
    client.post("/api/auth/change-password", json={
        "current_password": "NewSecretPassword2026!",
        "new_password": "SafiEclairage2026!"
    }, headers={"Authorization": f"Bearer {token}"})

