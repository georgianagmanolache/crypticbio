import os
import re
import json
import time
import requests
from bs4 import BeautifulSoup
import sys

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
# Safari has no Options class with headless; runs headed only.

INAT_API = "https://api.inaturalist.org/v1/taxa"
INAT_BASE = "https://www.inaturalist.org"

SCI_NAME_RX = re.compile(r"^[A-Z][a-z\-]+(?:\s+(?:×\s*)?[a-z\-]+){0,3}$")

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

def resolve_taxon(species_name: str):
    """Return (id, canonical_name, slug) or None if not found."""
    params = {"q": species_name, "rank": "species", "per_page": 1}
    r = requests.get(INAT_API, params=params, timeout=30)
    r.raise_for_status()
    res = r.json().get("results", [])
    if not res:
        return None
    t = res[0]
    tid = t["id"]
    name = t["name"]  # scientific
    slug = name.replace(" ", "-")
    return tid, name, slug

def build_taxon_url(tid: int, slug: str) -> str:
    return f"{INAT_BASE}/taxa/{tid}-{slug}#similar-tab"

def _try_make_driver(browser: str, headless: bool):
    """Attempt to create a driver for a specific browser using Selenium Manager."""
    b = (browser or "").strip().lower()

    # Remote WebDriver support (e.g., Selenium Grid)
    remote_url = os.getenv("SELENIUM_REMOTE_URL")
    if remote_url:
        caps = {}
        if b == "chrome":
            opts = ChromeOptions()
            if headless: opts.add_argument("--headless=new")
            opts.add_argument("--no-sandbox")
            opts.add_argument("--disable-dev-shm-usage")
            opts.add_argument("--window-size=1200,1600")
            opts.add_argument("--lang=en-US,en")
            opts.add_argument(f"--user-agent={UA}")
            caps = opts.to_capabilities()
        elif b == "edge":
            opts = EdgeOptions()
            if headless: opts.add_argument("--headless=new")
            opts.add_argument("--no-sandbox")
            opts.add_argument("--disable-dev-shm-usage")
            opts.add_argument("--window-size=1200,1600")
            opts.add_argument("--lang=en-US,en")
            opts.add_argument(f"--user-agent={UA}")
            caps = opts.to_capabilities()
        elif b == "firefox":
            opts = FirefoxOptions()
            if headless: opts.add_argument("-headless")
            opts.set_preference("intl.accept_languages", "en-US,en")
            opts.set_preference("general.useragent.override", UA)
            caps = opts.to_capabilities()
        elif b == "safari":
            # Safari Tech Preview + Grid may vary; try plain caps.
            caps = {"browserName": "safari"}
        else:
            return None

        try:
            return webdriver.Remote(command_executor=remote_url, desired_capabilities=caps)
        except Exception:
            return None

    # Local drivers using Selenium Manager (no external driver managers)
    try:
        if b == "chrome":
            opts = ChromeOptions()
            if headless: opts.add_argument("--headless=new")
            opts.add_argument("--no-sandbox")
            opts.add_argument("--disable-dev-shm-usage")
            opts.add_argument("--window-size=1200,1600")
            opts.add_argument("--lang=en-US,en")
            opts.add_argument(f"--user-agent={UA}")
            return webdriver.Chrome(options=opts)
        if b == "edge":
            opts = EdgeOptions()
            if headless: opts.add_argument("--headless=new")
            opts.add_argument("--no-sandbox")
            opts.add_argument("--disable-dev-shm-usage")
            opts.add_argument("--window-size=1200,1600")
            opts.add_argument("--lang=en-US,en")
            opts.add_argument(f"--user-agent={UA}")
            return webdriver.Edge(options=opts)
        if b == "firefox":
            opts = FirefoxOptions()
            if headless: opts.add_argument("-headless")
            opts.set_preference("intl.accept_languages", "en-US,en")
            opts.set_preference("general.useragent.override", UA)
            drv = webdriver.Firefox(options=opts)
            try:
                drv.set_window_rect(width=1200, height=1600)
            except Exception:
                pass
            return drv
        if b == "safari":
            # macOS only; no headless mode
            if headless:
                print("[note] Safari doesn't support headless; running headed.")
            drv = webdriver.Safari()
            try:
                drv.set_window_rect(width=1200, height=1600)
            except Exception:
                pass
            return drv
    except Exception:
        return None

    return None

