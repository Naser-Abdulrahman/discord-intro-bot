import json
import os
import logging
from urllib.parse import urlparse
from config import DATA_FILE

logger = logging.getLogger(__name__)

ALLOWED_YOUTUBE_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
}

def is_valid_youtube_url(url):
    """
    Validates that the provided string is an HTTP(S) YouTube video URL
    (not a bare playlist or an arbitrary external/local URL).
    """
    if not url or not isinstance(url, str):
        return False
    try:
        parsed = urlparse(url.strip())
    except ValueError:
        return False

    if parsed.scheme not in ("http", "https"):
        return False

    host = (parsed.hostname or "").lower()
    if host not in ALLOWED_YOUTUBE_HOSTS:
        return False

    path = parsed.path or ""
    if host == "youtu.be":
        return len(path.strip("/")) > 0

    if path.startswith("/playlist"):
        return False

    if "list=" in parsed.query and "watch" not in path:
        return False

    return path.startswith(("/watch", "/shorts/", "/embed/", "/live/")) or "v=" in parsed.query

def load_user_data():
    """Loads user data from the configured JSON file."""
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError:
        logger.error(f"Failed to decode JSON from {DATA_FILE}")
        return {}
    except Exception as e:
        logger.error(f"Error loading user data: {e}")
        return {}

def save_user_data(data):
    """Saves user data into the configured JSON file."""
    try:
        # Ensure directory exists just in case
        os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
        with open(DATA_FILE, 'w') as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        logger.error(f"Error saving user data: {e}")

def parse_time(time_str):
    """
    Parses a time string like "00:10", "1:30", "10" (seconds) into seconds.
    Returns integer seconds.
    """
    try:
        parts = list(map(int, time_str.split(':')))
        if len(parts) == 1:
            return parts[0]
        elif len(parts) == 2:
            return parts[0] * 60 + parts[1]
        elif len(parts) == 3:
            return parts[0] * 3600 + parts[1] * 60 + parts[2]
        return 0
    except ValueError:
        return 0
