import asyncio
import json
import os
from pathlib import Path
from colorama import Fore, Style, init
from playwright.async_api import async_playwright

# ✅ Initialize colorama
init(autoreset=True)

# ✅ List of NCR locations to scrape
NCR_LOCATIONS = [
"Andheri",
"Aram Nagar",
"Amboli",
"Chakala",
"D.N. Nagar",
"Four Bungalows",
"JB Nagar",
"Kajuwadi",
"Lokhandwala Complex",
"Marol",
"Mogra Village",
"Model Town",
"Poonam Nagar",
"Saki Naka",
"Seven Bungalows",
"Versova",
"SEEPZ",
"Sahar",
"Bandra",
"Bandra Kurla Complex",
"Bandstand Promenade",
"Gandhi Nagar",
"M I G Colony",
"Kherwadi",
"Bharat Nagar",
"Land's End",
"Pali Hill",
"Old Town",
"Bandra reclamation",
"Chapel Avenue",
"KC Marg",
"Carter road",
"Kala Nagar",
"Naupada",
"Nirmal Nagar",
"WEH Western Express Highway",
"Valmiki Nagar",
"Sadguru Colony",
"Bharam Nagar",
"Subhash Nagar",
"Sanjay Nagar",
"Sant Dnyaneshwar Nagar",
"Bairam Naupada",
"Patkar Blocks",
"Vaidya Nagar",
"Santosh Nagar",
"Saint Martin road",
"Saint Andrew road",
"Bandra Fort",
"Saint Paul road",
"Guru Nanak road",
"Mount Mary road",
"Saint Josephs road",
"Rizvi Complex",
"Ranwar",
"D'Monte Park road",
"Perry Cross road",
"Tata Blocks",
"Indiraji Nagar",
"Somnath lane",
"Bandra Terminus",
"28th road",
"1st road",
"9th road",
"Saint Cyril road",
"SG Joshi Marg",
"B Block BKC",
"National Library road",
"Bandra Worli Sea Link",
"Manuel Gonsalves road",
"Pandurang Ashram Marg",
"Chimbai road",
"Hill road",
"Pereira road",
"BJ road",
"DR. Ambedkar road",
"St. Sebastian road",
"Mount Carmel road",
"Vastu",
"Galaxy Apartment",
"Pali Mala road",
"Borivali",
"I.C. Colony",
"L.I.C. Colony aka Jeevan Bhima Nagar",
"Eksar Colony",
"Shimpoli",
"Gorai",
"Kora Kendra",
"Vazira Naka",
"Babhai",
"Chikuwadi",
"Yogi Nagar",
"Devipada",
"Magathane",
"Nancy Colony",
"Sukurwadi",
"Dahisar",
"NL Complex",
"Mandapeshwar Caves",
"Northern heights",
"Shakti Nagar",
"Anand Nagar",
"Ketkipada",
"Anand Park",
"Krishna Colony",
"Rawalpada",
"Ashok Van",
"Balaji Colony",
"Ekta Colony",
"Maratha Nagar",
"Konkani pada",
"CS Complex",
"Avdhut Nagar",
"Narendra Complex",
"Shanti Nagar",
"Yadav Nagar",
"Gavde Nagar",
"Ganpat Patil Marg",
"Navagaon",
"Mhatre Wadi Tadwe Wadi",
"Goregaon",
"Best Nagar",
"Jawahar Nagar",
"Aarey Milk Colony",
"Motilal Nagar",
"Bangur Nagar",
"Gokuldham",
"Jayprakash Nagar",
"Pandurang Wadi",
"Nesco Colony",
"Oshiwara",
"Jogeshwari",
"Amrut Nagar",
"Kevni Pada",
"Behram Baug",
"Malcolm Bau",
"Patliputra Nagar",
"Vahatuk Nagar",
"Vaishali Nagar",
"Sainik Nagar",
"Patilwadi",
"Dnyaneshwar Marg",
"Shastri Nagar",
"Azad Nagar",
"Khan Estate",
"Pratiksha Nagar",
"BR Nagar",
"Momin Nagar",
"Prabhat Nagar",
"Kadam Nagar",
"Ambivali",
"Mahatma Jyotiba Phule Nagar",
"Patel Estate",
"Prathmesh Complex",
"Somani Gram",
"Gautam Nagar",
"Adarsh Nagar",
"Balasaheb Thackeray Flyover",
"JVLR",
"Gupha Tekdi",
"Poonam Nagar",
"Squatters Colony",
"Samarth Nagar",
"Seetawadi",
"Janata Colony",
"Kranti Nagar",
"Rup Nagar",
"Majas Wadi",
"Morga Pada",
"Natwar Nagar",
"Samarth Nagar",
"Namesingh Chawl",
"Oberoi Splendor",
"Anand Nagar",
"Shankar Wadi",
"Pratap Nagar",
"Sunder Nagar",
"Jivali Pada",
"Khar",
"Pali Naka",
"Khar Danda",
"21st road",
"18th road",
"16th road",
"14th road",
"Ambedkar road",
"Malad",
"Dindoshi",
"Sunder Nagar",
"Pathanwadi",
"Rani Sati Marg",
"Malvani",
"Orlem",
"Ambujwadi",
"Evershine Nagar",
"Liliya Nagar",
"Jankalyan Nagar",
"Santacruz",
"Kalina",
"Vakola",
"Prabhat colony",
"Anand Nagar",
"Agripada",
"New Agripada",
"Chaitanya Nagar",
"Davri Nagar",
"Shivaji Nagar",
"Vakola Pipeline",
"Yashwant Nagar",
"Khira Nagar",
"Juhu Koliwada",
"P L Lokhande Marg",
"Thakkar Bappa Colony",
"Suman Nagar",
"Postal Colony",
"shell Colony",
"Sahakar Nagar",
"Tilak Nagar",
"New tilak Nagar",
"Mahul",
"Vashinaka",
"Mahul Village",
"Panjarpol",
"Siddharth Colony",
"Ramakrishna Chemburkar Marg",
"Bhakti Park",
"RCF",
"Mysore Colony",
"Collector Colony",
"Anushakti Nagar",
"Vishnu Nagar",
"HP nagar",
"BPCL",
"Deonar",
"Mankhurd",
"Mandala",
"Govandi",
"Baiganwadi",
"Deonar",
"Shivaji Nagar",
"Gautam Nagar",
"Lallubhai Compound",
"Wadala",
"Sangam Nagar",
"BPT Colony",
"Sahakar Nagar",
"Madhav Nagar",
"Kidwai Nagar",
"GTB Nagar",
"Chunabhatti",
"Trombay",
"Trombay Koliwada",
"Cheetah Camp",
"South Mumbai",
"Agripada",
"Chinchpokli",
"Chor Bazaar",
"Churchgate",
"Cuffe Parade",
"Dava Bazaar",
"Grant road",
"Kemps Corner",
"Lower Parel",
"Mahalaxmi",
"Mahim",
"Masjid Bunder",
"Marine Drive, Mumbai",
"Marine Lines",
"Mumbai Central",
"Nagpada",
"Nariman Point",
"Prabhadevi",
"Worli",
"Antop Hill",
"C.G.S. colony",
"Bhuleshwar",
"Zaveri Baazar",
"Bhendi Bazaar",
"Byculla",
"Dagdi Chawl",
"Ghodapdeo",
"Colaba",
"Navy Nagar",
"Cumbala Hill",
"Breach Candy",
"Dadar",
"Hindu colony",
"Shivaji park Residential Zone",
"Parsi Colony",
"Naigaon",
"Fort",
"Ballard Estate",
"Dhobitalao",
"Kala Ghoda",
"Girgaon",
"Charni road",
"Khotachiwadi",
"Kalbadevi",
"Abdul Rehman Street",
"Agiary Lane",
"Anant Wadi",
"Arthur roadjunction",
"Badam Wadi",
"Balaji Mandir",
"Bhuleshwar road",
"Cavel",
"Cavel Cross Lane",
"Champa Wadi",
"Chandanwadi road",
"Chira Bazaar",
"Clive road",
"Cotton Exchange",
"Dadasaheb Parulekar Marg",
"Dadiseth Agiary Lane",
"Dhanji Street",
"Dhirubhai Parekh Marg",
"Dr. Atmaram Merchant road",
"Dr. M.B. Velkar Street",
"Dr. Viegas Street",
"Fanas Wadi",
"Fofal Wadi",
"Gaiwadi Lane",
"Gaushala",
"Gulal Wadi",
"Haines road",
"Hollvard road",
"Jagannath Shankarseth (JSS) road",
"Kalbadevi road",
"Kavi Nirav Lane",
"Kazi Syed Street",
"Khodad Circle",
"Kika Street",
"Kolbhat Lane",
"Lohar Chawl",
"M.J. Market",
"Malharrao Wadi",
"Mangaladevi Marg",
"Mirza Street",
"Nagdevi Cross Street",
"Narayan Dhuru Street",
"Old Satta Gully",
"Panjrapole Lane",
"Pophalwadi",
"Premkumar Sharma road",
"Ram Wadi",
"Shaikh Memon Street",
"ShrikantPalekar Marg",
"Sitaram Poddar Marg",
"Swadeshi Market",
"Tambakata",
"Tatya Gharpure Marg",
"Thakurdwar road",
"Vithal Wadi",
"Vithoba Lane",
"Kamathipura",
"Malabar Hill",
"Walkeshwar",
"Matunga",
"Parel",
"Cotton Green",
"Lalbaug",
"Chunabhatti",
"Tardeo",
"Carmichael road",
"Gowalia Tank",
"Altamount road",
"Nana Chowk",
"Umarkhadi",
"Dongri",
"Other",
"Dharavi",
"Koliwada",
"Koombarwara"
]
# ✅ Output setup
OUTPUT_DIR = "output"
OUTPUT_FILE = "maps_data.json"
OUTPUT_PATH = Path(OUTPUT_DIR) / OUTPUT_FILE

