"""Gera a tabela de IA e o índice de busca a partir do acervo."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit, urlunsplit


ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS = ("README.md", "CURSOS.md")
INDEX = "assets/catalogo.json"
START = "<!-- catalogo:ia:inicio -->"
END = "<!-- catalogo:ia:fim -->"
ROW = re.compile(
    r"^\|\s*((?:\\\||[^|])+?)\s*\|\s*((?:\\\||[^|])+?)\s*"
    r"\|\s*\[([^\]]+)\]\((https?://\S+)\)\s*\|$"
)
HEADER = re.compile(r"^\|\s*Nome\s*\|\s*Descrição\s*\|\s*Site\s*\|$", re.I)
DIVIDER = re.compile(r"^\|[\s:|\-]+\|$")
FILTERS = {
    "idiomas": {"pt", "en", "zh", "multilíngue"},
    "nivel": {"iniciante", "intermediário", "avançado"},
    "acesso": {"gratuito", "freemium", "pago"},
}
LEVEL_TERMS = {
    "iniciante": r"\b(?:iniciantes?|beginners?)\b",
    "intermediário": r"\b(?:intermediári[oa]s?|intermediate)\b",
    "avançado": r"\b(?:avançad[oa]s?|advanced)\b",
}


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def write(path, content):
    (ROOT / path).write_text(content, encoding="utf-8", newline="\n")


def canonical(url):
    parts = urlsplit(url)
    if parts.scheme not in {"http", "https"} or not parts.hostname or parts.username:
        raise ValueError(f"URL inválida: {url}")
    host = parts.hostname.lower().removeprefix("www.")
    port = parts.port
    if port is not None and (parts.scheme, port) not in {("http", 80), ("https", 443)}:
        host = f"{host}:{port}"
    return urlunsplit(("", host, parts.path.rstrip("/"), parts.query, parts.fragment))


def ai_entries():
    entries = []
    for path in sorted((ROOT / "catalogo/ia").glob("*.json")):
        item = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(item, dict) or set(item) - {"nome", "descricao", "url", *FILTERS}:
            raise ValueError(f"{path.name}: campos inválidos")
        for key in ("nome", "descricao", "url"):
            value = item.get(key)
            if not isinstance(value, str) or not value.strip() or re.search(r"[\r\n|<>]", value):
                raise ValueError(f"{path.name}: campo {key} inválido")
        if re.search(r"\s", item["url"]):
            raise ValueError(f"{path.name}: URL contém espaço")
        canonical(item["url"])
        for key, options in FILTERS.items():
            if key not in item:
                continue
            values = item[key] if key == "idiomas" else [item[key]]
            if not isinstance(values, list) or not values or any(
                not isinstance(value, str) or value not in options for value in values
            ):
                raise ValueError(f"{path.name}: campo {key} inválido")
        entries.append(item)
    if not entries:
        raise ValueError("O catálogo de IA está vazio.")
    return sorted(entries, key=lambda item: item["nome"].lstrip("❤️ ").casefold())


def render_ai(readme, entries):
    before, marker, rest = readme.partition(START)
    _, end, after = rest.partition(END)
    if readme.count(START) != 1 or readme.count(END) != 1 or not (marker and end):
        raise ValueError("Marcadores da tabela de IA ausentes ou duplicados.")
    lines = ["| Nome | Descrição | Site |", "| --- | --- | --- |"]
    lines.extend(
        f"| {item['nome']} | {item['descricao']} | [Link]({item['url']}) |"
        for item in entries
    )
    return before + START + "\n\n" + "\n".join(lines) + "\n\n" + END + after


def scan(documents):
    entries, errors = [], Counter()
    for filename, markdown in documents.items():
        section = "Geral"
        resource_table = False
        for raw in markdown.splitlines():
            line = raw.strip()
            if re.match(r"^#{1,6}\s", line):
                section = re.sub(r"^#+\s+[^\w]*", "", line).rstrip(".")
            if HEADER.fullmatch(line):
                resource_table = True
                continue
            if not line.startswith("|"):
                resource_table = False
                continue
            match = ROW.fullmatch(line)
            if not match:
                if resource_table and not DIVIDER.fullmatch(line):
                    errors[f"{filename} / {section}: linha fora do formato: {line}"] += 1
                continue
            name, description, _, url = match.groups()
            if not name.strip() or not description.strip():
                errors[f"{filename} / {section}: nome ou descrição vazios: {line}"] += 1
                continue
            try:
                canonical(url)
            except ValueError:
                errors[f"{filename} / {section}: URL inválida: {url}"] += 1
                continue
            entries.append({
                "nome": name.strip(), "descricao": description.strip(), "url": url,
                "categoria": section, "origem": filename,
            })
    counts = Counter(canonical(item["url"]) for item in entries)
    errors.update({f"URL duplicada: {url}": count - 1 for url, count in counts.items() if count > 1})
    return entries, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Confere os arquivos gerados")
    parser.add_argument("--base", help="Revisão Git para comparar problemas de curadoria")
    args = parser.parse_args()
    try:
        ai = ai_entries()
        documents = {path: read(path) for path in DOCUMENTS}
        readme = render_ai(documents["README.md"], ai)
        entries, errors = scan({**documents, "README.md": readme})
        metadata = {item["url"]: item for item in ai}
        for entry in entries:
            if entry["origem"] == "README.md" and entry["categoria"] == "Inteligência Artificial":
                entry.update({key: metadata[entry["url"]][key] for key in FILTERS if key in metadata[entry["url"]]})
            if entry["origem"] == "CURSOS.md":
                entry["acesso"] = "gratuito"
                course_text = f"{entry['nome']} {entry['descricao']}"
                levels = [level for level, term in LEVEL_TERMS.items() if re.search(term, course_text, re.I)]
                if len(levels) == 1:
                    entry["nivel"] = levels[0]
                if re.search(r"(?:\bem inglês\b|\(inglês\))", entry["nome"], re.I):
                    entry["idiomas"] = ["en"]
                elif re.search(r"(?:\bem português\b|\(português\))", entry["nome"], re.I):
                    entry["idiomas"] = ["pt"]
        generated = {"README.md": readme, INDEX: json.dumps(entries, ensure_ascii=False, indent=2) + "\n"}
        if args.base:
            old = {
                path: subprocess.check_output(
                    ["git", "show", f"{args.base}:{path}"], cwd=ROOT, encoding="utf-8"
                )
                for path in DOCUMENTS
            }
            _, old_errors = scan(old)
            for error in errors - old_errors:
                print(error, file=sys.stderr)
            if errors - old_errors:
                return 1
        if args.check:
            stale = [path for path, data in generated.items() if not (ROOT / path).is_file() or read(path) != data]
            if stale:
                raise ValueError(f"Arquivos desatualizados: {', '.join(stale)}. Execute python scripts/catalogo.py.")
        else:
            for path, data in generated.items():
                write(path, data)
        print(f"{len(entries)} recursos no índice, {len(ai)} na categoria de IA.")
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
