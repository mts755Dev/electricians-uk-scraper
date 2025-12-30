"""
NICEIC Electrician Scraper
Scrapes certified electrician data from https://niceic.com/browse-tradespeople/
"""

import time
import re
import pandas as pd
from typing import List, Dict
from bs4 import BeautifulSoup
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import html


class NICEICElectricianScraper:
    def __init__(self, headless=True):
        self.headless = headless
        self.driver = None
        self.results = []
        
    def _init_driver(self):
        """Initialize undetected Chrome driver"""
        if self.driver:
            return
            
        options = uc.ChromeOptions()
        
        # Headless mode
        if self.headless:
            options.add_argument('--headless=new')
        
        # Essential options for cloud/containerized environments
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-gpu')
        options.add_argument('--disable-software-rasterizer')
        options.add_argument('--disable-extensions')
        options.add_argument('--disable-setuid-sandbox')
        options.add_argument('--single-process')
        
        # Set chromium binary for Streamlit Cloud (if available)
        import os
        chromium_path = '/usr/bin/chromium'
        if os.path.exists(chromium_path):
            options.binary_location = chromium_path
        
        # User agent to avoid detection
        options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        try:
            self.driver = uc.Chrome(options=options, version_main=None)
            self.driver.set_page_load_timeout(30)
        except Exception as e:
            print(f"[!] Error initializing Chrome: {e}")
            print(f"[!] Trying with driver_executable_path...")
            # Try with explicit driver path
            self.driver = uc.Chrome(
                options=options,
                driver_executable_path='/usr/bin/chromedriver',
                version_main=None
            )
            self.driver.set_page_load_timeout(30)
        
    def search_niceic(self, postcode: str) -> List[Dict]:
        """
        Search for NICEIC-registered electricians by postcode using form interaction
        
        Args:
            postcode: UK postal code (e.g., 'SW1A 1AA')
            
        Returns:
            List of electrician data dictionaries
        """
        electricians = []
        seen_names = set()
        
        try:
            self._init_driver()
            
            # Load the browse tradespeople page with the search form
            form_url = "https://www.niceic.com/browse-tradespeople"
            
            print(f"[+] Loading NICEIC search form...")
            print(f"[+] URL: {form_url}")
            self.driver.get(form_url)
            
            # Wait for initial page load
            time.sleep(3)
            
            # Handle cookie consent popup quickly
            try:
                print("[+] Looking for cookie consent popup...")
                # Wait for cookie dialog to appear
                deny_button = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.ID, "CybotCookiebotDialogBodyButtonDecline"))
                )
                print("[+] Found cookie consent popup - clicking 'Deny'...")
                deny_button.click()
                time.sleep(2)
                print("[+] Cookie consent dismissed!")
            except Exception as e:
                print("[!] No cookie popup found (or already dismissed) - continuing...")
            
            # Short wait for page to fully load (no Cloudflare verification needed)
            print("[+] Waiting for page to fully load...")
            time.sleep(3)
            
            print("[+] Now filling the search form...")
            
            # Find and fill the postcode input field
            try:
                # Find input field: <input class="search-hero__input">
                input_field = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "input.search-hero__input"))
                )
                
                print(f"[+] Found search input field")
                
                # Clear and enter postcode
                input_field.clear()
                input_field.send_keys(postcode)
                print(f"[+] Entered postcode: {postcode}")
                
                time.sleep(2)
                
                # Find and click the arrow submit button
                submit_button = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "button.search-hero__search-btn"))
                )
                
                print(f"[+] Found submit button (arrow)")
                submit_button.click()
                print(f"[+] Clicked search button! Waiting for results...")
                
                # Wait for results iframe to load
                time.sleep(3)  # Initial wait for iframe to appear
                print(f"[+] Current URL after submit: {self.driver.current_url}")
                
                try:
                    print("[+] Waiting for results iframe to appear...")
                    # The results are loaded in an iframe with id="jsFACiframe"
                    iframe = WebDriverWait(self.driver, 20).until(
                        EC.presence_of_element_located((By.ID, "jsFACiframe"))
                    )
                    print("[+] Results iframe found!")
                    
                    # Switch to the iframe
                    self.driver.switch_to.frame(iframe)
                    print("[+] Switched to iframe context")
                    
                    # Now wait for the results table inside the iframe
                    print("[+] Waiting for results table inside iframe...")
                    results_table = WebDriverWait(self.driver, 20).until(
                        EC.presence_of_element_located((By.ID, "gvContractors"))
                    )
                    print("[+] Results table loaded in iframe!")
                    time.sleep(2)  # Extra time for all data to populate
                    
                except Exception as e:
                    print(f"[!] Error loading results: {e}")
                    print(f"[!] Final URL: {self.driver.current_url}")
                    # Switch back to main content if we're in iframe
                    try:
                        self.driver.switch_to.default_content()
                    except:
                        pass
                    return electricians
                
                # Minimize browser if running in visible mode
                if not self.headless:
                    try:
                        self.driver.minimize_window()
                        print("[+] Browser minimized - continuing scraping in background...")
                    except:
                        pass
                
            except Exception as e:
                print(f"[!] Error interacting with form: {e}")
                print("[!] Please make sure the page loaded correctly")
                import traceback
                traceback.print_exc()
                return electricians
            
            print(f"\n[+] Scraping NICEIC contractors near {postcode}...")
            print("[+] Will scrape ALL pages until no more results (NO LIMIT!)...")
            
            page_num = 1
            consecutive_empty_pages = 0
            
            # Now scrape the results pages
            while True:
                # No page limit - scrape everything until we reach the end
                if page_num > 1000:  # Extremely high safety limit to prevent infinite loops
                    print(f"[!] Reached 1000 pages - stopping (this is extremely unusual)")
                    break
                
                if page_num > 1:
                    print(f"\n[+] Loading page {page_num}...")
                    # Click "Next" button using JavaScript postback (more reliable)
                    try:
                        # First check if Next button exists
                        next_exists = self.driver.execute_script("""
                            var links = document.querySelectorAll('a[href*="Page$Next"]');
                            return links.length > 0;
                        """)
                        
                        if not next_exists:
                            print("[!] No 'Next' button found - reached last page")
                            break
                        
                        # Execute the postback JavaScript directly
                        print("[+] Clicking 'Next' button via JavaScript...")
                        self.driver.execute_script("__doPostBack('gvContractors','Page$Next')")
                        time.sleep(4)  # Wait for page to load
                        
                    except Exception as e:
                        print(f"[!] Error clicking Next button: {e}")
                        break
                
                # Parse the page
                soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                
                # Debug: Check if table exists
                table = soup.find('table', {'id': 'gvContractors'})
                if not table:
                    print(f"[!] ERROR: Results table 'gvContractors' not found in page source!")
                    print(f"[!] Page title: {self.driver.title}")
                    consecutive_empty_pages += 1
                    if consecutive_empty_pages >= 2:
                        break
                    page_num += 1
                    continue
                
                # Find contractor listings using NICEIC structure
                # Company names are in: <span class="lblName black">
                name_elements = soup.find_all('span', {'class': 'lblName'})
                
                if len(name_elements) == 0:
                    consecutive_empty_pages += 1
                    print(f"[!] No business names found on page {page_num}")
                    print(f"[!] Table exists but no <span class='lblName'> elements found")
                    # Debug: show what's in the table
                    rows = table.find_all('tr')
                    print(f"[!] Table has {len(rows)} rows")
                    if consecutive_empty_pages >= 2:
                        print(f"[!] No results for 2 consecutive pages, stopping")
                        break
                    page_num += 1
                    continue
                
                consecutive_empty_pages = 0
                print(f"[+] Found {len(name_elements)} contractors on page {page_num}")
                page_results = 0
                
                for name_elem in name_elements:
                    try:
                        # Extract business name
                        business_name = name_elem.get_text(strip=True)
                        
                        if not business_name or len(business_name) < 3:
                            continue
                        
                        name_normalized = business_name.lower().strip()
                        if name_normalized in seen_names:
                            continue
                        
                        seen_names.add(name_normalized)
                        data = {'business_name': business_name}
                        
                        # Find the parent row/container for this contractor
                        parent = name_elem.find_parent('tr')
                        if not parent:
                            parent = name_elem.find_parent('div', {'class': re.compile(r'contractor|row', re.I)})
                        
                        if parent:
                            # Extract address from data-address attribute (it's HTML-encoded!)
                            address_button = parent.find('span', {'class': 'AddressButton'})
                            if address_button and address_button.get('data-address'):
                                # Get the HTML-encoded data and decode it
                                encoded_data = address_button.get('data-address', '')
                                decoded_html = html.unescape(encoded_data)
                                
                                # Parse the decoded HTML
                                address_soup = BeautifulSoup(decoded_html, 'html.parser')
                                
                                # Extract address parts (spans without links)
                                address_parts = []
                                for span in address_soup.find_all('span', recursive=False):
                                    # Skip if it contains links (phone/email/website)
                                    if not span.find('a'):
                                        text = span.get_text(strip=True)
                                        if text:
                                            address_parts.append(text)
                                
                                if address_parts:
                                    data['address'] = ', '.join(address_parts)
                                
                                # Extract phone
                                phone_link = address_soup.find('a', {'href': re.compile(r'^tel:')})
                                if phone_link:
                                    data['phone'] = phone_link.get_text(strip=True)
                                
                                # Extract email
                                email_link = address_soup.find('a', {'href': re.compile(r'^mailto:')})
                                if email_link:
                                    data['email'] = email_link.get('href', '').replace('mailto:', '')
                                
                                # Extract website
                                website_link = address_soup.find('a', {'href': re.compile(r'^http'), 'target': '_blank'})
                                if website_link:
                                    website = website_link.get('href', '')
                                    if website and website != 'http://':
                                        data['website'] = website
                            
                            # Extract distance
                            distance_div = parent.find('div', {'class': 'distance'})
                            if distance_div:
                                distance_link = distance_div.find('a')
                                if distance_link:
                                    distance_text = distance_link.get_text(strip=True)
                                    data['distance_miles'] = distance_text
                            
                            # Extract schemes/certifications
                            schemes = []
                            scheme_links = parent.find_all('a', {'class': 'schemes-title'})
                            for scheme_link in scheme_links:
                                scheme_name = scheme_link.get_text(strip=True)
                                if scheme_name and len(scheme_name) > 5:
                                    schemes.append(scheme_name)
                            
                            if schemes:
                                data['schemes'] = ' | '.join(schemes)
                            
                            # Extract coordinates from map button (if available)
                            map_button = parent.find('a', {'onclick': re.compile(r'mapLoad')})
                            if map_button:
                                onclick = map_button.get('onclick', '')
                                # Extract coordinates: mapLoad(51.505780,-0.137824,...)
                                coord_match = re.search(r'mapLoad\(([-\d.]+),([-\d.]+),', onclick)
                                if coord_match:
                                    data['latitude'] = coord_match.group(1)
                                    data['longitude'] = coord_match.group(2)
                        
                        data['postcode_searched'] = postcode
                        data['source'] = 'NICEIC'
                        data['verified'] = 'NICEIC Certified'
                        
                        electricians.append(data)
                        page_results += 1
                        print(f"  [{len(electricians)}] {business_name}")
                        if 'address' in data:
                            print(f"      Address: {data['address']}")
                        if 'phone' in data:
                            print(f"      Phone: {data['phone']}")
                        if 'email' in data:
                            print(f"      Email: {data['email']}")
                        if 'website' in data:
                            print(f"      Website: {data['website']}")
                        if 'distance_miles' in data:
                            print(f"      Distance: {data['distance_miles']} miles")
                        if 'schemes' in data:
                            print(f"      Certifications: {data['schemes']}")
                        
                    except Exception as e:
                        continue
                
                print(f"[+] Page {page_num}: Extracted {page_results} new businesses (Total: {len(electricians)})")
                
                # Stop if no new results
                if page_results == 0:
                    print(f"[!] No new unique businesses found on page {page_num}, stopping")
                    break
                
                page_num += 1
            
            print(f"\n[+] NICEIC: Extracted {len(electricians)} NICEIC-certified electricians from {page_num} page(s)")
            
            # Switch back to default content
            try:
                self.driver.switch_to.default_content()
                print("[+] Switched back to main page context")
            except:
                pass
            
        except Exception as e:
            print(f"[X] Error searching NICEIC: {e}")
            import traceback
            traceback.print_exc()
            # Make sure we switch back to default content
            try:
                self.driver.switch_to.default_content()
            except:
                pass
        
        return electricians
    
    def remove_duplicates(self):
        """
        Remove duplicate entries based on business name, phone, or email.
        Keeps the first occurrence of each unique business.
        """
        if not self.results:
            return
        
        original_count = len(self.results)
        seen = set()
        unique_results = []
        
        for record in self.results:
            # Create unique identifier from normalized business name, phone, and email
            name = record.get('business_name', '').lower().strip()
            phone = record.get('phone', '').strip()
            email = record.get('email', '').lower().strip()
            
            # Create identifier tuple (use any available identifier)
            identifier = (name, phone, email)
            
            if identifier not in seen:
                seen.add(identifier)
                unique_results.append(record)
        
        duplicates_removed = original_count - len(unique_results)
        
        if duplicates_removed > 0:
            print(f"[+] Removed {duplicates_removed} duplicate(s)")
            print(f"[+] Unique records: {len(unique_results)} (was {original_count})")
        else:
            print(f"[+] No duplicates found - all {original_count} records are unique")
        
        self.results = unique_results
    
    def save_to_csv(self, filename='niceic_electricians.csv', remove_duplicates=True):
        """
        Save results to CSV file
        
        Args:
            filename: Output CSV filename
            remove_duplicates: If True, removes duplicates before saving (default: True)
        """
        if not self.results:
            print("[!] No results to save")
            return None
        
        # Remove duplicates if requested
        if remove_duplicates:
            self.remove_duplicates()
        
        df = pd.DataFrame(self.results)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"[+] Saved {len(self.results)} records to {filename}")
        return filename
    
    def print_summary(self):
        """Print summary statistics"""
        if not self.results:
            print("[!] No results to summarize")
            return
        
        print("\n" + "="*70)
        print("SCRAPING SUMMARY")
        print("="*70)
        print(f"Total Records: {len(self.results)}")
        print(f"Unique Businesses: {len(set(r['business_name'] for r in self.results))}")
        print(f"Records with Phone: {sum(1 for r in self.results if 'phone' in r and r['phone'])}")
        print(f"Records with Email: {sum(1 for r in self.results if 'email' in r and r['email'])}")
        print(f"Records with Website: {sum(1 for r in self.results if 'website' in r and r['website'])}")
        print(f"Records with Address: {sum(1 for r in self.results if 'address' in r and r['address'])}")
        print("="*70)
    
    def close(self):
        """Close the browser"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass


if __name__ == "__main__":
    # Test with SW1A 1AA
    postcode = 'SW1A 1AA'
    
    print(f"[+] Testing NICEIC scraper with: {postcode}")
    print("[+] This will scrape NICEIC-certified electricians")
    print("[+] All results are verified and registered professionals\n")
    
    scraper = NICEICElectricianScraper(headless=False)
    
    try:
        results = scraper.search_niceic(postcode)
        scraper.results = results
        
        if results:
            print(f"\n[+] Found {len(results)} NICEIC-certified electricians!")
            print("\nSample results (first 3):")
            for i, biz in enumerate(results[:3], 1):
                print(f"\n{i}. {biz['business_name']}")
                if 'phone' in biz:
                    print(f"   Phone: {biz['phone']}")
                if 'address' in biz:
                    print(f"   Address: {biz['address'][:60]}...")
                if 'verified' in biz:
                    print(f"   Certification: {biz['verified']}")
            
            filename = scraper.save_to_csv()
            scraper.print_summary()
        else:
            print("[!] No results found")
    
    finally:
        scraper.close()
        print("\n[+] Done!")