# ✅ Google Maps Selectors
CONTAINER_SELECTOR = '[role="feed"]'  # scroll container
ITEM_SELECTOR = "div.Nv2PK.tH5CWc.THOPZb"  # each business card

# ========== FUNCTIONS (same as your original) ==========

async def auto_scroll_until_end(page, delay=1, max_no_change_rounds=3):
    container = await page.wait_for_selector(CONTAINER_SELECTOR)
    seen_ids = set()
    no_change_rounds = 0
    last_scroll_height = 0

    while no_change_rounds < max_no_change_rounds:
        await container.evaluate("(el) => el.scrollTo(0, el.scrollHeight)")
        await asyncio.sleep(delay + no_change_rounds)
        current_scroll_height = await container.evaluate("(el) => el.scrollHeight")
        item_divs = await container.query_selector_all(ITEM_SELECTOR)
        current_ids = set()

        for div in item_divs:
            identifier = await div.get_attribute("data-result-id")
            if not identifier:
                identifier = await div.inner_text()
            current_ids.add(identifier)

        new_ids = current_ids - seen_ids
        new_height_loaded = current_scroll_height != last_scroll_height

        if not new_ids and not new_height_loaded:
            no_change_rounds += 1
        else:
            seen_ids.update(current_ids)
            no_change_rounds = 0

        last_scroll_height = current_scroll_height

