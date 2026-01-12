import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Gdk', '4.0')

# Try to import GtkSource, fallback to standard TextView if not present (handled in exception or check)
HAS_GTKSOURCE = False
try:
    gi.require_version('GtkSource', '5')
    from gi.repository import GtkSource
    HAS_GTKSOURCE = True
except (ValueError, ImportError):
    print("GtkSourceView not found, falling back to standard TextView.")

from gi.repository import Gtk, Gdk, GLib, Pango

from notes_manager import NotesManager

class MainWindow(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="MyNotes")
        self.set_default_size(800, 600)

        # Force Dark Theme preference
        settings = Gtk.Settings.get_default()
        settings.set_property("gtk-application-prefer-dark-theme", True)

        # Initialize Data Manager
        self.notes_manager = NotesManager()
        self.current_note = None
        self.save_timeout_id = None

        # Cache notes in memory to avoid constant disk I/O
        self.notes_cache = {}

        # Setup UI
        self._setup_css()
        self._build_ui()
        self._load_notes()

        # Connect close request to ensure data is saved
        self.connect("close-request", self.on_close_request)

    def _setup_css(self):
        css_provider = Gtk.CssProvider()
        try:
            css_provider.load_from_path("style.css")
            display = Gdk.Display.get_default()
            Gtk.StyleContext.add_provider_for_display(
                display, css_provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
            )
        except Exception as e:
            print(f"Failed to load CSS: {e}")

        self.add_css_class("glass-window")

    def _build_ui(self):
        # Header Bar
        header = Gtk.HeaderBar()
        self.set_titlebar(header)

        # Add Button
        add_btn = Gtk.Button(icon_name="list-add-symbolic")
        add_btn.connect("clicked", self.on_add_clicked)
        header.pack_start(add_btn)

        # Delete Button
        delete_btn = Gtk.Button(icon_name="user-trash-symbolic")
        delete_btn.connect("clicked", self.on_delete_clicked)
        header.pack_end(delete_btn)

        # Main Layout (Paned for resizable sidebar)
        paned = Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL)
        paned.set_position(250) # Initial split position
        self.set_child(paned)

        # Sidebar (Left)
        sidebar_scroll = Gtk.ScrolledWindow()
        sidebar_scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.sidebar_list = Gtk.ListBox()
        self.sidebar_list.connect("row-selected", self.on_note_selected)
        self.sidebar_list.add_css_class("sidebar")
        sidebar_scroll.set_child(self.sidebar_list)
        paned.set_start_child(sidebar_scroll)

        # Content Area (Right)
        content_scroll = Gtk.ScrolledWindow()

        if HAS_GTKSOURCE:
            self.text_buffer = GtkSource.Buffer()
            self.text_view = GtkSource.View.new_with_buffer(self.text_buffer)
            self._setup_markdown_highlighting()
        else:
            self.text_view = Gtk.TextView()
            self.text_buffer = self.text_view.get_buffer()

        self.text_view.set_wrap_mode(Gtk.WrapMode.WORD)
        self.text_view.set_top_margin(20)
        self.text_view.set_bottom_margin(20)
        self.text_view.set_left_margin(20)
        self.text_view.set_right_margin(20)

        # Connect buffer changed signal
        self.text_buffer.connect("changed", self.on_text_changed)

        content_scroll.set_child(self.text_view)
        paned.set_end_child(content_scroll)

    def _setup_markdown_highlighting(self):
        lm = GtkSource.LanguageManager.get_default()
        lang = lm.get_language("markdown")
        if lang:
            self.text_buffer.set_language(lang)

        sm = GtkSource.StyleSchemeManager.get_default()
        # Try to find a dark scheme
        scheme = sm.get_scheme("oblivion") or sm.get_scheme("classic-dark")
        if scheme:
            self.text_buffer.set_style_scheme(scheme)

        # Optional: Enable line numbers or other source view features
        self.text_view.set_show_line_numbers(False)

    def _load_notes(self):
        # Clear existing items
        child = self.sidebar_list.get_first_child()
        while child:
            next_child = child.get_next_sibling()
            self.sidebar_list.remove(child)
            child = next_child

        # Load notes and populate cache
        notes = self.notes_manager.load_notes()
        self.notes_cache = {note["id"]: note for note in notes}

        for note in notes:
            self._add_note_to_sidebar(note)

        # Select first note if available
        if notes:
            row = self.sidebar_list.get_row_at_index(0)
            self.sidebar_list.select_row(row)

    def _add_note_to_sidebar(self, note):
        row = Gtk.ListBoxRow()
        label = Gtk.Label(label=note.get("title", "Untitled"))
        label.set_xalign(0)
        label.set_margin_start(10)
        label.set_margin_end(10)
        label.set_margin_top(10)
        label.set_margin_bottom(10)
        row.set_child(label)
        # Store the note ID in the row for retrieval
        row.note_id = note["id"]
        self.sidebar_list.append(row)

    def on_add_clicked(self, button):
        # Ensure current note is saved before creating new one
        self._save_current_note_if_pending()

        note = self.notes_manager.create_note("New Note", "")
        self.notes_cache[note["id"]] = note
        self._add_note_to_sidebar(note)

        # Select the new note
        last_index = 0
        child = self.sidebar_list.get_first_child()
        while child:
            last_index += 1
            child = child.get_next_sibling()

        row = self.sidebar_list.get_row_at_index(last_index - 1)
        self.sidebar_list.select_row(row)
        self.text_view.grab_focus()

    def on_delete_clicked(self, button):
        row = self.sidebar_list.get_selected_row()
        if row:
            note_id = row.note_id

            # Remove from cache and disk
            if note_id in self.notes_cache:
                del self.notes_cache[note_id]
            self.notes_manager.delete_note(note_id)

            self.sidebar_list.remove(row)

            # If deleted note was current, clear selection
            if self.current_note and self.current_note["id"] == note_id:
                self.current_note = None
                self.text_buffer.set_text("")

    def on_note_selected(self, box, row):
        # Save previous note if there are pending changes
        self._save_current_note_if_pending()

        if row:
            note_id = row.note_id

            # Retrieve from cache
            target_note = self.notes_cache.get(note_id)

            if target_note:
                self.current_note = target_note

                # Block signal to prevent triggering on_text_changed logic (autosave loop)
                with self.text_buffer.handler_block_by_func(self.on_text_changed):
                    self.text_buffer.set_text(target_note.get("content", ""))

        else:
            self.current_note = None
            with self.text_buffer.handler_block_by_func(self.on_text_changed):
                self.text_buffer.set_text("")

    def on_text_changed(self, buffer):
        if self.current_note:
            # Update content
            start_iter = buffer.get_start_iter()
            end_iter = buffer.get_end_iter()
            text = buffer.get_text(start_iter, end_iter, True)

            self.current_note["content"] = text

            # Update title from first line
            lines = text.split('\n')
            new_title = lines[0].strip() if lines and lines[0].strip() else "New Note"
            if len(new_title) > 30:
                new_title = new_title[:30] + "..."

            old_title = self.current_note["title"]
            self.current_note["title"] = new_title

            # Debounce save
            if self.save_timeout_id:
                GLib.source_remove(self.save_timeout_id)

            self.save_timeout_id = GLib.timeout_add(500, self._save_current_note)

            # Update sidebar label if title changed
            if old_title != new_title:
                row = self.sidebar_list.get_selected_row()
                if row:
                    label = row.get_child()
                    if isinstance(label, Gtk.Label):
                        label.set_label(new_title)

    def on_close_request(self, window):
        """Handle application close request to save pending changes."""
        self._save_current_note_if_pending()
        return False # Propagate the close event

    def _save_current_note_if_pending(self):
        """Force save if there is a pending timeout."""
        if self.save_timeout_id:
            GLib.source_remove(self.save_timeout_id)
            self._save_current_note()

    def _save_current_note(self):
        if self.current_note:
            self.notes_manager.save_note(self.current_note)
        self.save_timeout_id = None
        return False # Stop the timer
