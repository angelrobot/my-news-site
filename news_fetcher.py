import os
import requests
import datetime
from pathlib import Path
import openai

# ===== 設定 =====
BING_API_KEY = os.getenv("BING_API_KEY")  # Bing News Search API
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
NEWS_QUERY = "world news"
NUM_ARTICLES = 5

openai.api_key = OPENAI_API_KEY

def fetch_news():
    url = f"https://api.bing.microsoft.com/v7.0/news/search?q={NEWS_QUERY}&count={NUM_ARTICLES}&mkt=en-US"
    headers = {"Ocp-Apim-Subscription-Key": BING_API_KEY}
    res = requests.get(url, headers=headers)
    res.raise_for_status()
    data = res.json()
    return [
        {
            "title": article["name"],
            "url": article["url"],
            "description": article.get("description", ""),
            "provider": article["provider"][0]["name"]
        }
        for article in data["value"]
    ]

def summarize_text(text):
    prompt = f"Summarize the following news in Japanese within 200 characters:\n\n{text}"
    resp = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    return resp["choices"][0]["message"]["content"]

def save_as_markdown(news_list):
    date_str = datetime.date.today().isoformat()
    md_dir = Path("content/news")
    md_dir.mkdir(parents=True, exist_ok=True)

    for i, news in enumerate(news_list, start=1):
        summary = summarize_text(news["description"] or news["title"])
        md_content = f"""---
title: "{news['title']}"
date: {date_str}
---

{summary}

[Read original article]({news['url']})  
*Source: {news['provider']}*
"""
        md_file = md_dir / f"{date_str}-{i}.md"
        md_file.write_text(md_content, encoding="utf-8")

if __name__ == "__main__":
    news_list = fetch_news()
    save_as_markdown(news_list)
