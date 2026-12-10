# LeetCode Progress

| Difficulty | Count |
|------------|--------|
| Easy       | 52 |
| Medium     | 24 |
| Hard       | 3 |
| Total      | 79 |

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

To sync locally first, use the Python entry point.

```sh
.venv/bin/python sync_questions.py valid-parentheses merge-intervals
```
