#!/usr/bin/env python3
"""
Deploy a site from sites_workspace/{project}/ to a new GitHub repository
with GitHub Pages enabled. Returns the live URL.
"""

import os
import sys
import json
import re
import subprocess
import time
import tempfile
import shutil
from pathlib import Path
from typing import Optional, Dict, Any
import urllib.request
import urllib.error
import random


def _sanitize_ascii_token(token: str) -> str:
    token = (token or "").strip().strip('"').strip("'")
    if token.lower().startswith("bearer "):
        token = token[7:].strip()
    elif token.lower().startswith("token "):
        token = token[6:].strip()
    token = re.sub(r"\s+", "", token)
    # Explicit validation: print message instead of raising UnicodeEncodeError
    try:
        token.encode("ascii")
    except UnicodeEncodeError:
        print("Укажите валидный GITHUB_TOKEN в .env")
        return ""
    return token


def _ascii_token(val: str) -> str:
    val = re.sub(r'^(bearer|token)\s+', '', (val or '').strip().strip('"').strip("'"), flags=re.I)
    return ''.join(ch for ch in val if 32 <= ord(ch) < 127 and not ch.isspace())


def find_env_file(start_path: Path) -> Optional[Path]:
    """Find .env file starting from path, searching up."""
    p = start_path
    while p.parent != p:
        if (p / ".env").exists():
            return p / ".env"
        p = p.parent
    return None


def _load_env():
    env_path = find_env_file(Path(__file__).resolve().parent)
    if not env_path or not env_path.exists():
        return
    for raw in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v


class GitHubDeployer:
    def __init__(self, github_token: str, github_username: str):
        self.github_token = _sanitize_ascii_token(github_token)
        self.github_username = github_username
        self.api_base = "https://api.github.com"
        safe_token = _sanitize_ascii_token(self.github_token)
        self.headers = {
            "Authorization": f"token {_ascii_token(_ascii_token(safe_token))}",
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "AI-Flow-Lab-Deployer"
        }

    def _request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        """Send a request to GitHub API with retry for transient errors.

        Retries on HTTP status codes 409, 429, 502, 503 with exponential backoff
        and jitter. Logs and propagates 422 errors as warnings.
        """
        import random

        max_retries = 5
        base_delay = 1.0  # seconds

        for attempt in range(max_retries):
            try:
                url = f"{self.api_base}{endpoint}"
                req_data = json.dumps(data).encode("utf-8") if data else None
                req = urllib.request.Request(url, data=req_data, headers=self.headers, method=method)
                with urllib.request.urlopen(req, timeout=30) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                # Handle specific error codes
                if e.code in (409, 429, 502, 503):
                    if attempt < max_retries - 1:
                        # Exponential backoff with jitter: delay = base * 2^attempt + jitter
                        jitter = random.uniform(0, 0.5 * base_delay)
                        delay = (base_delay * (2 ** attempt)) + jitter
                        print(f"HTTP {e.code} on {endpoint} (attempt {attempt + 1}/{max_retries}). "
                              f"Retrying in {delay:.2f}s...")
                        time.sleep(delay)
                        continue
                    # Last attempt failed - re-raise
                    raise RuntimeError(f"GitHub API error {e.code}: {e.read().decode('utf-8')}")
                elif e.code == 422:
                    # 422 Unprocessable Entity - log and propagate
                    error_body = e.read().decode("utf-8")
                    raise RuntimeError(f"GitHub API error 422 (Unprocessable Entity): {error_body}")
                else:
                    # Other errors - re-raise immediately
                    raise RuntimeError(f"GitHub API error {e.code}: {e.read().decode('utf-8')}")

    def create_repo(self, repo_name: str, description: str = "", private: bool = False) -> Dict[str, Any]:
        """Create a new GitHub repository."""
        print(f"Creating repository: {repo_name}")
        data = {
            "name": repo_name,
            "description": description,
            "private": private,
            "auto_init": False,
            "has_issues": False,
            "has_projects": False,
            "has_wiki": False
        }
        return self._request("POST", "/user/repos", data)

    def enable_pages(self, repo_name: str, source_branch: str = "main", source_path: str = "/") -> Dict[str, Any]:
        """Enable GitHub Pages for the repository."""
        print(f"Enabling GitHub Pages for: {repo_name}")
        data = {
            "source": {
                "branch": source_branch,
                "path": source_path
            }
        }
        return self._request("POST", f"/repos/{self.github_username}/{repo_name}/pages", data)

    def get_pages_info(self, repo_name: str) -> Dict[str, Any]:
        """Get GitHub Pages deployment info."""
        return self._request("GET", f"/repos/{self.github_username}/{repo_name}/pages")

    def delete_repo(self, repo_name: str) -> None:
        """Delete a repository (for cleanup on failure)."""
        self._request("DELETE", f"/repos/{self.github_username}/{repo_name}")


