from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.config import settings
from app.models.calculation import TechnicalCalculation
from app.models.settings import AppSettings
from app.models.user import User
from app.schemas.calculator import (
    CalculationInput, CalculationResult, CalculationSaveRequest, TechnicalCalculationResponse
)
from app.services.calculator import calculate_technical_metrics
from app.services.pdf_generator import generate_calculation_pdf
from app.api.deps import get_current_user

router = APIRouter(prefix="/calculator", tags=["Calculateur Technique"])

@router.post("/calculate", response_model=CalculationResult)
def calculate_metrics(
    payload: CalculationInput,
    current_user: User = Depends(get_current_user)
):
    try:
        return calculate_technical_metrics(payload)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.post("/save", response_model=TechnicalCalculationResponse)
def save_calculation(
    payload: CalculationSaveRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        results = calculate_technical_metrics(payload)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    calc = TechnicalCalculation(
        project_id=payload.project_id,
        title=payload.title.strip(),
        road_width_m=payload.road_width_m,
        road_length_m=payload.road_length_m,
        pole_height_m=payload.pole_height_m,
        pole_spacing_m=payload.pole_spacing_m,
        luminaire_power_w=payload.luminaire_power_w,
        luminaire_flux_lm=payload.luminaire_flux_lm,
        number_of_rows=payload.number_of_rows,
        operating_hours_per_day=payload.operating_hours_per_day,
        electricity_tariff_mad=payload.electricity_tariff_mad,
        luminous_efficacy_lm_w=results.luminous_efficacy_lm_w,
        spacing_height_ratio=results.spacing_height_ratio,
        estimated_poles_count=results.estimated_poles_count,
        daily_consumption_kwh=results.daily_consumption_kwh,
        annual_consumption_kwh=results.annual_consumption_kwh,
        annual_cost_mad=results.annual_cost_mad,
        notes=payload.notes
    )
    db.add(calc)
    db.commit()
    db.refresh(calc)

    res = TechnicalCalculationResponse.model_validate(calc)
    res.disclaimer = results.disclaimer
    res.normative_class = results.normative_class
    res.target_lux_min = results.target_lux_min
    res.target_lux_max = results.target_lux_max
    res.estimated_lux = results.estimated_lux
    res.compliance_status = results.compliance_status
    res.recommended_height_m = results.recommended_height_m
    res.recommended_spacing_m = results.recommended_spacing_m
    res.recommended_arrangement = results.recommended_arrangement
    res.recommended_power_w = results.recommended_power_w
    return res

@router.get("/saved", response_model=List[TechnicalCalculationResponse])
def list_saved_calculations(
    project_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(TechnicalCalculation)
    if project_id is not None:
        query = query.filter(TechnicalCalculation.project_id == project_id)
    calcs = query.order_by(TechnicalCalculation.created_at.desc()).all()
    
    results = []
    for c in calcs:
        r = TechnicalCalculationResponse.model_validate(c)
        try:
            m = calculate_technical_metrics(CalculationInput.model_validate(c))
            r.disclaimer = m.disclaimer
            r.normative_class = m.normative_class
            r.target_lux_min = m.target_lux_min
            r.target_lux_max = m.target_lux_max
            r.estimated_lux = m.estimated_lux
            r.compliance_status = m.compliance_status
            r.recommended_height_m = m.recommended_height_m
            r.recommended_spacing_m = m.recommended_spacing_m
            r.recommended_arrangement = m.recommended_arrangement
            r.recommended_power_w = m.recommended_power_w
        except Exception:
            r.disclaimer = ""
        results.append(r)
    return results

@router.get("/saved/{calc_id}", response_model=TechnicalCalculationResponse)
def get_saved_calculation(
    calc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    calc = db.query(TechnicalCalculation).filter(TechnicalCalculation.id == calc_id).first()
    if not calc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Calcul technique introuvable.")
    res = TechnicalCalculationResponse.model_validate(calc)
    try:
        m = calculate_technical_metrics(CalculationInput.model_validate(calc))
        res.disclaimer = m.disclaimer
        res.normative_class = m.normative_class
        res.target_lux_min = m.target_lux_min
        res.target_lux_max = m.target_lux_max
        res.estimated_lux = m.estimated_lux
        res.compliance_status = m.compliance_status
        res.recommended_height_m = m.recommended_height_m
        res.recommended_spacing_m = m.recommended_spacing_m
        res.recommended_arrangement = m.recommended_arrangement
        res.recommended_power_w = m.recommended_power_w
    except Exception:
        pass
    return res

@router.delete("/saved/{calc_id}")
def delete_saved_calculation(
    calc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    calc = db.query(TechnicalCalculation).filter(TechnicalCalculation.id == calc_id).first()
    if not calc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Calcul technique introuvable.")
    db.delete(calc)
    db.commit()
    return {"message": "Calcul technique supprimé avec succès."}

@router.get("/saved/{calc_id}/pdf")
def download_calculation_pdf(
    calc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    calc = db.query(TechnicalCalculation).filter(TechnicalCalculation.id == calc_id).first()
    if not calc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Calcul technique introuvable.")
    
    app_settings = db.query(AppSettings).first() or AppSettings()
    pdf_bytes = generate_calculation_pdf(calc, app_settings)

    filename = f"Calcul_Technique_{calc.id}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )

