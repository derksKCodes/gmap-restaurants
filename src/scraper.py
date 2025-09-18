import time
import random
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import logging
from urllib.parse import quote_plus

logger = logging.getLogger(__name__)

class GoogleMapsScraper:
    def __init__(self, headless=True):
        self.driver = self._init_driver(headless)
        self.session = requests.Session()
        
    def _init_driver(self, headless):
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
        
        driver = webdriver.Chrome(options=options)
        return driver
    
    def search_businesses(self, query, location, max_results=50):
        """Search for businesses on Google Maps"""
        url = f"https://www.google.com/maps/search/{quote_plus(query)}+in+{quote_plus(location)}"
        self.driver.get(url)
        
        businesses = []
        try:
            # Wait for results to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[role='feed']"))
            )
            
            # Scroll to load more results
            self._scroll_to_load_more(max_results)
            
            # Extract business links
            business_links = self._extract_business_links()
            
            for link in business_links[:max_results]:
                business_data = self._scrape_business_details(link)
                if business_data:
                    businesses.append(business_data)
                    time.sleep(random.uniform(1, 3))  # Be polite
                    
        except Exception as e:
            logger.error(f"Error during search: {e}")
        
        return businesses
    
    def _scroll_to_load_more(self, max_results):
        """Scroll down to load more results"""
        scroll_pause_time = 2
        last_height = self.driver.execute_script("return document.body.scrollHeight")
        results_loaded = 0
        
        while results_loaded < max_results:
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(scroll_pause_time)
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            
            if new_height == last_height:
                break
            last_height = new_height
            
            # Count visible results
            results = self.driver.find_elements(By.CSS_SELECTOR, "[role='feed'] > div > div > a")
            results_loaded = len(results)
    
    def _extract_business_links(self):
        """Extract links to business profiles"""
        links = []
        try:
            elements = self.driver.find_elements(By.CSS_SELECTOR, "[role='feed'] > div > div > a")
            links = [elem.get_attribute('href') for elem in elements if elem.get_attribute('href')]
        except Exception as e:
            logger.error(f"Error extracting links: {e}")
        
        return links
    
    def _scrape_business_details(self, url):
        """Scrape detailed information from a business profile"""
        try:
            self.driver.get(url)
            time.sleep(3)  # Wait for page to load
            
            # Wait for main content
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[aria-label*='Information']"))
            )
            
            business_data = {
                'name': self._extract_name(),
                'phone': self._extract_phone(),
                'website': self._extract_website(),
                'address': self._extract_address(),
                'rating': self._extract_rating(),
                'reviews_count': self._extract_reviews_count(),
                'reviews': self._extract_reviews(),
                'opening_hours': self._extract_opening_hours(),
                'google_maps_url': url,
            }
            
            return business_data
            
        except Exception as e:
            logger.error(f"Error scraping business details from {url}: {e}")
            return None
    
    def _extract_name(self):
        try:
            return self.driver.find_element(By.CSS_SELECTOR, "h1").text
        except:
            return ""
    
    def _extract_phone(self):
        try:
            button = self.driver.find_element(By.CSS_SELECTOR, "[data-item-id*='phone'] button")
            button.click()
            time.sleep(0.5)
            phone = self.driver.find_element(By.CSS_SELECTOR, "[data-item-id*='phone'] a").get_attribute('href')
            return phone.replace('tel:', '') if phone else ""
        except:
            return ""
    
    def _extract_website(self):
        try:
            button = self.driver.find_element(By.CSS_SELECTOR, "[data-item-id*='website'] button")
            button.click()
            time.sleep(0.5)
            website = self.driver.find_element(By.CSS_SELECTOR, "[data-item-id*='website'] a").get_attribute('href')
            return website
        except:
            return ""
    
    def _extract_address(self):
        try:
            address_elem = self.driver.find_element(By.CSS_SELECTOR, "[data-item-id*='address'] button")
            return address_elem.text
        except:
            return ""
    
    def _extract_rating(self):
        try:
            rating_elem = self.driver.find_element(By.CSS_SELECTOR, "[aria-label*='stars']")
            return rating_elem.get_attribute('aria-label').split(' ')[0]
        except:
            return ""
    
    def _extract_reviews_count(self):
        try:
            reviews_elem = self.driver.find_element(By.CSS_SELECTOR, "[aria-label*='stars']")
            return reviews_elem.get_attribute('aria-label').split(' ')[-2].replace(',', '')
        except:
            return ""
    
    def _extract_reviews(self):
        try:
            reviews = []
            # Click on reviews section
            reviews_button = self.driver.find_element(By.CSS_SELECTOR, "[jsaction*='reviews']")
            reviews_button.click()
            time.sleep(2)
            
            # Extract some sample reviews
            review_elements = self.driver.find_elements(By.CSS_SELECTOR, "[jsaction*='review']")
            for i, elem in enumerate(review_elements[:5]):  # Get first 5 reviews
                try:
                    review_text = elem.find_element(By.CSS_SELECTOR, ".review-text").text
                    reviews.append(review_text)
                except:
                    continue
            
            return " | ".join(reviews)
        except:
            return ""
    
    def _extract_opening_hours(self):
        try:
            # Click on hours section
            hours_button = self.driver.find_element(By.CSS_SELECTOR, "[data-item-id*='hours']")
            hours_button.click()
            time.sleep(1)
            
            # Extract hours
            hours_elements = self.driver.find_elements(By.CSS_SELECTOR, "[jsaction*='hours'] table tr")
            hours = [elem.text for elem in hours_elements]
            return " | ".join(hours)
        except:
            return ""
    
    def close(self):
        self.driver.quit()