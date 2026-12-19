"""Verifica os links públicos alterados ou todo o acervo."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import partial
import ipaddress
import os
import re
import socket
import subprocess
import sys
from urllib.parse import urldefrag, urljoin, urlsplit

from catalogo import ROOT, read


DOCUMENTS = ("README.md", "CURSOS.md", "TRILHAS.md", "CONTRIBUTING.md")
LOCAL_PAGES = {"https://vncsmnl.github.io/guiadoprogramador/busca.html": "busca.html"}
LINK = re.compile(
    r"""\]\((https?://(?:[^\s()<>"']|\([^\s()]+\))+)\)"""
    r"""|(?:\b(?:href|src)=["']|<)(https?://[^\s<>"']+)""",
    re.I,
)


def urls(text):
    return {urldefrag(markdown or html)[0] for markdown, html in LINK.findall(text)}


def public_address(host, port):
    addresses = {result[4][0] for result in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)}
    if not addresses or any(not ipaddress.ip_address(address).is_global for address in addresses):
        raise ValueError("endereço fora da rede pública")
    return sorted(addresses, key=lambda address: (":" in address, address))[0]


def request(url):
    target = urlsplit(url)
    if target.scheme not in {"https", "http"} or not target.hostname or target.username or target.password:
        raise ValueError("URL pública inválida")
    port = 443 if target.scheme == "https" else 80
    if target.port not in {None, port}:
        raise ValueError("porta não permitida")
    host = target.hostname
    if not re.fullmatch(r"[A-Za-z0-9.-]+", host):
        raise ValueError("nome de host inválido")
    address = public_address(host, port)
    if ":" in address:
        address = f"[{address}]"
    response = subprocess.run(
        ["curl", "-q", "--silent", "--show-error", "--noproxy", "*", "--globoff",
         "--proto", "=http,https", "--connect-timeout", "4", "--max-time", "8",
         "--resolve", f"{host}:{port}:{address}", "--output", os.devnull,
         "--write-out", "%{http_code}\n%{redirect_url}", "--url", url],
        capture_output=True, text=True, timeout=10,
    )
    if response.returncode:
        raise OSError(f"curl retornou {response.returncode}")
    code, _, destination = response.stdout.partition("\n")
    return int(code), destination.strip()


def check(url, retries):
    if url in LOCAL_PAGES:
        if (ROOT / LOCAL_PAGES[url]).is_file():
            return "OK", url, ""
        return "Link quebrado", url, "arquivo da página ausente"
    current = url
    for _ in range(6):
        try:
            code, destination = request(current)
            if retries and code in {404, 410}:
                code, destination = request(current)
        except ValueError as error:
            return "URL inválida", url, str(error)
        except (OSError, subprocess.TimeoutExpired) as error:
            return "Falha temporária ou acesso bloqueado", url, str(error)
        if code in {301, 302, 303, 307, 308} and destination:
            current = urljoin(current, destination)
            continue
        if 200 <= code < 300:
            return ("Redirecionamento", url, current) if current != url else ("OK", url, "")
        if code in {404, 410}:
            return "Link quebrado", url, f"HTTP {code}"
        return "Falha temporária ou acesso bloqueado", url, f"HTTP {code}"
    return "Falha temporária ou acesso bloqueado", url, "limite de redirecionamentos"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="Revisão Git anterior para comparar os links por arquivo")
    args = parser.parse_args()
    if args.base:
        subprocess.run(["git", "rev-parse", "--verify", f"{args.base}^{{commit}}"], cwd=ROOT,
                       check=True, stdout=subprocess.DEVNULL)
    selected = set()
    for path in DOCUMENTS:
        current = urls(read(path))
        if args.base:
            spec = f"{args.base}:{path}"
            exists = subprocess.run(["git", "cat-file", "-e", spec], cwd=ROOT, capture_output=True)
            if exists.returncode == 0:
                old = subprocess.check_output(["git", "show", spec], cwd=ROOT, encoding="utf-8")
                current -= urls(old)
        selected.update(current)

    groups = {}
    with ThreadPoolExecutor(max_workers=12) as pool:
        for category, url, detail in pool.map(partial(check, retries=bool(args.base)), sorted(selected)):
            groups.setdefault(category, []).append((url, detail))
    report = ["# Verificação de links", "", f"{len(selected)} URLs verificadas, {len(groups.get('OK', []))} sem ocorrência."]
    for category, results in sorted(groups.items()):
        if category != "OK":
            report.extend(["", f"## {category} ({len(results)})", ""])
            for url, detail in results:
                safe_url = url.replace("`", "%60")
                safe_detail = " ".join(detail.split()).replace("`", "%60")
                report.append(f"- `{safe_url}` — `{safe_detail}`")
    output = "\n".join(report) + "\n"
    print(output)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as target:
            target.write(output)
    return int(bool(args.base and (groups.get("Link quebrado") or groups.get("URL inválida"))))


if __name__ == "__main__":
    sys.exit(main())
