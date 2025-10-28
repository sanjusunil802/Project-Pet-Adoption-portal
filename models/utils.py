from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import datetime 
adoption_date = datetime.datetime.now()


def generate_certificate(buyer_name, pet_name, adoption_date, file_name="adoption_certificate.pdf"):
    c = canvas.Canvas(file_name, pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 24)
    c.drawCentredString(width/2, height-100, " Pet Adoption Certificate ")

    
    c.setFont("Helvetica", 16)
    c.drawCentredString(width/2, height-150, "This certificate is proudly presented to")

    
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width/2, height-200, buyer_name)

    
    c.setFont("Helvetica", 14)
    text = f"For giving a loving home to {pet_name} on {adoption_date}."
    c.drawCentredString(width/2, height-250, text)

    
    c.setFont("Helvetica-Oblique", 12)
    c.drawCentredString(width/2, 100, "Thank you for choosing adoption 💖")

    c.save()
    print(f" Certificate saved as {file_name}")
