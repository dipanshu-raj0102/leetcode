import argparse
import os
import re
import subprocess
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import quote, urlsplit

import requests
from dotenv import dotenv_values
from markdownify import markdownify


REPO = Path(__file__).resolve().parent
PROBLEMS = REPO / "problems"
CONFIG = Path.home() / ".leetcode_sync" / ".env"
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
NUMBERED = re.compile(rf"[0-9]{{4,}}-({SLUG})")
PLACEHOLDER = "Add any notes or explanations about your solution here."

GRAPHQL_URL = "https://leetcode.com/graphql/"

QUESTION_QUERY = """
query questionData($titleSlug: String!) {
    question(titleSlug: $titleSlug) {
        questionFrontendId
        title
        titleSlug
        content
        difficulty
        exampleTestcases
        topicTags {
            name
        }
    }
}
"""

SUBMISSIONS_QUERY = """
query submissionList($offset: Int!, $limit: Int!) {
    userStatus { isSignedIn }
    submissionList(offset: $offset, limit: $limit) {
        hasNext
        submissions { id titleSlug lang timestamp statusDisplay }
    }
}
"""

SUBMISSION_QUERY = """
query submissionDetails($submissionId: Int!) {
    submissionDetails(submissionId: $submissionId) {
        code
        statusCode
        lang { name }
        question { titleSlug }
    }
}
"""

LANGUAGE_ALIASES = {
    "c++": "cpp",
    "c#": "csharp",
    "golang": "go",
    "python2": "python",
}

LANGUAGE_SUFFIXES = {
    "bash": "sh",
    "c": "c",
    "cpp": "cpp",
    "csharp": "cs",
    "dart": "dart",
    "elixir": "ex",
    "erlang": "erl",
    "go": "go",
    "java": "java",
    "javascript": "js",
    "kotlin": "kt",
    "mssql": "mssql.sql",
    "mysql": "mysql.sql",
    "oraclesql": "oracle.sql",
    "pandas": "pandas.py",
    "php": "php",
    "postgresql": "postgresql.sql",
    "python": "python2.py",
    "python3": "py",
    "racket": "rkt",
    "ruby": "rb",
    "rust": "rs",
    "scala": "scala",
    "swift": "swift",
    "typescript": "ts",
}


def parse_question(value):
    if re.fullmatch(SLUG, value):
        return value

    url = urlsplit(value)
    if url.scheme in ("http", "https") and url.netloc in ("leetcode.com", "www.leetcode.com"):
        match = re.fullmatch(rf"/problems/({SLUG})(?:/[^/]*)*/?", url.path)
        if match:
            return match.group(1)

    raise argparse.ArgumentTypeError(f"Expected a LeetCode problem URL or slug, got {value!r}")


def load_credentials():
    config = dotenv_values(CONFIG, interpolate=False) if CONFIG.is_file() else {}
    credentials = {
        key: os.environ.get(key) or config.get(key)
        for key in ("LEETCODE_SESSION", "CSRFTOKEN")
    }
    if not all(credentials.values()):
        raise RuntimeError(f"Set LEETCODE_SESSION and CSRFTOKEN in {CONFIG} or the environment.")
    return credentials


def query_leetcode(credentials, operation, query, variables):
    csrf = credentials["CSRFTOKEN"]
    headers = {
        "Origin": "https://leetcode.com",
        "Referer": "https://leetcode.com/",
        "User-Agent": "Mozilla/5.0",
        "x-csrftoken": csrf,
    }
    cookies = {"LEETCODE_SESSION": credentials["LEETCODE_SESSION"], "csrftoken": csrf}

    response = requests.post(
        GRAPHQL_URL,
        json={"operationName": operation, "variables": variables, "query": query},
        headers=headers,
        cookies=cookies,
        allow_redirects=False,
        timeout=30,
    )

    response.raise_for_status()

    try:
        data = response.json()
        if data.get("errors"):
            raise RuntimeError(f"LeetCode rejected {operation}. Check your session and CSRF cookies.")
        return data["data"]
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        raise RuntimeError(f"Unexpected response from LeetCode for {operation}") from error


def fetch_question(slug, credentials):
    data = query_leetcode(credentials, "questionData", QUESTION_QUERY, {"titleSlug": slug})
    question = data["question"]
    if question is None:
        raise RuntimeError(f"Question not found: {slug}")
    return question


def solution_filename(language):
    language = language.lower()
    language = LANGUAGE_ALIASES.get(language, language)
    if not language:
        raise RuntimeError("LeetCode returned a submission without a language")
    suffix = LANGUAGE_SUFFIXES.get(language) or f"{quote(language, safe='')}.txt"
    return f"solution.{suffix}"


