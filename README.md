# LeetCode Progress

| Difficulty | Count |
|------------|--------|
| Easy       | 52 |
| Medium     | 26 |
| Hard       | 3 |
| Total      | 81 |

## Sync to GitHub

Set up the local Python environment from the repository root.

```sh
uv venv
uv pip install requests markdownify python-dotenv
```

Set `LEETCODE_SESSION` and `CSRFTOKEN` to your signed-in LeetCode cookies
in `~/.leetcode_sync/.env` or as environment variables. Use the value of the
`csrftoken` cookie for `CSRFTOKEN`.

Sync all accepted solutions, or pass problem URLs or slugs to sync a selection.
Both commands commit the synced files and push to the current Git branch's upstream.

```sh
./sync.fish
./sync.fish https://leetcode.com/problems/valid-parentheses/ merge-intervals
```

Each problem keeps its numbered folder and README. The latest accepted submission
in each language is saved in that folder, for example as `solution.c`,
`solution.cpp`, or `solution.py`. Python 2 uses `solution.python2.py`. Languages
that share an extension use distinct filenames, such as `solution.mysql.sql`
and `solution.postgresql.sql`. The progress table counts solved problems once.

The Python entry point automatically commits synced changes locally. Use
`--no-commit` to update files without making a commit. Unchanged solutions
reuse the local cache when the LeetCode submission ID and file contents match.

```sh
uv run python sync_questions.py
uv run python sync_questions.py --no-commit valid-parentheses merge-intervals
```