def setup_driver(headless: bool = True):
    """
    Create a Selenium driver with maximum portability:
    - If BROWSER is set, try that browser.
    - Otherwise, try Chrome → Edge → Firefox → Safari (first that works).
    - If SELENIUM_REMOTE_URL is set, use Remote WebDriver.
    """
    requested = os.getenv("BROWSER")  # chrome | edge | firefox | safari
    order = [requested] if requested else ["chrome", "edge", "firefox", "safari"]
    tried = []
    for b in [x for x in order if x]:
        tried.append(b)
        drv = _try_make_driver(b, headless=headless)
        if drv is not None:
            print(f"[driver] Using {b}{' (headless)' if headless and b!='safari' else ''}")
            return drv
    raise RuntimeError(f"Could not start a Selenium driver. Tried: {', '.join(tried)}. "
                       f"Ensure at least one browser is installed "
                       f"(or set SELENIUM_REMOTE_URL to a Selenium Grid).")

def scrape_similar_for_taxon(driver, tid: int, name: str, slug: str):

    url = build_taxon_url(tid, slug)
    driver.get(url)

    time.sleep(10)  # initial wait for page load

    # Ensure the Similar tab is present/loaded
    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'a[href="#similar-tab"], #similar-tab'))
        )
    except Exception:
        try:
            tab = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, 'a[href="#similar-tab"]'))
            )
            try:
                tab.click()
            except Exception:
                driver.execute_script("arguments[0].click();", tab)
        except Exception:
            pass

    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "#similar-tab"))
        )
    except Exception:
        return []

    soup = BeautifulSoup(driver.page_source, "html.parser")
    container = soup.select_one("#similar-tab") or soup
    results = [el.text.strip() for el in container.find_all(class_="sciname species secondary-name")]
    return results

def scrape_similar_for_species_list(species_list, out_json="similar_species.json",
                                    headless=True, pause=20):
    driver = setup_driver(headless=headless)
    os.makedirs(os.path.dirname(out_json) or ".", exist_ok=True)

    all_similar = {}

    for sp in species_list:
        try:
            resolved = resolve_taxon(sp)
            if not resolved:
                print(f"[skip] not found via API: {sp}")
                continue

            tid, name, slug = resolved
            similars = scrape_similar_for_taxon(driver, tid, name, slug)
            all_similar[name] = similars
            if similars:
                print(f"[ok] {name}: {len(similars)} similar species found")
            else:
                print(f"[none] {name}: no similar species found")

            time.sleep(pause)
        except Exception as e:
            print(f"[warn] {sp}: {e}")

    try:
        driver.quit()
    except Exception:
        pass

    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(all_similar, f, indent=4, ensure_ascii=False)

    print(f"[done] wrote {out_json}")
    return all_similar

def read_species_list(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

if __name__ == "__main__":

    if len(sys.argv) < 2:
        print("❌ Usage: python similar_species_webscraper.py <species_list.txt>")
        sys.exit(1)

    species_file = sys.argv[1]

    if not os.path.exists(species_file):
        print(f"❌ File not found: {species_file}")
        sys.exit(1)

    species_list = read_species_list(species_file)

    print(f"✅ Loaded {len(species_list)} species from {species_file}")

    out_file = f"similar_species_webscraper/similar_{os.path.splitext(os.path.basename(species_file))[0]}.json"

    # Headless is honored for Chrome/Edge/Firefox; Safari always headed.
    scrape_similar_for_species_list(
        species_list,
        out_json=out_file,
        headless=True
    )
