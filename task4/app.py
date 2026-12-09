import json
from pathlib import Path
from datetime import datetime

from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Query
from fastapi.responses import HTMLResponse, Response

from stats import music_report
from ID_handler import save_index, get_history_path_by_id

import uuid

from html import escape


app = FastAPI()

HISTORIES_DIR = Path("saved_histories")
HISTORIES_DIR.mkdir(parents=True, exist_ok=True)

INDEX_FILE = HISTORIES_DIR / "index.json"

if not INDEX_FILE.exists():
    INDEX_FILE.write_text(json.dumps({}, indent=2), encoding="utf-8")



@app.get("/", response_class=HTMLResponse)

def home():
    return """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: system-ui, sans-serif; background: #A8D2C9; color: #174F4D; margin: 0; padding: 2rem; display: grid; place-items: center; }
        form { background: #FFF8E9; padding: 1.5rem; border: 2px solid #174F4D; width: min(100%, 460px); display: grid; gap: .85rem; }
        h2 { margin: 0 0 .25rem; font-size: 1.35rem; color: #174F4D; border-bottom: 1px solid #F6C1A9; padding-bottom: .4rem; }
        label { display: grid; grid-template-columns: 9.5rem 1fr; align-items: center; gap: .75rem; font-size: .9rem; font-weight: 600; color: #174F4D; }
        input { height: 2.25rem; box-sizing: border-box; padding: 0 .6rem; border: 1px solid #F6C1A9; background: #FFF8E9; color: #174F4D; font: inherit; }
        input[type="file"] { height: auto; min-height: 2.25rem; padding: .35rem .5rem; background: #F6C1A9; }
        input:focus { outline: 2px solid #FF8748; border-color: #FF8748; }
        button { margin-top: .25rem; height: 2.4rem; padding: 0 1rem; border: 1px solid #174F4D; background: #A8D2C9; color: #174F4D; font: inherit; font-weight: 600; cursor: pointer; }
        button:hover { background: #FF8748; color: #FFF8E9; }
    </style>
</head>
<body>
    <form action="/report" method="post" enctype="multipart/form-data">
        <h2>See your music report</h2>
        <label>Year <input type="number" min="1900" name="Year" required></label>
        <label> Top Artists <input type="number" min="1" name="Top" value="5" required></label>
        <label>Saved history id <input type="text" name="saved_file_id" placeholder="e.g. abcd1234"></label>
        <label>Or upload JSON <input type="file" name="file" accept=".json,application/json"></label>
        <p class="note">(Enter a saved history ID or upload a new JSON file, not both. If both are given, ID takes priority.)</p>
        <button type="submit">Generate my Music Report</button>
    </form>
</body>
</html>
"""


