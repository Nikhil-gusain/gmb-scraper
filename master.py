import subprocess
import sys
from colorama import Fore, Style, init

# Initialize colorama
init(autoreset=True)

# Define the scripts to run in order
scripts = [
    "1.py",  # Run Google Maps scraper
    "2.py",  # Possibly parse scraped HTML into structured data
    "ib_unique.py",
    "3.py",  # Possibly enrich or augment data
    "4.py",  # Clean/filter data
    # "5.py",  # Final process, e.g., download images, update JSON
    # "6.py",   # Scrape missing addresses
    "excelconverter.py"
]

print(Fore.CYAN + "🚀 Starting full data processing pipeline...\n")

for script in scripts:
    print(Fore.YELLOW + f"➡️ Running {script}...")
    try:
        result = subprocess.run([sys.executable, script], check=True)
        print(Fore.GREEN + f"✅ Completed {script}\n")
    except subprocess.CalledProcessError as e:
        print(Fore.RED + f"❌ Error running {script}: {e}")
        break  # Stop the pipeline if any script fails

print(Fore.MAGENTA + "\n🎉 All scripts executed. Final data is ready.")
