
import requests
import os

PLAYLIST_URL = "https://palashbari-plex.pages.dev/playlist.m3u"
OUTPUT_FILE = "playlist.m3u"

def fetch_playlist():
    try:
        response = requests.get(
            PLAYLIST_URL,
            timeout=60,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        response.raise_for_status()

        content = response.content

        if not content or b"#EXTM3U" not in content[:500]:
            raise ValueError("Invalid M3U playlist")

        with open(OUTPUT_FILE, "wb") as file:
            file.write(content)

        print("Playlist fetched successfully!")

    except Exception as error:
        print(f"Fetch failed: {error}")
        raise

if __name__ == "__main__":
    fetch_playlist()
