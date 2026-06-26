# -*- coding: utf-8 -*-
import requests
from bs4 import BeautifulSoup
import time
import json

print("鑴氭湰鍚姩...")

# 缁村熀鐧剧瀹樻柟寤鸿鎻愪緵鏈夋剰涔夌殑 User-Agent锛屽寘鍚仈绯讳俊鎭?
HEADERS = {
    'User-Agent': 'MyKnowledgeAssistant/1.0 (https://example.com; contact@example.com)'
}

def fetch_wikipedia_articles(titles, save_path='wiki_docs.jsonl'):
    print("寮€濮嬫姄鍙?..")
    base_raw_url = "https://en.wikipedia.org/w/index.php"
    
    with open(save_path, 'w', encoding='utf-8') as f:
        for idx, title in enumerate(titles, 1):
            print(f"[{idx}/{len(titles)}] 姝ｅ湪鎶撳彇: {title}")
            raw_text = ""
            success = False

            # 绛栫暐1锛氬皾璇曠洿鎺ヨ幏鍙?HTML 椤甸潰锛堥€氬父鏇村瀹癸級
            try:
                page_url = f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}"
                print(f"  灏濊瘯 HTML 椤甸潰: {page_url}")
                page_response = requests.get(page_url, headers=HEADERS, timeout=15)
                if page_response.status_code == 200:
                    soup = BeautifulSoup(page_response.content, 'html.parser')
                    content_div = soup.find('div', {'id': 'mw-content-text'})
                    if content_div:
                        # 绉婚櫎寮曠敤绛夊櫔澹?
                        for sup in content_div.find_all('sup'):
                            sup.decompose()
                        raw_text = content_div.get_text(strip=True)
                        success = True
                        print(f"  鉁?鎴愬姛浠?HTML 鎶撳彇")
                    else:
                        print(f"  鈿狅笍 鏈壘鍒板唴瀹瑰尯鍩?)
            except Exception as e:
                print(f"  鈿狅笍 HTML 鎶撳彇澶辫触: {e}")

            # 濡傛灉 HTML 澶辫触锛屽皾璇?raw 鎺ュ彛锛堝鐢級
            if not success:
                try:
                    print(f"  灏濊瘯 raw 鎺ュ彛...")
                    params = {'action': 'raw', 'format': 'json', 'title': title}
                    response = requests.get(base_raw_url, params=params, headers=HEADERS, timeout=10)
                    if response.status_code == 200:
                        data = response.json()
                        raw_text = data.get('parse', {}).get('wikitext', {}).get('*', '')
                        if raw_text:
                            success = True
                            print(f"  鉁?鎴愬姛浠?raw 鎶撳彇")
                        else:
                            print(f"  鈿狅笍 raw 杩斿洖绌哄唴瀹?)
                    else:
                        print(f"  鈿狅笍 raw 杩斿洖鐘舵€佺爜 {response.status_code}")
                except Exception as e:
                    print(f"  鉂?raw 鎶撳彇寮傚父: {e}")

            # 淇濆瓨缁撴灉
            if success and raw_text and len(raw_text) > 100:
                doc = {"id": title, "title": title, "text": raw_text[:5000]}
                f.write(json.dumps(doc, ensure_ascii=False) + '\n')
                print(f"  鉁?鎴愬姛鎶撳彇: {title} (闀垮害 {len(raw_text)})")
            else:
                print(f"  鉂?鏈兘鎶撳彇: {title} (鍐呭澶煭鎴栧け璐?")

            # 銆愭牳蹇冧慨鏀广€戝鍔犻棿闅旇嚦 5 绉掞紝閬靛畧缁村熀鐧剧鏈哄櫒浜虹瓥鐣?
            time.sleep(5)

    print(f"鎶撳彇瀹屾垚锛佺粨鏋滃凡淇濆瓨鑷?{save_path}")

if __name__ == "__main__":
    wiki_titles = [
        "Artificial intelligence", "Machine learning", "Deep learning", "Neural network",
        "Natural language processing", "Computer vision", "Robotics", "Data science",
        "Big data", "Cloud computing", "Internet of things", "Cybersecurity",
        "Blockchain", "Cryptocurrency", "Quantum computing", "Nanotechnology",
        "Biotechnology", "Genetic engineering", "Renewable energy", "Climate change",
        "Global warming", "Solar power", "Wind power", "Electric vehicle",
        "Space exploration", "Mars", "International Space Station", "Telescope",
        "Black hole", "Theory of relativity"
    ]
    fetch_wikipedia_articles(wiki_titles)