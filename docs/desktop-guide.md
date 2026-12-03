# Desktop operations

## Locate the active database

| Launch method | Default data location |
| --- | --- |
| LibraryManager.exe | %LOCALAPPDATA%\LibraryManager\library.db |
| Source checkout | Existing library.db at the repository root, otherwise the per-user location above |
| Start-Demo.cmd from the extracted demo bundle | demo-library.db beside the launcher |

An explicit **LIBRARY_DB_PATH** takes precedence. To open a particular database, run this from the folder containing the executable. Replace the example path with the full path of your existing file.

~~~powershell
$env:LIBRARY_DB_PATH = 'D:\LibraryData\library.db'
Test-Path -LiteralPath $env:LIBRARY_DB_PATH
.\LibraryManager.exe
~~~

For an existing library, verify that the check prints **True**. A new path initializes an empty library. The environment setting applies to this PowerShell session and the processes it launches. Source users can also copy [.env.example](../.env.example) to .env in the repository root and set LIBRARY_DB_PATH there.

## Upgrade and verify

1. Close every instance using the database. Copy the database to a dated backup folder before launching the new version. If SQLite companion files are present, keep them together with the database.
2. Test the upgrade on a separate copy first. Point LIBRARY_DB_PATH at that copy and open the new executable.
3. Compare the books, available quantities and active loans with the original library. Open **Loans → History** and filter by a known member ID to check a returned loan.
4. After verification, point the app at the intended working database. Keep the dated backup for recovery.

Schema version 1 adds a nullable due date and enforces one open loan per reader and book. Old deadlines remain unknown. The upgrade retains recorded stock and ISBN values. Correct an invalid ISBN using the physical book before issuing it again. A discrepancy between total and available copies should be reconciled against actual stock.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| The library appears empty after switching to the executable | Check the active database path. A checkout can use a project-local database while the executable defaults to the per-user folder. |
| Upgrade encounters duplicate active loans | Keep the backup. Review open loans for the same reader and book on a working copy and reconcile them against circulation records before retrying. |
| The database requires a newer Library Manager | Use a compatible application version. For recovery with the older application, point it to a separate copy of the pre-upgrade backup. |
| A returned loan disappears from the list | The Active filter shows open loans. Use History and the member ID to find the return date. |
