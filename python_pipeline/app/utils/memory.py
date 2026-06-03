import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, "data")
MEMORY_FILE = os.path.join(DATA_DIR, "database_memori.json")

def _load_memory() -> dict:
    if not os.path.exists(MEMORY_FILE):
        return {}
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def _save_memory(data: dict):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def save_summary(chat_id: str, summary_text: str):
    data = _load_memory()
    chat_str = str(chat_id)
    # Jika data lama masih berupa string (struktur lama), reset menjadi dictionary
    if chat_str not in data or not isinstance(data[chat_str], dict):
        data[chat_str] = {}
    data[chat_str]["summary_text"] = summary_text
    _save_memory(data)

def save_questions(chat_id: str, questions_text: str):
    data = _load_memory()
    chat_str = str(chat_id)
    # Jika data lama masih berupa string (struktur lama), reset menjadi dictionary
    if chat_str not in data or not isinstance(data[chat_str], dict):
        data[chat_str] = {}
    data[chat_str]["questions_text"] = questions_text
    _save_memory(data)

def save_last_wrong_answer(chat_id: str, context: dict):
    data = _load_memory()
    chat_str = str(chat_id)
    if chat_str not in data or not isinstance(data[chat_str], dict):
        data[chat_str] = {}
    data[chat_str]["last_wrong_answer"] = context
    _save_memory(data)

def get_session_data(chat_id: str) -> dict:
    data = _load_memory()
    return data.get(str(chat_id), {})
