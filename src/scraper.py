import time
import random
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementClickInterceptedException
import logging
from urllib.parse import quote_plus, urlparse
import re
import pandas as pd
logger = logging.getLogger(__name__)

class GoogleMapsScraper:
    def __init__(self, headless=True):
        self.driver = self._init_driver(headless)
        self.session = requests.Session()
        
    def _init_driver(self, headless):
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument('--headless=new')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        driver = webdriver.Chrome(options=options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        return driver
    
    def search_businesses(self, query, location, max_results=50):
        """Search for businesses on Google Maps"""
        search_query = f"{query} in {location}"
        url = f"https://www.google.com/maps/search/{quote_plus(search_query)}"
        logger.info(f"Searching: {search_query}")
        
        self.driver.get(url)
        
        businesses = []
        try:
            # Wait for results to load with longer timeout
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div[role='feed']"))
            )
            
            # Scroll to load more results
            business_links = self._scroll_to_load_more(max_results)
            
            logger.info(f"Found {len(business_links)} business links")
            
            for i, link in enumerate(business_links[:max_results]):
                logger.info(f"Scraping business {i+1}/{len(business_links[:max_results])}")
                business_data = self._scrape_business_details(link)
                if business_data:
                    businesses.append(business_data)
                time.sleep(random.uniform(2, 4))  # Be more polite with delays
                    
        except Exception as e:
            logger.error(f"Error during search: {e}")
        
        return businesses
    
    def _scroll_to_load_more(self, max_results):
        """Scroll down to load more results and extract business links"""
        scroll_pause_time = 3
        last_height = self.driver.execute_script("return document.body.scrollHeight")
        links_set = set()
        scroll_attempts = 0
        max_scroll_attempts = 10
        
        while scroll_attempts < max_scroll_attempts and len(links_set) < max_results:
            # Scroll to bottom
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(scroll_pause_time)
            
            # Extract new links
            try:
                link_elements = self.driver.find_elements(By.CSS_SELECTOR, "a[href*='/maps/place/']")
                for elem in link_elements:
                    href = elem.get_attribute('href')
                    if href and '/maps/place/' in href and not href.endswith('/maps'):
                        links_set.add(href)
            except Exception as e:
                logger.warning(f"Error extracting links during scroll: {e}")
            
            # Check if we've reached the end
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                scroll_attempts += 1
            else:
                scroll_attempts = 0
            last_height = new_height
            
            logger.info(f"Found {len(links_set)} links so far...")
        
        return list(links_set)
    
    def _scrape_business_details(self, url):
        """Scrape detailed information from a business profile"""
        try:
            logger.info(f"Scraping: {url}")
            self.driver.get(url)
            
            # Wait for page to load with longer timeout
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "h1"))
            )
            
            time.sleep(2)  # Additional wait for dynamic content
            
            business_data = {
                'name': self._extract_text(By.CSS_SELECTOR, "h1"),
                'phone': self._extract_phone(),
                'website': self._extract_website(),
                'address': self._extract_address(),
                'rating': self._extract_rating(),
                'reviews_count': self._extract_reviews_count(),
                'reviews': self._extract_reviews(),
                'opening_hours': self._extract_opening_hours(),
                'google_maps_url': url,
            }
            
            logger.info(f"Successfully scraped: {business_data['name']}")
            return business_data
            
        except Exception as e:
            logger.error(f"Error scraping business details from {url}: {e}")
            return None
    
    def _extract_text(self, by, selector):
        """Safe text extraction"""
        try:
            element = self.driver.find_element(by, selector)
            return element.text.strip()
        except:
            return ""
    
    def _extract_phone(self):
        """Extract phone number using multiple strategies"""
        try:
            # Try to find phone in various locations
            phone_selectors = [
                "button[data-item-id*='phone']",
                "a[href*='tel:']",
                "div[data-item-id*='phone']",
                "span[class*='phone']",
                "div[class*='phone']"
            ]
            
            for selector in phone_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for elem in elements:
                        text = elem.text.strip() or elem.get_attribute('textContent') or elem.get_attribute('innerHTML')
                        if text and any(char.isdigit() for char in text):
                            # Clean the phone number
                            phone = ''.join(filter(str.isdigit, text))
                            if len(phone) >= 10:
                                return phone
                except:
                    continue
            
            return ""
        except:
            return ""
    
    def _extract_website(self):
        """Extract website using multiple strategies"""
        try:
            # Try to find website in various locations
            website_selectors = [
                "a[href*='://']",
                "button[data-item-id*='website']",
                "div[data-item-id*='website']",
                "span[class*='website']",
                "div[class*='website']"
            ]
            
            for selector in website_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for elem in elements:
                        href = elem.get_attribute('href')
                        if href and ('http://' in href or 'https://' in href):
                            return href
                        # Try clicking if it's a button
                        if elem.tag_name == 'button':
                            try:
                                elem.click()
                                time.sleep(1)
                                # Look for the actual link after click
                                link_elem = self.driver.find_element(By.CSS_SELECTOR, "a[href*='://']")
                                href = link_elem.get_attribute('href')
                                if href:
                                    return href
                            except:
                                continue
                except:
                    continue
            
            return ""
        except:
            return ""
    
    def _extract_address(self):
        """Extract address"""
        try:
            address_selectors = [
                "button[data-item-id*='address']",
                "div[data-item-id*='address']",
                "span[class*='address']",
                "div[class*='address']",
                "[aria-label*='Address']"
            ]
            
            for selector in address_selectors:
                try:
                    element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    address = element.text.strip()
                    if address and len(address) > 5:  # Basic validation
                        return address
                except:
                    continue
            
            return ""
        except:
            return ""
    
    def _extract_rating(self):
        """Extract rating"""
        try:
            rating_selectors = [
                "[aria-label*='stars']",
                "span[class*='rating']",
                "div[class*='rating']",
                "span[aria-label*='out of']"
            ]
            
            for selector in rating_selectors:
                try:
                    element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    aria_label = element.get_attribute('aria-label') or element.text
                    if aria_label:
                        # Extract numeric rating
                        import re
                        match = re.search(r'(\d+\.\d+)', aria_label)
                        if match:
                            return match.group(1)
                except:
                    continue
            
            return ""
        except:
            return ""
    
    def _extract_reviews_count(self):
        """Extract reviews count"""
        try:
            review_selectors = [
                "span[class*='reviews']",
                "div[class*='reviews']",
                "button[class*='reviews']",
                "[aria-label*='reviews']"
            ]
            
            for selector in review_selectors:
                try:
                    element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    text = element.text.strip()
                    if text:
                        # Extract numeric value
                        import re
                        match = re.search(r'(\d+,?\d*)', text.replace(' ', ''))
                        if match:
                            return match.group(1).replace(',', '')
                except:
                    continue
            
            return ""
        except:
            return ""
    
    def _extract_reviews(self):
        """Extract sample reviews"""
        try:
            # Don't attempt to click reviews for now to avoid complexity
            # Just return empty string to focus on core data
            return ""
        except:
            return ""
    
    def _extract_opening_hours(self):
        """Extract opening hours"""
        try:
            hours_selectors = [
                "div[data-item-id*='hours']",
                "div[class*='hours']",
                "span[class*='hours']",
                "[aria-label*='hours']"
            ]
            
            for selector in hours_selectors:
                try:
                    element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    hours_text = element.text.strip()
                    if hours_text and len(hours_text) > 5:
                        return hours_text
                except:
                    continue
            
            return ""
        except:
            return ""
    
    def close(self):
        if self.driver:
            self.driver.quit()