import zipfile
import re

def read_docx(path):
    with zipfile.ZipFile(path, 'r') as z:
        with z.open('word/document.xml') as f:
            content = f.read().decode('utf-8', errors='ignore')
            return re.sub('<[^>]*>', '', content)

content = read_docx('Projects/CFDME-2025-041_Ocotillo_WUI/Reports/CFDME-2025-041_Phase1_report_revB.docx')
# Find Section 7
start_idx = content.find("7.")
if start_idx != -1:
    print(content[start_idx:start_idx+2000])
else:
    print("Section 7 not found")
