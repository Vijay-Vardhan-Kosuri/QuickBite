"""Shared GitHub PR automation engine for Developer 1 and Developer 2."""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from pr_manifest import PR_MANIFEST

REPO_ROOT = Path(__file__).resolve().parent.parent


def run_git(args: list[str], check: bool = True, env: dict | None = None) -> subprocess.CompletedProcess:
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    proc = subprocess.run(
        ["git", *args],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        env=merged_env,
    )
    if check and proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {proc.stderr.strip() or proc.stdout.strip()}")
    return proc


def detect_github_repo() -> str:
    override = os.environ.get("GITHUB_REPO", "").strip()
    if override:
        return override
    proc = run_git(["remote", "get-url", "origin"], check=False)
    url = proc.stdout.strip()
    if not url:
        raise RuntimeError("No git remote 'origin' found. Set GITHUB_REPO=owner/repo or add origin remote.")
    match = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(?:\.git)?$", url)
    if not match:
        raise RuntimeError(f"Could not parse GitHub owner/repo from origin URL: {url}")
    return match.group(1)


def github_api(method: str, path: str, token: str, payload: dict | None = None) -> tuple[int, dict]:
    url = f"https://api.github.com{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode("utf-8")
            return resp.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as err:
        body = err.read().decode("utf-8", errors="ignore")
        try:
            parsed = json.loads(body)
        except Exception:
            parsed = {"message": body}
        return err.code, parsed


def slugify_branch(pr_num: int, title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:50]
    return f"pr-{pr_num:03d}-{slug}"


def run_pr(
    pr_num: int,
    title: str,
    commit_msg: str,
    files: list[str],
    git_name: str,
    git_email: str,
    token: str,
    repo: str,
    push: bool,
    merge: bool,
    allow_empty: bool,
    no_wait: bool,
    dry_run: bool,
) -> None:
    branch = slugify_branch(pr_num, title)
    pr_title = f"PR {pr_num:03d}: {title}"
    print(f"\n==> [{pr_num:03d}] {pr_title} (branch: {branch})")

    if dry_run:
        print(f"    [DRY RUN] commit='{commit_msg}' push={push} merge={merge} allow_empty={allow_empty}")
        return

    run_git(["config", "user.name", git_name])
    run_git(["config", "user.email", git_email])

    # Ensure we branch from latest main
    run_git(["checkout", "main"])
    if push and token:
        auth_remote = f"https://x-access-token:{token}@github.com/{repo}.git"
        run_git(["pull", "--ff-only", auth_remote, "main"], check=False)

    # Create or reset feature branch
    run_git(["checkout", "-B", branch, "main"])

    # Stage mapped files if they exist and have changes
    existing_files = [f for f in files if (REPO_ROOT / f).exists()]
    if existing_files:
        run_git(["add", "--", *existing_files], check=False)

    diff_check = run_git(["diff", "--cached", "--quiet"], check=False)
    has_staged = diff_check.returncode != 0

    commit_args = ["commit", "-m", commit_msg]
    if not has_staged:
        if allow_empty:
            commit_args.append("--allow-empty")
        else:
            print(f"    [SKIP] No staged changes for PR {pr_num:03d} (use --allow-empty to force).")
            run_git(["checkout", "main"])
            return

    run_git(commit_args)

    if push:
        auth_remote = f"https://x-access-token:{token}@github.com/{repo}.git"
        run_git(["push", "-u", auth_remote, branch, "--force-with-lease"])

        status_code, pr_resp = github_api(
            "POST",
            f"/repos/{repo}/pulls",
            token,
            {
                "title": pr_title,
                "head": branch,
                "base": "main",
                "body": f"Automated QuickBite PR {pr_num:03d}\n\nCommit: `{commit_msg}`",
            },
        )
        if status_code == 201:
            pr_number = pr_resp["number"]
            print(f"    Created PR #{pr_number}: {pr_resp.get('html_url')}")
        elif status_code == 422:
            # PR may already exist for this branch
            _, existing = github_api("GET", f"/repos/{repo}/pulls?head={repo.split('/')[0]}:{branch}&state=open", token)
            if isinstance(existing, list) and existing:
                pr_number = existing[0]["number"]
                print(f"    Reusing open PR #{pr_number}")
            else:
                raise RuntimeError(f"Failed to create PR {pr_num:03d}: {pr_resp}")
        else:
            raise RuntimeError(f"GitHub PR creation failed ({status_code}): {pr_resp}")

        if merge:
            if not no_wait:
                time.sleep(2)
            m_code, m_resp = github_api(
                "PUT",
                f"/repos/{repo}/pulls/{pr_number}/merge",
                token,
                {"commit_title": pr_title, "merge_method": "squash"},
            )
            if m_code in (200, 201):
                print(f"    Merged PR #{pr_number} into main.")
                github_api("DELETE", f"/repos/{repo}/git/refs/heads/{branch}", token)
            else:
                raise RuntimeError(f"Failed to merge PR #{pr_number} ({m_code}): {m_resp}")

    run_git(["checkout", "main"])
    if push and merge and token:
        auth_remote = f"https://x-access-token:{token}@github.com/{repo}.git"
        run_git(["pull", "--ff-only", auth_remote, "main"], check=False)