def validate_html_pre_push(repo_dir: Path) -> list:
    """
    Validate HTML file before push for compliance.
    Checks: viewport, meta tags, WhatsApp/Telegram links for Baku,
    no forbidden AI stamps (anti-II filter).
    Returns list of issues found.
    """
    issues = []
    index_files = list(repo_dir.glob("*.html"))
    if not index_files:
        issues.append("No index.html found in project root")
        return issues

    html_content = index_files[0].read_text(encoding="utf-8")

    # Check viewport meta tag
    if 'name="viewport"' not in html_content:
        issues.append("Missing viewport meta tag")
    else:
        # Verify viewport has content attribute
        if 'content="' not in html_content or 'width=device-width' not in html_content:
            issues.append("Viewport meta tag incomplete (missing width=device-width)")

    # Check for WhatsApp link for Baku
    has_whatsapp = "wa.me" in html_content or "whatsapp" in html_content.lower()
    has_baku = "Baku" in html_content or "baku" in html_content.lower()
    if has_baku and not has_whatsapp:
        issues.append("Baku references found but no WhatsApp/Telegram CTA link")

    # Check for Telegram link
    has_telegram = "t.me" in html_content or "telegram" in html_content.lower()
    if has_baku and not has_telegram:
        issues.append("Baku references found but no Telegram link")

    # Anti-II filter: check for 'не просто X, а Y' pattern
    if re.search(r'не\s+просто\s+\S+\s*,\s*а\s+\S+', html_content):
        issues.append("Forbidden phrase 'не просто X, а Y' detected")

    # Anti-II filter: no three consecutive adjectives
    # Check for pattern of 3 adjectives in sequence (simple heuristic)
    words = html_content.split()
    adj_count = 0
    for i, word in enumerate(words):
        # Simple check - words ending in common adjective patterns
        # This is a basic check; real implementation would use POS tagging
        if word.endswith(('ий', 'ая', 'ое', 'ие', 'ой', 'ий')):
            adj_count += 1
            if adj_count >= 3:
                issues.append("Three consecutive adjectives detected")
                break
        else:
            adj_count = 0

    # Anti-II filter: no bold **Term:** text format
    if re.search(r'\*\*[\w\s]+\*\*:\s*\S+', html_content):
        issues.append("Bold **Term:** text format detected (forbidden)")

    # Anti-II filter: no marker words lacking concrete meaning
    marker_words = ['ключевой', 'погрузиться', 'уникальный опыт', 'бесшовный', 'crafted with intent', 'elevate']
    for word in marker_words:
        if word in html_content.lower():
            issues.append(f"Forbidden marker word detected: '{word}'")

    # Check for AZN pricing mentions (required for compliance)
    has_azn = "AZN" in html_content or "₼" in html_content or "manat" in html_content.lower()
    if not has_azn:
        issues.append("No AZN pricing mention found (required for compliance)")

    return issues


def run_git_command(cmd: list, cwd: str) -> subprocess.CompletedProcess:
    """Run a git command and return the result."""
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Git command failed: {' '.join(cmd)}\n{result.stderr}")
    return result


