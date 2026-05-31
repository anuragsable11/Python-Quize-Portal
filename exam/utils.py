from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from reportlab.lib import colors
import os

def generate_certificate(candidate):
    os.makedirs('media/certificates', exist_ok=True)
    path = f'media/certificates/certificate_{candidate.id}.pdf'

    c = canvas.Canvas(path, pagesize=landscape(A4))
    width, height = landscape(A4)

    # Background
    c.setFillColor(colors.HexColor('#1a1a2e'))
    c.rect(0, 0, width, height, fill=True)

    # Border
    c.setStrokeColor(colors.HexColor('#f0c040'))
    c.setLineWidth(4)
    c.rect(20, 20, width - 40, height - 40)

    # Title
    c.setFillColor(colors.HexColor('#f0c040'))
    c.setFont('Helvetica-Bold', 36)
    c.drawCentredString(width / 2, height - 100, 'CERTIFICATE OF ACHIEVEMENT')

    # Subtitle
    c.setFillColor(colors.white)
    c.setFont('Helvetica', 18)
    c.drawCentredString(width / 2, height - 145, 'This is to certify that')

    # Name
    c.setFillColor(colors.HexColor('#f0c040'))
    c.setFont('Helvetica-Bold', 28)
    c.drawCentredString(width / 2, height - 200, candidate.name)

    # Body text
    c.setFillColor(colors.white)
    c.setFont('Helvetica', 16)
    c.drawCentredString(width / 2, height - 245, f'from {candidate.college}')
    c.drawCentredString(width / 2, height - 280,
        'has successfully completed the Python Certification Exam')
    c.drawCentredString(width / 2, height - 315,
        f'with a score of {candidate.score}/25')

    # Footer
    c.setFont('Helvetica', 12)
    c.drawCentredString(width / 2, 60, 'Python Certification Portal')

    c.save()
    return path