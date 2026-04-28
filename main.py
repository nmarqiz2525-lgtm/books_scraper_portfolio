import csv
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin


base_url = "https://books.toscrape.com/"
catalogue_url = "https://books.toscrape.com/catalogue/page-{}.html"


def get_page_html(url):
    headers = {
        "user-agent": "mozilla/5.0"
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        response.encoding = "utf-8"
        return response.text
    except requests.RequestException as error:
        print(f"ошибка при загрузке страницы: {url}")
        print(error)
        return None


def rating_to_number(rating_text):
    ratings = {
        "one": 1,
        "two": 2,
        "three": 3,
        "four": 4,
        "five": 5
    }

    return ratings.get(rating_text.lower(), 0)

def clean_price(price_text):
    cleaned_price = re.sub(r"[^0-9.]", "", price_text)
    return float(cleaned_price)

def parse_books_from_page(html):
    soup = BeautifulSoup(html, "html.parser")
    books = soup.select("article.product_pod")

    result = []

    for book in books:
        title = book.h3.a["title"]

        price_text = book.select_one(".price_color").text.strip()
        price = clean_price(price_text)

        availability = book.select_one(".availability").text.strip()

        rating_class = book.select_one("p.star-rating")["class"]
        rating_text = rating_class[1]
        rating = rating_to_number(rating_text)

        relative_link = book.h3.a["href"]
        full_link = urljoin(base_url + "catalogue/", relative_link)

        result.append({
            "title": title,
            "price": price,
            "availability": availability,
            "rating": rating,
            "link": full_link
        })

    return result


def scrape_all_books():
    all_books = []

    page = 1

    while True:
        url = catalogue_url.format(page)
        print(f"собираю страницу {page}: {url}")

        html = get_page_html(url)

        if html is None:
            break

        books = parse_books_from_page(html)

        if not books:
            break

        all_books.extend(books)

        page += 1

    return all_books


def filter_books(books, keyword="", max_price=None):
    filtered_books = []

    for book in books:
        title = book["title"].lower()

        if keyword and keyword.lower() not in title:
            continue

        if max_price is not None and book["price"] > max_price:
            continue

        filtered_books.append(book)

    return filtered_books


def save_to_csv(books, filename="books.csv"):
    if not books:
        print("нечего сохранять. список пустой.")
        return

    fieldnames = ["title", "price", "availability", "rating", "link"]

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(books)

    print(f"готово. сохранено книг: {len(books)}")
    print(f"файл: {filename}")


def main():
    print("парсер книг запущен")

    books = scrape_all_books()

    print(f"всего найдено книг: {len(books)}")

    keyword = input("введи слово для поиска в названии или нажми enter: ").strip()

    max_price_input = input("введи максимальную цену или нажми enter: ").strip()

    max_price = None

    if max_price_input:
        try:
            max_price = float(max_price_input)
        except ValueError:
            print("цена введена неправильно. фильтр по цене не будет применён.")

    filtered_books = filter_books(
        books=books,
        keyword=keyword,
        max_price=max_price
    )

    print(f"после фильтра осталось книг: {len(filtered_books)}")

    save_to_csv(filtered_books)


if __name__ == "__main__":
    main()