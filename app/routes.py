# from flask import Blueprint, jsonify, request
# from app.services.youtube_utils import get_video_id, get_video_details
# from app.services.preprocess import preprocess_comments
# from app.services.sentiment import analyze_sentiment, aggregate_sentiment
# from app.services.keywords import extract_keywords
# main = Blueprint("main", __name__)
# from app.services.groq_service import generate_insights
# from app.models.db import save_analysis, save_raw_comments, get_analysis_history
# from datetime import datetime, timezone
# @main.route("/test-groq")
# def test_groq():
#     """
#     /test-groq?url=https://www.youtube.com/watch?v=SOME_VIDEO_ID
#     """
#     url = request.args.get("url")
#     video_id = get_video_id(url)

#     if not video_id:
#         return jsonify({"error": "Invalid YouTube URL"}), 400

#     details = get_video_details(video_id)
#     comments = get_video_comments(video_id, max_comments=150)
#     comments = preprocess_comments(comments)
#     comments = analyze_sentiment(comments)

#     insights = generate_insights(comments, video_title=details["title"])

#     return jsonify({
#         "video_id": video_id,
#         "insights": insights
#     })
# @main.route("/test-keywords")
# def test_keywords():
#     """
#     /test-keywords?url=https://www.youtube.com/watch?v=SOME_VIDEO_ID
#     """
#     url = request.args.get("url")
#     video_id = get_video_id(url)

#     if not video_id:
#         return jsonify({"error": "Invalid YouTube URL"}), 400

#     comments = get_video_comments(video_id, max_comments=50)
#     comments = preprocess_comments(comments)   # needed! keywords depend on Module 4's output
#     keywords = extract_keywords(comments)

#     return jsonify({
#         "video_id": video_id,
#         "keywords": keywords
#     })


# @main.route("/test-sentiment")
# def test_sentiment():
#     """
#     /test-sentiment?url=https://www.youtube.com/watch?v=SOME_VIDEO_ID
#     """
#     url = request.args.get("url")
#     video_id = get_video_id(url)

#     if not video_id:
#         return jsonify({"error": "Invalid YouTube URL"}), 400

#     comments = get_video_comments(video_id, max_comments=20)
#     comments = analyze_sentiment(comments)
#     summary = aggregate_sentiment(comments)

#     return jsonify({
#         "video_id": video_id,
#         "summary": summary,
#         "sample_comments": [
#             {
#                 "text": c["text"],
#                 "sentiment_label": c["sentiment_label"],
#                 "compound": c["sentiment_scores"]["compound"]
#             }
#             for c in comments[:5]
#         ]
#     })
# @main.route("/test-preprocess")
# def test_preprocess():
#     """
#     /test-preprocess?url=https://www.youtube.com/watch?v=SOME_VIDEO_ID
#     """
#     url = request.args.get("url")
#     video_id = get_video_id(url)

#     if not video_id:
#         return jsonify({"error": "Invalid YouTube URL"}), 400

#     comments = get_video_comments(video_id, max_comments=20)  # small number for quick testing
#     comments = preprocess_comments(comments)

#     return jsonify({
#         "video_id": video_id,
#         "sample": comments[:3]
#     })


# @main.route("/health")
# def health_check():
#     return jsonify({"status": "ok", "message": "InsightAI backend is running"})


# @main.route("/test-video-details")
# def test_video_details():
#     """
#     Temporary test endpoint. Pass a YouTube URL as a query param:
#     /test-video-details?url=https://www.youtube.com/watch?v=dQw4w9WgXcQ
#     """
#     url = request.args.get("url")
#     video_id = get_video_id(url)

#     if not video_id:
#         return jsonify({"error": "Invalid YouTube URL"}), 400

#     details = get_video_details(video_id)
#     if not details:
#         return jsonify({"error": "Video not found"}), 404

#     return jsonify(details)



# from app.services.youtube_utils import get_video_id, get_video_details, get_video_comments

# @main.route("/test-comments")
# def test_comments():
#     """
#     Temporary test endpoint.
#     /test-comments?url=https://www.youtube.com/watch?v=dQw4w9WgXcQ
#     """
#     url = request.args.get("url")
#     video_id = get_video_id(url)

#     if not video_id:
#         return jsonify({"error": "Invalid YouTube URL"}), 400

#     comments = get_video_comments(video_id, max_comments=500)

#     return jsonify({
#         "video_id": video_id,
#         "total_comments_fetched": len(comments),
#         "sample_comments": comments[:5]  # just show first 5 so the response isn't huge
#     })



# @main.route("/test-db-save")
# def test_db_save():
#     """
#     /test-db-save?url=https://www.youtube.com/watch?v=SOME_VIDEO_ID
#     Runs a lightweight end-to-end save (not the full pipeline yet —
#     that's Module 9's job). Just proving the DB layer works correctly.
#     """
#     url = request.args.get("url")
#     video_id = get_video_id(url)

