"""
Informacoes de versao do aplicativo.

Fonte unica da verdade para a versao. Usada por:
  - core/updater.py  (comparacao com a ultima release no GitHub)
  - gui (exibicao da versao no "Sobre")
  - packaging/version_info.txt e installer.iss (metadados do .exe / instalador)

Ao lancar uma nova versao, atualize APENAS __version__ aqui e crie uma
Release no GitHub com o mesmo numero (ex.: tag "v1.1.0").
"""

__version__ = "1.1.0"

# Repositorio usado para checar atualizacoes (GitHub Releases API).
GITHUB_OWNER = "ezsouza"
GITHUB_REPO = "auto-input"

# Verificar atualizacoes automaticamente ao iniciar o app.
UPDATE_CHECK_ENABLED = True
