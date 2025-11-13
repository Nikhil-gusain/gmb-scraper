import json

def keep_unique_strings(input_file, output_file):
    """
    Reads a JSON file containing a list of strings, keeps only unique strings,
    and writes them to another file as a JSON array.
    """
    # Step 1: Read the input file
    with open(input_file, 'r', encoding='utf-8') as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            print("Error: Input file is not a valid JSON array.")
            return

    # Ensure it's a list of strings
    if not isinstance(data, list):
        print("Error: JSON data is not a list.")
        return

    # Step 2: Keep only unique strings (preserving order)
    seen = set()
    unique_strings = []
    for s in data:
        if s not in seen:
            seen.add(s)
            unique_strings.append(s)

    # Step 3: Save to output file
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(unique_strings, f, ensure_ascii=False, indent=2)

    print(f"Saved {len(unique_strings)} unique strings to {output_file}")

# Example usage:
inputFile = "output/maps_data.json"
outputFile ="output/maps_data_unique.json"
keep_unique_strings(inputFile, outputFile)
