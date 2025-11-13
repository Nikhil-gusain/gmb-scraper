import json
from datetime import datetime
import uuid

def parse_address(address):
    # print(address)
    """
    Parses the address string and returns a tuple of city, state, and pincode.
    Assumes the format is similar to:
    "No 60, Main Market, Mohit Complex, Shop no. 02, Metro Piller, Sikanderpur, Gurugram, Haryana 122002"
    """
    # Split address by commas and strip leading/trailing spaces
    address_parts = [part.strip() for part in address.split(',')]
    # print(address_parts)
    try:
        state_pincode = address_parts[-1].split()
        state = ' '.join(state_pincode[:-1])  # All parts except the last one are the state
        pincode = state_pincode[-1]  # The last part is the pincode

        # Extract the city from the second last part of the address
        city = address_parts[-2]

        # Ensure the pincode is a valid number (6 digits)
        if not pincode.isdigit() or len(pincode) != 6:
            pincode = '000000'  # Default if pincode is invalid

        return city, state, pincode
    except Exception as e:
        print(f"Error parsing address: {e}")
        return "","",""

# Function to transform and write business data
def transform_business_data(input_file, output_file):
    # Read the data from the input JSON file
    with open(input_file, 'r') as file:
        businesses = json.load(file)

    # List to hold the output
    data_to_load = []

    # Starting integer PK
    start_pk = 25

    for index, business in enumerate(businesses):
        current_pk = start_pk + index  # Linear increasing integer

        business_name = business['business_name']
        category = "Interior"
        phone_number = business['phone_number']
        maps_link = business['maps_link']
        social_links = business['social_links']
        banner_url = business['banner']
        logo_url = business['logo']
        website_url = business['website_url']
        address = business.get('address', '')
        status = business.get('status', '')
        close_time = business.get('close_time', 'Closes soon')
        city, state, pincode = parse_address(address)

        now_iso = datetime.now().isoformat()

        # CustomUser
        user_profile = {
            "model": "app_ib.customuser",
            "pk": current_pk,
            "fields": {
                "username": business_name,
                "password": "interior@123",  # Plain text for placeholder; hash in production
                "is_superuser": False,
                "is_active": True,
                "is_staff": False,
                "is_delete": False,
                "timestamp": now_iso,
                "last_login": now_iso,
                "my_id": "",
                "unique_id": str(uuid.uuid4()),  # Optional or could generate random if needed
                "groups": [],
                "user_permissions": []
            }
        }

        # UserProfile
        user_profile_data = {
            "model": "app_ib.userprofile",
            "pk": current_pk,
            "fields": {
                "user": current_pk,
                "name": business_name,
                "phone": phone_number,
                "email": "",
                "profile_image": "",
                "profile_image_url": logo_url,
                "timestamp": now_iso,
                "updated_at": now_iso
            }
        }

        # Business
        business_entry = {
            "model": "app_ib.business",
            "pk": current_pk,
            "fields": {
                "user": current_pk,
                "business_name": business_name,
                "whatsapp": phone_number,
                "cover_image_url": banner_url,
                "gst": "",
                "since": "2000",
                "segment": "Interior Design",
                "catigory": category,
                "businessBadge": 1,
                "bio": "",
                "timestamp": now_iso,
                "updated_at": now_iso
            }
        }

        # BusinessProfile
        business_profile = {
            "model": "app_ib.businessprofile",
            "pk": current_pk,
            "fields": {
                "business": current_pk,
                "primary_image": "",
                "secondary_images": "",
                "primary_image_url": logo_url,
                "secondary_images_url": "",
                "about": "About the business.",
                "youtube_link": ""
            }
        }

        # Location
        business_location = {
            "model": "app_ib.location",
            "pk": current_pk,
            "fields": {
                "user": None,
                "business": current_pk,
                "pin_code": pincode,
                "city": city,
                "state": state,
                "country": "India",
                "location_link": maps_link,
                "timestamp": now_iso,
                "updated_at": now_iso
            }
        }

        # Append all models for this business
        data_to_load.extend([
            user_profile,
            user_profile_data,
            business_entry,
            business_profile,
            business_location
        ])

    # Save to output file (overwrite)
    with open(output_file, 'w') as outfile:
        json.dump(data_to_load, outfile, indent=4)

    print(f"✅ Data saved to {output_file} with integer PKs starting from {start_pk}")

# Run the transformation
input_file = 'IB/filtered.json'
output_file = 'IB/output.json'

transform_business_data(input_file, output_file)