def deploy_site(
    project_name: str,
    github_token: str,
    github_username: str,
    sites_workspace: str,
    repo_name: Optional[str] = None,
    description: str = "",
    private: bool = False
) -> str:
    """
    Deploy a site from sites_workspace/{project_name}/ to GitHub Pages.

    Returns the live URL.
    """
    project_path = Path(sites_workspace) / project_name
    if not project_path.exists():
        raise FileNotFoundError(f"Project not found: {project_path}")

    if not any(project_path.iterdir()):
        raise ValueError(f"Project directory is empty: {project_path}")

    # Use project_name as repo_name if not provided
    repo_name = repo_name or project_name.lower().replace(" ", "-").replace("_", "-")
    repo_name = "".join(c for c in repo_name if c.isalnum() or c in "-_")

    print(f"Deploying {project_name} -> {repo_name}")

    deployer = GitHubDeployer(github_token, github_username)

    # Create repository
    try:
        repo_info = deployer.create_repo(repo_name, description, private)
        clone_url = repo_info["clone_url"]
        repo_url = repo_info["html_url"]
        print(f"Repository created: {repo_url}")
    except RuntimeError as e:
        if "name already exists" in str(e):
            print(f"Repository {repo_name} already exists, using existing")
            clone_url = f"https://github.com/{github_username}/{repo_name}.git"
            try:
                repo_info = deployer._request("GET", f"/repos/{github_username}/{repo_name}")
                repo_url = repo_info.get("html_url", clone_url.replace(".git", ""))
            except Exception:
                repo_url = clone_url.replace(".git", "")
        else:
            raise

    # Prepare temp directory for git operations
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_dir = Path(tmpdir) / repo_name

        # Clone the empty repo
        run_git_command(["git", "clone", f"https://{github_token}@github.com/{github_username}/{repo_name}.git"], str(tmpdir))
        # Align local branch to remote tip to avoid divergent-history push rejections
        run_git_command(["git", "checkout", "-f", "main"], str(repo_dir))
        run_git_command(["git", "reset", "--hard", "origin/main"], str(repo_dir))

        # Copy project files (overwrite everything on remote tip)
        for item in project_path.iterdir():
            if item.is_file():
                shutil.copy2(item, repo_dir / item.name)
            else:
                shutil.copytree(item, repo_dir / item.name, dirs_exist_ok=True)

        # Ensure index.html exists at root
        index_files = list(repo_dir.glob("*.html"))
        if not index_files:
            raise ValueError("No index.html found in project root")

        # Pre-push HTML compliance validation (anti-II filter, Baku links, AZN pricing)
        html_issues = validate_html_pre_push(repo_dir)
        if html_issues:
            print(f"HTML compliance warnings (pre-push):")
            for issue in html_issues:
                print(f"  - {issue}")
            # Do NOT block deployment for warnings, but log them
            print("  (Continuing deployment - warnings are informational)")

        # Git config
        run_git_command(["git", "config", "user.name", github_username], str(repo_dir))
        run_git_command(["git", "config", "user.email", f"{github_username}@users.noreply.github.com"], str(repo_dir))

        # Add, commit, push (without force -- prohibited by project rules)
        run_git_command(["git", "add", "."], str(repo_dir))
        try:
            run_git_command(["git", "commit", "-m", f"Deploy {project_name} to GitHub Pages"], str(repo_dir))
        except RuntimeError:
            pass  # nothing to commit
        # Push without --force; if branch diverges, pull first then push
        try:
            run_git_command(["git", "push", "-u", "origin", "HEAD:main"], str(repo_dir))
        except RuntimeError as e:
            if "non-fast-forward" in str(e) or "rejected" in str(e):
                try:
                    run_git_command(["git", "pull", "--rebase", "origin", "main"], str(repo_dir))
                except RuntimeError:
                    # Resolve rebase conflicts by keeping local versions, then continue
                    try:
                        run_git_command(["git", "checkout", "--ours", "."], str(repo_dir))
                        run_git_command(["git", "add", "-A"], str(repo_dir))
                        run_git_command(["git", "rebase", "--continue"], str(repo_dir))
                    except Exception:
                        run_git_command(["git", "rebase", "--abort"], str(repo_dir))
                        run_git_command(["git", "reset", "--hard", "origin/main"], str(repo_dir))
                        run_git_command(["git", "checkout", "-f", "main"], str(repo_dir))
                        run_git_command(["git", "reset", "--hard", "origin/main"], str(repo_dir))
                run_git_command(["git", "push", "-u", "origin", "HEAD:main"], str(repo_dir))
            else:
                raise

        print(f"Files pushed to {repo_url}")

    # Enable GitHub Pages
    try:
        pages_info = deployer.enable_pages(repo_name)
        print(f"GitHub Pages enabled: {pages_info.get('html_url', 'pending')}")
    except RuntimeError as e:
        if "already exists" in str(e).lower() or "already enabled" in str(e).lower():
            print("GitHub Pages already enabled")
        else:
            raise

    # Get the Pages URL
    pages_info = deployer.get_pages_info(repo_name)
    live_url = pages_info.get("html_url", f"https://{github_username}.github.io/{repo_name}/")

    print(f"Live URL: {live_url}")
    return live_url