def latest_accepted_submissions(credentials, questions):
    latest = {}
    offset = 0
    while True:
        data = query_leetcode(
            credentials, "submissionList", SUBMISSIONS_QUERY, {"offset": offset, "limit": 20}
        )
        if data["userStatus"]["isSignedIn"] is not True:
            raise RuntimeError("LeetCode session expired. Refresh your session and CSRF cookies.")

        page = data["submissionList"]
        submissions = page["submissions"]
        for submission in submissions:
            slug = submission["titleSlug"]
            if submission["statusDisplay"] != "Accepted" or (questions and slug not in questions):
                continue
            if not re.fullmatch(SLUG, slug):
                raise RuntimeError(f"Unexpected LeetCode problem slug: {slug!r}")
            filename = solution_filename(submission["lang"])
            order = (int(submission["timestamp"]), int(submission["id"]))
            previous = latest.get((slug, filename))
            if previous is None or order > previous:
                latest[slug, filename] = order

        if not page["hasNext"]:
            return latest
        if not submissions:
            raise RuntimeError("LeetCode returned an empty page before the end of submission history")
        offset += len(submissions)


def fetch_accepted_code(submission_id, slug, filename, credentials):
    data = query_leetcode(
        credentials, "submissionDetails", SUBMISSION_QUERY, {"submissionId": submission_id}
    )
    detail = data["submissionDetails"]
    if (
        not detail
        or str(detail["statusCode"]) != "10"
        or detail["question"]["titleSlug"] != slug
        or solution_filename(detail["lang"]["name"]) != filename
    ):
        raise RuntimeError(f"Could not verify accepted submission {submission_id} for {slug}")

    code = detail["code"]
    if not isinstance(code, str) or not code.strip():
        raise RuntimeError(f"LeetCode returned no code for accepted submission {submission_id}")
    return code.encode("utf-8")


def clean_markdown(content):
    return markdownify(content, heading_style="ATX").strip()


def is_placeholder(readme):
    text = readme.strip()
    return text in ("", PLACEHOLDER, f"- {PLACEHOLDER}") or bool(
        re.fullmatch(
            rf"# [^\n]+\n\s*## Difficulty:[ \t]*\n[^\n]+\n\s*"
            rf"## Language:[ \t]*\n[^\n]+\n\s*"
            rf"## Notes:[ \t]*\n- {re.escape(PLACEHOLDER)}",
            text,
        )
    )


def build_readme(question):
    number = question["questionFrontendId"]
    title = question["title"]
    slug = question["titleSlug"]
    difficulty = question["difficulty"]

    content = clean_markdown(question.get("content") or "")

    tags = [
        tag["name"]
        for tag in question.get("topicTags", [])
    ]

    examples = question.get("exampleTestcases") or ""

    lines = [
        f"# {number}. {title}",
        "",
        f"**Difficulty:** {difficulty}",
        "",
        f"**LeetCode:** https://leetcode.com/problems/{slug}/",
        "",
    ]

    if tags:
        lines.extend([
            "**Topics:** " + ", ".join(tags),
            "",
        ])

    if content:
        lines.extend(["## Problem", "", content, ""])

    if examples:
        lines.extend([
            "## Example Testcases",
            "",
            "```text",
            examples.strip(),
            "```",
            "",
        ])

    return "\n".join(lines)


def numbered_directories():
    return sorted(
        directory for directory in PROBLEMS.iterdir()
        if directory.is_dir() and not directory.is_symlink() and NUMBERED.fullmatch(directory.name)
    )


def readme_text(path):
    if path.is_symlink():
        raise RuntimeError(f"Expected a regular README at {path}")
    return path.read_text(encoding="utf-8") if path.exists() else ""


def write_file(path, content):
    if path.is_symlink():
        raise RuntimeError(f"Expected a regular file at {path}")
    if path.exists() and path.read_bytes() == content:
        return
    with NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
        temp_path = Path(temporary.name)
        try:
            temporary.write(content)
            temporary.close()
            temp_path.chmod(path.stat().st_mode & 0o777 if path.exists() else 0o644)
            temp_path.replace(path)
        finally:
            temp_path.unlink(missing_ok=True)


def sync_question(slug, directories, credentials):
    target = directories.get(slug)
    if target:
        readme = target / "README.md"
        if not is_placeholder(readme_text(readme)):
            return readme

    print(f"Fetching question: {slug}", flush=True)
    question = fetch_question(slug, credentials)
    number = str(question["questionFrontendId"])
    if not re.fullmatch(r"[0-9]+", number) or question["titleSlug"] != slug:
        raise RuntimeError(f"Unexpected problem number or slug returned for {slug}")
    target = target or PROBLEMS / f"{int(number):04d}-{slug}"
    if target.is_symlink():
        raise RuntimeError(f"Expected a regular problem directory at {target}")

    target.mkdir(exist_ok=True)
    readme = target / "README.md"
    write_file(readme, build_readme(question).encode("utf-8"))
    directories[slug] = target
    return readme


