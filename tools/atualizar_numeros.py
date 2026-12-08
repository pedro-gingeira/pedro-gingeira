"""Atualiza o bloco de números do VEX no README do perfil.

Lê o repositório privado do VEX (somente leitura, `origin/master`) e reescreve
o trecho entre <!-- VEX:START --> e <!-- VEX:END -->. Publica apenas contagens:
nenhum nome de arquivo, mensagem de commit ou trecho de código sai daqui.

Uso:
    python tools/atualizar_numeros.py C:/VEC/automacao
"""
import datetime
import pathlib
import re
import subprocess
import sys

README = pathlib.Path(__file__).resolve().parent.parent / "README.md"
REF = "origin/master"


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", repo, *args], capture_output=True, text=True,
        encoding="utf-8", check=True,
    ).stdout


def medir(repo):
    git(repo, "fetch", "-q", "origin")
    commits = int(git(repo, "rev-list", "--count", REF))
    msgs = git(repo, "log", REF, "--format=%B")
    coautoria = len(re.findall(r"(?im)^co-authored-by:\s*claude", msgs))
    primeiro = git(repo, "log", REF, "--reverse", "--format=%ad",
                   "--date=format:%b %Y").splitlines()[0]
    arquivos = git(repo, "ls-tree", "-r", "--name-only", REF).splitlines()
    migrations = sum(1 for f in arquivos
                     if f.startswith("migrations/") and f.endswith(".sql"))
    testes = len(re.findall(
        r"(?m)^\s*(?:async\s+)?def\s+test_",
        git(repo, "grep", "-h", "-E", r"^\s*(async )?def test_", REF, "--", "tests/*.py"),
    ))
    return commits, coautoria, primeiro, migrations, testes


def bloco(commits, coautoria, primeiro, migrations, testes):
    pct = round(100 * coautoria / commits) if commits else 0
    hoje = datetime.date.today().isoformat()
    return (
        "<!-- VEX:START -->\n"
        "| | |\n|---|---|\n"
        f"| First commit | {primeiro} |\n"
        f"| Commits | **{commits:,}** |\n"
        f"| Co-authored with AI (Claude Code) | **{coautoria:,}** ({pct}%) |\n"
        f"| Automated tests | **{testes:,}** |\n"
        f"| Database migrations | **{migrations:,}** |\n"
        "| Marketplaces in production | **2** (Mercado Livre, Shopee) · 3 more in progress |\n"
        f"\n<sub>Last updated: {hoje}</sub>\n"
        "<!-- VEX:END -->"
    )


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    novo = bloco(*medir(sys.argv[1]))
    texto = README.read_text(encoding="utf-8")
    atualizado, n = re.subn(r"<!-- VEX:START -->.*?<!-- VEX:END -->", novo,
                            texto, flags=re.S)
    if n != 1:
        sys.exit("Marcadores VEX:START/VEX:END não encontrados no README.")
    README.write_text(atualizado, encoding="utf-8", newline="\n")
    print(novo)


if __name__ == "__main__":
    main()
