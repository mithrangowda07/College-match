import pandas as pd
import re

# Load all sheets
file_path = "2024_last_round.xlsx"  # Replace with your actual Excel file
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

        # Detect college header line
        if re.match(r"^[A-Z]\d{3}\s", first_cell):
            parts = first_cell.split()
            current_college_code = parts[0]
            current_college_name = " ".join(parts[1:])
            reading_table = False  # Reset reading state
            continue

        # Detect category row: first cell is blank or NaN, and next cells are like 'GM', '1G', etc.
        if (first_cell == "" or pd.isna(row[0])) and row[1:].notna().sum() > 0:
            categories = [str(cell).strip() for cell in row[1:] if pd.notna(cell)]
            reading_table = True
            continue

        # If reading branch+cutoff rows
        if reading_table and pd.notna(row[0]):
            branch = str(row[0]).strip()
            for col_idx, category in enumerate(categories):
                if col_idx + 1 >= len(row):  # Prevent out-of-bounds
                    continue
                value = row[col_idx + 1]
                cutoff = "--" if pd.isna(value) or str(value).strip() == "" else str(value).strip()

                flattened_data.append({
                    "College Code": current_college_code,
                    "College Name": current_college_name,
                    "Branch": branch,
                    "Category": category,
                    "Cutoff": cutoff
                })

# Convert to DataFrame
final_df = pd.DataFrame(flattened_data)

# Save the output
final_df.to_excel("clean_2024_last_round.xlsx", index=False)

print("✅ Done: All colleges, branches, categories, and cutoffs extracted successfully.")
