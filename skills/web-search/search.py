"""Web search tool using SearXNG meta-search engine"""

import os
import requests
from typing import List, Dict


def execute(
    query: str,
    num_results: int = 5,
    categories: str = "general"
) -> str:
    """
    Search the web using SearXNG meta-search engine
    
    SearXNG is a privacy-friendly free metasearch engine that
    aggregates results from multiple search engines and databases.
    
    Args:
        query: Search query
        num_results: Number of results to return (default: 5)
        categories: Search categories (default: "general")
                   Options: general, news, social, images, videos, music, it, science
    
    Returns:
        Formatted search results
    """
    # Get SearXNG instance URL from config or environment
    searxng_url = os.environ.get(
        "SEARXNG_URL",
        "https://searx.be"  # Public instance fallback
    )
    
    # Remove trailing slash
    searxng_url = searxng_url.rstrip("/")
    
    # API endpoint
    search_url = f"{searxng_url}/search"
    
    # Parameters
    params = {
        "q": query,
        "format": "json",
        "categories": categories,
        "language": "en",
    }
    
    # Headers
    headers = {
        "User-Agent": "TinyClaw/1.0 (Privacy-Friendly Search Client)",
        "Accept": "application/json",
    }
    
    try:
        # Make request
        response = requests.get(
            search_url,
            params=params,
            headers=headers,
            timeout=10
        )
        response.raise_for_status()
        
        # Parse JSON results
        data = response.json()
        
        results = data.get("results", [])
        
        if not results:
            return "No results found."
        
        # Format results
        formatted = []
        for i, result in enumerate(results[:num_results], 1):
            title = result.get("title", "No title")
            url = result.get("url", "")
            content = result.get("content", "")
            
            # Format each result
            formatted_result = f"{i}. **{title}**"
            if content:
                formatted_result += f"\n   {content}"
            if url:
                formatted_result += f"\n   🔗 {url}"
            
            formatted.append(formatted_result)
        
        # Add search info
        info = f"Found {len(results)} results from {searxng_url}\n\n"
        
        return info + "\n\n".join(formatted)
        
    except requests.exceptions.Timeout:
        return f"Search timeout. The SearXNG instance ({searxng_url}) may be slow or unavailable."
    except requests.exceptions.ConnectionError:
        return f"Cannot connect to SearXNG instance: {searxng_url}\n\nTry setting a different instance:\nexport SEARXNG_URL=https://another-searx-instance.org"
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 403:
            return f"Access forbidden by {searxng_url}\n\nJSON format may not be enabled on this instance.\nTry a different SearXNG instance."
        return f"HTTP error: {e.response.status_code}"
    except requests.exceptions.RequestException as e:
        return f"Search failed: {type(e).__name__}: {e}"
    except ValueError as e:
        return f"Failed to parse JSON response: {e}"


def get_available_instances() -> str:
    """Get list of public SearXNG instances"""
    return """
## Public SearXNG Instances

You can use these public instances or run your own:

- https://searx.be (Belgium)
- https://searx.tiekoetter.com (Germany)
- https://search.ononoki.org (Japan)
- https://searx.si (Slovenia)
- https://search.sapti.me (India)

## Self-hosted

Run your own SearXNG instance:
```bash
docker run -d -p 8080:8080 searxng/searxng
export SEARXNG_URL=http://localhost:8080
```

For more instances, see: https://searx.space
"""
