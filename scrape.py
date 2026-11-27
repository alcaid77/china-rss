
import requests
from bs4 import BeautifulSoup
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
import time

BASE = "https://www.zaobao.com.sg"
URL = BASE + "/news/china"

headers = {
    "User-Agent": "Mozilla/5.0"
}

def get_text(url):
    try:
        r = requests.get(url, headers=headers, timeout=20)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        desc = soup.find("meta", attrs={"name": "description"})
        if desc and desc.get("content"):
            return desc["content"].strip()
        paragraphs = soup.find_all("p")
        for p in paragraphs:
            text = p.get_text(" ", strip=True)
            if len(text) > 40:
                return text
    except Exception:
        pass
    return ""

response = requests.get(URL, headers=headers, timeout=20)
response.raise_for_status()
soup = BeautifulSoup(response.text, "html.parser")

items = []
seen = set()

for a in soup.find_all("a", href=True):
    href = a["href"]
    title = a.get_text(" ", strip=True)

    if "/news/china/" not in href or not title or href in seen:
        continue

    seen.add(href)
    if href.startswith("/"):
        href = BASE + href

    items.append((title, href))

    if len(items) >= 15:
        break

rss = ET.Element("rss", version="2.0")
channel = ET.SubElement(rss, "channel")
ET.SubElement(channel, "title").text = "联合早报中国新闻"
ET.SubElement(channel, "link").text = URL
ET.SubElement(channel, "description").text = "联合早报中国新闻自动更新 RSS"
ET.SubElement(channel, "lastBuildDate").text = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S GMT")

for title, link in items:
    item = ET.SubElement(channel, "item")
    ET.SubElement(item, "title").text = title
    ET.SubElement(item, "link").text = link
    ET.SubElement(item, "guid").text = link
    ET.SubElement(item, "description").text = get_text(link)
    time.sleep(0.5)

ET.indent(rss, space="  ")
ET.ElementTree(rss).write("china.xml", encoding="utf-8", xml_declaration=True)

print(f"成功生成 RSS，共 {len(items)} 条新闻")
