# Library Manager

Library Manager is an offline Windows desktop app for a library circulation desk. A librarian can catalogue books, register readers, issue and return copies, and look up overdue loans or a reader's borrowing history. The application stores its records locally in SQLite.

![Demonstration of the Library Manager desktop workflow](demo.gif)

## Start on Windows

**From the [Windows release](https://github.com/Saeed-Hosseinzadeh/library_management_system/releases/tag/v1.0.0).** Download LibraryManager-Windows.zip. Extract the full ZIP to a writable folder. Open **LibraryManager.exe** for your own library or **Start-Demo.cmd** to explore the included fictional records. The demo saves changes in the extracted folder.

**From a source checkout.** Install Python 3.13 with Tcl/Tk support, then run these commands from the repository root in PowerShell.

~~~powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
~~~

## Try a loan from start to finish

In an empty library:

1. In **Books**, add *Clean Code* by Robert C. Martin with ISBN `9780132350884`. Enter `1` for both total and available copies.
2. In **Members**, register a reader with member ID `DEMO`.
3. In **Loans**, enter the member ID and ISBN and select **Issue Loan**. The active loan shows a due date 14 days after issue. Available stock is now zero.
4. Select that loan and choose **Return selected loan**. Switch to **History**, enter `DEMO` in the member filter and select **Filter**. The returned loan remains visible with its return date, and the copy is available again.

With the bundled demo, go directly to **Loans** and choose **Overdue** to inspect an existing overdue loan.

## How circulation records stay consistent

| Situation | Application behavior |
| --- | --- |
| Two readers request the last copy | SQLite serializes the transactions before the availability check. One loan succeeds. |
| A reader already holds the same title | A unique index on active member/book pairs prevents a second open loan for that pair. Returning it allows a later loan. |
| A librarian edits stock while copies are on loan | The service rejects a change when available copies plus active loans would exceed total copies. |
| A reader or title has borrowing history | The service blocks deletion, including after return, so the history can still be retrieved. |
| A legacy loan has no recorded due date | The upgrade preserves the loan and leaves its deadline blank. Only open loans with a known, past deadline appear under **Overdue**. |

## Development and verification

The UI uses Tkinter and ttk. Controllers manage transaction boundaries, services validate circulation rules, and SQLAlchemy maps books, members and loans to SQLite. Schema upgrades run at startup. See the [migration implementation](library_app/db/migrations.py) and the [regression tests](tests/).

Run the suite from the same environment used to launch the app:

~~~powershell
.\.venv\Scripts\python.exe -m pytest -q
~~~

The suite covers ISBN validation, issuing and returning loans, editing stock with outstanding loans, preserving history, filtering overdue records, repeatable migration and two readers competing for one copy.

- [Desktop operations guide](docs/desktop-guide.md) covers database location, backup, upgrade and recovery.
- [Windows build guide](docs/windows-build.md) covers executable packaging, the screen smoke test and the GitHub Actions artifact.
