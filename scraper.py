import time
import random
import json
import requests
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
import re

DATA_FILE = "trend_data.json"

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'
}

# 1. 구글
def fetch_google_trends():
    try:
        url = "https://trends.google.com/trending/rss?geo=KR"
        
        res = requests.get(url, headers=HEADERS, timeout=10)
        
        if res.status_code != 200:
            return [f"구글 접속 실패 (코드: {res.status_code})"] * 10
            
        root = ET.fromstring(res.text)
        
        trends = []
        for item in root.findall('.//item'):
            title_elem = item.find('title')
            if title_elem is not None and title_elem.text:
                trends.append(title_elem.text.strip())
                
        while len(trends) < 10:
            trends.append("수집 대기 중...")
            
        return trends[:10]
        
    except Exception as e:
        print(f"구글 RSS 파싱 에러: {e}")
        return ["구글 수집 오류"] * 10

# 2. 네이트
def fetch_nate_trends():
    try:
        url = "https://www.nate.com/js/data/jsonLiveKeywordDataV1.js"
        res = requests.get(url, headers=HEADERS, timeout=5)
        res.encoding = 'euc-kr' 
        
        text = res.text
        start = text.find('[')
        end = text.rfind(']') + 1
        json_data = json.loads(text[start:end])
        
        return [item[4] for item in json_data[:10]]
        
    except Exception as e:
        print(f"네이트 에러: {e}")
        return ["네이트 수집 오류"] * 10

# 3. 줌(Zum)
def fetch_zum_trends():
    try:
        url = "https://zum.com"
        res = requests.get(url, headers=HEADERS, timeout=5)
        soup = BeautifulSoup(res.text, 'html.parser')
        
        keywords = soup.select('.issue-word-list__link')
        
        result = []
        for k in keywords:
            raw_text = k.text.strip()
            
            clean_word = re.sub(r'^\d+', '', raw_text)
            clean_word = re.sub(r'\s\d+$', '', clean_word)
            
            if clean_word:
                result.append(clean_word)
                
        return result[:10] if result else ["줌 데이터 구조 변경됨"] * 10
        
    except Exception as e:
        print(f"줌 에러: {e}")
        return ["줌 수집 오류"] * 10

# 4. 다음(투데이 버블)
def fetch_daum_trends():
    driver = None
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.service import Service
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from webdriver_manager.chrome import ChromeDriverManager
        from bs4 import BeautifulSoup
        
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36')
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        driver.get("https://search.daum.net/search?w=tot&q=투데이버블")
        
        WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, '.list_trend .txt_keyword'))
        )
        
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        keywords = soup.select('.list_trend .txt_keyword')
        
        trends = []
        for k in keywords:
            word = k.text.strip()
            if word and word not in trends:
                trends.append(word)
                
        driver.quit()
        
        while len(trends) < 10:
            trends.append("수집 대기 중...")
            
        return trends[:10]
        
    except Exception as e:
        print(f"다음 투데이 버블 셀레니움 에러: {e}")
        if driver:
            driver.quit()
        return ["다음 수집 오류"] * 10

# 5. 시그널
def fetch_signal_trends():
    try:
        url = "https://api.signal.bz/news/realtime"
        
        res = requests.get(url, headers=HEADERS, timeout=5)
        
        data = res.json()
        
        top_list = data.get('top10', [])
        
        trends = []
        for item in top_list:
            keyword = item.get('keyword')
            if keyword:
                trends.append(keyword)
        
        while len(trends) < 10:
            trends.append("수집 대기 중...")
            
        return trends[:10]
        
    except Exception as e:
        print(f"시그널 API 파싱 에러: {e}")
        return ["시그널 수집 오류"] * 10

def run_crawler():
    while True:
        print("포털 데이터 수집을 시작합니다...")
        
        trend_data = {
            "google": fetch_google_trends(),
            "nate": fetch_nate_trends(),
            "zum": fetch_zum_trends(),
            "signal": fetch_signal_trends(),
            "daum": fetch_daum_trends()
        }
        
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(trend_data, f, ensure_ascii=False)
            
        sleep_time = random.randint(70, 200)
        print(f"수집 완료! 다음 수집까지 {sleep_time}초 대기합니다.")
        time.sleep(sleep_time)

if __name__ == "__main__":
    run_crawler()