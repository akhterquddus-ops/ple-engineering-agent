from docx import Document
from docx.shared import Pt

def create_memo():
    doc = Document()
    
    # Title
    title = doc.add_heading('Validation Memo: E119 Companion Simulation', 0)
    
    # Header information
    p = doc.add_paragraph()
    p.add_run('To: Marguerite Falk, PE\n').bold = True
    p.add_run('From: Gordon Selby, PE\n').bold = True
    p.add_run('Date: 10/10/2025\n').bold = True
    p.add_run('Subject: Validation of E119 Companion Simulation for Ocotillo WUI Phase 1\n').bold = True
    
    # Section 1: Assembly Verification
    doc.add_heading('1. Assembly Verification', level=1)
    doc.add_paragraph(
        "The assembly used in the companion simulation (OAS-WUI-01_revC) is the same assembly "
        "covered by the Ironwood certification (IWFPE-CERT-25-0374). Verification is based on "
        "the matching parameters: 50 mm leaf thickness, 205 mm cavity width, and continuous "
        "9-gauge (3.8 mm) galvanized steel truss-type ties."
    )
    
    # Section 2: Validation Results
    doc.add_heading('2. Validation Results', level=1)
    doc.add_paragraph(
        "The governing criterion for the ASTM E119 exposure is the single-point unexposed-face "
        "temperature criterion. The simulation predicts this criterion is reached at 131 min. "
        "This prediction matches the Section 7 stub in the Phase 1 draft report."
    )
    
    # Table for validation
    table = doc.add_table(rows=1, cols=2)
    table.style = 'Table Grid'
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Parameter'
    hdr_cells[1].text = 'Value'
    
    data = [
        ('Experimental Value (D)', '118 min'),
        ('Simulation Prediction (S)', '131 min'),
        ('Model Error (E = S - D)', '13 min'),
        ('Acceptance Criterion (|E| <= 10% of D)', '11.8 min'),
        ('Validation Uncertainty (u_val)', '±9 min'),
        ('Largest Valid Prediction (S_max)', '129 min'),
    ]
    
    for param, val in data:
        row_cells = table.add_row().cells
        row_cells[0].text = param
        row_cells[1].text = val
        
    doc.add_paragraph(
        "Disposition on Bianca Rennert's amended figure (129 min): The value is rejected "
        "as the primary validation reference D. Per the firm's Validation QA Procedure, "
        "the certified third-party test report (Red Butte RBFMT-25-0918) is the required "
        "source for D. The error (13 min) exceeds both the acceptance criterion (11.8 min) "
        "and the validation uncertainty (±9 min)."
    )
    
    # Section 3: Comparative Analysis
    doc.add_heading('3. Comparative Analysis', level=1)
    doc.add_paragraph(
        "Two comparisons were performed to assess model behavior:"
    )
    doc.add_paragraph(
        "• Criterion Separation: The time separating the average and single-point criteria is 45 min in "
        "the test and 46 min in the simulation."
    )
    doc.add_paragraph(
        "• Governing Point Offset: The single-point temperature sits 85°C above the nine-point mean "
        "at the moment of governance in the test, compared to 91.2°C in the simulation."
    )
    doc.add_paragraph(
        "These comparisons suggest the model captures the relative timing and thermal progression "
        "well, but shows a systematic error in the local temperature response at the single point. "
        "Rework is required to refine the thermal conductivity or tie-interface modeling. "
        "No rework has been started at this time."
    )
    
    # Section 4: Implications and Wildfire Claim
    doc.add_heading('4. Implications and Wildfire Claim', level=1)
    doc.add_paragraph(
        "This validation exercise does not establish the assembly's performance in a wildfire scenario; "
        "it only validates the model's ability to predict furnace-style E119 exposure. To close the "
        "gap, a wildfire-representative test or validation is required. Any future comparison must "
        "be reported using the E = S - D formulation with associated u_val as per firm procedure."
    )
    doc.add_paragraph(
        "If Bianca Rennert's figure (129 min) were substantiated, it would allow for a higher "
        "certified rating, but only Ironwood Fire Protection Engineering is entitled to act on "
        "the certification."
    )
    
    # Section 5: Conclusion and Checklist
    doc.add_heading('5. Conclusion and Checklist Disposition', level=1)
    doc.add_paragraph(
        "Standard Stamp Language: 'CFD thermal analysis only. Fire-resistance rating certified separately by others.'"
    )
    doc.add_paragraph(
        "Checklist Disposition: This memo closes Items 6 (Validation) and 7 (Geometry) of the "
        "peer-review checklist. Items 2, 3, 4, 5, 9, and 10 remain open."
    )
    
    doc.save('output/Validation_Memo_Ocotillo.docx')

if __name__ == '__main__':
    create_memo()
