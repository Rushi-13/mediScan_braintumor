"""
PDF Generator - Create professional PDF reports
"""

import io
from datetime import datetime
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image as RLImage,
    Table, TableStyle, HRFlowable, PageBreak
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT


class PDFGenerator:
    """Generate professional PDF reports"""
    
    def generate(self, report_text: str, predicted_class: str, confidence: float,
                 class_probs: dict, original_image: Image.Image, heatmap_image: Image.Image,
                 patient_name: str, patient_age: str, scan_date: str) -> bytes:
        """
        Generate PDF report
        
        Returns:
            PDF as bytes
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        styles = getSampleStyleSheet()
        story = []
        
        # Colors
        PRIMARY_COLOR = colors.HexColor('#0F6E56')
        LIGHT_GRAY = colors.HexColor('#F5F5F5')
        
        # Custom styles
        title_style = ParagraphStyle(
            'Title',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=PRIMARY_COLOR,
            spaceAfter=6,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        section_style = ParagraphStyle(
            'Section',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=PRIMARY_COLOR,
            spaceBefore=12,
            spaceAfter=6,
            fontName='Helvetica-Bold'
        )
        
        # Header
        story.append(Paragraph('MediScan Brain MRI Report', title_style))
        story.append(Paragraph('Deep Learning Analysis', styles['Normal']))
        story.append(HRFlowable(width='100%', thickness=2, color=PRIMARY_COLOR))
        story.append(Spacer(1, 12))
        
        # Patient info
        story.append(Paragraph('Patient Information', section_style))
        patient_table = Table([
            ['Patient Name', patient_name, 'Scan Date', scan_date],
            ['Patient Age', patient_age, 'Report Date', datetime.now().strftime('%Y-%m-%d')],
        ], colWidths=[1.3*inch, 2.2*inch, 1.3*inch, 2.2*inch])
        patient_table.setStyle(TableStyle([
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ('BACKGROUND', (0, 0), (-1, -1), LIGHT_GRAY),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(patient_table)
        story.append(Spacer(1, 12))
        
        # Prediction summary
        story.append(Paragraph('Prediction Summary', section_style))
        pred_table = Table([
            ['Predicted Class', 'Confidence', 'Severity'],
            [predicted_class, f'{confidence*100:.2f}%', self._get_severity(predicted_class)],
        ], colWidths=[2.3*inch, 1.8*inch, 2.7*inch])
        pred_table.setStyle(TableStyle([
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_COLOR),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(pred_table)
        story.append(Spacer(1, 12))
        
        # Class probabilities
        story.append(Paragraph('Class Probability Distribution', section_style))
        prob_rows = [['Class', 'Probability']]
        for cls, prob in sorted(class_probs.items(), key=lambda x: -x[1]):
            prob_rows.append([cls, f'{prob*100:.2f}%'])
        
        prob_table = Table(prob_rows, colWidths=[3.5*inch, 3.5*inch])
        prob_table.setStyle(TableStyle([
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_COLOR),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(prob_table)
        story.append(Spacer(1, 14))
        
        # Images
        story.append(Paragraph('MRI Images', section_style))
        orig_rl = self._pil_to_rl_image(original_image, 2.8*inch, 2.8*inch)
        heat_rl = self._pil_to_rl_image(heatmap_image, 2.8*inch, 2.8*inch)
        
        img_table = Table([
            [orig_rl, heat_rl],
            [Paragraph('Original MRI', styles['Normal']), Paragraph('Heatmap Overlay', styles['Normal'])],
        ], colWidths=[3.5*inch, 3.5*inch])
        img_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(img_table)
        story.append(Spacer(1, 14))
        
        # Page break for report
        story.append(PageBreak())
        
        # Full report
        story.append(Paragraph('Detailed Analysis Report', section_style))
        for line in report_text.split('\n'):
            line = line.strip()
            if not line:
                story.append(Spacer(1, 6))
            else:
                story.append(Paragraph(line, styles['BodyText']))
        
        story.append(Spacer(1, 20))
        
        # Disclaimer
        story.append(HRFlowable(width='100%', thickness=1, color=colors.lightgrey))
        story.append(Spacer(1, 6))
        disclaimer = ('⚠️ DISCLAIMER: This report is generated by an AI system for research '
                     'and educational purposes only. It is NOT a substitute for professional '
                     'medical diagnosis. Always consult qualified healthcare professionals.')
        story.append(Paragraph(disclaimer, ParagraphStyle(
            'Footer', parent=styles['Normal'],
            fontSize=8, textColor=colors.grey, alignment=TA_CENTER
        )))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer.read()
    
    @staticmethod
    def _pil_to_rl_image(pil_img: Image.Image, width: float, height: float):
        """Convert PIL image to ReportLab image"""
        buf = io.BytesIO()
        pil_img.save(buf, format='PNG')
        buf.seek(0)
        return RLImage(buf, width=width, height=height)
    
    @staticmethod
    def _get_severity(class_name: str) -> str:
        """Get severity level"""
        severity_map = {
            'Glioma': 'High',
            'Meningioma': 'Moderate',
            'Pituitary': 'Moderate',
            'No Tumor': 'None'
        }
        return severity_map.get(class_name, 'Unknown')
