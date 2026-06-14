"""
Scraper-Realestate Scraper - Extract data from www.zillow.com.
"""
import requests
from bs4 import BeautifulSoup
import json
import time
import csv
from typing import List, Dict

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

class ScraperRealestateScraper:
    def __init__(self, base_url: str = None):
        self.base_url = base_url or "https://www.zillow.com"
        self.session = requests.Session()
        self.session.headers.update(HEADERS)

    def fetch_page(self, endpoint: str = "") -> str:
        url = f"{self.base_url}{endpoint}"
        resp = self.session.get(url, timeout=30)
        resp.raise_for_status()
        return resp.text

    def parse(self, html: str) -> List[Dict]:
        soup = BeautifulSoup(html, "html.parser")
        items = []
        for container in soup.select("article, .item, .card, tr, li"):
            item = {
                "title": self._get_text(container, "h2, h3, .title, a"),
                "url": self._get_link(container, "a"),
                "snippet": self._get_text(container, "p, .desc, .snippet"),
            }
            if item["title"]:
                items.append(item)
        return items

    def _get_text(self, tag, selector: str) -> str:
        el = tag.select_one(selector)
        return el.get_text(strip=True) if el else ""

    def _get_link(self, tag, selector: str) -> str:
        el = tag.select_one(selector)
        return el.get("href", "") if el else ""

    def save_json(self, data: List[Dict], filename: str = "output.json"):
        with open(filename, "w") as f:
            json.dump(data, f, indent=2)
        print(f"Saved {len(data)} items to {filename}")

    def save_csv(self, data: List[Dict], filename: str = "output.csv"):
        if not data:
            return
        with open(filename, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=data[0].keys())
            w.writeheader()
            w.writerows(data)
        print(f"Saved {len(data)} items to {filename}")

    def run(self, endpoints: List[str] = None):
        endpoints = endpoints or ["", "/latest", "/popular"]
        all_data = []
        for ep in endpoints:
            try:
                html = self.fetch_page(ep)
                data = self.parse(html)
                all_data.extend(data)
                print(f"Fetched {ep}: got {len(data)} items")
                time.sleep(1.5)
            except Exception as e:
                print(f"Error on {ep}: {e}")
        self.save_json(all_data)
        self.save_csv(all_data)
        return all_data

if __name__ == "__main__":
    scraper = ScraperRealestateScraper()
    scraper.run()
