import json
from datetime import datetime
from pathlib import Path
from collections import Counter, defaultdict


#history is a list of dictionaries






def music_report(file_path, year, top=5):

    if isinstance(top, bool) or not isinstance(top, int) or top < 1:
        raise ValueError("top must be an integer greater than or equal to 1.")

    with open(file_path, "r", encoding="utf-8") as f:
        history = json.load(f)



    total_ms = 0
    artist_ms: defaultdict[str, int] = defaultdict(int)
    track_plays: Counter[tuple[str, str]] = Counter()
    month_ms: dict[str, int] = {f"{m:02d}": 0 for m in range(1, 13)} #why 13


    for item in history:
        if item.get("episode_name") is not None:
            continue

        track = item.get("master_metadata_track_name")
        artist = item.get("master_metadata_album_artist_name")
        if not track or not artist:
            continue

        ms_played = item.get("ms_played")
        if isinstance(ms_played, bool) or not isinstance(ms_played, (int, float)) or ms_played < 30000:
            continue

        ts = item.get("ts")
        if isinstance(ts, str):
            try:
                ts = datetime.fromisoformat(ts)
            except ValueError:
                continue

        if isinstance(ts, datetime) and ts.year == year:
            ms_int = int(ms_played)
            total_ms += ms_int
            month_ms[f"{ts.month:02d}"] += ms_int
            artist_ms[artist] += ms_int
            track_plays[(track, artist)] += 1

    top_artists = [
        {"name": name, "minutes": ms // 60000}
        for name, ms in sorted(artist_ms.items(), key=lambda pair: (-pair[1] // 60000, pair[0]))[:top]
    ]

    top_tracks = [
        {"name": name, "artist": artist, "plays": plays}
        for (name, artist), plays in sorted(track_plays.items(), key=lambda pair: (-pair[1], pair[0][0], pair[0][1]))[:top]
    ]


    summary = {
        "year": year,
        "minutes": total_ms // 60000,
        "top_artists": top_artists,
        "top_tracks": top_tracks,
        "minutes_by_month": {month: ms // 60000 for month, ms in month_ms.items()}
    }

    output = json.dumps(summary, indent=3, ensure_ascii=False)

    return output
