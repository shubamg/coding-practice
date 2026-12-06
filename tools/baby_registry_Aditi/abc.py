from bs4 import BeautifulSoup

# Load the HTML file (Replace 'amazon_registry.html' with your actual file)
with open("myRegistry.html", "r", encoding="utf-8") as file:
    soup = BeautifulSoup(file, "html.parser")  # Using built-in parser

# Select all items from the registry
items = soup.select("div.br-yr-item-info-price-col")  # Selecting all price info containers

results = []

for item in items:
    try:
        # Extract Product Title
        title_element = item.select_one("a.br-yr-item-card-box-item-detail-title")
        title = title_element.text.strip() if title_element else "Title Not Available"

        # Extract Product Link
        link = title_element["href"].strip() if title_element and "href" in title_element.attrs else "No Link"
        full_link = f"https://www.amazon.com{link}" if link.startswith("/dp/") else link  # Convert relative link

        # Extract Availability
        availability_element = item.select_one("span.a-color-error")
        availability = availability_element.text.strip() if availability_element else "Available"

        # Print output in the requested format
        print(f'                        {{ name: "{title}", url: "{full_link}" }},')
    except Exception as e:
        print(f"Error extracting item: {e}")

