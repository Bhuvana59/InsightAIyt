from flask import Blueprint, jsonify, request
from app.services.youtube_utils import get_video_id, get_video_details
from app.services.preprocess import preprocess_comments
from app.services.sentiment import analyze_sentiment, aggregate_sentiment
from app.services.keywords import extract_keywords
main = Blueprint("main", __name__)
from app.services.ollama_service import generate_insights

@main.route("/test-ollama")
def test_ollama():
    """
    /test-ollama?url=https://www.youtube.com/watch?v=SOME_VIDEO_ID
    """
    url = request.args.get("url")
    video_id = get_video_id(url)

    if not video_id:
        return jsonify({"error": "Invalid YouTube URL"}), 400

    details = get_video_details(video_id)
    comments = get_video_comments(video_id, max_comments=150)  # smaller for faster testing
    comments = preprocess_comments(comments)
    comments = analyze_sentiment(comments)   # REQUIRED before generate_insights

    insights = generate_insights(comments, video_title=details["title"])

    return jsonify({
        "video_id": video_id,
        "insights": insights
    })
@main.route("/test-keywords")
def test_keywords():
    """
    /test-keywords?url=https://www.youtube.com/watch?v=SOME_VIDEO_ID
    """
    url = request.args.get("url")
    video_id = get_video_id(url)

    if not video_id:
        return jsonify({"error": "Invalid YouTube URL"}), 400

    comments = get_video_comments(video_id, max_comments=50)
    comments = preprocess_comments(comments)   # needed! keywords depend on Module 4's output
    keywords = extract_keywords(comments)

    return jsonify({
        "video_id": video_id,
        "keywords": keywords
    })


@main.route("/test-sentiment")
def test_sentiment():
    """
    /test-sentiment?url=https://www.youtube.com/watch?v=SOME_VIDEO_ID
    """
    url = request.args.get("url")
    video_id = get_video_id(url)

    if not video_id:
        return jsonify({"error": "Invalid YouTube URL"}), 400

    comments = get_video_comments(video_id, max_comments=20)
    comments = analyze_sentiment(comments)
    summary = aggregate_sentiment(comments)

    return jsonify({
        "video_id": video_id,
        "summary": summary,
        "sample_comments": [
            {
                "text": c["text"],
                "sentiment_label": c["sentiment_label"],
                "compound": c["sentiment_scores"]["compound"]
            }
            for c in comments[:5]
        ]
    })
@main.route("/test-preprocess")
def test_preprocess():
    """
    /test-preprocess?url=https://www.youtube.com/watch?v=SOME_VIDEO_ID
    """
    url = request.args.get("url")
    video_id = get_video_id(url)

    if not video_id:
        return jsonify({"error": "Invalid YouTube URL"}), 400

    comments = get_video_comments(video_id, max_comments=20)  # small number for quick testing
    comments = preprocess_comments(comments)

    return jsonify({
        "video_id": video_id,
        "sample": comments[:3]
    })


@main.route("/health")
def health_check():
    return jsonify({"status": "ok", "message": "InsightAI backend is running"})


@main.route("/test-video-details")
def test_video_details():
    """
    Temporary test endpoint. Pass a YouTube URL as a query param:
    /test-video-details?url=https://www.youtube.com/watch?v=dQw4w9WgXcQ
    """
    url = request.args.get("url")
    video_id = get_video_id(url)

    if not video_id:
        return jsonify({"error": "Invalid YouTube URL"}), 400

    details = get_video_details(video_id)
    if not details:
        return jsonify({"error": "Video not found"}), 404

    return jsonify(details)



from app.services.youtube_utils import get_video_id, get_video_details, get_video_comments

@main.route("/test-comments")
def test_comments():
    """
    Temporary test endpoint.
    /test-comments?url=https://www.youtube.com/watch?v=dQw4w9WgXcQ
    """
    url = request.args.get("url")
    video_id = get_video_id(url)

    if not video_id:
        return jsonify({"error": "Invalid YouTube URL"}), 400

    comments = get_video_comments(video_id, max_comments=500)

    return jsonify({
        "video_id": video_id,
        "total_comments_fetched": len(comments),
        "sample_comments": comments[:5]  # just show first 5 so the response isn't huge
    })
