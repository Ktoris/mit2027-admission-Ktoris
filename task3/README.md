Task 3 — Your year in music
This file uses history.json (or any .json file written in the same format) and outputs report as json with the total minutes listened, the top artists, top tracks and minutes played per month. If specified, it creates a .json file with those details.

Example Output:
{
   "year": 2026,
   "minutes": 41330,
   "top_artists": [
      {
         "name": "The Copper Foxes",
         "minutes": 4208
      },
      {
         "name": "Selene Oaks",
         "minutes": 2738
      },
      {
         "name": "DJ Parallax",
         "minutes": 2302
      },
      {
         "name": "Ember & Ash",
         "minutes": 2092
      },
      {
         "name": "Nova Rell",
         "minutes": 1920
      }
   ],
   "top_tracks": [
      {
         "name": "Cold Coffee",
         "artist": "The Copper Foxes",
         "plays": 296
      },
      {
         "name": "Moonwater",
         "artist": "Selene Oaks",
         "plays": 272
      },
      {
         "name": "Lowlight",
         "artist": "DJ Parallax",
         "plays": 204
      },
      {
         "name": "Phoenix Road",
         "artist": "Ember & Ash",
         "plays": 184
      },
      {
         "name": "Run the Hill",
         "artist": "The Copper Foxes",
         "plays": 160
      }
   ],
   "minutes_by_month": {
      "01": 3498,
      "02": 2785,
      "03": 3693,
      "04": 3232,
      "05": 3730,
      "06": 3872,
      "07": 3298,
      "08": 3524,
      "09": 3409,
      "10": 2879,
      "11": 3682,
      "12": 3720
   }
}


Requirements:
- Python 3.10+
- json
- datetime
- pathlib
- collections
- argparse
- pytest



To run ensure you are inside the directory "task3" and that both task3.py and history.json are located inside and then use "python task3.py history.json --year 2026 --top 5 --out year.json"
Note: year and top can be specifiec and when --out is left as None, it prints the report inside the terminal.


To run the test ensure you are in "task3" directory with test_task3.py inside.
Run: python -m pytest -s

Expected output if task3.py's output matches the output in TASK.md
test_task3.py Test passed.
