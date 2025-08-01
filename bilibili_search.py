import logging
import requests
import json
from urllib.parse import quote

logger = logging.getLogger(__name__)

def search_bilibili_reviews(product_name, max_results=3):
    """
    Search Bilibili for product review videos.
    
    Args:
        product_name (str): Name of the product to search reviews for
        max_results (int): Maximum number of results to return
        
    Returns:
        list: List of dictionaries containing video information
    """
    try:
        # Bilibili search API endpoint
        search_query = f"{product_name} 测评"  # Adding Chinese word for "review"
        encoded_query = quote(search_query)
        
        # Using Bilibili's web search API
        search_url = f"https://api.bilibili.com/x/web-interface/search/type?search_type=video&keyword={encoded_query}&page=1&page_size={max_results}"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': 'https://www.bilibili.com/',
            'Accept': 'application/json'
        }
        
        response = requests.get(search_url, headers=headers)
        response.raise_for_status()
        
        data = response.json()
        
        if data.get('code') != 0:
            logger.error(f"Bilibili API error: {data.get('message', 'Unknown error')}")
            return []
        
        video_info = []
        results = data.get('data', {}).get('result', [])
        
        for video in results[:max_results]:
            # Extract BV ID (Bilibili's video ID format)
            bvid = video.get('bvid', '')
            
            info = {
                'title': video.get('title', '').replace('<em class="keyword">', '').replace('</em>', ''),
                'url': f"https://www.bilibili.com/video/{bvid}",
                'id': bvid,
                'duration': video.get('duration', 'Unknown'),
                'channel': video.get('author', 'Unknown'),
                'views': video.get('play', 0),
                'platform': 'bilibili'
            }
            video_info.append(info)
            logger.info(f"Found video: {info['title']} by {info['channel']}")
            
        return video_info
        
    except Exception as e:
        logger.error(f"Error searching Bilibili: {str(e)}")
        return []

def search_bilibili_with_fallback(product_name, max_results=3):
    """
    Search Bilibili with fallback to alternative search terms.
    """
    # Try primary search
    results = search_bilibili_reviews(product_name, max_results)
    
    if results:
        return results
    
    # Try with English + Chinese terms
    alternative_queries = [
        f"{product_name} review",
        f"{product_name} 评测",
        f"{product_name} 开箱",  # Unboxing
        f"{product_name} 体验"   # Experience
    ]
    
    for query in alternative_queries:
        logger.info(f"Trying alternative search: {query}")
        results = search_bilibili_reviews(query, max_results)
        if results:
            return results
    
    return []