async def extract_html_from_divs(page):
    container = await page.query_selector(CONTAINER_SELECTOR)
    item_divs = await container.query_selector_all(ITEM_SELECTOR)
    html_list = await asyncio.gather(*[div.inner_html() for div in item_divs])
    return html_list

def load_existing_data(path):
    if path.exists():
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_to_json(data, path):
    os.makedirs(path.parent, exist_ok=True)
    existing_data = load_existing_data(path)
    combined_data = existing_data + data
    unique_data = list(set(combined_data))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(unique_data, f, ensure_ascii=False, indent=2)
    print(f"{Fore.GREEN}[✓] Saved {len(unique_data)} total listings → {path}")

async def run_scraper_for_location(context, location):
    print(f"{Fore.BLUE}🌐 Scraping: {location}")
    page = await context.new_page()
    url = f"https://www.google.com/maps/search/interior+designers+in+{location}/"
    await page.goto(url, timeout=60000)
    await page.wait_for_selector(CONTAINER_SELECTOR, timeout=60000)
    await auto_scroll_until_end(page)
    html_data = await extract_html_from_divs(page)
    save_to_json(html_data, OUTPUT_PATH)
    await page.close()
    print(f"{Fore.GREEN}[✓] Done → {location}")

# ========== CONCURRENT EXECUTION ==========

async def run_scraper_concurrent(concurrency_limit=6):
    print(f"{Fore.BLUE}🚀 Starting concurrent scraper for multiple locations...\n")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()

        sem = asyncio.Semaphore(concurrency_limit)

        async def sem_task(location):
            async with sem:
                try:
                    await run_scraper_for_location(context, location)
                except Exception as e:
                    print(f"{Fore.RED}[!] Error scraping {location}: {e}")

        # Run all locations concurrently with limit
        await asyncio.gather(*(sem_task(loc) for loc in NCR_LOCATIONS))

        await browser.close()

    print(f"{Fore.MAGENTA}🎉 All done! Results saved to {OUTPUT_PATH}")

# ========== ENTRY POINT ==========

