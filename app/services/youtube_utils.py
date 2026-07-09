import re
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from app.config import Config


def get_video_id(youtube_url: str) -> str | None:
    """
    Extracts the 11-character YouTube video ID from various URL formats.
    Returns None if no valid ID is found.
    """
    # This pattern matches video IDs after 'v=', 'youtu.be/', or 'embed/'
    pattern = r"(?:v=|youtu\.be/|embed/)([A-Za-z0-9_-]{11})"
    match = re.search(pattern, youtube_url)

    if match:
        return match.group(1)
    return None


def get_youtube_client():
    """
    Builds and returns an authenticated YouTube Data API v3 client.
    Kept as a separate function so it can be reused by other
    service files (e.g. the comment-fetching module later).
    """
    return build("youtube", "v3", developerKey=Config.YOUTUBE_API_KEY)


def get_video_details(video_id: str) -> dict | None:
    """
    Fetches video metadata: title, thumbnail, channel name,
    published date, and view count.
    Returns None if the video doesn't exist or is private/deleted.
    """
    youtube = get_youtube_client()

    try:
        request = youtube.videos().list(
            part="snippet,statistics",
            id=video_id
        )
        response = request.execute()
    except HttpError as e:
        # Network/API-level failure (quota exceeded, invalid key, etc.)
        print(f"YouTube API error: {e}")
        return None

    items = response.get("items", [])
    if not items:
        # Valid-looking ID but video doesn't exist / is private
        return None

    video = items[0]
    snippet = video["snippet"]
    statistics = video["statistics"]

    return {
        "video_id": video_id,
        "title": snippet.get("title"),
        "channel_name": snippet.get("channelTitle"),
        "published_date": snippet.get("publishedAt"),
        "thumbnail": snippet["thumbnails"]["high"]["url"],
        "view_count": statistics.get("viewCount", "0")
    }
from googleapiclient.errors import HttpError

def get_video_comments(video_id: str, max_comments: int = 500) -> list[dict]:
    """
    Fetches up to `max_comments` top-level comments for a video,
    using pagination to go beyond YouTube's 100-per-request limit.

    Returns a list of dicts. Returns an empty list if comments
    are disabled or the video has none.
    """
    youtube = get_youtube_client()
    comments = []
    next_page_token = None

    while len(comments) < max_comments:
        try:
            request = youtube.commentThreads().list(
                part="snippet",
                videoId=video_id,
                maxResults=100,               # YouTube's per-request cap
                pageToken=next_page_token,    # None on first call = start from beginning
                textFormat="plainText",       # avoids HTML-escaped text like &quot;
                order="relevance"             # prioritizes more meaningful comments over pure chronological noise
            )
            response = request.execute()

        except HttpError as e:
            if e.resp.status == 403:
                # Comments disabled on this video
                print("Comments are disabled for this video.")
                return []
            else:
                print(f"YouTube API error while fetching comments: {e}")
                break  # stop trying, return whatever we've collected so far

        # Extract each comment from the response structure
        for item in response.get("items", []):
            top_comment = item["snippet"]["topLevelComment"]["snippet"]

            comments.append({
                "text": top_comment.get("textOriginal", ""),
                "author": top_comment.get("authorDisplayName", "Unknown"),
                "like_count": top_comment.get("likeCount", 0),
                "published_at": top_comment.get("publishedAt")
            })

            if len(comments) >= max_comments:
                break  # stop mid-batch once we've hit our target

        # Check if there's another page to fetch
        next_page_token = response.get("nextPageToken")
        if not next_page_token:
            break  # no more comments available, video has fewer than max_comments

    return comments