import requests
from pathlib import Path

SOURCE_URL = "https://palashbari-plex.pages.dev/playlist.m3u"
OUTPUT_FILE = Path("playlist.m3u")

def fetch_playlist():
    response = requests.get(
        SOURCE_URL,
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=120
    )
    response.raise_for_status()

    content = response.content

    # JSON হলে সেভ করবে না
    if content.lstrip().startswith((b"{", b"[")):
        raise ValueError("Source returned JSON, not M3U!")

    # M3U ফরম্যাট যাচাই
    if b"#EXTM3U" not in content[:500]:
        raise ValueError("Invalid M3U playlist!")

    OUTPUT_FILE.write_bytes(content)

    print("M3U playlist updated successfully!")
    print(f"File size: {len(content)} bytes")


if __name__ == "__main__":
    fetch_playlist()
