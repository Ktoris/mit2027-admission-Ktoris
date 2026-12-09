import json
from datetime import datetime
from pathlib import Path
from collections import Counter, defaultdict



from argparse import ArgumentParser, Namespace

parser = ArgumentParser(description="Filters and outputs your top songs for a given year")

parser.add_argument("file", help="Path to the history.json file", type=str, default="history.json")
parser.add_argument("--year", help="Filter entry based on the year", type=int, required=True)
parser.add_argument("--top", help="Filter how many instances should be on entry", type=int, default=5)
parser.add_argument("--out", type=Path, help="The Path of the output file, or print to screen")
parser.add_argument("-v", "--verbose", help="provides a verbose desc", type=int, choices=[0, 1, 2], default=0)


args: Namespace = parser.parse_args()

if args.top < 1:
    parser.error("--top must be at least 1")

with open(args.file, "r", encoding="utf-8") as f:
    history = json.load(f)


total_ms = 0
artist_ms: defaultdict[str, int] = defaultdict(int)
track_plays: Counter[tuple[str, str]] = Counter()
month_ms: dict[str, int] = {f"{m:02d}": 0 for m in range(1, 13)} #12 months of the year


for item in history:

    if item.get("episode_name") is not None:
        if args.verbose >= 1:
            print(f"Skipping episode: {item}")
        continue

    track = item.get("master_metadata_track_name")
    artist = item.get("master_metadata_album_artist_name")

    if not track or not artist:
        if args.verbose >= 2:
            print(f"Skipping item with missing track or artist: {item}")

        continue

    ms_played = item.get("ms_played")
    if not isinstance(ms_played, (int, float)) or isinstance(ms_played, bool) or ms_played < 30000:

        if args.verbose >= 2:
            print(f"Skipping item with less than 30 seconds played: {item}")

        continue

    ts = item.get("ts")

    if isinstance(ts, str):
        try:
            ts = datetime.fromisoformat(item["ts"])
        except ValueError:
            if args.verbose >=1:
                print(f"Invalid format of item, skipping: {item}")

            continue



    if isinstance(ts, datetime) and ts.year == args.year:

        ms_int = int(ms_played)
        total_ms += ms_int

        month_ms[f"{ts.month:02d}"] += ms_int
        artist_ms[artist] += ms_int
        track_plays[(track, artist)] += 1



top_artists = [
    {"name": name, "minutes": ms // 60000}
    for name, ms in sorted(artist_ms.items(), key=lambda pair: (-pair[1] // 60000, pair[0]))[:args.top]
]

top_tracks = [
    {"name": name, "artist": artist, "plays": plays}
    for (name, artist), plays in sorted(track_plays.items(), key=lambda pair: (-pair[1], pair[0][0], pair[0][1]))[:args.top]
]


summary = {
    "year": args.year,
    "minutes": total_ms // 60000,
    "top_artists": top_artists,
    "top_tracks": top_tracks,
    "minutes_by_month": {month: ms // 60000 for month, ms in month_ms.items()}
}

output = json.dumps(summary, indent=3, ensure_ascii=False)

if args.out is not None:

    if args.out.suffix != ".json":
        args.out = Path(f"{args.out}.json")

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(output + "\n")
else:
    print(output)