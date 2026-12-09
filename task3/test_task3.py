import json
import subprocess
import sys
from pathlib import Path

Expected_output = {
  "year": 2026,
  "minutes": 41330,
  "top_artists": [
    {"name": "The Copper Foxes", "minutes": 4208},
    {"name": "Selene Oaks", "minutes": 2738},
    {"name": "DJ Parallax", "minutes": 2302},
    {"name": "Ember & Ash", "minutes": 2092},
    {"name": "Nova Rell", "minutes": 1920}
  ],
  "top_tracks": [
    {"name": "Cold Coffee", "artist": "The Copper Foxes", "plays": 296},
    {"name": "Moonwater", "artist": "Selene Oaks", "plays": 272},
    {"name": "Lowlight", "artist": "DJ Parallax", "plays": 204},
    {"name": "Phoenix Road", "artist": "Ember & Ash", "plays": 184},
    {"name": "Run the Hill", "artist": "The Copper Foxes", "plays": 160}
  ],
  "minutes_by_month": {"01": 3498, "02": 2785, "03": 3693, "04": 3232, "05": 3730, "06": 3872, "07": 3298, "08": 3524, "09": 3409, "10": 2879, "11": 3682, "12": 3720}
}
#pasted from the github Task.MD to determine whether task3.py's output matches this output


def test_output():

    historyfile = "history.json"

    result = subprocess.run(
        [sys.executable, "task3.py", str(historyfile), "--year", "2026"],
         capture_output=True, encoding="utf-8", check=True
    )
    #run command to capture task3's output and simulate user input

    assert json.loads(result.stdout) == Expected_output
    print("Test passed.")