if __name__ == "__main__":
    asyncio.run(run_scraper_concurrent(concurrency_limit=7))

# # ✅ Scroll until listings stop changing
# async def auto_scroll_until_end(page, delay=0.5, max_no_change_rounds=4):
#     print(f"{Fore.YELLOW}[*] Auto-scrolling to the absolute bottom of feed...")

#     container = await page.wait_for_selector('[role="feed"]')
#     seen_ids = set()
#     no_change_rounds = 0
#     last_scroll_height = 0

#     while no_change_rounds < max_no_change_rounds:
#         # Scroll to bottom
#         await container.evaluate("(el) => el.scrollTo(0, el.scrollHeight)")
#         await asyncio.sleep(delay+no_change_rounds)

#         # Check current scroll height
#         current_scroll_height = await container.evaluate("(el) => el.scrollHeight")

#         # Get current business divs
#         item_divs = await container.query_selector_all("div.Nv2PK.tH5CWc.THOPZb")
#         current_ids = set()

#         for div in item_divs:
#             identifier = await div.get_attribute("data-result-id")
#             if not identifier:
#                 identifier = await div.inner_text()
#             current_ids.add(identifier)

#         new_ids = current_ids - seen_ids
#         new_height_loaded = current_scroll_height != last_scroll_height

#         if not new_ids and not new_height_loaded:
#             no_change_rounds += 1
#             print(f"{Fore.CYAN}[i] No new items or scroll height change. {no_change_rounds}/{max_no_change_rounds}")
#         else:
#             print(f"{Fore.GREEN}[+] Scroll #{no_change_rounds + 1}: {len(new_ids)} new listings. Scroll height: {current_scroll_height}")
#             seen_ids.update(current_ids)
#             no_change_rounds = 0

#         last_scroll_height = current_scroll_height

#     print(f"{Fore.GREEN}[✓] Finished scrolling. Total listings collected: {len(seen_ids)}")

# # ✅ Extract inner HTML from each listing
# async def extract_html_from_divs(page):
#     print(f"{Fore.YELLOW}[*] Extracting listing HTML...")

#     container = await page.query_selector(CONTAINER_SELECTOR)
#     item_divs = await container.query_selector_all(ITEM_SELECTOR)

#     print(f"{Fore.CYAN}[i] Found {len(item_divs)} listing divs.")

#     html_list = await asyncio.gather(*[div.inner_html() for div in item_divs])

#     print(f"{Fore.GREEN}[✓] Extracted all HTML.")
#     return html_list

# # ✅ Load previously saved HTML
# def load_existing_data(path):
#     if path.exists():
#         with open(path, 'r', encoding='utf-8') as f:
#             return json.load(f)
#     return []

# # ✅ Save new HTML while avoiding duplicates
# def save_to_json(data, path):
#     os.makedirs(path.parent, exist_ok=True)
#     existing_data = load_existing_data(path)

#     combined_data = existing_data + data
#     unique_data = list(set(combined_data))  # Remove duplicates

#     with open(path, "w", encoding="utf-8") as f:
#         json.dump(unique_data, f, ensure_ascii=False, indent=2)

#     print(f"{Fore.GREEN}[✓] Data appended and saved to {Fore.CYAN}{path}")

# # ✅ Run scraper for one location
# async def run_scraper_for_location(context, location):
#     print(f"\n{Fore.BLUE}🌐 Scraping for location: {location}")

#     page = await context.new_page()
#     url = f"https://www.google.com/maps/search/interior+designers+in+{location}/"
#     await page.goto(url, timeout=60000)

#     await page.wait_for_selector(CONTAINER_SELECTOR, timeout=60000)
#     await auto_scroll_until_end(page)
#     html_data = await extract_html_from_divs(page)
#     save_to_json(html_data, OUTPUT_PATH)

#     await page.close()

# # ✅ Main scraper loop
# async def run_scraper():
#     print(f"{Fore.BLUE}🚀 Starting Google Maps Scraper for multiple NCR locations...\n")

#     async with async_playwright() as p:
#         browser = await p.chromium.launch(headless=True)
#         context = await browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)")

#         for location in NCR_LOCATIONS:
#             try:
#                 await run_scraper_for_location(context, location)
#             except Exception as e:
#                 print(f"{Fore.RED}[!] Error scraping {location}: {e}")

#         await browser.close()

#     print(f"\n{Fore.MAGENTA}🎉 All done! Combined results stored in: {OUTPUT_PATH}")

# # ✅ Entry point
# if __name__ == "__main__":
#     asyncio.run(run_scraper())