def deploy_perfume_links():
    """Update only order links on the existing Pages branch, preserving public assets."""
    import subprocess, tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as folder:
        def git(*args):
            subprocess.run(['git','-c','credential.helper=','-c','credential.helper=!gh auth git-credential',*args],cwd=folder,check=True)
        git('clone','--depth','1','--filter=blob:none','--sparse','--branch','master','https://github.com/Ferid-Agazade/niche-perfume-baku.git','.')
        for name in ('index.html','app.js'):
            p=Path(folder)/name
            before=p.read_text(encoding='utf8')
            after=before.replace('wa.me/994500000000"', 'wa.me/?text=Salam%2C%20parfum%20sifari%C5%9Fi"').replace('wa.me/994500000000?', 'wa.me/?').replace("const WA = '994500000000';", "const WA = '';").replace('rel="noopener"','rel="noopener noreferrer"')
            if '994500000000' in after or 'noopener noreferrer' not in after or 'wa.me/' not in after:
                raise ValueError('Unexpected order markup')
            if before!=after:
                p.write_bytes(after.encode('utf8'))
        git('diff','--stat')
        if subprocess.run(['git','diff','--quiet'],cwd=folder).returncode==1:
            git('add','index.html','app.js')
            git('commit','-m','Use recipient picker until the boutique supplies its WhatsApp number')
            git('push','origin','master')
        git('rev-parse','HEAD')
def main():
    import sys
    _load_env()
    if sys.argv[1:] == ['niche-perfume-baku','--links-only']:
        return deploy_perfume_links()

    import argparse

    parser = argparse.ArgumentParser(description="Deploy site to GitHub Pages")
    parser.add_argument("project", help="Project name in sites_workspace/")
    parser.add_argument("--repo-name", help="Custom repository name (default: project name)")
    parser.add_argument("--description", default="", help="Repository description")
    parser.add_argument("--private", action="store_true", help="Create private repository")
    parser.add_argument("--sites-workspace", default="sites_workspace", help="Path to sites_workspace")
    parser.add_argument("--github-token", help="GitHub token (or use GITHUB_TOKEN env)")
    parser.add_argument("--github-username", help="GitHub username (or use GITHUB_USERNAME env)")

    args = parser.parse_args()

    # Get credentials from env if not provided
    raw_token = args.github_token or os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    github_token = _sanitize_ascii_token(raw_token) if raw_token.strip() else ""
    github_username = args.github_username or os.environ.get("GITHUB_USERNAME")

    if not github_token:
        print("Error: GitHub token required. Set GITHUB_TOKEN env var or use --github-token")
        sys.exit(1)
    if not github_username:
        print("Error: GitHub username required. Set GITHUB_USERNAME env var or use --github-username")
        sys.exit(1)

    # Resolve sites_workspace path
    sites_workspace = args.sites_workspace
    if not os.path.isabs(sites_workspace):
        sites_workspace = os.path.join(os.path.dirname(__file__), "..", sites_workspace)
    sites_workspace = os.path.abspath(sites_workspace)

    try:
        url = deploy_site(
            project_name=args.project,
            github_token=github_token,
            github_username=github_username,
            sites_workspace=sites_workspace,
            repo_name=args.repo_name,
            description=args.description,
            private=args.private
        )
        print(f"\n[OK] Deployment successful!")
        print(f"URL: {url}")
    except Exception as e:
        print(f"\n[FAIL] Deployment failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

# SAFE_RETRY_HELPER_V1
import random as _random
import time as _time

def call_with_retry(fn, max_attempts=4, base_delay=1.0):
    for attempt in range(max_attempts):
        try:
            return fn()
        except Exception as exc:
            msg = str(exc)
            is_transient = any(code in msg for code in ("409", "429", "502", "503", "Timeout", "timed out", "Connection"))
            if not is_transient or attempt == max_attempts - 1:
                raise
            delay = (base_delay * (2 ** attempt)) + _random.uniform(0.2, 0.9)
            _time.sleep(delay)