def main(dev_id: int) -> None:
    parser = argparse.ArgumentParser(description=f"QuickBite Developer {dev_id} PR Automation")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help=f"List PRs assigned to Developer {dev_id}")

    run_p = sub.add_parser("run-all", help=f"Create, push, and optionally merge Developer {dev_id} PRs")
    run_p.add_argument("--push", action="store_true", help="Push branches and open GitHub PRs")
    run_p.add_argument("--merge", action="store_true", help="Merge opened PRs into main")
    run_p.add_argument("--allow-empty", action="store_true", help="Allow empty commits if files are already on main")
    run_p.add_argument("--no-wait", action="store_true", help="Do not wait between PR creation and merge")
    run_p.add_argument("--start", type=int, default=1, help="Start PR number (inclusive)")
    run_p.add_argument("--end", type=int, default=120, help="End PR number (inclusive)")
    run_p.add_argument("--dry-run", action="store_true", help="Preview PRs without modifying git or GitHub")

    args = parser.parse_args()
    assigned = [row for row in PR_MANIFEST if row[1] == dev_id]

    if args.command == "list":
        for num, _, title, commit_msg, _ in assigned:
            print(f"PR {num:03d}: {title} | {commit_msg}")
        print(f"\nTotal assigned to Developer {dev_id}: {len(assigned)} PRs")
        return

    git_name = os.environ.get(f"DEV{dev_id}_GIT_NAME", "").strip()
    git_email = os.environ.get(f"DEV{dev_id}_GIT_EMAIL", "").strip()
    token = os.environ.get(f"DEVELOPER_{dev_id}_GITHUB_TOKEN", "").strip()

    if not args.dry_run:
        if not git_name or not git_email:
            sys.exit(f"Error: Set DEV{dev_id}_GIT_NAME and DEV{dev_id}_GIT_EMAIL environment variables.")
        if args.push and not token:
            sys.exit(f"Error: Set DEVELOPER_{dev_id}_GITHUB_TOKEN when using --push.")

    repo = detect_github_repo() if not args.dry_run else "owner/quickbite"
    selected = [row for row in assigned if args.start <= row[0] <= args.end]
    print(f"Developer {dev_id} ({git_name or 'dry-run'}) -> {len(selected)} PRs targeting {repo}")

    for pr_num, _, title, commit_msg, files in selected:
        run_pr(
            pr_num=pr_num,
            title=title,
            commit_msg=commit_msg,
            files=files,
            git_name=git_name,
            git_email=git_email,
            token=token,
            repo=repo,
            push=args.push,
            merge=args.merge,
            allow_empty=args.allow_empty,
            no_wait=args.no_wait,
            dry_run=args.dry_run,
        )

    print(f"\nCompleted {len(selected)} PR(s) for Developer {dev_id}.")
