import asyncio
import json
from bs4 import BeautifulSoup
import aiohttp
import os
from pathlib import Path
from colorama import Fore, init
import urllib
# Initialize colorama
init(autoreset=True)

# File paths
INPUT_PATH = Path("output/maps_data_unique.json")
OUTPUT_DIR = Path("output/html_parsed")
OUTPUT_PATH = OUTPUT_DIR / "beautifulsoup_parsed_data.json"

async def parse_listing_html(html):
    """
    Parse individual listing HTML and extract structured data.
    """
    soup = BeautifulSoup(html, "lxml")

    # Safe navigation to deeply nested business name
    try:
        name_div = soup.select_one(
            '.bfdHYd.Ppzolf.OFBs3e .lI9IFe .y7PRA .Lui3Od.T7Wufd .Z8fK3b .UaQhfb.fontBodyMedium .NrDZNb .qBF1Pd.fontHeadlineSmall'
        )
        business_name = name_div.get_text(strip=True) if name_div else None
    except Exception:
        business_name = None

    # Category (first span inside .W4Efsd span span)
    try:
        category = soup.select(".W4Efsd span span")[0].get_text(strip=True)
    except Exception:
        category = None

    # Address (3rd span inside .W4Efsd)
    try:
        address = soup.select(".W4Efsd .W4Efsd span")[2].get_text(strip=True)
    except Exception:
        address = None

    # Status (green-colored text)
    try:
        status = soup.select_one('span[style*="rgba(25,134,57,1.00)"]').get_text(strip=True)
    except Exception:
        status = None

    # Close Time (based on font weight)
    try:
        close_time = soup.select_one('span[style*="font-weight: 400"]').get_text(strip=True)
    except Exception:
        close_time = None

    # Phone Number
    try:
        phone_number = soup.select_one("span.UsdlK").get_text(strip=True)
    except Exception:
        phone_number = None

    # Website
    website_url = None
    label_tags = soup.select(".etWJQ")
    for tag in label_tags:
        label = tag.select_one(".R8c4Qb.fontLabelMedium")
        if label and label.get_text(strip=True).lower() == "website":
            link_tag = tag.select_one("a[href]")

            if link_tag:
                raw_url = link_tag["href"]
                website_url = raw_url
                # print(f"{Fore.CYAN}[i] Raw URL: {raw_url}")
                break
    # Google Maps link and name from outer card anchor
    try:
        card_link = soup.select_one("a.hfpxzc")
        maps_link = card_link["href"]
        name_from_aria = card_link["aria-label"]
    except Exception:
        maps_link = None
        name_from_aria = None

    return {
        "business_name": business_name or name_from_aria,
        "category": category,
        "address": address,
        "status": status,
        "close_time": close_time,
        "phone_number": phone_number,
        "website_url": website_url,
        "maps_link": maps_link,
    }

async def parse_all_listings(listings):
    """
    Parse all listings concurrently using asyncio.gather.
    """
    # Use asyncio.gather to parallelize the parsing
    parsed_data = await asyncio.gather(*[parse_listing_html(html) for html in listings])
    return parsed_data

async def main():
    print(f"{Fore.BLUE}🔍 Parsing Google Maps listings...")

    if not INPUT_PATH.exists():
        print(f"{Fore.RED}[!] Input file {INPUT_PATH} not found.")
        return

    # Load raw HTML data from the input JSON file
    with open(INPUT_PATH, "r", encoding="utf-8") as f:
        html_listings = json.load(f)

    print(f"{Fore.YELLOW}[*] Loaded {len(html_listings)} listings. Parsing asynchronously...")

    # Parse all listings concurrently
    parsed_data = await parse_all_listings(html_listings)

    # Ensure the output folder exists
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Save parsed results to the output file
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(parsed_data, f, ensure_ascii=False, indent=2)

    print(f"{Fore.GREEN}[✓] Parsed data saved to {Fore.CYAN}{OUTPUT_PATH}")

if __name__ == "__main__":
    asyncio.run(main())
