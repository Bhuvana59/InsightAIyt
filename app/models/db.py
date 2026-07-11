from pymongo import MongoClient
from app.config import Config

# Created once at module level — a MongoClient manages an internal
# connection pool, so creating a new one per-request would be wasteful
# and is explicitly discouraged by PyMongo's own documentation.
client = MongoClient(Config.MONGO_URI)
db = client[Config.DB_NAME]

# Two collections, as decided above
analyses_collection = db["analyses"]
raw_comments_collection = db["raw_comments"]


def save_analysis(analysis_doc: dict) -> str:
    """
    Saves (or updates, if this video was analyzed before) the
    summary analysis document. Returns the inserted/updated document's
    video_id as confirmation.

    Uses upsert: if a document with this video_id already exists,
    it's replaced rather than creating a duplicate entry.
    """
    analyses_collection.update_one(
        {"video_id": analysis_doc["video_id"]},   # filter: find by video_id
        {"$set": analysis_doc},                    # what to set
        upsert=True                                 # insert if not found
    )
    return analysis_doc["video_id"]


def save_raw_comments(video_id: str, comments: list[dict]) -> int:
    """
    Saves the full raw comment list for a video. Deletes any previous
    comments for this video_id first, to avoid accumulating stale
    duplicates if the same video is re-analyzed later.

    Returns the number of comments inserted.
    """
    # Remove old comments for this video first (clean overwrite, not append)
    raw_comments_collection.delete_many({"video_id": video_id})

    if not comments:
        return 0

    # Tag every comment with the video_id so we can query them back later
    for comment in comments:
        comment["video_id"] = video_id

    result = raw_comments_collection.insert_many(comments)
    return len(result.inserted_ids)


def get_analysis_history(limit: int = 20) -> list[dict]:
    """
    Fetches past analyses for the dashboard's "Analysis History" section,
    most recent first. Excludes MongoDB's internal _id field since it's
    not JSON-serializable by default and not useful to the frontend.
    """
    cursor = analyses_collection.find(
        {},
        {"_id": 0}          # projection: exclude _id from results
    ).sort("analyzed_at", -1).limit(limit)   # -1 = descending (newest first)

    return list(cursor)


def get_analysis_by_video_id(video_id: str) -> dict | None:
    """
    Fetches a single past analysis by video_id, e.g. to check if
    a video was already analyzed before re-running the full pipeline.
    """
    return analyses_collection.find_one({"video_id": video_id}, {"_id": 0})