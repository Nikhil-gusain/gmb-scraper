import json
import asyncio
import os
from playwright.async_api import async_playwright

DATA_FILE = "output/html_parsed/chunks/beautifulsoup_parsed_data_part_1.json"
CONCURRENCY = 7  # Number of concurrent reusable tabs (workers)


# Scrape address using the selector
async def scrape_address(page):
    try:
        await page.wait_for_selector('div.Io6YTe.fontBodyMedium.kR99db.fdkmkc', timeout=10000)
        elements = await page.query_selector_all('div.Io6YTe.fontBodyMedium.kR99db.fdkmkc')
        if elements:
            address = await elements[0].inner_text()
            return address.strip()
    except Exception:
        pass
    return None


# Retry logic for each page visit
async def fetch_with_retries(page, link, retries=4, delay=1):
    for attempt in range(retries):
        try:
            await page.goto(link, timeout=30000)
            address = await scrape_address(page)
            if address:
                return address
        except Exception as e:
            print(f"[Retry {attempt + 1}] Failed to fetch {link}: {e}")
        await asyncio.sleep(delay)
    return None


# Worker: keeps one tab open and reuses it for multiple businesses
async def worker(name, queue, browser_context, businesses):
    page = await browser_context.new_page()
    print(f"🟢 Worker {name} started (tab created)")

    while not queue.empty():
        index = await queue.get()
        business = businesses[index]
        link = business.get("maps_link")

        if not link:
            business["address"] = None
            queue.task_done()
            continue

        address = await fetch_with_retries(page, link)
        business["address"] = address if address else None

        print(f"✅ Worker {name} processed {index + 1}/{len(businesses)}: {business['business_name']}")
        queue.task_done()

    await page.close()
    print(f"🔴 Worker {name} finished (tab closed)")


# Main function
async def run():
    if not os.path.exists(DATA_FILE):
        print("❌ Data file not found.")
        return

    # Load data
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        businesses = json.load(f)

    # Find which businesses still need addresses
    unprocessed_indices = [
        i for i, b in enumerate(businesses)
        if not b.get("address") or b["address"].strip() == "" or "(" in b["address"]
    ]

    total = len(unprocessed_indices)
    print(f"🔍 Found {total} businesses to process...")

    if total == 0:
        print("✅ Nothing to scrape — all businesses already processed.")
        return

    # Queue setup
    queue = asyncio.Queue()
    for index in unprocessed_indices:
        queue.put_nowait(index)

    # Start Playwright and browser
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()

        # Launch N workers (tabs)
        tasks = [
            asyncio.create_task(worker(f"W{i+1}", queue, context, businesses))
            for i in range(min(CONCURRENCY, total))
        ]

        await queue.join()  # Wait for all scraping to complete

        for task in tasks:
            task.cancel()

        await context.close()
        await browser.close()

    # Save updated file
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(businesses, f, indent=2, ensure_ascii=False)

    print("✅ All businesses scraped and file updated.")


# Run script
if __name__ == "__main__":
    asyncio.run(run())
    DATA_FILE = "output/filter/no_phone.json"
