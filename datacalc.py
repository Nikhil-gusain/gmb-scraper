import json

# Function to read the JSON file and count the number of objects
def count_objects_in_json(file_path):
    try:
        # Open and load the JSON data
        with open(file_path, 'r') as file:
            data = json.load(file)

        # Check if the data is a list (array of objects)
        if isinstance(data, list):
            return len(data)  # Return the number of objects in the array
        else:
            print("The JSON data is not an array of objects.")
            return 0

    except FileNotFoundError:
        print(f"Error: The file '{file_path}' was not found.")
        return 0
    except json.JSONDecodeError:
        print("Error: The file contains invalid JSON.")
        return 0

# Example usage:
file_path = 'output/html_parsed/beautifulsoup_parsed_data.json'  # Change this to your JSON file's path
num_objects = count_objects_in_json(file_path)

if num_objects >= 0:
    print(f"The number of objects in the JSON file is: {num_objects}")
