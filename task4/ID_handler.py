import json
from pathlib import Path



HISTORIES_DIR = Path("saved_histories")
INDEX_FILE = HISTORIES_DIR / "index.json"

def load_index():

    if not INDEX_FILE.is_file():

        return {}

    data = json.loads(INDEX_FILE.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def save_index(history_id: str, filename:str):

    index = load_index()
    index[str(history_id)] = filename
    tmp_file = INDEX_FILE.with_suffix(".json.tmp")

    tmp_file.write_text(json.dumps(index, indent=2), encoding="utf-8")
    tmp_file.replace(INDEX_FILE)


def get_history_path_by_id(history_id):

    index = load_index()
    filename = index.get(history_id)

    if not filename or not isinstance(filename, str):
        return None

    candidate = (HISTORIES_DIR / Path(filename).name).resolve()
    if candidate.parent != HISTORIES_DIR.resolve() or not candidate.is_file():
        raise FileNotFoundError(f"Saved file for {history_id} was not found on disk")

    return candidate