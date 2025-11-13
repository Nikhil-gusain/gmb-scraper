import json
from pathlib import Path

# Path to your JSON file
INPUT_FILE = Path("output/html_parsed/beautifulsoup_parsed_data.json")
OUTPUT_FILE = Path("output/html_parsed/beautifulsoup_parsed_data.json")  # or overwrite INPUT_FILE

def remove_duplicates(input_path, output_path):
    # Load data
    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"Loaded {len(data)} total entries.")

    # Use dict to ensure uniqueness by key (business_name + maps_link)
    unique_dict = {}
    for item in data:
        name = item.get("business_name", "").strip().lower()
        link = item.get("maps_link", "").strip().lower()
        unique_key = f"{name}|{link}"
        unique_dict[unique_key] = item  # overwrites duplicates

    # Get the unique list
    unique_data = list(unique_dict.values())

    # Save cleaned data
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(unique_data, f, ensure_ascii=False, indent=2)

    print(f"✅ Saved {len(unique_data)} unique entries to {output_path}")
    print(f"🧹 Removed {len(data) - len(unique_data)} duplicates.")

if __name__ == "__main__":
    remove_duplicates(INPUT_FILE, OUTPUT_FILE)
