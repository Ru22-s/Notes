import unittest
import shutil
import tempfile
import notes_manager
from pathlib import Path

class TestNotesManager(unittest.TestCase):
    def setUp(self):
        self.test_dir = Path(tempfile.mkdtemp())
        # Monkeypatch the NOTES_DIR
        self.original_notes_dir = notes_manager.NOTES_DIR
        notes_manager.NOTES_DIR = self.test_dir
        self.manager = notes_manager.NotesManager()

    def tearDown(self):
        notes_manager.NOTES_DIR = self.original_notes_dir
        shutil.rmtree(self.test_dir)

    def test_create_and_load_note(self):
        note = self.manager.create_note("Test Title", "Test Content")
        self.assertEqual(note["title"], "Test Title")

        loaded_notes = self.manager.load_notes()
        self.assertEqual(len(loaded_notes), 1)
        self.assertEqual(loaded_notes[0]["id"], note["id"])
        self.assertEqual(loaded_notes[0]["content"], "Test Content")

    def test_save_and_update_note(self):
        note = self.manager.create_note("Title 1", "Content 1")
        note["content"] = "Updated Content"
        self.manager.save_note(note)

        loaded_notes = self.manager.load_notes()
        self.assertEqual(loaded_notes[0]["content"], "Updated Content")

    def test_delete_note(self):
        note = self.manager.create_note("Delete Me", "")
        self.manager.delete_note(note["id"])

        loaded_notes = self.manager.load_notes()
        self.assertEqual(len(loaded_notes), 0)

if __name__ == '__main__':
    unittest.main()
