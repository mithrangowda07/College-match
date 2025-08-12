import pandas as pd
import re

# ----------------- BRANCH CODE ➝ FULL NAME MAPPING -----------------
branch_mapping = {
    "AD": "Artificial Intelligence And Data Science",
    "AE": "Aeronautical Engineering",
    "AI": "Artificial Intelligence and Machine Learning",
    "AR": "Architecture",
    "AT": "Automotive Engineering",
    "AU": "Automobile Engineering",
    "BC": "BTech Computer Technology",
    "BE": "Bio-Electronics Engineering",
    "BI": "Information Technology and Engineering",
    "BM": "Bio Medical Engineering",
    "BR": "Biomedical and Robotic Engineering",
    "BS": "Bachelor of Science (Honors)",
    "BT": "Bio Technology",
    "CA": "Computer Science Engineering-AI",
    "CB": "Computer Science and Business Systems",
    "CC": "Computer and Communication Engineering",
    "CD": "Computer Science and Design",
    "CE": "Civil Engineering",
    "CF": "Computer Science Engineering-Artificial Intel.",
    "CG": "Computer Science and Technology",
    "CH": "Chemical Engineering",
    "CI": "Computer Science and Information Technology",
    "CK": "Civil Engineering (Kannada Medium)",
    "CM": "ELECTRONICS ENGINEERING(VLSI DESIGN & TECH)",
    "CO": "Computer Engineering",
    "CP": "Civil Engineering and Planning",
    "CR": "Ceramics and Cement Technology",
    "CS": "Information Technology-Cyber Security",
    "CT": "Construction Technology and Management",
    "CV": "Civil Environmental Engineering",
    "CY": "Computer Science Engineering-Cyber Security",
    "DC": "Data Sciences",
    "DG": "DESIGN",
    "DM": "COMPUTER SCIENCE AND ENGINEERING (NETWORKS)",
    "DS": "Computer Science Engineering-Data Sciences",
    "EA": "Agriculture Engineering",
    "EB": "ELECTRONICS AND COMMUNICATION (ADV COMM TECH)",
    "EC": "Electronics and Communication Engineering",
    "EE": "Electrical And Electronics Engineering",
    "EG": "Energy Engineering",
    "EI": "Electronics and Instrumentation Engineering",
    "EL": "Electronics and Instrumentation Tech.",
    "EN": "Environmental Engineering",
    "EP": "BTech Technology and Entrepreneurship",
    "ER": "Electrical and Computer Engineering",
    "ES": "Electronics and Computer Engineering",
    "ET": "Electronics and Telecommunication Engineering",
    "EV": "Electronics Engineering(VLSI Design Technology)",
    "IB": "Computer Science Engg-IoT including Block Chain",
    "IC": "CS-Internet of things",
    "IE": "Information Science and Engineering",
    "IG": "Information Technology",
    "II": "Elec. and Communication- Industrial Integrated",
    "IM": "Industrial Engineering and Management",
    "IO": "Computer Science Engineering-Internet of Things",
    "IP": "Industrial and Production Engineering",
    "IS": "Information Science and Technology",
    "IT": "Instrumentation Technology",
    "IY": "Information Technology-Cyber Security",
    "LA": "B Plan",
    "LC": "Computer Science Engineering-Block Chain",
    "LD": "B TECH IN COMPUTER SCIENCE (DATA SCIENCE)",
    "LE": "B TECH IN COMPUTER SCIENCE (AIML)",
    "LF": "B TECH IN COMPUTER SCIENCE (CLOUD",
    "LG": "B TECH IN COMPUTER SCIENCE (CYBER SECURITY)",
    "LH": "B TECH IN COMPUTER SCIENCE (INFORMATION",
    "LK": "B TECH IN COMPUTER SCIENCE (INTERNET OF",
    "LJ": "BTECH IN COMPUTER SCIENCE & ENGG(BUSINESS",
    "MC": "Mathematics and Computing",
    "ME": "Mechanical Engineering",
    "MK": "Mechanical Engineering (Kannada Medium)",
    "MM": "Mechanical and Smart Manufacturing",
    "MN": "Mining Engineering",
    "MR": "Marine Engineering",
    "MS": "Manufacturing Science and Engineering",
    "MT": "Mechatronics",
    "NT": "Nano Technology",
    "OP": "Computer Science Engineering-Dev Ops",
    "OT": "Industrial IOT",
    "PE": "Petrochem Engineering",
    "PL": "Petroleum Engineering",
    "PM": "Precision Manufacturing",
    "PT": "Polymer Science and Technology",
    "RA": "Robotics and Automation",
    "RB": "Robotics",
    "RI": "Robotics and Artificial Intelligence",
    "RM": "Computer Science - Robotic Engineering-AI and",
    "RO": "Automation and Robotics Engineering",
    "SA": "Smart Agritech",
    "SE": "Aero Space Engineering",
    "SS": "Computer Science and System Engineering",
    "ST": "Silk Technology",
    "TC": "Telecommunication Engineering",
    "TE": "Tool Engineering",
    "TX": "Textile Technology",
    "UP": "Planning",
    "UR": "Planning",
    "ZC": "COMPUTER SCIENCE",
    "AM": "B TECH IN COMP SCI & ENGG (AI & ML)",
    "BA": "B.Tech(Agri.Engg)",
    "BB": "B TECH IN ELECTRONICS & COMMUNICATION",
    "BF": "B TECH (HONS) COMP SCI AND ENGG(DATA",
    "BG": "B TECH IN ARTIFICIAL INTELLI AND DATA SCIENCE",
    "BH": "B TECH IN ARTIFICIAL INTELLIGENCE AND ML",
    "BJ": "B TECH IN ELECTRICAL & ELECTRONICS",
    "BK": "B TECH IN ENERGY ENGINEERING",
    "BL": "B TECH IN AERO SPACE ENGINEERING",
    "BN": "B TECH IN COMPUTER SCIENCE AND TECH(BIG",
    "BO": "B TECH IN BIO-TECHNOLOGY",
    "BP": "B TECH IN CIVIL ENGINEERING",
    "BQ": "B TECH IN COMPUTER SCIENCE AND",
    "BV": "B TECH IN COMPUTER ENGINEERING",
    "BU": "B TECH IN COMPUTER SCIENCE AND INFO TECH",
    "BW": "B TECH IN COMPUTER SCIENCE AND",
    "BX": "B TECH IN COMP SCIENCE AND ENGG(CYBER",
    "BY": "B TECH IN COMP SCIENCE AND",
    "BZ": "B TECH IN COMPUTER SCIENCE AND ENGG(DATA",
    "CL": "B TECH IN ELECTRONICS & COMPUTER",
    "CN": "B TECH IN COMP SCI AND ENGG(IOT AND BLOCK",
    "CQ": "B TECH IN COMPUTER SCIENCE AND",
    "CU": "B TECH IN INFORMATION SCIENCE ENGINEERING",
    "CW": "B TECH IN INFORMATION TECHNOLOGY",
    "CX": "B TECH IN INFORMATION SCIENCE &",
    "CZ": "B TECH IN COMPUTER SCIENCE AND",
    "DA": "B TECH IN MATHAMATICS AND COMPUTING",
    "DB": "B TECH IN MECHANICAL ENGINEERING",
    "DD": "B TECH IN MECHATRONICS ENGINEERING",
    "DE": "B TECH IN PETROLEUM ENGINEERING",
    "DF": "B TECH IN ROBOTICS AND AUTOMATION",
    "DH": "B Tech in ROBOTICS AND ARTIFICIAL",
    "DI": "B TECH IN ROBOTIC ENGINEERING",
    "DJ": "B TECH IN ROBOTICS",
    "DK": "B TECH IN COMPUTER SCIENCE AND SYSTEM",
    "DL": "B TECH IN COMPUTER SCIENCE",
    "DN": "B.Tech in VLSI",
    "MD": "Medical Electronics"
}

