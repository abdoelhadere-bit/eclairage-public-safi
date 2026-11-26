"""
Script de peuplement de données de test pour l'environnement de développement.
ATTENTION : À exécuter UNIQUEMENT en développement pour visualiser des données réalistes de Safi.
"""
from datetime import date, timedelta
from app.core.database import SessionLocal, engine, Base
from app.models.project import Project
from app.models.work_item import WorkItem
from app.models.daily_report import DailyReport, DailyReportItem
from app.models.calculation import TechnicalCalculation

def seed_development_data():
    db = SessionLocal()
    try:
        # Ne pas ré-insérer si des projets existent déjà
        if db.query(Project).count() > 0:
            print("Des projets existent déjà en base. Seed ignoré.")
            return

        print("Création de données de test réalistes pour Safi...")

        # 1. Projet 1 : Lotissement Al Bassatine (Sidi Bouzid)
        p1 = Project(
            name="Lotissement Al Bassatine",
            neighborhood="Sidi Bouzid",
            address_description="Tranche 1 & 2 - Face à la corniche de Sidi Bouzid",
            company="Électro-Safi SARL",
            start_date=date.today() - timedelta(days=20),
            planned_end_date=date.today() + timedelta(days=40),
            status="EN_COURS",
            notes="Chantier prioritaire. Attention à la corrosion saline côtière (spécification IP66/IK10)."
        )
        db.add(p1)
        db.flush()

        # Postes de P1
        wi1_1 = WorkItem(project_id=p1.id, designation="Candélabres métalliques 8m (Galva marine)", unit="U", planned_quantity=32.0, display_order=1, weight=25.0)
        wi1_2 = WorkItem(project_id=p1.id, designation="Luminaires LED 60W (140 lm/W)", unit="U", planned_quantity=32.0, display_order=2, weight=25.0)
        wi1_3 = WorkItem(project_id=p1.id, designation="Câble armé U1000 ARVFV 4x16 mm²", unit="ml", planned_quantity=950.0, display_order=3, weight=20.0)
        wi1_4 = WorkItem(project_id=p1.id, designation="Fouilles en tranchée & Fourreaux TPC Ø90", unit="ml", planned_quantity=950.0, display_order=4, weight=15.0)
        wi1_5 = WorkItem(project_id=p1.id, designation="Massifs d'ancrage béton (0.6x0.6x0.8m)", unit="U", planned_quantity=32.0, display_order=5, weight=10.0)
        wi1_6 = WorkItem(project_id=p1.id, designation="Armoire de commande & Télégestion (EP)", unit="U", planned_quantity=2.0, display_order=6, weight=5.0)
        db.add_all([wi1_1, wi1_2, wi1_3, wi1_4, wi1_5, wi1_6])
        db.flush()

        # Rapport 1 pour P1
        rep1 = DailyReport(
            project_id=p1.id,
            report_date=date.today() - timedelta(days=10),
            company="Électro-Safi SARL",
            weather="Beau temps ensoleillé",
            status="VALIDE",
            work_performed="Ouverture des tranchées principales sur la rue A et coulage de 12 massifs.",
            observations="Profondeur de tranchée conforme (85 cm). Dosage béton vérifié à 350 kg/m³.",
            problems_encountered="Néant.",
            recommendations="Poursuivre la pose de la câblette de terre en fond de fouille."
        )
        db.add(rep1)
        db.flush()
        db.add_all([
            DailyReportItem(daily_report_id=rep1.id, work_item_id=wi1_4.id, quantity_today=320.0),
            DailyReportItem(daily_report_id=rep1.id, work_item_id=wi1_5.id, quantity_today=12.0),
        ])

        # Rapport 2 pour P1
        rep2 = DailyReport(
            project_id=p1.id,
            report_date=date.today() - timedelta(days=3),
            company="Électro-Safi SARL",
            weather="Vent fort marin, humidité",
            status="VALIDE",
            work_performed="Tirage du câble armé sur 400m et levage des 10 premiers candélabres.",
            observations="Candélabres alignés au laser. Raccordement de la borne de terre effectué.",
            problems_encountered="Léger retard de livraison du second lot de luminaires LED.",
            recommendations="Exiger le bon de livraison et la fiche d'essais du fournisseur de luminaires."
        )
        db.add(rep2)
        db.flush()
        db.add_all([
            DailyReportItem(daily_report_id=rep2.id, work_item_id=wi1_1.id, quantity_today=10.0),
            DailyReportItem(daily_report_id=rep2.id, work_item_id=wi1_3.id, quantity_today=400.0),
            DailyReportItem(daily_report_id=rep2.id, work_item_id=wi1_4.id, quantity_today=250.0),
        ])

        # 2. Projet 2 : Lotissement Al Kawki (Plateau)
        p2 = Project(
            name="Lotissement Al Kawki - Extension",
            neighborhood="Quartier Kawki",
            address_description="Avenue principale et ruelles adjacentes",
            company="Maroc Travaux Réseaux",
            start_date=date.today() - timedelta(days=5),
            planned_end_date=date.today() + timedelta(days=60),
            status="EN_COURS",
            notes="Nouvelle tranche d'aménagement urbain."
        )
        db.add(p2)
        db.flush()
        db.add_all([
            WorkItem(project_id=p2.id, designation="Candélabres métalliques 7m", unit="U", planned_quantity=20.0, display_order=1),
            WorkItem(project_id=p2.id, designation="Luminaires LED 50W", unit="U", planned_quantity=20.0, display_order=2),
            WorkItem(project_id=p2.id, designation="Câble armé 4x16 mm²", unit="ml", planned_quantity=600.0, display_order=3),
            WorkItem(project_id=p2.id, designation="Fouilles en tranchée", unit="ml", planned_quantity=600.0, display_order=4),
            WorkItem(project_id=p2.id, designation="Massifs béton", unit="U", planned_quantity=20.0, display_order=5),
            WorkItem(project_id=p2.id, designation="Armoire de commande", unit="U", planned_quantity=1.0, display_order=6),
        ])

        # 3. Calcul technique pré-enregistré
        c1 = TechnicalCalculation(
            project_id=p1.id,
            title="Dimensionnement Voie Principale - Al Bassatine",
            road_width_m=8.0,
            road_length_m=950.0,
            pole_height_m=8.0,
            pole_spacing_m=28.0,
            luminaire_power_w=60.0,
            luminaire_flux_lm=8800.0,
            number_of_rows=1,
            operating_hours_per_day=11.0,
            electricity_tariff_mad=1.30,
            luminous_efficacy_lm_w=146.67,
            spacing_height_ratio=3.5,
            estimated_poles_count=34,
            daily_consumption_kwh=22.44,
            annual_consumption_kwh=8190.6,
            annual_cost_mad=10647.78,
            notes="Étude préliminaire pour voie de 8m à Sidi Bouzid."
        )
        db.add(c1)

        db.commit()
        print("✅ Données de développement insérées avec succès !")
    finally:
        db.close()

if __name__ == "__main__":
    seed_development_data()

