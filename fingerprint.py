import csv
import os

input_path = os.path.join("data", "orders_raw.csv")
output_dir = "outputs"
fingerprint_path = os.path.join(output_dir, "fingerprint.txt")
readme_path = "README.md"

os.makedirs(output_dir, exist_ok=True)

row_count = 0
sum_items = 0
sum_store_id = 0

with open(input_path, mode="r", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        row_count += 1
        sum_items += int(row["items"])
        sum_store_id += int(row["store_id"])

lines = [
    f"orders_raw.csv rows = {row_count}",
    f"sum of items = {sum_items}",
    f"sum of store_id = {sum_store_id}",
]
fingerprint_text = "\n".join(lines) + "\n"

# Print to terminal
print(fingerprint_text, end="")

# Write to outputs/fingerprint.txt
with open(fingerprint_path, mode="w", encoding="utf-8") as out_f:
    out_f.write(fingerprint_text)

# Write/update in README.md
section_header = "## Data Fingerprint"
readme_block = f"{section_header}\n\n```text\n{fingerprint_text}```\n"

if os.path.exists(readme_path):
    with open(readme_path, mode="r", encoding="utf-8") as r_f:
        content = r_f.read()
    if section_header in content:
        prefix = content.split(section_header)[0]
        updated_content = prefix.rstrip() + "\n\n" + readme_block
    else:
        updated_content = content.rstrip() + "\n\n" + readme_block
else:
    updated_content = f"# Capstone Project\n\n{readme_block}"

with open(readme_path, mode="w", encoding="utf-8") as r_f:
    r_f.write(updated_content)