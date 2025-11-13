import asyncio
import json
from pathlib import Path
from urllib.parse import urlparse

import aiohttp
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright
from tqdm.asyncio import tqdm
from colorama import Fore, init

# Initialize colorama
init(autoreset=True)

# Constants
INPUT_FILE = Path("output/html_parsed/chunks/beautifulsoup_parsed_data_part_1.json")
CONCURRENT_TABS = 10  # Max concurrent browser tabs
SOCIAL_DOMAINS = [
    "facebook.com", "instagram.com", "linkedin.com", "twitter.com",
    "youtube.com", "pinterest.com", "tiktok.com", "threads.net"
]

def is_social_url(url):
    try:
        netloc = urlparse(url).netloc.replace("www.", "")
        return any(domain in netloc for domain in SOCIAL_DOMAINS)
    except:
        return False

async def extract_social_links_bs(session, website_url):
    try:
        async with session.get(website_url, timeout=10) as response:
            if response.status != 200:
                return []
            html = await response.text()
            soup = BeautifulSoup(html, "lxml")
            links = soup.find_all("a", href=True)
            return list({link["href"] for link in links if is_social_url(link["href"])})
    except Exception as e:
        print(f"{Fore.RED}[BS] Error loading {website_url}: {e}")
        return []

async def extract_social_links_playwright(page, website_url):
    try:
        await page.goto(website_url, timeout=15000)
        await page.wait_for_load_state('networkidle')
        html = await page.content()
        soup = BeautifulSoup(html, "lxml")
        links = soup.find_all("a", href=True)
        return list({link["href"] for link in links if is_social_url(link["href"])})
    except Exception as e:
        print(f"{Fore.RED}[PW] Error loading {website_url}: {e}")
        return []

async def process_listing(session, semaphore, browser, item, index, total):
    website_url = item.get("website_url")

    if not website_url or is_social_url(website_url):
        item["social_links"] = []
        return item

    if not website_url.startswith("http"):
        website_url = "http://" + website_url

    print(f"{Fore.YELLOW}[{index+1}/{total}] Trying BS4 for: {Fore.BLUE}{website_url}")
    bs_links = await extract_social_links_bs(session, website_url)

    if bs_links:
        item["social_links"] = bs_links
        print(f"{Fore.GREEN}    ↪ [BS] Found {len(bs_links)} social links")
        return item

    print(f"{Fore.LIGHTBLACK_EX}    ↪ [BS] No links found, trying Playwright...")

    async with semaphore:
        page = await browser.new_page()
        pw_links = await extract_social_links_playwright(page, website_url)
        await page.close()

        item["social_links"] = pw_links
        if pw_links:
            print(f"{Fore.GREEN}    ↪ [PW] Found {len(pw_links)} social links")
        else:
            print(f"{Fore.RED}    ↪ [PW] No social links found")
        return item

async def main():
    if not INPUT_FILE.exists():
        print(f"{Fore.RED}[!] File not found: {INPUT_FILE}")
        return

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        listings = json.load(f)

    total = len(listings)
    print(f"{Fore.CYAN}[*] Processing {total} listings...")

    semaphore = asyncio.Semaphore(CONCURRENT_TABS)

    async with aiohttp.ClientSession() as session:
        async with async_playwright() as pw:
            user_data_dir = "./playwright-profile"
            context = await pw.chromium.launch_persistent_context(user_data_dir, headless=True)

            tasks = [
                process_listing(session, semaphore, context, item, idx, total)
                for idx, item in enumerate(listings)
            ]

            updated_data = []
            for coro in tqdm(asyncio.as_completed(tasks), total=total, desc=f"{Fore.MAGENTA}Scraping", colour="magenta"):
                result = await coro
                updated_data.append(result)

            await context.close()

    with open(INPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(updated_data, f, ensure_ascii=False, indent=2)

    print(f"{Fore.GREEN}[✓] Done! Social links extracted and saved to {INPUT_FILE}")

if __name__ == "__main__":
    for i in range(1,27):
        asyncio.run(main())
        INPUT_FILE = Path(f"output/html_parsed/chunks/beautifulsoup_parsed_data_part_{i+1}.json")
