# Système de Gestion Technique d'Éclairage Public — Safi

Application web de niveau production conçue pour le responsable de l'éclairage public de la commune de Safi (Maroc). Elle combine le dimensionnement technique préliminaire des luminaires LED, le suivi de chantier par lotissement, la saisie et le calcul des métrés cumulatifs journaliers, ainsi que la génération de rapports officiels A4 au format PDF.

---

## 🏗️ Architecture & Stack Technique

* **Frontend :** React 19, TypeScript, Vite, Tailwind CSS v4, Lucide Icons.
* **Backend :** Python 3.12, FastAPI, Pydantic V2, SQLAlchemy 2.0, Alembic, SlowAPI (Rate Limiting).
* **Génération PDF :** ReportLab (Mise en page A4 officielle, encodage des accents français, calcul dynamique `Page X sur Y`, tableaux métrés et galerie photo).
* **Base de Données :** PostgreSQL 16 (production et Docker) / SQLite (développement local et tests automatisés).
* **Sécurité :** Compte unique administrateur (aucun enregistrement public), hachage bcrypt, cookies `HttpOnly` avec SameSite et CSRF tokens, médias protégés (accès restreint aux utilisateurs connectés).

---

## 📁 Structure du Monorepo

```text
c:\lwalid\
├── backend/
│   ├── alembic/                      # Migrations de schéma de données
│   ├── app/
│   │   ├── api/                      # Points d'accès REST (Auth, Projets, Rapports, Calculateur, Paramètres, Médias)
│   │   ├── core/                     # Configuration, Sécurité (bcrypt, JWT), Base de données, Seed
│   │   ├── models/                   # Modèles SQLAlchemy (User, Project, WorkItem, DailyReport, etc.)
│   │   ├── schemas/                  # Schémas Pydantic V2 de validation
│   │   ├── services/                 # Métier pur (Calculateur technique, Métrés cumulatifs, Générateur PDF)
│   │   └── main.py                   # Application FastAPI
│   ├── tests/                        # 27 tests automatisés pytest (Calculs, Sécurité, Projets, Cumuls, PDF)
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/               # Navbar réactive, menu mobile
│   │   ├── pages/                    # Vues (Dashboard, ProjectsList, ProjectDetail, DailyReportForm, DailyReportDetail, Calculator, Settings, Login)
│   │   ├── services/                 # Client API avec credentials include et protection CSRF
│   │   └── types/                    # Interfaces TypeScript
│   ├── Dockerfile
│   └── package.json
│
├── storage/                          # Répertoire persistant sécurisé
│   ├── photos/                       # Photos de chantier
│   ├── reports/                      # Archives de rapports
│   └── logos/                        # Logos de l'organisme
│
├── docker-compose.yml                # Déploiement multi-conteneurs (db + backend + frontend)
├── .env.example                      # Modèle de variables d'environnement
└── README.md                         # Documentation complète
```

---

## 🚀 Démarrage Rapide

### Option A : Déploiement avec Docker Compose (Recommandé)

1. **Cloner ou se placer dans le répertoire :**
   ```bash
   cd c:\lwalid
   ```

2. **Créer le fichier d'environnement :**
   ```bash
   cp .env.example .env
   ```

3. **Lancer les conteneurs :**
   ```bash
   docker compose up --build -d
   ```

4. **Accéder à l'application :**
   * **Interface Web :** [http://localhost:3000](http://localhost:3000)
   * **API Backend & Documentation Swagger :** [http://localhost:8000/api/docs](http://localhost:8000/api/docs)
   * **Identifiants initiaux :**
     * **Nom d'utilisateur :** `admin`
     * **Mot de passe :** `SafiEclairage2026!`

---

### Option B : Lancement en Développement Local

#### 1. Backend (FastAPI)
```powershell
cd c:\lwalid\backend

# Activer l'environnement virtuel
.\.venv\Scripts\activate

# Appliquer les migrations de base de données
python -m alembic upgrade head

# (Optionnel) Peupler avec des données réalistes de Safi (Lotissements Sidi Bouzid & Kawki)
python -m app.core.seed

# Démarrer le serveur
uvicorn app.main:app --reload --port 8000
```

#### 2. Frontend (React + Vite)
```powershell
cd c:\lwalid\frontend

# Installer les dépendances
pnpm install

# Démarrer le serveur de développement Vite
pnpm run dev
```
L'interface sera accessible sur [http://localhost:3000](http://localhost:3000).

---

## 🧪 Tests Automatisés

Le backend dispose d'une suite de **27 tests automatisés** couvrant :
* Les formules photométriques et calculs d'efficacité LED ($lm/W$).
* Le calcul du ratio $S/H$ et l'estimation géométrique des mâts avec hypothèse d'extrémités.
* Les consommations journalières et annuelles en $kWh$ et la facture en $MAD$.
* Les cas limites et rejets de données invalides (puissances négatives, heures $>24$, etc.).
* La création de chantiers, les 6 postes de travail standards et les postes personnalisés.
* La saisie des rapports journaliers, le recalcul automatique rétroactif des cumuls de métrés et la détection des dépassements.
* La génération des fichiers PDF A4 avec ReportLab.

Pour exécuter les tests :
```powershell
cd c:\lwalid\backend
.\.venv\Scripts\python.exe -m pytest -v tests
```

---

## 💾 Sauvegarde et Restauration de la Base de Données

### 1. Sauvegarde (Backup)
* **Sous Docker / PostgreSQL :**
  ```bash
  docker exec -t safi_ep_db pg_dump -U safi_admin -d eclairage_safi -F c -b -v -f /tmp/backup_safi.dump
  docker cp safi_ep_db:/tmp/backup_safi.dump ./backup_safi_$(date +%Y%m%d).dump
  ```
* **Sous SQLite (Développement) :**
  ```powershell
  Copy-Item backend\safi_eclairage.db "backend\safi_eclairage_backup_$(Get-Date -Format 'yyyyMMdd').db"
  ```

### 2. Restauration (Restore)
* **Sous Docker / PostgreSQL :**
  ```bash
  docker cp ./backup_safi.dump safi_ep_db:/tmp/backup_safi.dump
  docker exec -t safi_ep_db pg_restore -U safi_admin -d eclairage_safi -v --clean /tmp/backup_safi.dump
  ```

---

## 🔒 Sécurité & Exploitation en Production

1. **Compte Unique :** Un seul administrateur existe. L'enregistrement public est désactivé au niveau du code et de la base de données.
2. **Cookies Sécurisés :** En production (`ENVIRONMENT=production`), les cookies de session basculent automatiquement avec le drapeau `Secure=True`, nécessitant HTTPS.
3. **Protection des Médias :** Les photos de chantier et rapports générés sont stockés dans le dossier privé `storage/` et ne sont accessibles qu'à travers les routes protégées `/api/media/...` et `/api/reports/.../pdf` vérifiant la session active.
4. **Limitation de Débit (Rate Limiting) :** L'endpoint de connexion est bridé (5 tentatives par minute par IP) pour bloquer les attaques par force brute.

