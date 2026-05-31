# ============================================================
#  UNIVERSAL WEB SCRAPER
#  Works on ANY public URL — auto-detects tables, lists, links
# ============================================================

import requests
from bs4 import BeautifulSoup
import csv
import json
import time
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

# ────────────────────────────────────────────────────────────
# STEP 1: Fetch the page
# ────────────────────────────────────────────────────────────
def fetch_page(url):
    headers = {"User-Agent": "Mozilla/5.0 (compatible; MyBot/1.0)"}
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        print(f"[OK] Fetched: {url}")
        return response.text
    except requests.RequestException as e:
        print(f"[ERROR] {e}")
        return None

# ────────────────────────────────────────────────────────────
# STEP 2: Check robots.txt
# ────────────────────────────────────────────────────────────
def is_allowed(url):
    parsed = urlparse(url)
    base = f"{parsed.scheme}://{parsed.netloc}"
    try:
        rp = RobotFileParser()
        rp.set_url(base + "/robots.txt")
        rp.read()
        allowed = rp.can_fetch("*", url)
        print(f"[robots.txt] {'Allowed ✅' if allowed else 'Blocked ❌'}")
        return allowed
    except:
        print("[robots.txt] Could not read — proceeding carefully.")
        return True

# ────────────────────────────────────────────────────────────
# STEP 3: Auto-detect & extract all data from ANY page
# ────────────────────────────────────────────────────────────
def extract_data(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    results = {}

    # --- Extract page title ---
    results["page_title"] = soup.title.text.strip() if soup.title else "N/A"

    # --- Extract all text headings ---
    headings = []
    for tag in soup.find_all(["h1", "h2", "h3"]):
        text = tag.text.strip()
        if text:
            headings.append({"tag": tag.name, "text": text})
    results["headings"] = headings

    # --- Extract all links ---
    links = []
    for a in soup.find_all("a", href=True):
        text = a.text.strip()
        href = urljoin(base_url, a["href"])
        if text and href.startswith("http"):
            links.append({"text": text, "url": href})
    results["links"] = links

    # --- Extract all tables ---
    tables = []
    for table in soup.find_all("table"):
        rows = []
        headers = [th.text.strip() for th in table.find_all("th")]
        for tr in table.find_all("tr"):
            cols = [td.text.strip() for td in tr.find_all("td")]
            if cols:
                if headers:
                    row = dict(zip(headers, cols))
                else:
                    row = {f"col_{i}": v for i, v in enumerate(cols)}
                rows.append(row)
        if rows:
            tables.append(rows)
    results["tables"] = tables

    # --- Extract all list items ---
    list_items = []
    for ul in soup.find_all(["ul", "ol"]):
        for li in ul.find_all("li"):
            text = li.text.strip()
            if text:
                list_items.append(text)
    results["list_items"] = list_items

    # --- Extract all images ---
    images = []
    for img in soup.find_all("img", src=True):
        src = urljoin(base_url, img["src"])
        alt = img.get("alt", "").strip()
        images.append({"alt": alt, "src": src})
    results["images"] = images

    # --- Extract all paragraphs ---
    paragraphs = []
    for p in soup.find_all("p"):
        text = p.text.strip()
        if len(text) > 20:
            paragraphs.append(text)
    results["paragraphs"] = paragraphs

    # --- Summary ---
    print(f"\n[DETECTED]")
    print(f"  Headings   : {len(headings)}")
    print(f"  Links      : {len(links)}")
    print(f"  Tables     : {len(tables)}")
    print(f"  List items : {len(list_items)}")
    print(f"  Images     : {len(images)}")
    print(f"  Paragraphs : {len(paragraphs)}")

    return results

# ────────────────────────────────────────────────────────────
# STEP 4: Export to CSV + JSON
# ────────────────────────────────────────────────────────────
def export_csv(data, filename):
    if not data:
        return
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    print(f"[SAVED] {filename} ({len(data)} rows)")

def export_json(data, filename):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"[SAVED] {filename}")

# ────────────────────────────────────────────────────────────
# MAIN — Ask user for any URL
# ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 50)
    print("   UNIVERSAL WEB SCRAPER")
    print("=" * 50)

    url = input("\nEnter any URL to scrape: ").strip()
    if not url.startswith("http"):
        url = "https://" + url

    # Step 1 — robots.txt check
    print("\n[STEP 1] Checking robots.txt...")
    if not is_allowed(url):
        print("Scraping not allowed by this site. Exiting.")
        exit()

    # Step 2 — Fetch page
    print("\n[STEP 2] Fetching page...")
    html = fetch_page(url)
    if not html:
        print("Could not fetch page. Exiting.")
        exit()

    # Step 3 — Extract all data
    print("\n[STEP 3] Extracting data...")
    data = extract_data(html, url)

    # Step 4 — Export datasets
    print("\n[STEP 4] Saving datasets...")
    export_csv(data["headings"],   "headings.csv")
    export_csv(data["links"],      "links.csv")
    export_csv(data["images"],     "images.csv")
    export_json(data,              "full_data.json")

    # Export first table if found
    if data["tables"]:
        export_csv(data["tables"][0], "table_data.csv")

    # Export list items
    if data["list_items"]:
        with open("list_items.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["item"])
            writer.writerows([[i] for i in data["list_items"]])
        print(f"[SAVED] list_items.csv ({len(data['list_items'])} rows)")

    print(f"\n✅ Done! Page: '{data['page_title']}'")
    print("Check your folder for the exported files.")
