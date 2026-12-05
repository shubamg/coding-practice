# Copy reconciliation

This repository is the single canonical local working copy for `solutions_in_python`.

Sources reconciled on 2026-12-05:

- OneDrive working copy: preserved in Git branch `reconcile/onedrive-snapshot`; its versions were selected for conflicting files.
- Google Drive working copy: preserved in Git branch `reconcile/google-drive-snapshot` and in the local recovery snapshot.

Unique useful files from both copies were retained. The Google-only `visa/` folder was excluded from the final tree because it contained a session file, logs, and credential-oriented automation modules. It remains recoverable in `/Users/shubhamgu/.Trash/ReconciliationBackup-2026-12-05/` and in the Google snapshot branch.

Generated metadata such as `.DS_Store` and `.idea/` is excluded by `.gitignore`.