# Reverse mapping: FULL NAME ➝ CODE
reverse_mapping = {v: k for k, v in branch_mapping.items()}

# ----------------- STEP 1: LOAD AND FLATTEN MULTI-SHEET EXCEL -----------------
file_path = "D:\Projects\College_match\clean_data\R3_2024.xlsx"
all_sheets = pd.read_excel(file_path, sheet_name=None, header=None)

flattened_data = []

for sheet_name, df in all_sheets.items():
    current_college_code = ""
    current_college_name = ""
    categories = []
    reading_table = False

    for row_idx in range(df.shape[0]):
        row = df.iloc[row_idx]
        first_cell = str(row[0]).strip() if pd.notna(row[0]) else ""

        # Detect college header like "A123 COLLEGE NAME"
        if re.match(r"^[A-Z]\d{3}\s", first_cell):
            parts = first_cell.split()
            current_college_code = parts[0]
            current_college_name = " ".join(parts[1:])
            reading_table = False
            continue

        # Detect categories row
        if (first_cell == "" or pd.isna(row[0])) and row[1:].notna().sum() > 0:
            categories = [str(cell).strip() for cell in row[1:] if pd.notna(cell)]
            reading_table = True
            continue

        # Reading branch + cutoff rows
        if reading_table and pd.notna(row[0]):
            branch = str(row[0]).strip()
            for col_idx, category in enumerate(categories):
                if col_idx + 1 >= len(row):
                    continue
                value = row[col_idx + 1]
                cutoff = "--" if pd.isna(value) or str(value).strip() == "" else str(value).strip()

                flattened_data.append({
                    "College Code": current_college_code,
                    "College Name": current_college_name,
                    "Branch Name": branch,
                    "Category": category,
                    "Cutoff": cutoff
                })

# ----------------- STEP 2: CREATE BRANCH CODE COLUMN -----------------
final_df = pd.DataFrame(flattened_data)

# Try mapping branch name ➝ branch code
final_df['Branch Code'] = final_df['Branch Name'].map(reverse_mapping)

# ----------------- STEP 3: SAVE CLEAN FILE -----------------
final_df.to_excel("cleaned_2024_R3.xlsx", index=False)

print("✅ Done: Flattened, cleaned, and branch codes assigned. Saved to clean_2024_last_round.xlsx")
