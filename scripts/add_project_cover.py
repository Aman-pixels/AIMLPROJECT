"""Create a personalized cover from the supplied RMIPR front page and prepend it."""
from io import BytesIO
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parents[1]
SOURCE_COVER = Path(r'C:\Users\amank\AppData\Local\Packages\5319275A.WhatsAppDesktop_cv1g1gvanyjgm\LocalState\sessions\57F67A44B64887DEB10A31BD5345A9424907C2FD\transfers\2026-48\RMIPR_front_page.pdf')
SOURCE_WORKSHEETS = ROOT / 'output/pdf/AL58_Research_Methodology_Units_I-V_Completed.pdf'
RASTER_COVER = ROOT / 'tmp/pdfs/rmit-front-render.png'
OUT = ROOT / 'output/pdf/AL58_Research_Methodology_Units_I-V_With_Cover.pdf'

def main():
    if not SOURCE_COVER.is_file() or not SOURCE_WORKSHEETS.is_file() or not RASTER_COVER.is_file():
        raise FileNotFoundError('Cover render, source cover, or combined worksheet PDF is missing.')

    stream = BytesIO()
    page = canvas.Canvas(stream, pagesize=letter, pageCompression=1)
    page.drawImage(str(RASTER_COVER), 0, 0, width=letter[0], height=letter[1])

    # Replace only the original project/student block; preserve the institutional
    # heading, logo, frame and footer rule from the provided cover.
    page.setFillColorRGB(1, 1, 1)
    page.rect(62, 138, 488, 398, fill=1, stroke=0)

    page.setFillColorRGB(0, 0, 0)
    page.setFont('Times-Bold', 17)
    page.drawCentredString(306, 494, 'FLOODSCOPE')
    page.setFont('Times-Bold', 14)
    page.drawCentredString(306, 473, 'Machine Learning-Based Flood Risk Prediction')
    page.drawCentredString(306, 454, 'Using Environmental and Hydrological Data')

    page.setFont('Times-Bold', 12)
    page.drawCentredString(306, 422, 'AL58: Research Methodology and Intellectual Property Rights')

    page.setFont('Times-Bold', 14)
    page.drawCentredString(306, 375, 'Submitted By:')

    # Two-column student details table, styled to match the supplied reference.
    left, split, right = 181, 306, 431
    top, header_bottom, bottom = 357, 333, 309
    page.setLineWidth(0.8)
    page.rect(left, bottom, right-left, top-bottom, fill=0, stroke=1)
    page.line(split, bottom, split, top)
    page.line(left, header_bottom, right, header_bottom)
    page.setFont('Times-Bold', 11)
    page.drawCentredString((left+split)/2, 340, 'Name')
    page.drawCentredString((split+right)/2, 340, 'USN')
    page.setFont('Times-Roman', 11)
    page.drawCentredString((left+split)/2, 316, 'Aman Kundal')
    page.drawCentredString((split+right)/2, 316, '1MS24CS016')

    page.setFont('Times-Bold', 14)
    page.drawCentredString(306, 269, 'Submitted to')
    page.drawCentredString(306, 249, 'Swetha M')
    page.setFont('Times-Bold', 14)
    page.drawCentredString(306, 221, 'Ramaiah Institute of Technology')
    page.setFont('Times-Roman', 11)
    page.drawCentredString(306, 204, '(Autonomous Institute, Affiliated to VTU)')
    page.drawCentredString(306, 188, 'MSR Nagar, MSRIT Post, Bangalore-560054')
    page.setFont('Times-Bold', 13)
    page.drawCentredString(306, 162, 'Aug-Dec 2026')
    page.showPage()
    page.save()
    stream.seek(0)

    writer = PdfWriter()
    writer.append(PdfReader(stream))
    writer.append(str(SOURCE_WORKSHEETS))
    writer.add_metadata({
        '/Title': 'FloodScope · AL58 Research Methodology Worksheets Units I–V',
        '/Author': 'Aman Kundal',
        '/Subject': 'Research Methodology and Intellectual Property Rights',
    })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open('wb') as f:
        writer.write(f)
    print(f'{OUT} ({len(PdfReader(str(OUT)).pages)} pages)')

if __name__ == '__main__':
    main()
