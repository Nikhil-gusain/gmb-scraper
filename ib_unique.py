import json
import os

def load_json(file_path):
    if not os.path.exists(file_path):
        print(f"⚠️ File not found: {file_path}")
        return []
    with open(file_path, 'r') as f:
        return json.load(f)

def save_json(data, file_path):
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=4)

def normalize(s):
    return s.strip().lower() if isinstance(s, str) else ''

def build_business_key(business):
    name = normalize(business.get('business_name'))
    phone = normalize(business.get('phone_number'))
    return f"{name}|{phone}"

def get_unique_businesses(file1_data, file2_data):
    # Build a set of keys from file2
    file2_keys = set(build_business_key(b) for b in file2_data)

    total = len(file1_data)
    unique_businesses = []
    duplicates = 0

    for b in file1_data:
        key = build_business_key(b)
        if key in file2_keys:
            duplicates += 1
        else:
            unique_businesses.append(b)

    return unique_businesses, total, duplicates

def main():
    file1_path = 'output/html_parsed/beautifulsoup_parsed_data.json'
    file2_path = 'output/html_parsed/last.json'

    # Load data
    file1_data = load_json(file1_path)
    file2_data = load_json(file2_path)

    # Filter unique
    unique_entries, total, duplicates = get_unique_businesses(file1_data, file2_data)

    # Save updated file1
    save_json(unique_entries, file1_path)

    # Status report
    print("\n📊 Status Report:")
    print(f"➡️  Total businesses in {file1_path}: {total}")
    print(f"🔁 Duplicates found (matched in {file2_path}): {duplicates}")
    print(f"✅ Unique businesses saved: {len(unique_entries)}")
    print(f"📁 Updated file: {file1_path}")

if __name__ == "__main__":
    main()
