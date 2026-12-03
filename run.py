import argparse
import logging
from pathlib import Path

from library_app.controllers.app_controller import AppController
from library_app.db.migrations import initialize_database
from library_app.db.session import engine
from library_app.views.main_window import MainWindow


def main():
    parser = argparse.ArgumentParser(description="Library Manager")
    parser.add_argument("--smoke-test", action="store_true", help="Open each screen and exit")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    Path(engine.url.database).parent.mkdir(parents=True, exist_ok=True)
    initialize_database(engine)
    window = MainWindow(AppController())
    if args.smoke_test:
        window.root.withdraw()
        window.show_members_view()
        window.show_loans_view()
        window.root.update_idletasks()
        window.root.destroy()
    else:
        window.run()


if __name__ == "__main__":
    main()
