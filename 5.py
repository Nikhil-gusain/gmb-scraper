import json
import asyncio
from playwright.async_api import async_playwright
from colorama import init, Fore

init(autoreset=True)

INPUT_FILE = 'output/html_parsed/beautifulsoup_parsed_data.json'
# INPUT_FILE = 'output/filter/no_phone.json'
MAX_CONCURRENT_TABS = 5

async def scrape_images_from_tab(context, fb_url, business_name, semaphore):
    banner_url = None
    logo_url = None
    async with semaphore:  # limit concurrency
        page = await context.new_page()
        try:
            print(Fore.CYAN + f"Starting scraping for '{business_name}' at {fb_url}")
            await page.goto(fb_url, timeout=60000)
            await page.wait_for_selector('img[data-imgperflogname="profileCoverPhoto"]', timeout=30000)
            await page.wait_for_selector('div.x1rg5ohu.x1n2onr6.x3ajldb.x1ja2u2z svg image', timeout=30000)

            banner_handle = await page.query_selector('img[data-imgperflogname="profileCoverPhoto"]')
            if banner_handle:
                banner_url = await banner_handle.get_attribute('src')

            logo_handle = await page.query_selector('div.x1rg5ohu.x1n2onr6.x3ajldb.x1ja2u2z svg image')
            if logo_handle:
                logo_url = await logo_handle.get_attribute('xlink:href')

            print(Fore.GREEN + f"Finished scraping for '{business_name}'")

        except Exception as e:
            print(Fore.RED + f"Error scraping {fb_url} for '{business_name}': {e}")

        await page.close()
    return business_name, banner_url, logo_url

async def main():
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        businesses = json.load(f)

    semaphore = asyncio.Semaphore(MAX_CONCURRENT_TABS)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()

        tasks = []
        for business in businesses:
            fb_urls = [link for link in business.get('social_links', []) if 'facebook.com' in link]
            if not fb_urls:
                print(Fore.YELLOW + f"No Facebook link found for {business['business_name']}. Skipping.")
                continue
            fb_url = fb_urls[0]
            tasks.append(scrape_images_from_tab(context, fb_url, business['business_name'], semaphore))

        # Run all tasks with concurrency limit
        results = await asyncio.gather(*tasks)

        # Update businesses with scraped data
        for business_name, banner, logo in results:
            for b in businesses:
                if b['business_name'] == business_name:
                    b['banner'] = banner if banner else None
                    b['logo'] = logo if logo else None

        # Save updated JSON
        with open(INPUT_FILE, 'w', encoding='utf-8') as f:
            json.dump(businesses, f, indent=2, ensure_ascii=False)

        await browser.close()
        print(Fore.GREEN + "✅ Updated JSON file with banner and logo URLs.")

if __name__ == "__main__":
    asyncio.run(main())
