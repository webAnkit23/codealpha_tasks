import requests
from bs4 import BeautifulSoup
import csv

URL = "https://books.toscrape.com"

print("Fetching page...")
response = requests.get(URL)
soup = BeautifulSoup(response.text, "html.parser")

books = []

for book in soup.find_all("article", class_="product_pod"):
    title = book.h3.a["title"]
    price = book.find("p", class_="price_color").text.strip()
    rating = book.find("p", class_="star-rating")["class"][1]
    books.append({"title": title, "price": price, "rating": rating})

# Save to CSV
with open("books.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["title", "price", "rating"])
    writer.writeheader()
    writer.writerows(books)

print(f"Done! Scraped {len(books)} books.")
for book in books[:5]:
    print(f"  {book['title']} | {book['price']} | {book['rating']} stars")
