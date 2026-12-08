"""Retrieve recent Reddit posts while keeping external failures recoverable."""

import logging
import re

import requests

logger = logging.getLogger(__name__)


def get_reddit_posts(subreddit="WWE", limit=10):
    """Return post titles, authors and original Reddit links.

    :param subreddit: A subreddit name containing letters, numbers or underscores.
    :param limit: Maximum number of posts, from 1 to 100.
    :return: A list of post dictionaries, or an empty list on external failure.
    """
    if not isinstance(subreddit, str) or not re.fullmatch(r"[A-Za-z0-9_]{1,21}", subreddit):
        return []
    if not isinstance(limit, int) or not 1 <= limit <= 100:
        return []

    url = f"https://www.reddit.com/r/{subreddit}/hot.json"
    headers = {
        "User-Agent": "python:wwe-superstore:v1.0 (coursework Reddit feed)",
        "Accept": "application/json",
    }
    try:
        response = requests.get(
            url,
            headers=headers,
            params={"limit": limit, "raw_json": 1},
            timeout=10,
        )
        response.raise_for_status()
        payload = response.json()
    except (requests.RequestException, ValueError):
        logger.warning("Reddit feed request failed for r/%s", subreddit)
        return []

    # Treat unexpected response structures as unavailable rather than crashing.
    if not isinstance(payload, dict) or not isinstance(payload.get("data"), dict):
        return []
    children = payload["data"].get("children", [])
    if not isinstance(children, list):
        return []

    posts = []
    for child in children[:limit]:
        if not isinstance(child, dict) or not isinstance(child.get("data"), dict):
            continue
        post = child["data"]
        permalink = post.get("permalink")
        if not isinstance(permalink, str) or not permalink.startswith("/r/"):
            continue
        posts.append({
            "title": post.get("title") or "Untitled",
            "author": post.get("author") or "Unknown",
            "url": "https://www.reddit.com" + permalink,
        })
    return posts
