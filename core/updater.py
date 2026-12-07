"""Stable Windows releases and the minimum supported version published on GitHub."""
import json
import re
from urllib.request import Request, urlopen

from version import __version__, GITHUB_REPOSITORY_ID

_REPO = f"https://api.github.com/repositories/{GITHUB_REPOSITORY_ID}"
_VERSION = r"[0-9]{1,8}\.[0-9]{1,8}\.[0-9]{1,8}"


def version_tuple(tag):
    if not isinstance(tag, str) or not re.fullmatch(f"v?{_VERSION}", tag):
        raise ValueError("Invalid release version")
    return tuple(map(int, tag.removeprefix("v").split(".")))


def _read(path, accept="application/vnd.github+json"):
    request = Request(_REPO + path, headers={"Accept": accept, "User-Agent": "AutoInput-Studio"})
    with urlopen(request, timeout=6) as response:
        result = json.loads(response.read(2_000_000))
    if not isinstance(result, dict):
        raise ValueError("Invalid GitHub response")
    return result


def validate_release(data, current=__version__):
    tag = data["version"]
    latest = version_tuple(tag)
    minimum = version_tuple(data["minimum"])
    if minimum > latest or data["reason"] not in ("security", "maintenance"):
        raise ValueError("Invalid release policy")
    repo = data["repository"]
    if not re.fullmatch(r"[\w-]+/[\w.-]+", repo) or repo.endswith(("/.", "/..")):
        raise ValueError("Invalid repository")
    if latest <= version_tuple(current):
        return None
    installer = f"AutoClicker-Setup-{tag.removeprefix('v')}.exe"
    return {"version": tag, "repository": repo, "minimum": data["minimum"], "reason": data["reason"],
            "required": version_tuple(current) < minimum,
            "download_url": f"https://github.com/{repo}/releases/download/{tag}/{installer}"}


def check_for_updates(current_version=__version__):
    release = _read("/releases/latest")
    tag = release["tag_name"]
    if release["draft"] or release["prerelease"]:
        raise ValueError("Expected a published stable release")
    if version_tuple(tag) <= version_tuple(current_version):
        return None
    policy = _read("/contents/packaging/update-policy.json", "application/vnd.github.raw+json")
    page = re.fullmatch(r"https://github\.com/([\w-]+/[\w.-]+)/releases/tag/" + re.escape(tag),
                        release["html_url"])
    if not page:
        raise ValueError("Invalid release page")
    result = validate_release({"version": tag, "repository": page[1],
                               "minimum": policy["minimum_version"], "reason": policy["reason"]}, current_version)
    if not any(isinstance(a, dict) and a.get("browser_download_url") == result["download_url"] and a.get("state") == "uploaded"
               for a in release["assets"]):
        raise ValueError("Installer unavailable")
    return result
