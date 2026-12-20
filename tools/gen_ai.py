#!/usr/bin/env python3
"""Build the AI model and inference provider galaxies from curated and public data."""

import argparse
import json
import re
import uuid
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "tools" / "ai"
NAMESPACE = uuid.UUID("b8107860-e4f5-43e1-af4c-2e425e40ae98")
SOURCES = {
    "ollama": "https://ollama.com/library",
    "ollama-tags": "https://ollama.com/api/tags",
    "openrouter": "https://openrouter.ai/api/v1/models",
    "models-dev": "https://models.dev/api.json",
}
GALAXIES = {
    "ai-model": {
        "name": "AI Model",
        "description": "AI models and model families identified in incident evidence, independent of the inference provider.",
        "icon": "brain",
        "sub_category": "tool",
    },
    "inference-provider": {
        "name": "Inference Provider",
        "description": "Inference APIs, model routers and hosting platforms identified in incident evidence, independent of the model used.",
        "icon": "cloud",
        "sub_category": "service",
    },
}


class NoRedirect(HTTPRedirectHandler):
    """Keep downloads on the exact catalog endpoints in SOURCES."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def read_source(source, location):
    url = SOURCES[source]
    if location != url:
        path = Path(location)
        if not path.drive and urlsplit(location).scheme:
            raise ValueError("Expected a local snapshot path or the configured catalog URL")
        return path.read_text(encoding="utf-8")

    if urlsplit(url).scheme != "https":
        raise ValueError("Catalog downloads require HTTPS")
    request = Request(url, headers={"User-Agent": "MISP-Galaxy/1.0 (+https://github.com/MISP/misp-galaxy)"})
    with build_opener(NoRedirect).open(request, timeout=30) as response:
        return response.read().decode("utf-8")


class OllamaLibrary(HTMLParser):
    def __init__(self):
        super().__init__()
        self.names = set()

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href") or ""
            match = re.fullmatch(r"(?:https://ollama\.com)?/library/([\w.-]+)/?", href)
            if match:
                self.names.add(model_id(match[1]))


def records(text, key):
    data = json.loads(text)
    if not isinstance(data, dict) or not isinstance(data.get(key), list) or not data[key]:
        raise ValueError(f"Expected a non-empty '{key}' array")
    for row in data[key]:
        if not isinstance(row, dict):
            raise ValueError(f"Invalid record in '{key}'")
        yield row


def model_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[\w-][\w.-]*(?:/[\w-][\w.-]*)*(?::[\w.-]+)?", value):
        raise ValueError(f"Invalid model identifier: {value!r}")
    return value.lower()


def aliases(entries):
    index = {}
    for value, entry in entries.items():
        for name in [value, *entry.get("synonyms", [])]:
            key = name.casefold()
            if index.setdefault(key, value) != value:
                raise ValueError(f"Ambiguous alias: {name}")
    return index


def add_model(models, value, identifier, ref, description):
    entry = models.setdefault(value, {"description": description, "refs": []})
    entry["refs"].append(ref)
    if identifier != value:
        entry.setdefault("synonyms", []).append(identifier)
    return entry


def import_ollama(models, index, text, tags=False):
    if tags:
        names = {model_id(row.get("name") or row.get("model")) for row in records(text, "models")}
    else:
        library = OllamaLibrary()
        library.feed(text)
        names = library.names
        if not names:
            raise ValueError("No Ollama library links found")
    for identifier in sorted(names):
        # Ollama tags identify variants. Preserve them for searches, including sizes.
        name = identifier.partition(":")[0].removeprefix("library/")
        ref = f"https://ollama.com/library/{name}" if "/" not in name else f"https://ollama.com/{name}"
        add_model(models, index.get(name, name), identifier, ref, f"Model family listed by Ollama as {name}.")


def import_openrouter(models, index, text):
    # Never discard an arbitrary publisher prefix. Different publishers can
    # use the same short ID for unrelated models.
    mappings = json.loads((DATA / "openrouter-aliases.json").read_text(encoding="utf-8"))
    imported = 0
    for row in records(text, "data"):
        identifier = row.get("id")
        # Routing policies and moving pointers do not identify a specific model.
        if isinstance(identifier, str) and identifier.startswith(("~", "openrouter/")):
            continue
        identifier = model_id(identifier)
        name = re.sub(r":(free|batch|tee)$", "", identifier)
        if "/" not in name:
            raise ValueError(f"Expected a namespaced OpenRouter ID: {identifier}")
        value = index.get(name, mappings.get(name, name))
        entry = add_model(models, value, identifier, f"https://openrouter.ai/{name}",
                          f"Model listed by OpenRouter as {name}.")
        entry["publisher"] = name.split("/")[0]
        if row.get("is_open_weight") is True:
            entry.setdefault("license-type", "open-weights")
        card = row.get("hugging_face_id")
        if isinstance(card, str) and re.fullmatch(r"[\w-][\w.-]*/[\w-][\w.-]*", card):
            entry["refs"].append(f"https://huggingface.co/{card}")
        imported += 1
    if not imported:
        raise ValueError("No OpenRouter model identifiers found")


def import_providers(providers, text):
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("Expected a models.dev provider object")
    domains = {domain: name for name, entry in providers.items() for domain in entry["api-domains"]}
    imported = 0
    # Prefer the base service over longer plan-specific identifiers on the same host.
    for key in sorted(data, key=lambda k: (len(k), k)):
        row = data[key]
        if not isinstance(row, dict):
            raise ValueError(f"Invalid models.dev record: {key}")
        endpoint = row.get("api")
        if not endpoint:
            continue
        if not isinstance(endpoint, str):
            raise ValueError(f"Invalid API URL for {key}")
        api = urlsplit(endpoint)
        domain = api.hostname or ""
        # Skip local services, IP addresses, missing URLs and tenant placeholders.
        if api.scheme != "https" or not re.fullmatch(r"(?:[a-z0-9-]+\.)+[a-z]{2,}", domain):
            continue
        name = row.get("name")
        if not isinstance(name, str) or not name.strip() or re.search(r'["\x00-\x1f]', name):
            raise ValueError(f"Invalid provider name: {key}")
        name = name.strip()
        value = domains.setdefault(domain, name)
        entry = providers.setdefault(value, {
            "description": f"Inference service listed by models.dev as {name}.",
            "api-domains": [],
            "refs": [],
        })
        entry["api-domains"].append(domain)
        entry["refs"].append(SOURCES["models-dev"])
        doc = row.get("doc")
        if isinstance(doc, str) and doc.startswith("https://"):
            entry["refs"].append(doc)
        if name.casefold() != value.casefold():
            entry.setdefault("synonyms", []).append(name)
        imported += 1
    if not imported:
        raise ValueError("No public provider API domains found")


def documents(kind, entries):
    aliases(entries)
    info = GALAXIES[kind]
    common = {"name": info["name"], "description": info["description"], "type": kind}
    galaxy = {
        **info, "type": kind, "namespace": "misp", "category": "context",
        "uuid": str(uuid.uuid5(NAMESPACE, f"galaxy:{kind}")),
    }
    cluster_id = uuid.uuid5(NAMESPACE, f"cluster:{kind}")
    values = []
    for value, entry in sorted(entries.items(), key=lambda pair: pair[0].casefold()):
        meta = {k: sorted(set(v)) if isinstance(v, list) else v
                for k, v in entry.items() if k != "description"}
        values.append({
            "value": value,
            "uuid": str(uuid.uuid5(cluster_id, value.casefold())),
            "description": entry["description"],
            "meta": meta,
        })
    cluster = {
        **common, "uuid": str(cluster_id), "category": info["sub_category"],
        "authors": ["MISP Project", "darses"], "source": "MISP Project and public model catalogs",
        "values": values,
    }
    return {"galaxies": galaxy, "clusters": cluster}


def generate(sources, output_dir):
    seed = json.loads((DATA / "seed.json").read_text(encoding="utf-8"))
    models = seed["ai-model"]
    index = aliases(models)
    for source in SOURCES:
        if source not in sources:
            continue
        try:
            text = read_source(source, sources[source])
            if source == "models-dev":
                import_providers(seed["inference-provider"], text)
            elif source == "openrouter":
                import_openrouter(models, index, text)
            else:
                import_ollama(models, index, text, tags=source == "ollama-tags")
        except (OSError, ValueError) as error:
            raise ValueError(f"{source}: {error}") from error

    # Finish parsing and checking all inputs before replacing any previous output.
    files = {}
    for kind, entries in seed.items():
        for folder, document in documents(kind, entries).items():
            path = output_dir / folder / f"{kind}.json"
            document["version"] = 1
            if path.exists():
                old = json.loads(path.read_text(encoding="utf-8"))
                document["version"] = old["version"]
                if document != old:
                    document["version"] += 1
            files[path] = json.dumps(document, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    for path, content in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    print(f"Generated {len(models)} models and {len(seed['inference-provider'])} providers in {output_dir}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT, help="Destination repository or staging directory")
    parser.add_argument("--all", action="store_true", help="Include all four public sources")
    for source, url in SOURCES.items():
        parser.add_argument(f"--{source}", nargs="?", const=url, metavar="FILE",
                            help=f"Include a local snapshot or fetch {url} if no file is specified")
    args = parser.parse_args()
    sources = {}
    for source, url in SOURCES.items():
        location = getattr(args, source.replace("-", "_"))
        if location or args.all:
            sources[source] = location or url
    try:
        generate(sources, args.output_dir)
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
