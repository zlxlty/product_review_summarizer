import logging
from openai import OpenAI

logger = logging.getLogger(__name__)

def summarize_transcript(transcript, video_title, api_key, model="gpt-4o-mini"):
    """
    Summarize a transcript using OpenAI's GPT API.
    
    Args:
        transcript (str): The full transcript text
        video_title (str): Title of the video for context
        api_key (str): OpenAI API key
        model (str): GPT model to use
        
    Returns:
        str: Summary text, or None if failed
    """
    try:
        client = OpenAI(api_key=api_key)
        
        prompt = f"""You are a helpful assistant that creates concise summaries of product review videos.
        
Video Title: {video_title}

Please provide a comprehensive summary of the following product review transcript. Include:
1. Main product features discussed
2. Pros and cons mentioned
3. Overall reviewer sentiment and recommendation
4. Key insights or notable points
5. Any comparisons with other products

Transcript:
{transcript}

Summary:"""

        logger.info(f"Generating summary for: {video_title}")
        
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are an expert at summarizing product reviews."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=1000
        )
        
        summary = response.choices[0].message.content
        logger.info("Summary generated successfully")
        return summary
        
    except Exception as e:
        logger.error(f"Error generating summary: {str(e)}")
        return None