def update_progress(directories):
    counts = dict.fromkeys(("Easy", "Medium", "Hard"), 0)
    unknown = 0
    for directory in directories.values():
        if not any(file.is_file() for file in directory.glob("solution.*")):
            continue
        match = re.search(
            r"^\*\*Difficulty:\*\* (Easy|Medium|Hard)$",
            readme_text(directory / "README.md"),
            re.MULTILINE,
        )
        if match:
            counts[match[1]] += 1
        else:
            unknown += 1
    if unknown:
        counts["Unknown"] = unknown

    table = [
        "| Difficulty | Count |",
        "|------------|--------|",
        *(f"| {difficulty:<10} | {count} |" for difficulty, count in counts.items()),
        f"| Total      | {sum(counts.values())} |",
    ]
    readme = REPO / "README.md"
    original = readme_text(readme)
    updated, found = re.subn(
        r"^\| Difficulty \| Count \|\n(?:\|[^\n]+\|\n?)+",
        "\n".join(table) + "\n",
        original,
        count=1,
        flags=re.MULTILINE,
    )
    if not found:
        heading = original.rstrip() or "# LeetCode Progress"
        updated = heading + "\n\n" + "\n".join(table) + "\n"
    write_file(readme, updated.encode("utf-8"))


def git(*args, check=True, capture=False):
    return subprocess.run(
        ["git", *args], cwd=REPO, check=check, capture_output=capture, text=True
    )


def upstream():
    branch = git(
        "symbolic-ref", "--quiet", "--short", "HEAD", check=False, capture=True
    ).stdout.strip()
    if branch:
        remote = git(
            "config", "--get", f"branch.{branch}.remote", check=False, capture=True
        ).stdout.strip()
        ref = git(
            "config", "--get", f"branch.{branch}.merge", check=False, capture=True
        ).stdout.strip()
        if remote and remote != "." and ref.startswith("refs/heads/"):
            git("remote", "get-url", "--push", remote, capture=True)
            return remote, ref
    raise RuntimeError("Configure an upstream remote branch before publishing.")


def publish(paths, remote, ref):
    git("add", "--intent-to-add", "--", *paths)
    diff = git("diff", "--quiet", "HEAD", "--", *paths, check=False)
    if diff.returncode == 1:
        git("commit", "--only", "-m", "Sync LeetCode problems", "--", *paths)
    else:
        diff.check_returncode()
        print("No new LeetCode changes to commit.", flush=True)

    # Also retry pushing a sync commit left behind by a failed push.
    git("push", "--", remote, f"HEAD:{ref}")


def main():
    parser = argparse.ArgumentParser(description="Sync your latest accepted LeetCode solutions by language.")
    parser.add_argument("questions", nargs="*", type=parse_question, help="LeetCode problem URLs or slugs")
    parser.add_argument(
        "--publish", action="store_true", help="commit and push to the current branch's upstream"
    )
    args = parser.parse_args()

    try:
        credentials = load_credentials()
        destination = upstream() if args.publish else None
        latest = latest_accepted_submissions(credentials, set(args.questions))
        accepted_slugs = {slug for slug, _ in latest}
        for slug in dict.fromkeys(args.questions):
            if slug not in accepted_slugs:
                print(f"No accepted submissions for {slug}.")
        if not latest:
            print("No accepted solutions to sync.")
            return 0

        if PROBLEMS.is_symlink():
            raise RuntimeError(f"Expected a regular problems directory at {PROBLEMS}")
        PROBLEMS.mkdir(exist_ok=True)
        directories = {}
        for directory in numbered_directories():
            slug = NUMBERED.fullmatch(directory.name)[1]
            if slug in directories:
                raise RuntimeError(f"Multiple numbered folders for {slug}")
            directories[slug] = directory

        solutions = {}
        for (slug, filename), (_, submission_id) in sorted(latest.items()):
            solutions.setdefault(slug, {})[filename] = submission_id

        paths = []
        for slug, submissions in solutions.items():
            print(f"Syncing {slug} ({len(submissions)} languages)", flush=True)
            contents = {
                filename: fetch_accepted_code(submission_id, slug, filename, credentials)
                for filename, submission_id in submissions.items()
            }
            readme = sync_question(slug, directories, credentials)
            paths.append(readme.relative_to(REPO).as_posix())
            for filename, code in contents.items():
                file = readme.parent / filename
                write_file(file, code)
                paths.append(file.relative_to(REPO).as_posix())

        update_progress(directories)
        if destination:
            publish(["README.md", *paths], *destination)
    except (OSError, RuntimeError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        print(f"Sync failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
