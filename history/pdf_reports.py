from io import BytesIO

from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


PRIMARY = colors.HexColor('#1A237E')
ACCENT = colors.HexColor('#3949AB')
LIGHT = colors.HexColor('#F5F7FF')
TEXT = colors.HexColor('#1F2937')
MUTED = colors.HexColor('#6B7280')
BORDER = colors.HexColor('#DDE2F0')


def _page_header_footer(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setStrokeColor(BORDER)
    canvas.line(18 * mm, height - 16 * mm, width - 18 * mm, height - 16 * mm)
    canvas.setFont('Helvetica-Bold', 9)
    canvas.setFillColor(PRIMARY)
    canvas.drawString(18 * mm, height - 12 * mm, 'PREDICTION HUB')
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(MUTED)
    canvas.drawRightString(width - 18 * mm, 11 * mm, f'Page {doc.page}')
    canvas.restoreState()


def _cell(value, style):
    text = 'Not available' if value in (None, '') else str(value)
    return Paragraph(text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'), style)


def _section_table(rows, styles, column_widths=None):
    data = [
        [_cell(label, styles['label']), _cell(value, styles['value'])]
        for label, value in rows
    ]
    table = Table(
        data,
        colWidths=column_widths or [58 * mm, 112 * mm],
        hAlign='LEFT',
        repeatRows=0,
    )
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), LIGHT),
        ('TEXTCOLOR', (0, 0), (-1, -1), TEXT),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 9),
        ('RIGHTPADDING', (0, 0), (-1, -1), 9),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    return table


def build_prediction_pdf(record, details):
    buffer = BytesIO()
    doc = BaseDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=24 * mm,
        bottomMargin=18 * mm,
        title=f'Prediction Report {details["prediction_id"]}',
        author='Prediction Hub',
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id='content')
    doc.addPageTemplates([
        PageTemplate(id='report', frames=frame, onPage=_page_header_footer),
    ])

    sample = getSampleStyleSheet()
    styles = {
        'title': ParagraphStyle(
            'ReportTitle',
            parent=sample['Title'],
            fontName='Helvetica-Bold',
            fontSize=22,
            leading=27,
            textColor=PRIMARY,
            alignment=TA_CENTER,
            spaceAfter=5 * mm,
        ),
        'subtitle': ParagraphStyle(
            'ReportSubtitle',
            parent=sample['Normal'],
            fontSize=10,
            leading=14,
            textColor=MUTED,
            alignment=TA_CENTER,
            spaceAfter=8 * mm,
        ),
        'heading': ParagraphStyle(
            'SectionHeading',
            parent=sample['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=12,
            leading=15,
            textColor=PRIMARY,
            spaceBefore=7 * mm,
            spaceAfter=3 * mm,
        ),
        'label': ParagraphStyle(
            'TableLabel',
            parent=sample['Normal'],
            fontName='Helvetica-Bold',
            fontSize=9,
            leading=12,
            textColor=ACCENT,
        ),
        'value': ParagraphStyle(
            'TableValue',
            parent=sample['Normal'],
            fontSize=9,
            leading=12,
            textColor=TEXT,
        ),
        'result': ParagraphStyle(
            'Result',
            parent=sample['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=15,
            leading=19,
            textColor=PRIMARY,
            alignment=TA_CENTER,
        ),
    }

    prediction_date = timezone.localtime(record.created_at).strftime('%B %d, %Y at %H:%M')
    story = [
        Paragraph('Prediction Hub', styles['title']),
        Paragraph('Prediction Report', styles['subtitle']),
        Table(
            [[Paragraph(record.prediction_result, styles['result'])]],
            colWidths=[170 * mm],
            style=TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), LIGHT),
                ('BOX', (0, 0), (-1, -1), 1, ACCENT),
                ('TOPPADDING', (0, 0), (-1, -1), 12),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ]),
        ),
        Paragraph('Prediction Summary', styles['heading']),
        _section_table([
            ('Project Title', 'Prediction Hub'),
            ('Prediction ID', details['prediction_id']),
            ('Module Name', record.module),
            ('Prediction Type', record.prediction_type),
            ('Prediction Result', record.prediction_result),
            ('Prediction Date & Time', prediction_date),
        ], styles),
        Paragraph('Input Parameters and Feature Values', styles['heading']),
    ]

    input_rows = [
        (item.get('name'), item.get('value'))
        for item in details.get('inputs', [])
    ] or [('Input Parameters', 'No input parameters were recorded.')]
    story.extend([
        _section_table(input_rows, styles),
        Paragraph('Confidence Scores', styles['heading']),
    ])

    confidence_rows = [
        (metric.get('name'), metric.get('display_value'))
        for metric in details.get('confidence', [])
    ] or [('Confidence Score', 'Not available for this prediction.')]
    story.append(_section_table(confidence_rows, styles))

    recommendations = details.get('recommendations', [])
    if recommendations:
        story.extend([
            Paragraph('Recommendations', styles['heading']),
            _section_table(
                [
                    (f'Recommendation {index}', recommendation)
                    for index, recommendation in enumerate(recommendations, 1)
                ],
                styles,
            ),
        ])

    story.extend([
        Spacer(1, 7 * mm),
        Paragraph(
            'This report was generated automatically from the saved prediction history record.',
            styles['subtitle'],
        ),
    ])

    doc.build(story)
    return buffer.getvalue()
