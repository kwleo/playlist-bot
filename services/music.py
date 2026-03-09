from urllib.parse import quote_plus


def get_youtube_search_url(query: str) -> str:
    encoded = quote_plus(query)
    return f"https://www.youtube.com/results?search_query={encoded}"


def get_youtube_music_url(query: str) -> str:
    encoded = quote_plus(query)
    return f"https://music.youtube.com/search?q={encoded}"
