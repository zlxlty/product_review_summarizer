from youtubesearchpython import VideosSearch
import logging

logger = logging.getLogger(__name__)

def search_youtube_reviews(product_name, max_results=3):
    """
    Search YouTube for product review videos.
    
    Args:
        product_name (str): Name of the product to search reviews for
        max_results (int): Maximum number of results to return
        
    Returns:
        list: List of dictionaries containing video information
    """
    try:
        search_query = f"{product_name} review"
        videos_search = VideosSearch(search_query, limit=max_results)
        results = videos_search.result()
        
        video_info = []
        for video in results['result']:
            info = {
                'title': video['title'],
                'url': video['link'],
                'id': video['id'],
                'duration': video.get('duration', 'Unknown'),
                'channel': video['channel']['name'],
                'views': video.get('viewCount', {}).get('text', 'Unknown')
            }
            video_info.append(info)
            logger.info(f"Found video: {info['title']} by {info['channel']}")
            
        return video_info
        
    except Exception as e:
        logger.error(f"Error searching YouTube: {str(e)}")
        return []