@app.post("/report", response_class=HTMLResponse)
async def generate_report(Year: int = Form(..., ge=1900), Top: int = Form(5, ge=1), 
                          saved_file_id: str = Form(""), file: UploadFile | None = File(None)):


    if saved_file_id:
        try:
            saved_path = get_history_path_by_id(saved_file_id.strip())
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail="Saved history file was not found on disk.") from exc
        if not saved_path:
            raise HTTPException(status_code=404, detail="ID did not correspond to any saved file.")

    else:

        if not file or not file.filename or not file.filename.lower().endswith(".json"):
            raise HTTPException(status_code=400, detail="Invalid file type. Please upload a JSON file.")
        
        content = await file.read()

        try:
            parsed_history = json.loads(content.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise HTTPException(status_code=400, detail="Invalid JSON file.") from exc

        if not isinstance(parsed_history, list) or not all(isinstance(row, dict) for row in parsed_history):
            raise HTTPException(status_code=400, detail="Invalid history format")             


        raw_stem = Path(Path(file.filename).name).stem
        safe_stem = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in raw_stem) or "history"

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        saved_path = HISTORIES_DIR / f"{safe_stem}_{timestamp}.json"
        saved_path.write_bytes(content)


        generated_id = uuid.uuid4().hex[:12]
        save_index(generated_id, saved_path.name)



    try:
        report = music_report(file_path=str(saved_path), year=Year, top=Top)

    except(json.JSONDecodeError, ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail="Invalid history data") from exc

    final_report = json.loads(report)

    active_id = saved_file_id.strip() or generated_id

    share_url = f"/api/report/{active_id}?year={Year}&top={Top}"

    artists_html = "".join(
    f"<li>{escape(str(a['name']))}: {a['minutes']} min</li>"
    for a in final_report["top_artists"]
    )

    #ENSURE not html code injection
    tracks_html = "".join(
        f"<li>{escape(str(t['name']))} - "
        f"{escape(str(t['artist']))} ({t['plays']} plays)</li>"
        for t in final_report["top_tracks"]
    )



    max_mins = max(final_report["minutes_by_month"].values(), default=1) or 1

    months_html = "".join(
        f'<li class="month-row" style="'
        f"background:linear-gradient(90deg,#A8D2C9 {mins * 100 // max_mins}%,transparent {mins * 100 // max_mins}%);"
        f'"><span>{m}</span><span>{mins} min</span></li>'
        for m, mins in final_report["minutes_by_month"].items()
    )

    return f"""<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {{ font-family: system-ui, sans-serif; background: #A8D2C9; color: #174F4D; margin: 0; padding: 2rem; display: grid; place-items: center; }}
        .card {{ background: #FFF8E9; padding: 1.5rem; border: 2px solid #174F4D; width: min(100%, 520px); display: grid; gap: .75rem; }}
        h2 {{ margin: 0; font-size: 1.35rem; color: #174F4D; border-bottom: 1px solid #F6C1A9; padding-bottom: .4rem; }}
        h3 {{ margin: .5rem 0 0; font-size: 1rem; color: #174F4D; border-bottom: 1px solid #F6C1A9; padding-bottom: .25rem; }}
        p {{ margin: 0; font-size: .92rem; }}
        ul {{ margin: 0; padding-left: 1.2rem; display: grid; gap: .3rem; font-size: .9rem; }}
        .months {{ padding-left: 0; }}
        .month-row {{ list-style: none; border: 1px solid #F6C1A9; padding: .35rem .6rem; display: flex; justify-content: space-between; }}
        a {{ color: #FF8748; font-weight: 600; }}
        a:hover {{ color: #174F4D; }}
        .back {{ display: inline-block; margin-top: .25rem; padding: .45rem .85rem; border: 1px solid #174F4D; background: #A8D2C9; color: #174F4D; text-decoration: none; font-size: .9rem; width: fit-content; }}
        .back:hover {{ background: #FF8748; color: #FFF8E9; }}
    </style>
</head>
<body>
    <div class="card">
        <h2>Report</h2>
        <p><strong>History ID:</strong> {active_id}</p>
        <p><strong>Listening year:</strong> {final_report["year"]}</p>
        <p><strong>Total Minutes:</strong> {final_report["minutes"]}</p>
        <h3>Top Artists</h3>
        <ul>{artists_html}</ul>
        <h3>Top Tracks</h3>
        <ul>{tracks_html}</ul>
        <h3>Minutes by Month</h3>
        <ul class="months">{months_html}</ul>
        <p>Share your Music Report as JSON with a friend: <a href="{share_url}">{share_url}</a></p>
        <a class="back" href="/">Back</a>
    </div>
</body>
</html>"""



@app.get("/api/report/{history_id}")
def get_json_report(
    history_id: str,
    year: int = Query(..., description="The Music Report's Year"),
    top: int = Query(5, ge=1, description="Top arists to include"),

):

    try:
        saved_path = get_history_path_by_id(history_id.strip())
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Saved history file was not found on disk") from exc
    if not saved_path:
        raise HTTPException(status_code=404, detail="History ID not found")
    try:
        report_json = music_report(file_path=str(saved_path), year=year, top=top)
    except (json.JSONDecodeError, ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail="History data is invalid") from exc

    return Response(content=report_json, media_type="application/json")