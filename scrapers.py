#Async scraping from news sites
import httpx
from bs4 import BeautifulSoup
import asyncio
from typing import List
from models import NewsArticle

async def scrape_timesofindia() -> List[NewsArticle]:
    async with httpx.AsyncClient() as client:
        resp = await client.get("https://timesofindia.indiatimes.com/")
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        articles = []
        for item in soup.select('.top-story a, .latest-news a')[:10]:
            title = item.get_text().strip()
            url = item.get('href', '')
            if title and url:
                articles.append(NewsArticle(
                    title=title,
                    url=url,
                    source="Times of India"
                ))
        return articles

async def scrape_thehindu() -> List[NewsArticle]:
    async with httpx.AsyncClient() as client:
        resp = await client.get("https://www.thehindu.com/")
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        articles = []
        for item in soup.select('h3 a, .story h2 a')[:10]:
            title = item.get_text().strip()
            url = item.get('href', '')
            if title and url:
                articles.append(NewsArticle(
                    title=title,
                    url=url,
                    source="The Hindu"
                ))
        return articles

# Add more: indianexpress.com, hindustantimes.com
