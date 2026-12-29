#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M3U -> LiveZone-style JSON converter
- Multiple URLs per channel -> tabs[] with Main Stream / Stream 1 / Stream 2 ...
- Extracts DRM clearkey from URL (|drmScheme=clearkey&drmLicense=...)
- Group from group-title
"""

import re, json, sys, urllib.request

INPUT_FILE  = "playlist.m3u"          # your #EXTM3U.txt renamed
OUTPUT_FILE = "playlist.json"

EXTINF_RE = re.compile(r'^#EXTINF:-?\d+', re.IGNORECASE)
ATTR_RE   = re.compile(r'([a-zA-Z0-9_-]+)="([^"]*)"')
URL_RE    = re.compile(r'https?://[^\s|]+')          # stop at | (DRM part)
DRM_RE    = re.compile(r'drmScheme=clearkey.*?drmLicense=([0-9a-fA-F:]+)')


def load():
    try:
        return open(INPUT_FILE, encoding="utf-8", errors="ignore").read()
    except FileNotFoundError:
        print(f"[!] {INPUT_FILE} not found"); sys.exit(1)


def parse(text):
    lines = text.splitlines()
    channels = []
    i, n = 0, len(lines)

    while i < n:
        line = lines[i].strip()
        if not EXTINF_RE.match(line):
            i += 1; continue

        attrs = dict(ATTR_RE.findall(line))
        name  = line.rsplit(",", 1)[1].strip() if "," in line else ""
        logo  = attrs.get("tvg-logo", "")
        group = attrs.get("group-title", "Undefined")

        # collect urls + drm until next #EXTINF / blank-comment block
        urls, drm_key = [], None
        j = i + 1
        while j < n:
            nxt = lines[j].strip()
            if not nxt:
                j += 1; continue
            if nxt.startswith("#"):
                break
            # DRM part (after |)
            m = DRM_RE.search(nxt)
            if m and not drm_key:
                drm_key = m.group(1)
            # clean urls (strip everything after |)
            for u in URL_RE.findall(nxt):
                if u not in urls:
                    urls.append(u)
            j += 1

        if not urls:
            i = j; continue

        # build tabs
        tabs = []
        for idx, u in enumerate(urls):
            label = "Main Stream" if idx == 0 else f"Stream {idx}"
            tabs.append({"name": label, "url": u})

        ch = {
            "name": name,
            "logo": logo,
            "group": group,
            "tabs": tabs,
            "autoPlayBackup": True,
        }
        if drm_key:
            ch["drmType"] = "clearkey"
            ch["drmLicenseKey"] = drm_key

        channels.append(ch)
        i = j if j > i else i + 1

    return channels


def main():
    text = load()
    chs  = parse(text)
    out  = {"playlist_name": "LiveZone TV", "channels": chs}

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print(f"[✓] {len(chs)} channels -> {OUTPUT_FILE}")
    multi = sum(1 for c in chs if len(c["tabs"]) > 1)
    drm   = sum(1 for c in chs if "drmLicenseKey" in c)
    print(f"[i] multi-stream: {multi} | DRM channels: {drm}")


if __name__ == "__main__":
    main()
