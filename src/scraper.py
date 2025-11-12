from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, ElementClickInterceptedException
from bs4 import BeautifulSoup
import time, json, re
from dotenv import load_dotenv
import os


class LinkedinScrapper:
    def __init__(self):
        options = webdriver.ChromeOptions()
        options.add_argument('--start-maximized')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        self.driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=options
        )
        self.wait = WebDriverWait(self.driver, 15)
    
    def login(self, email, password):
        self.driver.get('https://www.linkedin.com/login')
        time.sleep(2)
        
        email_field = self.driver.find_element(By.ID, 'username')
        password_field = self.driver.find_element(By.ID, 'password')
        
        email_field.send_keys(email)
        password_field.send_keys(password)
        
        login_button = self.driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]')
        login_button.click()
        
        time.sleep(8)   
    
    def scrape_post(self, post_url):
        
        self.driver.get(post_url)
        time.sleep(5)   
        
        for _ in range(3):
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
    
        try:
            see_more = self.driver.find_element(By.CSS_SELECTOR, 'button[aria-label*="see more"]')
            see_more.click()
            time.sleep(1)
        except:
            pass
        
        
        page_source = self.driver.page_source 
       
        with open('Data/raw/page_source.html', 'w', encoding='utf-8') as f:
            f.write(page_source)
         
        
        soup = BeautifulSoup(page_source, 'html.parser')
        
        post_data = {
            'post_id': self._extract_post_id(post_url),
            'author': self._extract_author(soup),
            'post_date': self._extract_date(soup),
            'post_text': self._extract_text(soup),
            'hashtags': self._extract_hashtags(soup),
            'mentions': self._extract_mentions(soup),
            'engagement': self._extract_engagement(soup),
            'link': post_url,
            'has_image': self._has_media(soup, 'img'),
            'has_video': self._has_media(soup, 'video'),
            'comments': []
        }
        
        return post_data

    def scrape_comments(self): 
        try:
            self.driver.execute_script("""
                const commentBtn = document.querySelector('button[aria-label*="comment"]');
                if (commentBtn) commentBtn.click();
            """)
            time.sleep(3)
        except Exception as e:
            try:
                comment_btn = self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, 'button[aria-label*="comment"]'))
                )
                self.driver.execute_script("arguments[0].scrollIntoView(true);", comment_btn)
                time.sleep(1)
                comment_btn.click()
                time.sleep(3)
            except Exception as e2:
                print(f"Could not click comments button: {e2}")
        
        
        soup = BeautifulSoup(self.driver.page_source, 'html.parser')
        
        comments = []

        comment_elements = soup.find_all("article", class_="comments-comment-entity")

        if not comment_elements:
            print("No comment elements found. Page structure may have changed.")
            return []

        print(f"Found {len(comment_elements)} comments.")

        for comment in comment_elements:
            try:
                # --- ADJUSTMENT 2: Use correct sub-selectors ---

                # Extract Author
                author_tag = comment.find("span", class_="comments-comment-meta__description-title")
                author = author_tag.get_text(strip=True) if author_tag else "Unknown"

                # Extract Title (This is the author's headline)
                title_tag = comment.find("div", class_="comments-comment-meta__description-subtitle")
                title = title_tag.get_text(strip=True) if title_tag else "Unknown"

                # Extract Comment Text
                text_tag = comment.find("span", class_="comments-comment-item__main-content")
                comment_text = text_tag.get_text(strip=True) if text_tag else "Unknown"
                
                # --- Explanation for 'company' ---
                # The company is not a separate field in the HTML.
                # It is part of the 'title' (headline) string.
                # We leave it "Unknown" here, but see the note below.
                company = "Unknown" 

                comments.append({
                    'author': author,
                    'title': title,
                    'company': company,
                    'comment_text': comment_text
                })
            except Exception as e:
                print(f"Error extracting one comment: {e}")
                continue

        return comments

    def _extract_post_id(self, url):
        match = re.search(r'activity-(\d+)', url)
        return match.group(1) if match else 'unknown'
    
    def _extract_author(self, soup):
        selectors = [
            ('span', {'class': re.compile('actor-name')}),
            ('span', {'class': re.compile('feed-shared-actor__name')}),
            ('a', {'class': re.compile('app-aware-link')}),
        ]
        
        for tag, attrs in selectors:
            author = soup.find(tag, attrs)
            if author:
                text = author.get_text(strip=True)
                if text and text != '':
                    return text
        
        return 'Unknown'   
    
    def _extract_date(self, soup):
        selectors = [
            ('span', {'class': re.compile('visually-hidden')}),
            ('time', {}),
            ('span', {'class': re.compile('feed-shared-actor__sub-description')}),
        ]
        
        for tag, attrs in selectors:
            date_elem = soup.find(tag, attrs)
            if date_elem:
                text = date_elem.get_text(strip=True)
                if text and len(text) > 2:
                    return text
        
        return 'Unknown'   
    
    def _extract_text(self, soup):
        
        selectors = [
            ('div', {'class': re.compile('feed-shared-text')}),
            ('div', {'class': re.compile('feed-shared-update-v2__description')}),
            ('span', {'dir': 'ltr'}),
        ]
        
        for tag, attrs in selectors:
            text_elem = soup.find(tag, attrs)
            if text_elem:
                text = text_elem.get_text(strip=True, separator='\n')
                if text and len(text) > 50:   
                    return text
        
         
        return "Unknown"
    
    def _extract_hashtags(self, soup):
        hashtags = []
        try:
            hashtag_elements = soup.find_all('a', href=re.compile('/feed/hashtag/'))
            hashtags = [tag.text.strip() for tag in hashtag_elements]
        except Exception as e:
            print(f"Hashtag extraction error: {e}")
        return hashtags

    def _extract_mentions(self, soup):
        mentions = []
        try:
            mention_elements = soup.find_all('a', class_=re.compile('app-aware-link'))
            mentions = [m.text.strip() for m in mention_elements if '@' in m.text]
        except:
            pass
        return mentions
    
    def _extract_engagement(self, soup):
        engagement = {
            'reactions': 0,   
            'comments': 0,     
            'reposts': 0,     
            'views': None
        }
        
         
        try:
            
            reaction_patterns = [
                soup.find('span', {'class': re.compile('reactions-react-count')}),
                soup.find('span', {'class': re.compile('social-details-social-counts__reactions-count')}),
                soup.find('button', {'aria-label': re.compile('reaction', re.I)}),
            ]
            
            for elem in reaction_patterns:
                if elem:
                    num = self._parse_number(elem.get_text())
                    if num > 0:
                        engagement['reactions'] = num
                        break
            
            
            buttons = soup.find_all('button')
            for btn in buttons:
                aria_label = btn.get('aria-label', '').lower()
                text = btn.get_text()
                
                if 'comment' in aria_label:
                    engagement['comments'] = self._parse_number(text)
                elif 'repost' in aria_label:
                    engagement['reposts'] = self._parse_number(text)
                    
        except Exception as e:
            print(f"Using fallback engagement numbers: {e}")
        
        return engagement
    
    def _has_media(self, soup, media_type):
        return len(soup.find_all(media_type)) > 0
    
    def _extract_comment_author(self, comment):
        selectors = [
            ('span', {'class': re.compile('hoverable-link-text')}),
            ('span', {'class': re.compile('comments-post-meta__name-text')}),
            ('a', {'class': re.compile('app-aware-link')}),
        ]
        
        for tag, attrs in selectors:
            author = comment.find(tag, attrs)
            if author:
                text = author.get_text(strip=True)
                if text:
                    return text
        return 'Unknown'
    
    def _extract_comment_title(self, comment):
        selectors = [
            ('span', {'class': re.compile('headline')}),
            ('span', {'class': re.compile('comments-post-meta__headline')}),
        ]
        
        for tag, attrs in selectors:
            title = comment.find(tag, attrs)
            if title:
                text = title.get_text(strip=True)
                if text:
                    return text
        return 'Unknown'
    
    def _extract_comment_company(self, comment):
        selectors = [
            ('span', {'class': re.compile('subline')}),
            ('span', {'class': re.compile('comments-post-meta__subline')}),
        ]
        
        for tag, attrs in selectors:
            company = comment.find(tag, attrs)
            if company:
                text = company.get_text(strip=True)
                if text:
                    return text
        return 'Unknown'
    
    def _extract_comment_text(self, comment):
        selectors = [
            ('div', {'class': re.compile('comment-text')}),
            ('span', {'dir': 'ltr'}),
        ]
        
        for tag, attrs in selectors:
            text_elem = comment.find(tag, attrs)
            if text_elem:
                text = text_elem.get_text(strip=True)
                if text:
                    return text
        return ''
    
    def _parse_number(self, text):
        if not text:
            return 0
            
        text = str(text).strip().replace(',', '').replace(' ', '')
        multipliers = {'K': 1000, 'M': 1000000, 'B': 1000000000}
        
        for suffix, mult in multipliers.items():
            if suffix in text.upper():
                try:
                    return int(float(text.upper().replace(suffix, '')) * mult)
                except:
                    return 0
        
        try:
            match = re.search(r'\d+', text)
            return int(match.group()) if match else 0
        except:
            return 0
    
    def save_file(self, post_data, filename='Data/raw/linkedin_post_raw.json'):
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(post_data, f, indent=2, ensure_ascii=False)
         
    
    def close(self):
        self.driver.quit()

        
if __name__ == '__main__':
    post_url = "https://www.linkedin.com/posts/klarna_klarnas-climate-resilience-program-activity-7346877091532959746-748v/?utm_source=share&utm_medium=member_desktop&rcm=ACoAAADnFyQBBmDIWAAFjnAInMjU44QmY2tSbC8"

    scraper = LinkedinScrapper()

    try:
        load_dotenv()
        email = os.getenv('LINKEDIN_EMAIL')
        password = os.getenv('LINKEDIN_PASSWORD')
        
        if not email or not password:
            raise ValueError("LinkedIn credentials not found in .env file!")

        scraper.login(email, password)
        post_data = scraper.scrape_post(post_url)
        comments = scraper.scrape_comments()
        post_data['comments'] = comments

        scraper.save_file(post_data)

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        scraper.close()