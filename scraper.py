from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from driver import CreateDriver
import time
from datetime import datetime
import threading
import re

class Scraper:
    def __init__(self, manager, status_label):
        self.manager = manager
        self.status_label = status_label

        self.product_list = []
        self.now = datetime.now()
        self.web_driver = CreateDriver()
        self.driver = self.web_driver.create_driver()

    def get_site_url(self, search_kw, search_count):
        self.status_label.config(text="Extracting...")
        self.driver.get("https://www.amazon.in/")


        # Input field
        WebDriverWait(self.driver, 5).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "#twotabsearchtextbox"))
        ).send_keys(search_kw)

        # Search Button
        WebDriverWait(self.driver, 5).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "#nav-search-submit-button"))
        ).click()

        time.sleep(3)
        scrape_data = threading.Thread(target=self.scrape_data, args=(search_kw, search_count))
        scrape_data.start()

    def parse_data(self, search_kw):
        time.sleep(3)
        self.status_label.config(text="Extracting...")
        products = []
        html = self.driver.page_source
        soup = BeautifulSoup(html, "html.parser")
        card_div = soup.select('[data-component-type="s-search-result"]')
        if card_div:
            for card in card_div:
                title_div = card.select_one('[data-cy="title-recipe"]')
                time_div = card.select_one('[data-cy="delivery-block"]')
                price_div = card.select_one('[data-cy="price-recipe"]')

                link_tag = card.select_one("a[href*='/dp/']")
                link = ""
                if link_tag:
                    link_string = link_tag.get("href")
                    link = f"https://www.amazon.in{link_string}"

                match = re.search(r"/dp/([A-Z0-9]{10})", link)
                asin = match.group(1) if match else None

                name = title_div.select_one("a h2 span").text

                price_element = price_div.select_one(".a-price .a-offscreen")
                if price_element:
                    price_symbol = price_element.text[0]
                else:
                    price_symbol = "₹"
                price = price_element.text.replace("₹", "").replace(",", "").rstrip(".")

                deliver_time_element = time_div.select_one("div")
                deliver_time = deliver_time_element.text

                scraped_time = f"{self.now.date()} -> {self.now.strftime('%I:%M:%S')}"

                products.append([asin, link, name, price_symbol, price, deliver_time, scraped_time, search_kw])

            return products

    def scrape_data(self, search_kw, count):
        product_list = []
        while True:
            products = self.parse_data(search_kw)
            for p in products:
                product_list.append(
                    {
                        "asin": p[0],
                        "link": p[1],
                        "name": p[2],
                        "price_symbol": p[3],
                        "price": p[4],
                        "deliver_time": p[5],
                        "scraped_time": p[6],
                        "product_type": p[7]
                    }
                )
            inserted, skipped = self.manager.insert_products(product_list, self.status_label)

            if inserted == 0 or len(product_list) < int(count):
                WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, '.s-list-item-margin-right-adjustment span.a-list-item a[role="button"]'))
                ).click()
            else:
                self.driver.quit()
                break