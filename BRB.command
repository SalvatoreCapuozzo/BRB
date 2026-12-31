#!/bin/sh
# macOS: double-click to open the app. Ubuntu: right-click, "Run as a Program", or: sh BRB.command
# It needs Python 3.10 or later and installs nothing.
cd "$(dirname "$0")" || exit 1
for python in .venv/bin/python python3.14 python3.13 python3.12 python3.11 python3.10 python3; do
  if command -v "$python" >/dev/null 2>&1 && "$python" -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null; then
    exec "$python" -m brb_interface "$@"
  fi
done
echo "Python 3.10 or later was not found. Ubuntu: sudo apt install python3. macOS: https://www.python.org/downloads/"
printf "Press Enter to close. "; read -r _
exit 1
