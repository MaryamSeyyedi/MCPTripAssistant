import os
from dotenv import load_dotenv

from tavily import TavilyClient


load_dotenv()

tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


def tavily_search(query):
    
    response = tavily_client.search(
        query=query,
        max_results=5
    )
    
    results = []
    for i, r in enumerate(response["results"], 1):
        title = r.get("title", "Unknown")
        snippet = r.get("content", "")
        url = r.get("url", "")
        
        if len(snippet) > 300:
            snippet = snippet[:300].rsplit(" ", 1)[0] + "..."
            
        results.append(f"{i}. **{title}**\n   {url}\n   {snippet}")
        
    return "\n\n".join(results)