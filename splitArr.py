import json
import os

def split_json_array_file(path, output_dir=None, chunk_size=100):
    """
    Reads a JSON file containing an array of objects, splits it into chunks, 
    and saves each chunk as a separate file.

    Args:
        path (str): Path to the input JSON file.
        output_dir (str, optional): Directory to save output files. 
                                    Defaults to the same directory as the input file.
        chunk_size (int): Maximum number of objects per output file. Defaults to 100.
    """
    print(f"🔍 Starting process for file: {path}")

    # Ensure file exists
    if not os.path.exists(path):
        raise FileNotFoundError(f"❌ File not found: {path}")
    print("✅ File exists, proceeding to read JSON...")

    # Read and parse JSON data
    with open(path, 'r', encoding='utf-8') as f:
        try:
            data = json.load(f)
            print("📥 Successfully loaded JSON data.")
        except json.JSONDecodeError as e:
            print(f"❌ Failed to decode JSON: {e}")
            raise

    # Validate JSON content
    if not isinstance(data, list):
        raise ValueError("❌ The JSON file must contain a top-level array.")
    print(f"📊 JSON array contains {len(data)} objects.")

    # Determine output directory
    if output_dir is None:
        output_dir = os.path.dirname(path)

    print(f"📁 Output directory set to: {output_dir}")
    os.makedirs(output_dir, exist_ok=True)
    print("📁 Verified output directory (created if missing).")

    base_name = os.path.splitext(os.path.basename(path))[0]
    total_chunks = (len(data) + chunk_size - 1) // chunk_size
    print(f"🧩 Splitting data into {total_chunks} chunks (max {chunk_size} per file).")

    # Split and save chunks
    for i in range(0, len(data), chunk_size):
        chunk_number = i // chunk_size + 1
        chunk = data[i:i + chunk_size]
        output_path = os.path.join(output_dir, f"{base_name}_part_{chunk_number}.json")

        print(f"💾 Writing chunk {chunk_number}/{total_chunks} ({len(chunk)} items) to {output_path}...")
        with open(output_path, 'w', encoding='utf-8') as out_file:
            json.dump(chunk, out_file, ensure_ascii=False, indent=2)
        print(f"✅ Saved chunk {chunk_number} successfully.")

    print("🎉 All chunks written successfully!")
    print("✅ Done splitting JSON file.")


# Example usage:
path = "output/html_parsed/beautifulsoup_parsed_data.json"
split_json_array_file(path, output_dir="output/html_parsed/chunks")
