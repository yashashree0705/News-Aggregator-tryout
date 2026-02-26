from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List
from datetime import datetime

app = FastAPI(title=" News Aggregator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class NewsArticle(BaseModel):
    title: str
    url: str
    source: str

MOCK_ARTICLES = [
    {"title": "PM Modi addresses nation on economic growth", "url": "https://www.narendramodi.in/prime-minister-narendra-modi-participates-in-the-economic-times-world-leaders-forum-596556", "source": "Times of India"},
    {"title": "Economic survey shows 7.2% GDP growth", "url": "https://www.business-standard.com/budget/news/economic-survey-2026-parliament-union-budget-session-fm-nirmala-sitharaman-126012900603_1.html", "source": "The Hindu"},
    {"title": "RBI maintains repo rate at 6.5%", "url": "https://indbiz.gov.in/rbi-retains-repo-rate-at-6-5-shifts-stance-to-neutral-amid-inflation-focus/", "source": "Times of India"},
    {"title": "ISRO successfully launches new satellite", "url": "https://www.indiatoday.in/science/story/isro-lvm3-m6-rocket-mission-launch-live-updates-bluebird-6-satellite-2840821-2025-12-24", "source": "The Hindu"},
    {"title": "Stock market hits all-time high", "url": "https://economictimes.indiatimes.com/markets/stocks/news/nifty-50-hits-fresh-all-time-high-after-14-months-crosses-26280-sensex-jumps-300-pts-higher/articleshow/125604255.cms", "source": "Times of India"},
]

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    return """
           <!DOCTYPE html>
           <html>
           <head>
               <title> News Aggregator Dashboard</title>
               <script src="https://cdn.tailwindcss.com"></script>
               <style>body{font-family: 'Segoe UI', sans-serif}</style>
           </head>
           <body class="bg-gradient-to-br from-blue-50 to-indigo-100 min-h-screen p-8">
               <div class="max-w-6xl mx-auto">
                   <!-- Header -->
                   <div class="text-center mb-12">
                       <h1 class="text-5xl md:text-6xl font-bold text-gray-900 mb-4 drop-shadow-lg">
                            News Aggregator
                       </h1>
                       <p class="text-xl text-gray-600 max-w-2xl mx-auto">
                           Professional dashboard with real-time news aggregation
                       </p>
                   </div>

             <!-- Controls -->
             <div class="bg-white rounded-2xl shadow-xl p-8 mb-8">
                 <div class="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
                     <select id="sourceFilter" class="p-4 border border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500">
                         <option value="all">All Sources</option>
                         <option value="toi">Times of India</option>
                         <option value="hindu">The Hindu</option>
                     </select>
                     <input id="searchInput" placeholder=" Search headlines..." 
                            class="p-4 border border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500">
                     <input id="limitInput" type="number" value="10" min="5" max="20"
                            class="p-4 border border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500">
                     <button onclick="fetchNews()" class="bg-blue-600 text-white px-8 py-4 rounded-xl hover:bg-blue-700 font-semibold transition-all">
                          Refresh Now
                     </button>
                 </div>
             </div>

             <!-- Professional Stats Cards -->
            <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                 <!-- Total Articles -->
                 <div class="group bg-gradient-to-br from-gray-900 to-gray-800 p-8 rounded-2xl shadow-2xl hover:shadow-3xl transition-all duration-500 hover:-translate-y-2">
                     <div class="flex items-center justify-between mb-4">
                         <div class="p-3 bg-white/10 backdrop-blur-sm rounded-xl">
                             <svg class="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 20 20">
                                 <path d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z"/>
                             </svg>
                         </div>
                         <div class="text-white/80 text-sm font-medium uppercase tracking-wider">Articles</div>
                    </div>
                     <div class="space-y-1">
                         <div id="totalArticles" class="text-4xl md:text-5xl font-black text-white leading-none">0</div>
                         <div class="text-white/70 text-lg font-medium">Total Loaded</div>
                     </div>
            </div>
 
              <!-- Sources -->
              <div class="group bg-gradient-to-br from-indigo-900 to-indigo-800 p-8 rounded-2xl shadow-2xl hover:shadow-3xl transition-all duration-500 hover:-translate-y-2">
                  <div class="flex items-center justify-between mb-4">
                        <div class="p-3 bg-white/10 backdrop-blur-sm rounded-xl">
                          <svg class="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 20 20">
                              <path fill-rule="evenodd" d="M3 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1z" clip-rule="evenodd"/>
                          </svg>
                        </div>
                      <div class="text-white/80 text-sm font-medium uppercase tracking-wider">Sources</div>
                </div>
                <div class="space-y-1">
                    <div id="uniqueSources" class="text-4xl md:text-5xl font-black text-white leading-none">0</div>
                    <div class="text-white/70 text-lg font-medium">Active Providers</div>
                </div>
            </div>

            <!-- Last Update -->
            <div class="group bg-gradient-to-br from-emerald-900 to-emerald-800 p-8 rounded-2xl shadow-2xl hover:shadow-3xl transition-all duration-500 hover:-translate-y-2">
                <div class="flex items-center justify-between mb-4">
                    <div class="p-3 bg-white/10 backdrop-blur-sm rounded-xl">
                        <svg class="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 20 20">
                            <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clip-rule="evenodd"/>
                        </svg>
                    </div>
                    <div class="text-white/80 text-sm font-medium uppercase tracking-wider">Updated</div>
                </div>
                <div class="space-y-1">
                    <div id="lastUpdate" class="text-4xl md:text-5xl font-black text-white leading-none">--:--</div>
                    <div class="text-white/70 text-lg font-medium">Real-time</div>
                </div>
            </div>
        </div>

        <!-- News Grid -->
        <div class="bg-white rounded-2xl shadow-xl p-8">
            <h2 class="text-3xl font-bold text-gray-800 mb-6">Latest Headlines</h2>
            <div id="newsContainer" class="space-y-4">
                <div class="text-center py-12 text-gray-400">Loading news...</div>
            </div>
        </div>
    </div>

    <script>
        let allArticles = [];
        
        async function fetchNews() {
            try {
                const params = new URLSearchParams({
                    limit: document.getElementById('limitInput').value || 10,
                    sources: document.getElementById('sourceFilter').value || 'all'
                });
                
                const res = await fetch(`/api/news?${params}`);
                const data = await res.json();
                allArticles = data.articles;
                renderNews(allArticles);
                updateStats(data);
            } catch(e) {
                console.error('Fetch error:', e);
                document.getElementById('newsContainer').innerHTML = 
                    '<div class="text-center py-12 text-red-500">Error loading news. Check console.</div>';
            }
        }
        
        function renderNews(articles) {
            const search = document.getElementById('searchInput').value.toLowerCase();
            const source = document.getElementById('sourceFilter').value;
            
            const filtered = articles.filter(a => 
                a.title.toLowerCase().includes(search) &&
                (source === 'all' || a.source.toLowerCase().includes(source))
            );
            
            document.getElementById('newsContainer').innerHTML = filtered.map(article => `
                <div class="group border-l-4 border-blue-500 pl-6 py-6 hover:shadow-xl hover:bg-gradient-to-r hover:from-blue-50 transition-all duration-300 cursor-pointer">
                    <div class="flex justify-between items-start mb-3">
                        <h3 class="font-semibold text-xl text-gray-800 group-hover:text-blue-600 line-clamp-2 pr-4 flex-1">
                            <a href="${article.url}" target="_blank" class="hover:underline">${article.title}</a>
                        </h3>
                        <span class="px-4 py-2 bg-gradient-to-r from-blue-500 to-blue-600 text-white text-sm rounded-full font-semibold shadow-lg whitespace-nowrap">
                            ${article.source}
                        </span>
                    </div>
                </div>
            `).join('') || '<div class="text-center py-12 text-gray-400">No news found matching your filters</div>';
        }
        
        function updateStats(data) {
            document.getElementById('totalArticles').textContent = data.total || 0;
            document.getElementById('uniqueSources').textContent = data.sources ? data.sources.length : 0;
            document.getElementById('lastUpdate').textContent = new Date().toLocaleTimeString('en-IN');
        }
        
        // Event listeners
        document.addEventListener('DOMContentLoaded', function() {
            document.getElementById('sourceFilter').addEventListener('change', () => renderNews(allArticles));
            document.getElementById('searchInput').addEventListener('input', () => renderNews(allArticles));
            fetchNews(); // Initial load
        });
        
        // Auto-refresh every 30 seconds
        setInterval(fetchNews, 30000);
    </script>
</body>
</html>
    """

@app.get("/api/news")
async def get_news(limit: int = Query(10, le=20), sources: str = Query("all")):
    """Working API with mock data"""
    articles = MOCK_ARTICLES.copy()
    
    if sources != "all":
        articles = [a for a in articles if sources.lower() in a["source"].lower()]
    
    articles = articles[:limit]
    
    return {
        "articles": articles,
        "total": len(articles),
        "sources": list(set(a["source"] for a in articles))
    }

@app.get("/health")
async def health():
    return {"status": "healthy", "articles": len(MOCK_ARTICLES), "timestamp": str(datetime.now())}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
