import os
import json
import pandas as pd

def extract_data_from_json_folder(folder_path, output_excel='output.xlsx'):
    data_list = []

    for filename in os.listdir(folder_path):
        if filename.endswith('.json'):
            file_path = os.path.join(folder_path, filename)
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = json.load(f)

                    if isinstance(content, list):
                        for item in content:
                            data_list.append({
                                'Business Name': item.get('business_name', ''),
                                'Website URL': item.get('website_url', ''),
                                'Phone Number': item.get('phone_number', ''),
                                'Maps Link': item.get('maps_link', ''),
                                'address': item.get('address', '')
                            })
                    else:
                        print(f"Skipping {filename}: JSON is not a list")
            except Exception as e:
                print(f"Error reading {filename}: {e}")

    if data_list:
        df = pd.DataFrame(data_list)
        df.to_excel(output_excel, index=False)
        print(f"Data saved to {output_excel}")
    else:
        print("No valid data found.")

# 🔧 Replace this path with your folder containing JSON files
folder_path = "output/html_parsed/chunks"
extract_data_from_json_folder(folder_path)
