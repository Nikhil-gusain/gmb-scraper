import json
import os
from colorama import init, Fore, Style

# Initialize colorama
init(autoreset=True)

# === Function to safely write JSON to a file ===
def write_json_file(filepath, data):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# === Function to remove exact duplicates from a list of dicts ===
def remove_duplicates(data_list):
    seen = set()
    unique_data = []
    for item in data_list:
        # Convert the item to a JSON string, this ensures nested structures are serialized
        item_str = json.dumps(item, sort_keys=True)
        if item_str not in seen:
            seen.add(item_str)
            unique_data.append(item)
    return unique_data

# === List of social media domains to consider as "no website" ===
SOCIAL_MEDIA_DOMAINS = [
    'facebook.com',
    'instagram.com',
    'twitter.com',
    'linkedin.com',
    'youtube.com',
    'tiktok.com',
    'pinterest.com',
    'snapchat.com',
    'reddit.com',
    'tumblr.com',
    'vimeo.com',
    'flickr.com'
]

def is_social_media_url(url):
    if not url or url.lower() in ['', 'null', None]:
        return False
    url = url.lower()
    return any(domain in url for domain in SOCIAL_MEDIA_DOMAINS)

# === INPUT FILE ===
input_file = 'output/html_parsed/beautifulsoup_parsed_data.json'

# === OUTPUT FILES ===
output_cleaned = 'output/html_parsed/beautifulsoup_parsed_data.json'
output_no_website = 'output/filter/no_website.json'
output_no_phone = 'output/filter/no_phone.json'
output_no_website_and_phone = 'output/filter/no_website_and_phone.json'
output_no_social_links = 'output/filter/no_social_links.json'

# === READ INPUT DATA ===
with open(input_file, 'r', encoding='utf-8') as f:
    data = json.load(f)

# === REMOVE DUPLICATES ===
original_count = len(data)
data = remove_duplicates(data)
deduplicated_count = len(data)
duplicates_removed = original_count - deduplicated_count

print(Fore.YELLOW + f"🔄 Removed {duplicates_removed} duplicate entries. {deduplicated_count} unique entries remain.\n")

# === FILTERING ===
no_website = []
no_phone = []
no_website_and_phone = []
no_social_links = []
cleaned_data = []

for obj in data:
    website_url = obj.get('website_url')
    # Treat social media URLs as no website
    has_website = website_url and not is_social_media_url(website_url)
    
    has_phone = obj.get('phone_number') not in [None, "", "null"]
    has_social_links = bool(obj.get('social_links', []))  # Check if social_links is empty or None

    if not has_website and not has_phone:
        no_website_and_phone.append(obj)
    elif not has_website:
        no_website.append(obj)
    elif not has_phone:
        no_phone.append(obj)
    elif not has_social_links:
        no_social_links.append(obj)
    else:
        cleaned_data.append(obj)

# === WRITE TO FILES ===
write_json_file(output_cleaned, cleaned_data)
write_json_file(output_no_website, no_website)
write_json_file(output_no_phone, no_phone)
write_json_file(output_no_website_and_phone, no_website_and_phone)
write_json_file(output_no_social_links, no_social_links)

# === SUMMARY REPORT ===
print(Fore.GREEN + "✅ Data filtering complete.\n")
print(Fore.CYAN + f"📁 {output_cleaned} — {len(cleaned_data)} entries with website, phone number, and social links")
print(Fore.MAGENTA + f"📁 {output_no_website} — {len(no_website)} entries missing website (including social media URLs)")
print(Fore.BLUE + f"📁 {output_no_phone} — {len(no_phone)} entries missing phone number")
print(Fore.RED + f"📁 {output_no_website_and_phone} — {len(no_website_and_phone)} entries missing both website and phone number")
print(Fore.YELLOW + f"📁 {output_no_social_links} — {len(no_social_links)} entries missing social links")
