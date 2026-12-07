"""
Verificacao de atualizacoes via GitHub Releases.

Ao iniciar, o app consulta a ultima release publicada no repositorio
(GITHUB_OWNER/GITHUB_REPO). Se houver uma versao mais nova que a instalada,
exibe um aviso orientando o usuario a baixar a atualizacao.

Usa apenas a biblioteca padrao (urllib) - sem dependencias extras.
A checagem roda em uma thread separada e falha silenciosamente se nao
houver internet, para nunca travar a inicializacao.
"""
import json
from urllib.error import URLError, HTTPError
from urllib.request import Request, urlopen

from version import __version__, GITHUB_OWNER, GITHUB_REPO

_API_URL = "https://api.github.com/repos/{owner}/{repo}/releases/latest"
_TIMEOUT = 6  # segundos

def _parse_version(value):
    """Converte 'v1.2.3' / '1.2.3' em tupla (1, 2, 3) para comparacao."""
    value = (value or "").strip().lstrip("vV")
    parts = []
    for chunk in value.split("."):
        digits = "".join(ch for ch in chunk if ch.isdigit())
        parts.append(int(digits) if digits else 0)
    return tuple(parts) or (0,)


def _is_newer(latest, current):
    return _parse_version(latest) > _parse_version(current)


def fetch_latest_release(owner=GITHUB_OWNER, repo=GITHUB_REPO, timeout=_TIMEOUT):
    """Consulta a ultima release. Retorna dict ou levanta excecao."""
    url = _API_URL.format(owner=owner, repo=repo)
    req = Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "AutoClicker-Updater",
        },
    )
    with urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    tag = data.get("tag_name") or data.get("name") or ""
    page_url = data.get("html_url", "")

    # Procura um instalador (.exe) anexado a release; senao, usa a pagina
    download_url = page_url
    for asset in data.get("assets", []):
        name = (asset.get("name") or "").lower()
        if name.endswith(".exe"):
            download_url = asset.get("browser_download_url", page_url)
            break

    return {"version": tag, "page_url": page_url, "download_url": download_url}


def check_for_updates(current_version=__version__, owner=GITHUB_OWNER, repo=GITHUB_REPO):
    """
    Retorna o dict da release se houver versao mais nova; caso contrario None.
    Nunca levanta excecao (offline / API indisponivel -> None).
    """
    try:
        release = fetch_latest_release(owner, repo)
    except (URLError, HTTPError, ValueError, OSError):
        return None
    except Exception:
        return None

    if release.get("version") and _is_newer(release["version"], current_version):
        return release
    return None
