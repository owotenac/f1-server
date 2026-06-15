import aiohttp
import requests
from urllib.request import urlparse
from cachetools import TTLCache
import hashlib
import json

# Create a cache with max 100 items, 1 hour TTL (3600 seconds)
api_cache = TTLCache(maxsize=100, ttl=3600)

def get_cache_key(url: str, customParams: dict | None) -> str:
    """Generate a stable cache key from URL + params."""
    normalized_params = json.dumps(
        customParams or {},
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        default=str,
    )
    return hashlib.md5(f"{url}|{normalized_params}".encode("utf-8")).hexdigest()

async def api_call(url: str, params: dict | None = None):
    """API call with caching support"""
    params = params or {}
    cache_key = get_cache_key(url, params)

    if cache_key in api_cache:
        print(f"Cache hit for {url} and {json.dumps(params, sort_keys=True)}")
        return {"status_code":200,"data":api_cache[cache_key], "cache_hit":True}

    print(f"Cache miss for {url} and {json.dumps(params, sort_keys=True)}")

    response = await p_api_call(url, params)
    if (response and response.get("status_code") != 200):
        return response

    api_cache[cache_key] = response["data"]
    return {"status_code":200,"data":response["data"], "cache_hit":False}

async def p_api_call(url: str, params: dict ):
    headers = {
        "Accept": "application/json",
    }
    print(f"Fetching URL: {url} with params: {params}")
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, params=params) as response:
                response.raise_for_status()
                data = await response.json()
                return {"data":data,"status_code":200}
            
    except aiohttp.ClientResponseError as e:
        print(f"Error fetching URL: {url} with {e.code}")
        return {"error": e.message, "status_code": e.status}
    except Exception as e:
        print(f"Error fetching URL: {url} with {e}")
        return {"error": str(e), "status_code": 500}
        



def is_valid_image_url(url, timeout=5):
    """
    Test if a URL is valid and points to an image without downloading it.
    
    Args:
        url: The URL to test
        timeout: Request timeout in seconds (default: 5)
    
    Returns:
        dict: Contains 'valid' (bool), 'status_code' (int), 'content_type' (str), 'message' (str)
    """
    try:
        # Validate URL format
        parsed = urlparse(url)
        if not all([parsed.scheme, parsed.netloc]):
            return {
                'valid': False,
                'status_code': None,
                'content_type': None,
                'message': 'Invalid URL format'
            }
        
        # Make HEAD request (doesn't download the body)
        response = requests.head(url, timeout=timeout, allow_redirects=True)
        
        # Check status code
        if response.status_code != 200:
            return {
                'valid': False,
                'status_code': response.status_code,
                'content_type': response.headers.get('Content-Type'),
                'message': f'HTTP {response.status_code}'
            }
        
        # Check content type
        content_type = response.headers.get('Content-Type', '').lower()
        is_image = content_type.startswith('image/')
        
        return {
            'valid': is_image,
            'status_code': response.status_code,
            'content_type': content_type,
            'message': 'Valid image URL' if is_image else f'Not an image (Content-Type: {content_type})'
        }
        
    except requests.exceptions.Timeout:
        return {
            'valid': False,
            'status_code': None,
            'content_type': None,
            'message': 'Request timeout'
        }
    except requests.exceptions.ConnectionError:
        return {
            'valid': False,
            'status_code': None,
            'content_type': None,
            'message': 'Connection error'
        }
    except Exception as e:
        return {
            'valid': False,
            'status_code': None,
            'content_type': None,
            'message': f'Error: {str(e)}'
        }