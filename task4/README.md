Task 4 — Your year as a service

This mini project creates a music report similar to task3's code. It displays it to the user in HTML format and gives the option to access and share each report in pure JSON format through a generated custom URL. Users can access their histories and their reports by a unique-id assigned to each history.

The project is split into 3 main scripts app.py, ID_handler.py and stats.py.




Requirements:
- Python 3.10+
- FastAPI
- Uvicorn
- python-multipart

Install dependencies:
pip install fastapi uvicorn python-multipart

How to Run:

Ensure you are on the directory task4 with app.py, ID_handler.py and stats.py included inside.

Power Shell
uvicorn app:app --reload

Then open: http://127.0.0.1:8000
Inside upload your json file, or specific ID if file has already been uploaded, along with the year and top artists to be displayed in the report.





## Endpoints

### GET /

Displays the HTML upload form.

No parameters are needed.

**Example:**

```powershell
curl.exe http://127.0.0.1:8000/
```

### POST /report

Generates and displays the music report in HTML format. You can either upload a new JSON file or use an ID from a history you have already uploaded.

**Parameters:**
- `Year` (required): The year for which you want to generate the report. Must be 1900 or later. (design choice to ensure no invalid years)
- `Top` (optional): Number of top artists and tracks to display. Defaults to 5.
- `file` (optional): The JSON listening-history file you want to upload.
- `saved_file_id` (optional): ID of a history that has already been uploaded.

You should provide either a file or a saved history ID. If both are provided, the saved ID takes priority.

**Example – Uploading a new history:**

```powershell
curl.exe -X POST http://127.0.0.1:8000/report `
  -F "Year=2025" `
  -F "Top=5" `
  -F "file=@history.json"
```

**Example – Using an existing history ID:**

```powershell
curl.exe -X POST http://127.0.0.1:8000/report `
  -F "Year=2025" `
  -F "Top=5" `
  -F "saved_file_id=YOUR_HISTORY_ID"
```

Replace `history.json` with the path to your actual JSON file.

Replace `YOUR_HISTORY_ID` with an ID generated after uploading a history.

### GET /api/report/{history_id}

Returns the music report in JSON format.

**Parameters:**
- `history_id` (required): The unique ID of a previously uploaded history. It is included in the URL.
- `year` (required): The year for which you want to generate the report.
- `top` (optional): Number of top artists and tracks to include. Defaults to 5.

**Example:**

```powershell
curl.exe "http://127.0.0.1:8000/api/report/YOUR_HISTORY_ID?year=2025&top=5"
```

Replace `YOUR_HISTORY_ID` with an existing history ID. You must upload a history first to obtain one.



Invalid requests return HTTP 400, missing histories return 404, and missing or invalid parameters return 422.

Uploaded histories are stored as individual JSON files in saved_histories/, while index.json maps unique UUIDs to filenames, allowing histories to persist after server restarts. (the directory saved histories and index,json are created if they do not exist)



You can use cloned_histories to see how it works with different json files.
Note: if there are no values for year it is intentionally left with 0's since in that year there are 0 total minutes arists and minutes per month.
