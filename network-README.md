# Install TimeSheet

1. Save and quit your current TimeSheet app before upgrading.
2. Run `network_install.bat` from this folder.
3. Choose **Install** or **Upgrade** in the app.
4. Start TimeSheet from your desktop or Start menu shortcut.

Python is not required. The installer keeps your existing personal settings and time records. The app installs in `%LOCALAPPDATA%\TimeSheet`.

## Use shared project descriptions

Use version 2.3.4 or later to load descriptions from `Projects\project_aliases.json` automatically. Existing installations need this update once. Accept the in-app update when offered, or use the network installer.

The app checks the catalogue at startup and every five minutes. Keep `W:` connected for the first download and later updates. After the first download, the local cache supplies descriptions offline.

Personal aliases take precedence over shared descriptions. In **Settings**, remove a personal alias to use the shared name. The app's **Update from CMAP Export** button imports personal overrides only.

## Update descriptions for everyone

1. Export the project list from CMAP as a CSV.
2. Drag the CSV onto `Update projects.bat`. Alternatively, double-click the batch file to use the newest `Export_*.csv` in your Downloads folder.
3. Check that the command reports the published project count.

The publisher retries file-lock conflicts for up to ten seconds. If the catalogue remains locked, it keeps the previous file. Close any editor or preview displaying the catalogue and try again.

The publisher includes only project numbers and descriptions. It excludes budgets, completion percentages, client columns, and owners. It keeps historical descriptions omitted from the latest export. Previous catalogues are saved in `Projects\Backups`.

Ask IT to give staff read access to `Projects` and restrict write access to the people who maintain the catalogue.

## Find older files

`SS` contains the retired installer, Python environment, viewer, and support files. Do not use the archived installer for new installations.

Existing `timesheet_data` and `timetracker_config.json` remain untouched in their original locations. They are not the shared project catalogue. The updated executable stores personal settings and its description cache locally, even if launched from the network folder.
