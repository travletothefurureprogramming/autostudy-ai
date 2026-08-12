from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from datetime import datetime
import os
import logging

logger = logging.getLogger(__name__)

class PDFExporter:
    """Export summaries and flashcards to PDF"""
    
    @staticmethod
    def export_summary(document_name, summary, output_path="exports"):
        """
        Export summary as professional PDF.
        
        Args:
            document_name (str): Name of document
            summary (str): Summary text
            output_path (str): Output directory
            
        Returns:
            dict: Result with file path
        """
        try:
            os.makedirs(output_path, exist_ok=True)
            
            # Sanitize filename
            safe_name = "".join(c for c in document_name if c.isalnum() or c in (' ', '-', '_')).strip()
            safe_name = safe_name[:50]
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            pdf_filename = os.path.join(output_path, f"{safe_name}_summary_{timestamp}.pdf")
            
            # Create PDF
            doc = SimpleDocTemplate(
                pdf_filename,
                pagesize=A4,
                rightMargin=2*cm,
                leftMargin=2*cm,
                topMargin=2.5*cm,
                bottomMargin=2.5*cm,
                title=f"Summary: {document_name}"
            )
            
            story = []
            styles = getSampleStyleSheet()
            
            # Custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#4f46e5'),
                spaceAfter=12,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )
            
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=14,
                textColor=colors.HexColor('#4f46e5'),
                spaceAfter=10,
                spaceBefore=10,
                fontName='Helvetica-Bold'
            )
            
            body_style = ParagraphStyle(
                'CustomBody',
                parent=styles['BodyText'],
                fontSize=11,
                alignment=TA_JUSTIFY,
                spaceAfter=12,
                leading=16
            )
            
            # Add title
            story.append(Paragraph(f"📚 {document_name}", title_style))
            story.append(Spacer(1, 0.3*cm))
            
            # Add metadata
            meta_text = f"Generated: {datetime.now().strftime('%d/%m/%Y %H:%M')} | AutoStudy AI"
            story.append(Paragraph(meta_text, styles['Normal']))
            story.append(Spacer(1, 0.5*cm))
            
            # Add horizontal line
            story.append(Spacer(1, 0.2*cm))
            
            # Add summary
            story.append(Paragraph("Summary", heading_style))
            
            # Parse summary into paragraphs
            summary_lines = summary.split('\n')
            for line in summary_lines:
                line = line.strip()
                if line:
                    # Remove numbering
                    if line[0].isdigit() and (line[1] == '.' or line[1] == ')'):
                        line = line[3:].strip()
                    
                    story.append(Paragraph(line, body_style))
            
            # Build PDF
            doc.build(story)
            
            file_size_kb = os.path.getsize(pdf_filename) / 1024
            
            return {
                "success": True,
                "path": pdf_filename,
                "filename": os.path.basename(pdf_filename),
                "file_size_kb": round(file_size_kb, 2),
                "message": "✅ PDF εξαγωγή επιτυχής!"
            }
            
        except Exception as e:
            logger.error(f"PDF export error: {str(e)}")
            return {
                "success": False,
                "error": f"Σφάλμα κατά την εξαγωγή PDF: {str(e)}"
            }
    
    @staticmethod
    def export_flashcards_pdf(document_name, flashcards, output_path="exports"):
        """
        Export flashcards as PDF (print-friendly).
        
        Args:
            document_name (str): Name of document
            flashcards (list): List of flashcard dicts
            output_path (str): Output directory
            
        Returns:
            dict: Result with file path
        """
        try:
            os.makedirs(output_path, exist_ok=True)
            
            safe_name = "".join(c for c in document_name if c.isalnum() or c in (' ', '-', '_')).strip()
            safe_name = safe_name[:50]
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            pdf_filename = os.path.join(output_path, f"{safe_name}_flashcards_{timestamp}.pdf")
            
            doc = SimpleDocTemplate(
                pdf_filename,
                pagesize=A4,
                rightMargin=1.5*cm,
                leftMargin=1.5*cm,
                topMargin=2*cm,
                bottomMargin=2*cm,
            )
            
            story = []
            styles = getSampleStyleSheet()
            
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=20,
                textColor=colors.HexColor('#4f46e5'),
                spaceAfter=12,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )
            
            q_style = ParagraphStyle(
                'Question',
                fontSize=11,
                fontName='Helvetica-Bold',
                textColor=colors.HexColor('#3498db'),
                spaceAfter=6
            )
            
            a_style = ParagraphStyle(
                'Answer',
                fontSize=10,
                spaceAfter=12,
                leading=14
            )
            
            # Title
            story.append(Paragraph(f"🃏 Flashcards: {document_name}", title_style))
            story.append(Spacer(1, 0.3*cm))
            
            # Flashcards table
            data = []
            for i, card in enumerate(flashcards, 1):
                q = card.get('question', '')
                a = card.get('answer', '')
                
                data.append([
                    Paragraph(f"<b>{i}. Q:</b> {q}", q_style),
                    Paragraph(f"<b>A:</b> {a}", a_style)
                ])
                data.append(['', ''])  # Spacing
            
            if data:
                table = Table(data, colWidths=[7.5*cm, 7.5*cm])
                table.setStyle(TableStyle([
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ('LEFTPADDING', (0, 0), (-1, -1), 10),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 10),
                    ('TOPPADDING', (0, 0), (-1, -1), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
                    ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
                ]))
                story.append(table)
            
            doc.build(story)
            
            file_size_kb = os.path.getsize(pdf_filename) / 1024
            
            return {
                "success": True,
                "path": pdf_filename,
                "filename": os.path.basename(pdf_filename),
                "card_count": len(flashcards),
                "file_size_kb": round(file_size_kb, 2),
                "message": f"✅ {len(flashcards)} flashcards εξήχθησαν σε PDF!"
            }
            
        except Exception as e:
            logger.error(f"Flashcards PDF export error: {str(e)}")
            return {
                "success": False,
                "error": f"Σφάλμα: {str(e)}"
            }