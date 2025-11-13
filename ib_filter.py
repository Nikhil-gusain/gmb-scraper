import json
import os

# Function to filter the data
def filter_business_data(input_file, output_file):
    # Check if the input file exists
    if os.path.exists(input_file):
        with open(input_file, 'r') as file:
            businesses = json.load(file)
    else:
        print(f"Input file {input_file} does not exist.")
        return

    # Filter out businesses where banner or logo is null
    filtered_businesses = [
        business for business in businesses if business.get('banner') and business.get('logo')
    ]

    # Ensure the directory exists
    output_dir = os.path.dirname(output_file)
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Save the filtered data into the output file
    with open(output_file, 'w') as outfile:
        json.dump(filtered_businesses, outfile, indent=4)

    print(f"Filtered data saved to {output_file}")

# Usage
input_file = 'output/html_parsed/beautifulsoup_parsed_data.json'  # Path to your input file (example)
output_file = 'IB/filtered.json'  # Path to the output file

filter_business_data(input_file, output_file)
