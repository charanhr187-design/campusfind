# CampusFind
Campus lost and found built with Flask, SQLite and hand-written data structures. All data is synthetic (60 seeded records).

## Run
Quick start: double-click run.bat (Windows) or use `sh run.sh` (Mac/Linux). run.bat asks you to choose a reviewer key.

    pip install -r requirements.txt
    REVIEW_KEY=choose-a-key python app.py      # open http://127.0.0.1:5000
    python -c "import test_app as t; t.test_structures(); t.test_delete_undo_and_claims()"
On Windows PowerShell set the key first: `$env:REVIEW_KEY="choose-a-key"; python app.py`

## Deploy (Render)
Push to GitHub, then choose New > Blueprint, pick the repo and enter REVIEW_KEY.
The free plan's disk is temporary, so added records reset on restart or redeploy.

## Features and DSA logic
Report, search, sort and match items; claim queue, undo delete (reviewer), performance table. See REPORT.md and dsa.py.

[Live URL: _add after deploying_](https://campusfind-jhut.onrender.com)
