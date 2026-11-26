from typing import List, Dict, Tuple, Optional
from sqlalchemy.orm import Session
from app.models.project import Project
from app.models.work_item import WorkItem
from app.models.daily_report import DailyReport, DailyReportItem
from app.schemas.project import WorkItemProgress
from app.schemas.report import ReportItemProgress

def calculate_project_work_items_progress(project: Project, db: Session) -> Tuple[List[WorkItemProgress], Optional[float]]:
    """
    Calcule pour chaque poste de travail d'un projet :
    - Quantité prévue
    - Quantité totale réalisée (cumul de tous les rapports sauvegardés)
    - Quantité restante
    - Pourcentage d'avancement
    - Dépassement éventuel (is_exceeded)
    
    Calcule également le pourcentage global pondéré SI ET SEULEMENT SI
    tous les postes disposent d'un poids explicite > 0.
    """
    work_items = db.query(WorkItem).filter(WorkItem.project_id == project.id).order_by(WorkItem.display_order).all()
    
    # Récupérer les totaux réalisés par work_item_id
    report_items = (
        db.query(DailyReportItem)
        .join(DailyReport)
        .filter(DailyReport.project_id == project.id)
        .all()
    )
    
    completed_map: Dict[int, float] = {wi.id: 0.0 for wi in work_items}
    for item in report_items:
        if item.work_item_id in completed_map:
            completed_map[item.work_item_id] += float(item.quantity_today or 0.0)

    progress_list: List[WorkItemProgress] = []
    has_valid_weights = len(work_items) > 0
    total_weights = 0.0
    weighted_progress_sum = 0.0

    for wi in work_items:
        completed = round(completed_map.get(wi.id, 0.0), 2)
        planned = round(float(wi.planned_quantity or 0.0), 2)
        remaining = round(planned - completed, 2)
        pct = round((completed / planned * 100.0) if planned > 0 else 0.0, 1)
        is_exceeded = completed > planned

        progress_list.append(WorkItemProgress(
            id=wi.id,
            project_id=wi.project_id,
            designation=wi.designation,
            unit=wi.unit,
            planned_quantity=planned,
            display_order=wi.display_order,
            weight=wi.weight,
            completed_quantity=completed,
            remaining_quantity=remaining,
            progress_percentage=pct,
            is_exceeded=is_exceeded
        ))

        if wi.weight is None or wi.weight <= 0:
            has_valid_weights = False
        else:
            total_weights += wi.weight
            item_ratio = min(1.0, (completed / planned)) if planned > 0 else 0.0
            weighted_progress_sum += item_ratio * wi.weight

    global_progress = None
    if has_valid_weights and total_weights > 0:
        global_progress = round((weighted_progress_sum / total_weights) * 100.0, 1)

    return progress_list, global_progress


def calculate_daily_report_items_progress(report: DailyReport, db: Session) -> List[ReportItemProgress]:
    """
    Calcule pour un rapport spécifique :
    - Cumul antérieur (somme des rapports précédents chronologiquement)
    - Quantité du jour
    - Nouveau cumul
    - Reste à réaliser
    - % d'avancement
    - Dépassement
    """
    project_id = report.project_id
    work_items = db.query(WorkItem).filter(WorkItem.project_id == project_id).order_by(WorkItem.display_order).all()

    # Rapports antérieurs : date strictement inférieure OU même date avec id inférieur
    prior_reports = (
        db.query(DailyReport)
        .filter(
            DailyReport.project_id == project_id,
            (DailyReport.report_date < report.report_date) | 
            ((DailyReport.report_date == report.report_date) & (DailyReport.id < report.id))
        )
        .all()
    )
    prior_report_ids = [r.id for r in prior_reports]

    prior_items = (
        db.query(DailyReportItem)
        .filter(DailyReportItem.daily_report_id.in_(prior_report_ids))
        .all()
    ) if prior_report_ids else []

    prior_map: Dict[int, float] = {wi.id: 0.0 for wi in work_items}
    for item in prior_items:
        if item.work_item_id in prior_map:
            prior_map[item.work_item_id] += float(item.quantity_today or 0.0)

    # Quantités de ce rapport
    current_items = db.query(DailyReportItem).filter(DailyReportItem.daily_report_id == report.id).all()
    today_map: Dict[int, Tuple[float, Optional[str]]] = {item.work_item_id: (float(item.quantity_today or 0.0), item.notes) for item in current_items}

    results: List[ReportItemProgress] = []
    for wi in work_items:
        qty_today, notes = today_map.get(wi.id, (0.0, None))
        cumul_ant = round(prior_map.get(wi.id, 0.0), 2)
        nouveau_cumul = round(cumul_ant + qty_today, 2)
        planned = round(float(wi.planned_quantity or 0.0), 2)
        remaining = round(planned - nouveau_cumul, 2)
        pct = round((nouveau_cumul / planned * 100.0) if planned > 0 else 0.0, 1)
        is_exceeded = nouveau_cumul > planned

        results.append(ReportItemProgress(
            work_item_id=wi.id,
            designation=wi.designation,
            unit=wi.unit,
            planned_quantity=planned,
            previous_cumulative_quantity=cumul_ant,
            quantity_today=qty_today,
            new_cumulative_quantity=nouveau_cumul,
            remaining_quantity=remaining,
            progress_percentage=pct,
            is_exceeded=is_exceeded,
            notes=notes
        ))

    return results

