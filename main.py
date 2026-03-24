import os
import re
import pdfplumber
from PyPDF2 import PdfMerger
from pathlib import Path

# --- Configuration ---
SOURCE_DIR = Path("./Master")
OUTPUT_DIR = Path("./organized_students_master")

# Improved Regex: \s* allows for optional spaces
ID_PATTERN = r"學號\s*:\s*([A-Z0-9]+)"
NAME_PATTERN = r"姓名\s*:\s*([\u4e00-\u9fa5]+)"
DEPT_PATTERN = r"系\s*組\s*:\s*([\u4e00-\u9fa5]+)"

def extract_info(pdf_path):
    try:
        with pdfplumber.open(pdf_path) as pdf:
            text = pdf.pages[0].extract_text()
            if not text:
                return None
            
            # Search for patterns
            sid = re.search(ID_PATTERN, text)
            name = re.search(NAME_PATTERN, text)
            dept = re.search(DEPT_PATTERN, text)
            
            if sid and name and dept:
                return {
                    "id": sid.group(1).strip(),
                    "name": name.group(1).strip(),
                    "dept": dept.group(1).strip()
                }
            else:
                # Debug: show what was missing
                missing = []
                if not sid: missing.append("ID")
                if not name: missing.append("Name")
                if not dept: missing.append("Dept")
                print(f"⚠️ Partial match in {pdf_path.name}. Missing: {', '.join(missing)}")
                
    except Exception as e:
        print(f"❌ Error reading {pdf_path.name}: {e}")
    return None

def main():
    if not SOURCE_DIR.exists():
        print(f"❌ Source directory '{SOURCE_DIR}' does not exist.")
        return

    OUTPUT_DIR.mkdir(exist_ok=True)
    student_data = {}

    print(f"🔍 Scanning files in: {SOURCE_DIR.resolve()}")
    
    pdf_files = list(SOURCE_DIR.glob("*.pdf"))
    if not pdf_files:
        print("Empty folder! No .pdf files found.")
        return

    for file_path in pdf_files:
        info = extract_info(file_path)
        if info:
            sid = info["id"]
            if sid not in student_data:
                student_data[sid] = {"name": info["name"], "dept": info["dept"], "files": []}
            student_data[sid]["files"].append(file_path)

    if not student_data:
        print("❌ No valid student information found. Check your Regex patterns or PDF text layer.")
        return

    print(f"📦 Found {len(student_data)} unique students. Starting organization...")

    for sid, data in student_data.items():
        dept_folder = OUTPUT_DIR / data["dept"]
        dept_folder.mkdir(parents=True, exist_ok=True)

        new_filename = f"{data['name']}_{sid}.pdf"
        final_path = dept_folder / new_filename

        merger = PdfMerger()
        for f in reversed(data["files"]):
            merger.append(str(f))
        
        with open(final_path, "wb") as output_file:
            merger.write(output_file)
        merger.close()
        print(f"✅ Organized: {new_filename}")

    print("\n✨ Automation complete!")

if __name__ == "__main__":
    main()