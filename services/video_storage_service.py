"""Video playback URL resolution (YouTube embeds, external HTTPS, static assets, local fallback)."""

from pathlib import Path
import re
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qs, urlparse

from django.conf import settings
from django.templatetags.static import static

CANONICAL_TOPIC_VIDEO_FILES = [
    "Unit 01 - Complexity Analysis.mp4",
    "Unit 02 - Arrays and Strings.mp4",
    "Unit 03 - Recursion and Backtracking.mp4",
    "Unit 04 - Linked Lists.mp4",
    "Unit 05 - Stacks and Queues.mp4",
    "Unit 06 - Searching and Sorting.mp4",
    "Unit 07 - Hashing.mp4",
    "Unit 08 - Trees and Binary Search Trees.mp4",
    "Unit 09 - Balanced Trees, Heaps and Priority Queues.mp4",
    "Unit 10 - Graphs.mp4",
    "Unit 11 - Greedy Algorithms.mp4",
    "Unit 12 - Dynamic Programming.mp4",
]


def normalize_video_title_key(title: str) -> str:
    """Normalize a topic name or video filename stem for matching."""
    words = re.findall(r"[a-z0-9]+", (title or "").lower().replace("&", " and "))
    if len(words) > 2 and words[0] == "unit" and words[1].isdigit():
        words = words[2:]
    normalized = " ".join(words)
    if normalized == "introduction and complexity analysis":
        return "complexity analysis"
    return normalized


def infer_mime_type(path_or_url: str) -> str:
    """Infer HTML5 video MIME type from a filename, key, or URL."""
    clean_path = urlparse(path_or_url or "").path.lower()
    ext = Path(clean_path).suffix
    return {
        ".webm": "video/webm",
        ".mov": "video/quicktime",
        ".m4v": "video/mp4",
        ".mp4": "video/mp4",
    }.get(ext, "video/mp4")


_YOUTUBE_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
    "www.youtu.be",
    "youtube-nocookie.com",
    "www.youtube-nocookie.com",
}


def _parse_youtube_start_seconds(raw_value: str) -> Optional[int]:
    """Convert YouTube 't' or 'start' query parameters (e.g. '90', '1m30s') to seconds."""
    if not raw_value:
        return None
    if raw_value.isdigit():
        return int(raw_value)
    match = re.fullmatch(r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s?)?", raw_value.strip().lower())
    if not match or not any(match.groups()):
        return None
    hours = int(match.group(1) or 0)
    minutes = int(match.group(2) or 0)
    seconds = int(match.group(3) or 0)
    total = hours * 3600 + minutes * 60 + seconds
    return total if total > 0 else None


def extract_youtube_video_id(url: str) -> Optional[str]:
    """Extract an 11-character YouTube video ID from standard, short, shorts, or embed URLs."""
    raw = (url or "").strip()
    if not raw:
        return None
    parsed = urlparse(raw)
    host = (parsed.hostname or "").lower()
    if host not in _YOUTUBE_HOSTS:
        return None

    path_parts = [part for part in parsed.path.split("/") if part]
    candidate = None
    if host.endswith("youtu.be") and path_parts:
        candidate = path_parts[0]
    elif parsed.path == "/watch":
        candidate = parse_qs(parsed.query).get("v", [None])[0]
    elif len(path_parts) >= 2 and path_parts[0] in {"embed", "shorts", "live", "v"}:
        candidate = path_parts[1]

    if candidate and re.fullmatch(r"[A-Za-z0-9_-]{11}", candidate):
        return candidate
    return None


def parse_youtube_embed_url(url: str) -> Optional[str]:
    """Normalize any YouTube link into a privacy-enhanced embed URL."""
    video_id = extract_youtube_video_id(url)
    if not video_id:
        return None
    parsed = urlparse((url or "").strip())
    query = parse_qs(parsed.query)
    start_raw = (query.get("start") or query.get("t") or [""])[0]
    start_seconds = _parse_youtube_start_seconds(start_raw)
    embed_url = f"https://www.youtube-nocookie.com/embed/{video_id}?rel=0"
    if start_seconds:
        embed_url += f"&start={start_seconds}"
    return embed_url


