import requests
from bs4 import BeautifulSoup
import re

def clean_price(price_str: str):
    if not price_str:
        return None
    price_num = re.sub(r"[^\d]", "", price_str)
    return float(price_num) if price_num else None

def search_amazon(query: str, max_results: int = 5):
    url = f"https://www.amazon.in/s?k={query.replace(' ', '+')}"
    headers = {"User-Agent": "Mozilla/5.0"}
    res = requests.get(url, headers=headers, timeout=15)
    soup = BeautifulSoup(res.text, "html.parser")

    results = []
    for item in soup.select(".s-result-item")[:max_results]:
        title = item.select_one("h2")
        price = item.select_one(".a-price .a-offscreen")
        link = item.select_one("a.a-link-normal")
        if title and price and link:
            results.append({
                "name": title.get_text(strip=True),
                "price": clean_price(price.get_text(strip=True)),
                "link": "https://www.amazon.in" + link["href"]
            })
    return results

def search_flipkart(query: str, max_results: int = 5):
    url = f"https://www.flipkart.com/search?q={query.replace(' ', '+')}"
    headers = {"User-Agent": "Mozilla/5.0"}
    res = requests.get(url, headers=headers, timeout=15)
    soup = BeautifulSoup(res.text, "html.parser")

    results = []
    for item in soup.select("._1AtVbE")[:max_results]:
        title = item.select_one("._4rR01T")
        price = item.select_one("._30jeq3")
        link = item.select_one("a")
        if title and price and link:
            results.append({
                "name": title.get_text(strip=True),
                "price": clean_price(price.get_text(strip=True)),
                "link": "https://www.flipkart.com" + link["href"]
            })
    return results

def compute_match(product, request):
    score = 0
    # Budget check
    if product["price"] and request.max_price:
        if product["price"] <= request.max_price:
            score += 1
    # Vendor preference (simplified: Amazon/Flipkart)
    if request.vendor_preference:
        if any(v.lower() in product["link"].lower() for v in request.vendor_preference):
            score += 1
    # Feature similarity (naive keyword match)
    if request.item.lower() in product["name"].lower():
        score += 1
    return round((score / 3) * 100, 2)
