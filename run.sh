#!/bin/sh
cd "$(dirname "$0")"
python3 -m venv .venv && .venv/bin/pip install flask==3.1.3 || exit 1
echo "Open http://127.0.0.1:5000"
printf "Reviewer key: "
read REVIEW_KEY
export REVIEW_KEY
.venv/bin/python app.py