def local_topic_video_fallback(topic) -> Optional[str]:
    """Resolve a local DEBUG-only static video path from topicvideos/."""
    if not settings.DEBUG:
        return None
    if not topic or not getattr(topic, "subject", None) or topic.subject.code != "SUB003":
        return None

    topic_dir = Path(settings.BASE_DIR) / "topicvideos"
    if not topic_dir.exists():
        return None

    name = normalize_video_title_key(topic.name)
    for video in sorted(topic_dir.glob("Unit *.mp4")):
        if normalize_video_title_key(video.stem) == name:
            return static(f"topicvideos/{video.name}")
    return None


def resolve_video_source(video) -> Optional[Dict[str, Any]]:
    """Resolve a TutorialVideo record to playback URL, embed flag, and MIME type."""
    src = (getattr(video, "src", "") or "").strip()
    video_file = getattr(video, "video_file", None)
    uploaded_name = getattr(video_file, "name", "") or ""
    backend = getattr(video, "storage_backend", "external") or "external"

    youtube_embed = parse_youtube_embed_url(src)
    if youtube_embed:
        return {"url": youtube_embed, "is_youtube": True, "mime_type": "text/html"}

    if backend == "external" or src.lower().startswith(("https://", "http://")):
        parsed = urlparse(src)
        if parsed.scheme == "https" or (settings.DEBUG and parsed.scheme == "http"):
            return {"url": src, "is_youtube": False, "mime_type": infer_mime_type(src)}
        return None

    if backend == "static" or src.startswith(("/videos/", "videos/", "/static/")):
        if src.startswith("/videos/"):
            static_url = static(f"videos/{src[len('/videos/'):]}")
        elif src.startswith("videos/"):
            static_url = static(src)
        elif src.startswith("/static/"):
            static_url = src
        else:
            static_url = static(src.lstrip("/")) if src else None
        if not static_url:
            return None
        return {"url": static_url, "is_youtube": False, "mime_type": infer_mime_type(static_url)}

    key = uploaded_name or src.lstrip("/")
    if not key:
        return None

    if settings.DEBUG:
        local_topic_file = Path(settings.BASE_DIR) / "topicvideos" / Path(key).name
        if local_topic_file.exists():
            return {
                "url": static(f"topicvideos/{local_topic_file.name}"),
                "is_youtube": False,
                "mime_type": infer_mime_type(local_topic_file.name),
            }

    return None


def resolve_video_playback_url(video) -> Optional[str]:
    """Resolve a TutorialVideo record to a playable URL (YouTube embed, static, or HTTPS)."""
    resolved = resolve_video_source(video)
    return resolved["url"] if resolved else None


def get_topic_videos_payload(topic) -> List[Dict[str, Any]]:
    """Return active TutorialVideo entries for a topic with resolved playback URLs."""
    if not topic:
        return []

    videos: List[Dict[str, Any]] = []
    queryset = topic.tutorial_videos.filter(is_active=True).order_by("order", "id")
    for video in queryset:
        resolved = resolve_video_source(video)
        if not resolved:
            continue
        videos.append({
            "id": video.id,
            "code": video.code or f"VID{video.id}",
            "title": video.title,
            "description": video.description or "",
            "url": resolved["url"],
            "is_youtube": resolved["is_youtube"],
            "mime_type": resolved["mime_type"],
        })

    if not videos:
        fallback_url = local_topic_video_fallback(topic)
        if fallback_url:
            videos.append({
                "id": None,
                "code": f"LOCAL_{topic.code}",
                "title": f"{topic.name} Walkthrough",
                "description": "",
                "url": fallback_url,
                "is_youtube": False,
                "mime_type": "video/mp4",
            })

    return videos
