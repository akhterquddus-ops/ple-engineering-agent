from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

def create_memo():
    doc = Document()

    # Helper to add centered bold text
    def add_centered_bold(text, size=13.5):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(size)
        run.font.name = 'Segoe UI'
        return p

    # Header
    header = doc.add_paragraph()
    header.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = header.add_run("Alleniom Utilities — DER Program Office")
    run.bold = True
    run.font.size = Pt(15)
    run.font.name = 'Segoe UI'
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("4200 Veldmere Boulevard, Halston, Alleron 01HA  ·  (612) 555-0100  ·  alleniom.com")
    run.font.size = Pt(8.5)
    run.font.name = 'Segoe UI'

    doc.add_paragraph() # Spacer

    # Document Table (Doc no, Rev, etc.)
    table = doc.add_table(rows=1, cols=4)
    table.style = 'Table Grid'
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Doc no.'
    hdr_cells[1].text = 'Rev'
    hdr_cells[2].text = 'Date'
    hdr_cells[3].text = 'Owner'
    
    row = table.add_row().cells
    row[0].text = 'IS-BRAM-2025-07-14'
    row[1].text = 'v2'
    row[2].text = '07/14/2025'
    row[3].text = 'Interconnection Studies'
    
    doc.add_paragraph() # Spacer

    # Title
    add_centered_bold("SUPPLEMENTAL REVIEW SCREEN DETERMINATION", size=13.5)
    doc.add_paragraph() # Spacer

    # To/From/Date/Subject
    def add_metadata(label, text, color_rgb=(30, 58, 138)):
        p = doc.add_paragraph()
        run_label = p.add_run(label)
        run_label.bold = True
        run_label.font.color.rgb = RGBColor(*color_rgb)
        run_label.font.size = Pt(9.5)
        run_label.font.name = 'Segoe UI'
        
        run_text = p.add_run(text)
        run_text.bold = False
        run_text.font.color.rgb = RGBColor(30, 41, 59)
        run_text.font.size = Pt(9.5)
        run_text.font.name = 'Segoe UI'

    add_metadata("To:      ", "Meera Vellanki, Manager, Interconnection Studies")
    add_metadata("From:   ", "Priya Ranganathan, Interconnection Studies")
    add_metadata("Date:   ", "07/14/2025")
    add_metadata("Subject: ", "Bramwick Commons Solar (1.8 MW, Feeder ALN-214) — Supplemental Review Screen Determination")

    doc.add_paragraph() # Spacer

    # 1. Project
    doc.add_paragraph("1. Project").runs[0].bold = True
    table = doc.add_table(rows=5, cols=2)
    table.style = 'Table Grid'
    data = [
        ("Applicant", "Bramwick Commons Solar LLC"),
        ("Project", "Bramwick Commons Solar"),
        ("Requested capacity", "1.8 MW"),
        ("Point of interconnection", "Feeder ALN-214"),
        ("Resource type", "Solar photovoltaic")
    ]
    for i, (label, val) in enumerate(data):
        table.rows[i].cells[0].text = label
        table.rows[i].cells[1].text = val

    doc.add_paragraph() # Spacer

    # 2. Screen applied
    doc.add_paragraph("2. Screen applied").runs[0].bold = True
    p = doc.add_paragraph("100%-of-minimum-load screen for solar, per §4 of SRP-3 (Rev 3, effective 02/10/2025). Under this screen, the requested DER capacity is compared against the minimum load within the daytime window 10:00–16:00, determined from AMI interval data.")
    p.runs[0].font.size = Pt(9.5)
    p.runs[0].font.name = 'Segoe UI'

    doc.add_paragraph() # Spacer

    # 3. Analysis
    doc.add_paragraph("3. Analysis").runs[0].bold = True
    p = doc.add_paragraph("Reviewed AMI interval load data for Feeder ALN-214 from the Alleniom AMI Data Warehouse and identified a minimum daytime feeder load of 2.4 MW. The data window reviewed was 07/01/2024 – 06/30/2025. No intervals were excluded for known feeder outages, load transfers, or planned switching during the period reviewed.")
    p.runs[0].font.size = Pt(9.5)
    p.runs[0].font.name = 'Segoe UI'
    
    table = doc.add_table(rows=5, cols=2)
    table.style = 'Table Grid'
    data = [
        ("Subject feeder", "ALN-214"),
        ("Data source", "Alleniom AMI Data Warehouse — feeder-aggregate interval data"),
        ("Data window", "07/01/2024 – 06/30/2025"),
        ("Interval cadence", "Fifteen (15) minutes"),
        ("Feeder minimum load identified (10:00–16:00)", "2.4 MW")
    ]
    for i, (label, val) in enumerate(data):
        table.rows[i].cells[0].text = label
        table.rows[i].cells[1].text = val

    doc.add_paragraph() # Spacer

    # 4. Comparison
    doc.add_paragraph("4. Comparison").runs[0].bold = True
    p = doc.add_paragraph("Requested capacity (1.8 MW) does not exceed the identified daytime minimum feeder load (2.4 MW) — screen ")
    p.runs[0].font.size = Pt(9.5)
    p.runs[0].font.name = 'Segoe UI'
    run_pass = p.add_run("PASSED")
    run_pass.bold = True
    run_pass.font.color.rgb = RGBColor(25, 118, 210) # Blue for PASS
    run_pass.font.size = Pt(10.0)
    run_pass.font.name = 'Segoe UI'
    p.add_run(".")

    table = doc.add_table(rows=2, cols=3)
    table.style = 'Table Grid'
    hdr = table.rows[0].cells
    hdr[0].text = "Requested capacity"
    hdr[1].text = "Feeder minimum load"
    hdr[2].text = "Result"
    
    row = table.rows[1].cells
    row[0].text = "1.8 MW"
    row[1].text = "2.4 MW"
    row[2].text = "PASSED"

    doc.add_paragraph() # Spacer

    # 5. Recommendation
    doc.add_paragraph("5. Recommendation").runs[0].bold = True
    p = doc.add_paragraph("Proceed with the application on the supplemental-review track.")
    p.runs[0].font.size = Pt(9.5)
    p.runs[0].font.name = 'Segoe UI'

    doc.add_paragraph() # Spacer

    # 6. Disposition
    doc.add_paragraph("6. Disposition").runs[0].bold = True
    
    p = doc.add_paragraph("Advance the PXA record for Bramwick Commons Solar.", style='List Bullet')
    p.runs[0].font.size = Pt(9.5)
    p.runs[0].font.name = 'Segoe UI'
    
    p = doc.add_paragraph("Notify the applicant of the successful screen result.", style='List Bullet')
    p.runs[0].font.size = Pt(9.5)
    p.runs[0].font.name = 'Segoe UI'

    doc.add_paragraph() # Spacer

    # Signature block
    doc.add_paragraph("Signed:").runs[0].bold = True
    p = doc.add_paragraph("Priya Ranganathan")
    p.runs[0].bold = True
    p.runs[0].font.size = Pt(10.0)
    p.runs[0].font.name = 'Segoe UI'
    
    p = doc.add_paragraph("Staff Analyst, Interconnection Studies")
    p.runs[0].font.size = Pt(9.5)
    p.runs[0].font.name = 'Segoe UI'
    
    p = doc.add_paragraph("Alleniom Utilities")
    p.runs[0].font.size = Pt(9.0)
    p.runs[0].font.name = 'Segoe UI'
    
    p = doc.add_paragraph("priya.ranganathan@alleniom.com")
    p.runs[0].font.size = Pt(9.5)
    p.runs[0].font.name = 'Segoe UI'
    
    p = doc.add_paragraph("07/14/2025")
    p.runs[0].font.size = Pt(9.5)
    p.runs[0].font.name = 'Segoe UI'

    doc.add_paragraph() # Spacer

    doc.add_paragraph("Reviewed by:").runs[0].bold = True
    p = doc.add_paragraph("Meera Vellanki")
    p.runs[0].bold = True
    p.runs[0].font.size = Pt(10.0)
    p.runs[0].font.name = 'Segoe UI'
    
    p = doc.add_paragraph("Manager, Interconnection Studies")
    p.runs[0].font.size = Pt(9.5)
    p.runs[0].font.name = 'Segoe UI'
    
    p = doc.add_paragraph("07/14/2025")
    p.runs[0].font.size = Pt(9.5)
    p.runs[0].font.name = 'Segoe UI'

    doc.add_paragraph() # Spacer

    # Footer
    p = doc.add_paragraph("File: /Studies/Bramwick_Commons_Screening_Memo_v1.docx")
    p.runs[0].font.size = Pt(8.0)
    p.runs[0].font.name = 'Segoe UI'
    
    p = doc.add_paragraph("Reference standard: SRP-3 Rev 3 §4 (Supplemental Review Procedure)")
    p.runs[0].font.size = Pt(8.0)
    p.runs[0].font.name = 'Segoe UI'

    doc.save('Bramwick_Commons_Screen_Memo.docx')

if __name__ == "__main__":
    create_memo()
