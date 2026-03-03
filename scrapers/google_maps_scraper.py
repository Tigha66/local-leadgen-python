import time
import csv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import pandas as pd
from urllib.parse import quote

class GoogleMapsLeadScraper:
    def __init__(self, location, niche=None, headless=True):
        self.location = location
        self.niche = niche
        self.driver = self._setup_driver(headless)
        self.leads = []

    def _setup_driver(self, headless):
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        driver = webdriver.Chrome(options=options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        return driver

    def search_businesses(self):
        search_query = f"{self.niche} in {self.location}" if self.niche else f"businesses in {self.location}"
        encoded_query = quote(search_query)
        self.driver.get(f"https://www.google.com/maps/search/{encoded_query}")
        time.sleep(5)
        
        scrollable_div = self.driver.find_element(By.CSS_SELECTOR, 'div[role="feed"]')
        for i in range(10):
            self.driver.execute_script('arguments[0].scrollTop = arguments[0].scrollHeight', scrollable_div)
            time.sleep(2)
        
        return self._extract_business_links()

    def _extract_business_links(self):
        business_cards = self.driver.find_elements(By.CSS_SELECTOR, 'a[aria-label*="stars"]')
        business_urls = []
        for card in business_cards[:50]:
            try:
                url = card.get_attribute('href')
                business_urls.append(url)
            except:
                continue
        return business_urls

    def scrape_business_details(self, business_url):
        self.driver.get(business_url)
        time.sleep(3)
        
        business_data = {
            'name': '', 'phone': '', 'website': '', 'address': '',
            'rating': '', 'reviews_count': '', 'category': '',
            'google_maps_url': business_url
        }
        
        try:
            business_data['name'] = self.driver.find_element(By.CSS_SELECTOR, 'h1').text
        except:
            pass
        
        # Phone
        try:
            phone_button = self.driver.find_element(By.CSS_SELECTOR, 'button[data-tooltip*="Phone"]')
            phone_button.click()
            time.sleep(1)
            business_data['phone'] = self.driver.find_element(By.CSS_SELECTOR, 'div[data-item-id*="phone"]').text
        except:
            pass
        
        # Website
        try:
            website_element = self.driver.find_element(By.CSS_SELECTOR, 'a[data-tooltip*="website"]')
            business_data['website'] = website_element.get_attribute('href')
        except:
            pass
        
        # Address
        try:
            address_element = self.driver.find_element(By.CSS_SELECTOR, 'button[data-item-id*="address"]')
            business_data['address'] = address_element.text
        except:
            pass
        
        # Rating
        try:
            rating_element = self.driver.find_element(By.CSS_SELECTOR, 'div[role="img"][aria-label*="stars"]')
            business_data['rating'] = rating_element.get_attribute('aria-label')
        except:
            pass
        
        return business_data

    def filter_no_website(self, businesses):
        return [b for b in businesses if not b.get('website')]

    def run(self):
        print(f"🔍 Searching for {self.niche or 'businesses'} in {self.location}...")
        business_urls = self.search_businesses()
        print(f"📍 Found {len(business_urls)} potential leads. Scraping details...")
        
        for url in business_urls:
            try:
                business = self.scrape_business_details(url)
                if business['name'] and not business.get('website'):
                    self.leads.append(business)
                    print(f"✅ Lead found: {business['name']} (No website)")
                time.sleep(2)
            except Exception as e:
                print(f"❌ Error scraping {url}: {e}")
                continue
        
        self.driver.quit()
        
        df = pd.DataFrame(self.leads)
        df.to_csv(f'leads_{self.location}_{self.niche or "all"}.csv', index=False)
        print(f"\n🎯 Found {len(self.leads)} leads without websites!")
        return self.leads
