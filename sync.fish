#!/usr/bin/env fish

set -l root (dirname (status --current-filename))
set -l python "$root/.venv/bin/python"

if not test -x "$python"
    echo "Create the Python environment using the setup commands in README.md." >&2
    exit 1
end

"$python" "$root/sync_questions.py" --publish $argv
or exit $status

for file in "$root"/*.cpp
    rm -f -- "$file"
end
