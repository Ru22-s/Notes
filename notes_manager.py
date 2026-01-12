import os
import json
import uuid
from pathlib import Path

NOTES_DIR = Path.home() / ".config" / "mynotes"

class NotesManager:
    def __init__(self):
        self._ensure_notes_dir()

    def _ensure_notes_dir(self):
        if not NOTES_DIR.exists():
            NOTES_DIR.mkdir(parents=True, exist_ok=True)

    def load_notes(self):
        """Loads all notes from the notes directory."""
        notes = []
        for file_path in NOTES_DIR.glob("*.json"):
            try:
                with open(file_path, "r") as f:
                    note = json.load(f)
                    # Ensure basic fields exist
                    if "id" in note and "title" in note and "content" in note:
                        notes.append(note)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading note {file_path}: {e}")

        # Sort notes by title or modification time? Let's sort by title for now.
        notes.sort(key=lambda x: x.get("title", "").lower())
        return notes

    def create_note(self, title="New Note", content=""):
        """Creates a new note and saves it."""
        note_id = str(uuid.uuid4())
        note = {
            "id": note_id,
            "title": title,
            "content": content
        }
        self.save_note(note)
        return note

    def save_note(self, note):
        """Saves a note to a JSON file."""
        if "id" not in note:
            return # Should probably raise an error

        file_path = NOTES_DIR / f"{note['id']}.json"
        try:
            with open(file_path, "w") as f:
                json.dump(note, f, indent=4)
        except IOError as e:
            print(f"Error saving note {file_path}: {e}")

    def delete_note(self, note_id):
        """Deletes a note file."""
        file_path = NOTES_DIR / f"{note_id}.json"
        if file_path.exists():
            try:
                os.remove(file_path)
            except OSError as e:
                print(f"Error deleting note {file_path}: {e}")