#     if not video_id:
#         return jsonify({"error": "Invalid YouTube URL"}), 400

#     details = get_video_details(video_id)
#     comments = get_video_comments(video_id, max_comments=20)
#     comments = preprocess_comments(comments)
#     comments = analyze_sentiment(comments)
#     summary = aggregate_sentiment(comments)

#     analysis_doc = {
#         "video_id": video_id,
#         "title": details["title"],
#         "channel_name": details["channel_name"],
#         "thumbnail": details["thumbnail"],
#         "published_date": details["published_date"],
#         "view_count": details["view_count"],
#         "sentiment_summary": summary,
#         "analyzed_at": datetime.now(timezone.utc)
#     }

#     save_analysis(analysis_doc)
#     inserted_count = save_raw_comments(video_id, comments)

#     return jsonify({
#         "message": "Saved successfully",
#         "video_id": video_id,
#         "raw_comments_saved": inserted_count
#     })


# @main.route("/test-db-history")
# def test_db_history():
#     """
#     /test-db-history
#     Confirms we can read back the analysis history list.
#     """
#     history = get_analysis_history(limit=10)
#     return jsonify({"history": history})




import time
from datetime import datetime, timezone
from flask import Blueprint, jsonify, request

from app.services.youtube_utils import get_video_id, get_video_details, get_video_comments
from app.services.preprocess import preprocess_comments
from app.services.sentiment import analyze_sentiment, aggregate_sentiment
from app.services.keywords import extract_keywords
from app.services.groq_service import generate_insights
from app.models.db import save_analysis, save_raw_comments, get_analysis_history
from flask import render_template
main = Blueprint("main", __name__)
@main.route("/")
def index():
    return render_template("index.html")



@main.route("/health")
def health_check():
    return jsonify({"status": "ok", "message": "InsightAI backend is running"})

@main.route("/analyze", methods=["POST"])
def analyze():
    start_time = time.time()

    data = request.get_json(silent=True)
    if not data or "url" not in data:
        return jsonify({"error": "Request body must include a 'url' field"}), 400

    youtube_url = data["url"]

    video_id = get_video_id(youtube_url)
    if not video_id:
        return jsonify({"error": "Invalid YouTube URL"}), 400

    # --- Risky step: YouTube API (video details) ---
    try:
        details = get_video_details(video_id)
    except Exception as e:
        print(f"[analyze] YouTube API error (video details): {e}")
        return jsonify({"error": "Failed to fetch video details. Please try again shortly."}), 502

    if not details:
        return jsonify({"error": "Video not found or unavailable"}), 404

    # --- Risky step: YouTube API (comments) ---
    try:
        comments = get_video_comments(video_id, max_comments=500)
    except Exception as e:
        print(f"[analyze] YouTube API error (comments): {e}")
        return jsonify({"error": "Failed to fetch comments. Please try again shortly."}), 502

    if not comments:
        return jsonify({
            "video_id": video_id,
            "video_details": details,
            "message": "No comments available for this video (comments may be disabled).",
            "total_comments_analyzed": 0
        }), 200

    # --- Local processing: no external calls, low risk, no try/except needed ---
    comments = preprocess_comments(comments)
    comments = analyze_sentiment(comments)
    sentiment_summary = aggregate_sentiment(comments)
    keywords = extract_keywords(comments, top_n=15)

    # --- Risky step: Groq API ---
    try:
        insights = generate_insights(comments, video_title=details["title"])
    except Exception as e:
        print(f"[analyze] Groq API error: {e}")
        # Graceful degradation: don't fail the WHOLE analysis just because
        # the AI summary step failed — return everything else we already have,
        # with a clear placeholder for the missing piece.
        insights = {
            "summary": "AI summary temporarily unavailable.",
            "top_positive_points": [],
            "top_negative_points": [],
            "final_recommendation": "Unavailable due to a temporary service issue."
        }

    processing_time_seconds = round(time.time() - start_time, 2)

    analysis_doc = {
        "video_id": video_id,
        "title": details["title"],
        "channel_name": details["channel_name"],
        "thumbnail": details["thumbnail"],
        "published_date": details["published_date"],
        "view_count": details["view_count"],
        "total_comments_analyzed": len(comments),
        "sentiment_summary": sentiment_summary,
        "keywords": keywords,
        "insights": insights,
        "processing_time_seconds": processing_time_seconds,
        "analyzed_at": datetime.now(timezone.utc)
    }

    # --- Risky step: MongoDB writes ---
    try:
        save_analysis(analysis_doc)
        save_raw_comments(video_id, comments)
    except Exception as e:
        print(f"[analyze] MongoDB save error: {e}")
        # Graceful degradation: the user still gets their analysis result
        # even if saving to history failed — just flag it in the response.
        analysis_doc["storage_warning"] = "Result was not saved to history due to a database issue."

    return jsonify(analysis_doc), 200