# Build and verify the Windows executable

Use Windows and the Python 3.13 environment prepared in the [quick start](../README.md). Run from the repository root.

~~~powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe -m PyInstaller --onefile --windowed --name LibraryManager run.py
~~~

The output is **dist\LibraryManager.exe**. PyInstaller collects the local Tcl/Tk installation, so use a Python installation that can open the desktop app from source.

## Smoke-test the packaged application

In a fresh PowerShell session at the repository root, use a unique temporary database. The test creates a SQLite file, initializes the books, members and loans screens, then exits.

~~~powershell
$env:LIBRARY_DB_PATH = Join-Path $env:TEMP ("library-smoke-" + [guid]::NewGuid() + ".db")
$app = Start-Process .\dist\LibraryManager.exe -ArgumentList '--smoke-test' -PassThru -WindowStyle Hidden
if (-not $app.WaitForExit(60000)) {
    $app.Kill()
    throw 'Desktop smoke test timed out.'
}
if ($app.ExitCode -ne 0) { throw "Desktop smoke test failed ($($app.ExitCode))." }
~~~

## Continuous integration

The [Windows workflow template](windows-workflow.yml) can be installed as `.github/workflows/windows.yml` by a maintainer with workflow permission. Once installed, it is configured for pushes, pull requests and manual runs. It runs pytest, builds the executable, runs the packaged screen check and uploads **LibraryManager-Windows** as a workflow artifact. A successful run contains the executable. The separately assembled desktop demo ZIP also includes a fictional database, a demo launcher and a getting-started text file.
