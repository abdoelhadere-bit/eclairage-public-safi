import os
from io import BytesIO
from typing import List, Optional
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether, PageBreak
)
from reportlab.pdfgen import canvas
from PIL import Image as PILImage

from app.models.daily_report import DailyReport
from app.models.settings import AppSettings
from app.models.calculation import TechnicalCalculation
from app.schemas.report import ReportItemProgress

class NumberedCanvas(canvas.Canvas):
    """
    Canvas personnalisé pour calculer et afficher le numéro de page 'Page X sur Y'
    et un pied de page discret sur chaque page.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748b"))
        
        # Ligne de pied de page
        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.5)
        self.line(40, 35, A4[0] - 40, 35)

        # Texte de pied de page
        footer_text = "Système de Suivi Technique d'Éclairage Public - Safi"
        page_text = f"Page {self._pageNumber} sur {page_count}"
        self.drawString(40, 24, footer_text)
        self.drawRightString(A4[0] - 40, 24, page_text)
        self.restoreState()


def get_styles():
    styles = getSampleStyleSheet()
    
    # Titre principal
    styles.add(ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=18,
        textColor=colors.HexColor('#0f172a'),
        alignment=1, # Centré
        spaceAfter=6
    ))
    # Sous-titre
    styles.add(ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=13,
        textColor=colors.HexColor('#334155'),
        alignment=1,
        spaceAfter=12
    ))
    # Titre de section
    styles.add(ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=colors.HexColor('#1e40af'), # Bleu primaire
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    ))
    # Texte de cellule normal
    styles.add(ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=10,
        textColor=colors.HexColor('#1e293b')
    ))
    # Texte de cellule d'en-tête
    styles.add(ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10,
        textColor=colors.white,
        alignment=1
    ))
    # Texte de note / observation
    styles.add(ParagraphStyle(
        'NotesText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#334155')
    ))
    # Avertissement
    styles.add(ParagraphStyle(
        'DisclaimerText',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=8,
        leading=10,
        textColor=colors.HexColor('#991b1b')
    ))
    return styles


def generate_daily_report_pdf(
    report: DailyReport,
    items_progress: List[ReportItemProgress],
    settings: AppSettings,
    storage_dir: str
) -> bytes:
    """
    Génère le rapport journalier d'avancement au format PDF A4 en français.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=45
    )
    styles = get_styles()
    story = []

    # 1. En-tête de l'organisme
    org_name = settings.organization_name if settings and settings.organization_name else "COMMUNE DE SAFI - ÉCLAIRAGE PUBLIC"
    supervisor_info = f"{settings.supervisor_title} : {settings.supervisor_name}" if settings else "Suivi Technique de Chantier"

    header_data = [
        [
            Paragraph(f"<b>{org_name.upper()}</b>", styles['TableCell']),
            Paragraph(f"<b>Date du rapport :</b> {report.report_date.strftime('%d/%m/%Y')}", styles['TableCell'])
        ],
        [
            Paragraph(supervisor_info, styles['TableCell']),
            Paragraph(f"<b>Statut :</b> {'VALIDÉ' if report.status == 'VALIDE' else 'BROUILLON'}", styles['TableCell'])
        ]
    ]
    header_table = Table(header_data, colWidths=[340, 180])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ('TOPPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 8))

    # Titre du rapport
    story.append(Paragraph("RAPPORT JOURNALIER D'AVANCEMENT DES TRAVAUX", styles['DocTitle']))
    story.append(Paragraph(f"Projet / Lotissement : <b>{report.project.name}</b>", styles['DocSubtitle']))

    # 2. Informations générales du chantier
    meta_data = [
        [
            Paragraph(f"<b>Quartier / Emplacement :</b> {report.project.neighborhood or 'Safi'}", styles['TableCell']),
            Paragraph(f"<b>Entreprise :</b> {report.company}", styles['TableCell'])
        ],
        [
            Paragraph(f"<b>Période contractuelle :</b> Du {report.project.start_date.strftime('%d/%m/%Y')} au {report.project.planned_end_date.strftime('%d/%m/%Y') if report.project.planned_end_date else 'Non spécifiée'}", styles['TableCell']),
            Paragraph(f"<b>Météo :</b> {report.weather or 'Non spécifiée'}", styles['TableCell'])
        ]
    ]
    meta_table = Table(meta_data, colWidths=[300, 220])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f1f5f9')),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 10))

    # 3. Tableau des quantités et métrés cumulatifs
    story.append(Paragraph("1. État Quantitatif & Métré d'Avancement", styles['SectionHeading']))
    
    table_headers = [
        Paragraph("<b>Désignation du Poste</b>", styles['TableHeader']),
        Paragraph("<b>Unité</b>", styles['TableHeader']),
        Paragraph("<b>Prévu</b>", styles['TableHeader']),
        Paragraph("<b>Cumul Ant.</b>", styles['TableHeader']),
        Paragraph("<b>Du Jour</b>", styles['TableHeader']),
        Paragraph("<b>Nouv. Cumul</b>", styles['TableHeader']),
        Paragraph("<b>Reste</b>", styles['TableHeader']),
        Paragraph("<b>% Av.</b>", styles['TableHeader']),
    ]
    
    rows = [table_headers]
    for item in items_progress:
        # Signaler visuellement le dépassement
        reste_style = styles['TableCell']
        if item.is_exceeded:
            reste_str = f"<font color='#dc2626'><b>+{abs(item.remaining_quantity)} (Dép.)</b></font>"
        else:
            reste_str = str(item.remaining_quantity)

        rows.append([
            Paragraph(item.designation, styles['TableCell']),
            Paragraph(item.unit, styles['TableCell']),
            Paragraph(str(item.planned_quantity), styles['TableCell']),
            Paragraph(str(item.previous_cumulative_quantity), styles['TableCell']),
            Paragraph(f"<b>{item.quantity_today}</b>", styles['TableCell']),
            Paragraph(f"<b>{item.new_cumulative_quantity}</b>", styles['TableCell']),
            Paragraph(reste_str, reste_style),
            Paragraph(f"{item.progress_percentage}%", styles['TableCell']),
        ])

    quantities_table = Table(rows, colWidths=[150, 35, 55, 55, 55, 60, 60, 50])
    quantities_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1e40af')), # Bleu en-tête
        ('ALIGN', (1,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8fafc')]),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(quantities_table)
    story.append(Spacer(1, 10))

    # 4. Descriptions narratives
    if report.work_performed:
        story.append(Paragraph("2. Description des Travaux Réalisés", styles['SectionHeading']))
        story.append(Paragraph(report.work_performed.replace('\n', '<br/>'), styles['NotesText']))
        story.append(Spacer(1, 6))

    if report.observations:
        story.append(Paragraph("3. Remarques et Observations de Contrôle", styles['SectionHeading']))
        story.append(Paragraph(report.observations.replace('\n', '<br/>'), styles['NotesText']))
        story.append(Spacer(1, 6))

    if report.problems_encountered:
        story.append(Paragraph("4. Contraintes & Difficultés Rencontrées", styles['SectionHeading']))
        story.append(Paragraph(f"<font color='#b91c1c'>{report.problems_encountered.replace(chr(10), '<br/>')}</font>", styles['NotesText']))
        story.append(Spacer(1, 6))

    if report.recommendations:
        story.append(Paragraph("5. Directives & Mesures à Prendre", styles['SectionHeading']))
        story.append(Paragraph(report.recommendations.replace('\n', '<br/>'), styles['NotesText']))
        story.append(Spacer(1, 6))

    # 5. Photos du chantier
    if report.photos:
        story.append(Paragraph("6. Photos du Chantier", styles['SectionHeading']))
        photo_cells = []
        for photo in report.photos:
            full_path = os.path.join(storage_dir, "photos", photo.file_path)
            if os.path.exists(full_path):
                try:
                    # Ajuster l'image en conservant le ratio
                    img = Image(full_path, width=240, height=160)
                    caption_text = photo.caption or photo.original_filename
                    cell_content = [img, Paragraph(f"<font size=7 color='#64748b'>{caption_text}</font>", styles['TableCell'])]
                    photo_cells.append(cell_content)
                except Exception:
                    continue

        # Afficher en grille de 2 colonnes
        if photo_cells:
            grid_data = []
            for i in range(0, len(photo_cells), 2):
                row = [photo_cells[i]]
                if i + 1 < len(photo_cells):
                    row.append(photo_cells[i+1])
                else:
                    row.append("")
                grid_data.append(row)
            
            photo_table = Table(grid_data, colWidths=[260, 260])
            photo_table.setStyle(TableStyle([
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ]))
            story.append(photo_table)
            story.append(Spacer(1, 10))

    # 6. Cadre des Signatures (KeepTogether pour ne pas couper)
    signatures_data = [
        [
            Paragraph("<b>Pour l'Entreprise Adjudicataire :</b><br/><font size=7 color='#64748b'>Nom & Visa du Chef de Chantier</font><br/><br/><br/><br/>", styles['TableCell']),
            Paragraph(f"<b>Pour la Commune de Safi :</b><br/><font size=7 color='#64748b'>{supervisor_info}</font><br/><br/><br/><br/>", styles['TableCell']),
        ]
    ]
    signatures_table = Table(signatures_data, colWidths=[260, 260])
    signatures_table.setStyle(TableStyle([
        ('BOX', (0,0), (0,0), 0.5, colors.HexColor('#94a3b8')),
        ('BOX', (1,0), (1,0), 0.5, colors.HexColor('#94a3b8')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))

    story.append(KeepTogether([
        Spacer(1, 10),
        signatures_table
    ]))

    doc.build(story, canvasmaker=NumberedCanvas)
    return buffer.getvalue()


def generate_calculation_pdf(calc: TechnicalCalculation, settings: AppSettings) -> bytes:
    """
    Génère la fiche technique de dimensionnement et d'efficacité LED au format PDF A4.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=45
    )
    styles = get_styles()
    story = []

    org_name = settings.organization_name if settings and settings.organization_name else "COMMUNE DE SAFI - ÉCLAIRAGE PUBLIC"
    story.append(Paragraph(f"<b>{org_name.upper()}</b>", styles['TableCell']))
    story.append(Paragraph("FICHE DE CALCUL TECHNIQUE & DIMENSIONNEMENT LED", styles['DocTitle']))
    story.append(Paragraph(f"Intitulé : <b>{calc.title}</b>", styles['DocSubtitle']))
    story.append(Spacer(1, 6))

    # Tableau des Paramètres d'Entrée
    story.append(Paragraph("1. Paramètres de la Chaussée & du Matériel Proposé", styles['SectionHeading']))
    inputs_data = [
        [Paragraph("<b>Paramètre</b>", styles['TableHeader']), Paragraph("<b>Valeur</b>", styles['TableHeader']), Paragraph("<b>Unité</b>", styles['TableHeader'])],
        [Paragraph("Largeur de la chaussée (L)", styles['TableCell']), Paragraph(str(calc.road_width_m), styles['TableCell']), Paragraph("Mètres (m)", styles['TableCell'])],
        [Paragraph("Longueur du tronçon étudié", styles['TableCell']), Paragraph(str(calc.road_length_m), styles['TableCell']), Paragraph("Mètres (m)", styles['TableCell'])],
        [Paragraph("Hauteur du mât / candélabre (H)", styles['TableCell']), Paragraph(str(calc.pole_height_m), styles['TableCell']), Paragraph("Mètres (m)", styles['TableCell'])],
        [Paragraph("Espacement prévu entre mâts (S)", styles['TableCell']), Paragraph(str(calc.pole_spacing_m), styles['TableCell']), Paragraph("Mètres (m)", styles['TableCell'])],
        [Paragraph("Nombre de rangées de candélabres", styles['TableCell']), Paragraph(str(calc.number_of_rows), styles['TableCell']), Paragraph("Rangée(s)", styles['TableCell'])],
        [Paragraph("Puissance unitaire du luminaire LED", styles['TableCell']), Paragraph(str(calc.luminaire_power_w), styles['TableCell']), Paragraph("Watts (W)", styles['TableCell'])],
        [Paragraph("Flux lumineux unitaire du luminaire", styles['TableCell']), Paragraph(str(calc.luminaire_flux_lm), styles['TableCell']), Paragraph("Lumens (lm)", styles['TableCell'])],
        [Paragraph("Heures de fonctionnement quotidiennes", styles['TableCell']), Paragraph(str(calc.operating_hours_per_day), styles['TableCell']), Paragraph("Heures/jour", styles['TableCell'])],
        [Paragraph("Tarif appliqué de l'énergie électrique", styles['TableCell']), Paragraph(str(calc.electricity_tariff_mad), styles['TableCell']), Paragraph("MAD / kWh", styles['TableCell'])],
    ]
    t_inputs = Table(inputs_data, colWidths=[240, 140, 140])
    t_inputs.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1e40af')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8fafc')]),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_inputs)
    story.append(Spacer(1, 10))

    # Tableau des Résultats Obtenus
    story.append(Paragraph("2. Résultats Techniques & Énergétiques Calculés", styles['SectionHeading']))
    outputs_data = [
        [Paragraph("<b>Grandeur Calculée</b>", styles['TableHeader']), Paragraph("<b>Valeur Calculée</b>", styles['TableHeader']), Paragraph("<b>Appréciation Technique</b>", styles['TableHeader'])],
        [
            Paragraph("<b>Efficacité Lumineuse du Luminaire</b>", styles['TableCell']),
            Paragraph(f"<b>{calc.luminous_efficacy_lm_w} lm/W</b>", styles['TableCell']),
            Paragraph("Excellente si ≥ 140 lm/W | Standard 120-140 lm/W", styles['TableCell'])
        ],
        [
            Paragraph("<b>Rapport Espacement / Hauteur (S/H)</b>", styles['TableCell']),
            Paragraph(f"<b>{calc.spacing_height_ratio}</b>", styles['TableCell']),
            Paragraph("Optimal entre 3.0 et 3.5 pour voirie courante", styles['TableCell'])
        ],
        [
            Paragraph("<b>Nombre estimé de mâts (Préliminaire)</b>", styles['TableCell']),
            Paragraph(f"<b>{calc.estimated_poles_count} candélabres</b>", styles['TableCell']),
            Paragraph("Hypothèse : mâts aux deux extrémités du tronçon", styles['TableCell'])
        ],
        [
            Paragraph("Consommation journalière totale", styles['TableCell']),
            Paragraph(f"{calc.daily_consumption_kwh} kWh / jour", styles['TableCell']),
            Paragraph(f"Puissance totale : {round(calc.estimated_poles_count * calc.luminaire_power_w / 1000, 2)} kW", styles['TableCell'])
        ],
        [
            Paragraph("Consommation annuelle estimée", styles['TableCell']),
            Paragraph(f"{calc.annual_consumption_kwh} kWh / an", styles['TableCell']),
            Paragraph("Base de 365 jours / an", styles['TableCell'])
        ],
        [
            Paragraph("<b>Facture énergétique annuelle estimée</b>", styles['TableCell']),
            Paragraph(f"<b>{calc.annual_cost_mad} MAD / an</b>", styles['TableCell']),
            Paragraph(f"Au tarif de {calc.electricity_tariff_mad} MAD/kWh", styles['TableCell'])
        ],
    ]
    t_outputs = Table(outputs_data, colWidths=[200, 150, 170])
    t_outputs.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#047857')), # Vert foncé
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f0fdf4')]),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_outputs)
    story.append(Spacer(1, 10))

    # 3. Analyse Normative NM EN 13201 & Éclairement
    from app.schemas.calculator import CalculationInput
    from app.services.calculator import calculate_technical_metrics
    try:
        norm_metrics = calculate_technical_metrics(CalculationInput(
            road_width_m=calc.road_width_m,
            road_length_m=calc.road_length_m,
            pole_height_m=calc.pole_height_m,
            pole_spacing_m=calc.pole_spacing_m,
            luminaire_power_w=calc.luminaire_power_w,
            luminaire_flux_lm=calc.luminaire_flux_lm,
            number_of_rows=calc.number_of_rows,
            operating_hours_per_day=calc.operating_hours_per_day,
            electricity_tariff_mad=calc.electricity_tariff_mad
        ))
    except Exception:
        norm_metrics = None

    if norm_metrics:
        story.append(Paragraph("3. Analyse Normative & Éclairement Indicatif (NM EN 13201)", styles['SectionHeading']))
        norm_data = [
            [Paragraph("<b>Critère Normatif</b>", styles['TableHeader']), Paragraph("<b>Valeur & Cible</b>", styles['TableHeader']), Paragraph("<b>Recommandation Technique</b>", styles['TableHeader'])],
            [
                Paragraph("<b>Classe Normative Retenue</b>", styles['TableCell']),
                Paragraph(norm_metrics.normative_class, styles['TableCell']),
                Paragraph(f"Cible requise : <b>{norm_metrics.target_lux_min} à {norm_metrics.target_lux_max} Lux</b>", styles['TableCell'])
            ],
            [
                Paragraph("<b>Éclairement Moyen Estimé (Em)</b>", styles['TableCell']),
                Paragraph(f"<b>~ {norm_metrics.estimated_lux} Lux</b>", styles['TableCell']),
                Paragraph(f"Statut : <b>{norm_metrics.compliance_status}</b> (MF=0.80 côtier)", styles['TableCell'])
            ],
            [
                Paragraph(f"<b>Guide d'Implantation (L = {calc.road_width_m} m)</b>", styles['TableCell']),
                Paragraph(f"Mâts : {norm_metrics.recommended_height_m}<br/>Espacement : {norm_metrics.recommended_spacing_m}", styles['TableCell']),
                Paragraph(f"Disposition : {norm_metrics.recommended_arrangement}<br/>Puissance conseillée : {norm_metrics.recommended_power_w}", styles['TableCell'])
            ],
        ]
        t_norm = Table(norm_data, colWidths=[180, 160, 180])
        t_norm.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0284c7')), # Bleu ciel foncé
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f0f9ff')]),
            ('TOPPADDING', (0,0), (-1,-1), 4),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ]))
        story.append(t_norm)
        story.append(Spacer(1, 10))

    if calc.notes:
        story.append(Paragraph("4. Notes & Contexte Spécifique", styles['SectionHeading']))
        story.append(Paragraph(calc.notes.replace('\n', '<br/>'), styles['NotesText']))
        story.append(Spacer(1, 10))

    # Encadré d'avertissement obligatoire
    disclaimer_data = [[
        Paragraph(
            "<b>AVERTISSEMENT RÈGLEMENTAIRE & TECHNIQUE STRICT :</b><br/>"
            "Ce calcul géométrique et énergétique constitue un pré-dimensionnement indicatif. "
            "Il ne se substitue en aucun cas à une étude photométrique normalisée (ex: EN 13201 / NM) "
            "réalisée par un bureau d'études spécialisé au moyen d'un logiciel certifié (DIALux/Relux). "
            "Il est rigoureusement impossible de déterminer l'éclairement moyen (lux) ou l'uniformité globale (U0) "
            "uniquement à partir des Watts ou des Lumens.",
            styles['DisclaimerText']
        )
    ]]
    t_disc = Table(disclaimer_data, colWidths=[520])
    t_disc.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#fef2f2')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#ef4444')),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_disc)

    doc.build(story, canvasmaker=NumberedCanvas)
    return buffer.getvalue()

