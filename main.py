import sys
import gi
gi.require_version('Gtk', '4.0')
from gi.repository import Gtk, Gio

from ui import MainWindow

class MyNotesApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="com.example.mynotes",
                         flags=Gio.ApplicationFlags.FLAGS_NONE)

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = MainWindow(self)
        win.present()

if __name__ == '__main__':
    app = MyNotesApp()
    exit_status = app.run(sys.argv)
    sys.exit(exit_status)
