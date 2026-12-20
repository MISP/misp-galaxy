import json
import subprocess
import sys
from io import BytesIO
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPSHandler
from urllib.response import addinfourl
from uuid import UUID

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "gen_ai.py"


def run(output, *args, check=True):
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--output-dir", str(output), *args],
        cwd=output, check=check, capture_output=True, text=True,
    )


def cluster(output, kind):
    data = json.loads((output / "clusters" / f"{kind}.json").read_text())
    return data["version"], {entry["value"]: entry for entry in data["values"]}


@pytest.mark.parametrize("location", [
    "file:///snapshot.json",
    "ftp://example.org/models",
    "http://ollama.com/library",
    "https://example.org/library",
    "https://ollama.com/api/tags",
])
def test_source_rejects_unconfigured_urls(tmp_path, location):
    result = run(tmp_path, "--ollama", location, check=False)
    assert result.returncode != 0
    assert "Expected a local snapshot path" in result.stderr
    assert not (tmp_path / "clusters").exists()


def test_catalog_redirect_is_not_followed(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from tools import gen_ai

    calls = []

    def redirect(handler, request):
        calls.append(request.full_url)
        response = addinfourl(BytesIO(), {"location": "https://example.org/"}, request.full_url, 302)
        response.msg = "Found"
        return response

    monkeypatch.setattr(HTTPSHandler, "https_open", redirect)
    url = gen_ai.SOURCES["ollama"]
    with pytest.raises(HTTPError) as error:
        gen_ai.read_source("ollama", url)
    assert error.value.code == 302
    assert calls == [url]


def test_curated_files_regenerate_offline(tmp_path):
    run(tmp_path)
    ids = set()
    for kind in ("ai-model", "inference-provider"):
        for folder in ("galaxies", "clusters"):
            path = Path(folder) / f"{kind}.json"
            expected = json.loads((ROOT / path).read_text())
            actual = json.loads((tmp_path / path).read_text())
            # A fresh directory has no version history.
            actual["version"] = expected["version"]
            assert actual == expected
            for record in [actual, *actual.get("values", [])]:
                uid = UUID(record["uuid"])
                assert uid not in ids
                ids.add(uid)

    _, models = cluster(tmp_path, "ai-model")
    assert set("""
        deepseek-v4-flash deepseek-v4-1-flash deepseek-v4.1-flash-abliterated deepseek-v4-pro
        glm-5.3-abliterated glm-5.3-flash-abliterated glm-5.3-flash glm-5.2 qwen3.8-max
        qwen3.8-flash qwen3-max gpt-image-1-mini gpt-6-sol gpt-6-luna
    """.split()) <= models.keys()
    _, providers = cluster(tmp_path, "inference-provider")
    domains = {d for entry in providers.values() for d in entry["meta"]["api-domains"]}
    assert set("""
        api.deepseek.com ark.cn-beijing.volces.com api.z.ai api.openai.com
        api.refuseless.com opencode.ai jiutian.10086.cn api.xiaomimimo.com
    """.split()) <= domains


def test_catalogs_merge_and_preserve_ids(tmp_path):
    run(tmp_path)
    _, original = cluster(tmp_path, "ai-model")
    (tmp_path / "library.html").write_text("""
        <a href="/library/kimi-k3">Kimi</a><a href="/library/kimi-k3/tags">Tags</a>
        <a href="/library/kimi-k3">Duplicate</a><a href="/other">Other</a>
        <a href="/library/deepseek-v4.1-flash">DeepSeek</a>
    """)
    tags = [{"name": "kimi-k3:latest"}, {"model": "library/kimi-k3:8b"}, {"name": "kimi-k3:latest"}]
    router = [
        {"id": "moonshotai/kimi-k3:free", "is_open_weight": True},
        {"id": "moonshotai/kimi-k3", "hugging_face_id": "moonshotai/Kimi-K3"},
        {"id": "other/kimi-k3"}, {"id": "openrouter/auto"}, {"id": "~vendor/latest"},
        {"id": "deepseek/deepseek-v4.1-flash-1017:batch"},
    ]
    args = ("--ollama", "library.html", "--ollama-tags", "tags.json", "--openrouter", "router.json")
    for _ in range(2):
        (tmp_path / "tags.json").write_text(json.dumps({"models": tags}))
        (tmp_path / "router.json").write_text(json.dumps({"data": router}))
        run(tmp_path, *args)
        version, models = cluster(tmp_path, "ai-model")
        assert version == 2
        assert models.keys() - original.keys() == {"kimi-k3", "other/kimi-k3"}
        meta = models["kimi-k3"]["meta"]
        assert meta["license-type"] == "open-weights"
        assert meta["synonyms"] == ["kimi-k3:latest", "library/kimi-k3:8b", "moonshotai/kimi-k3", "moonshotai/kimi-k3:free"]
        assert meta["refs"] == ["https://huggingface.co/moonshotai/Kimi-K3",
                                "https://ollama.com/library/kimi-k3", "https://openrouter.ai/moonshotai/kimi-k3"]
        value = "deepseek-v4-1-flash"
        assert models[value]["uuid"] == original[value]["uuid"]
        assert "deepseek/deepseek-v4.1-flash-1017:batch" in models[value]["meta"]["synonyms"]
        assert models[value]["meta"]["developer"] == "DeepSeek"
        assert cluster(tmp_path, "inference-provider")[0] == 1
        tags.reverse()
        router.reverse()


def test_provider_domains_and_aliases(tmp_path):
    run(tmp_path)
    _, before = cluster(tmp_path, "inference-provider")
    data = {
        "demo-plan": {"name": "Demo Plan", "api": "https://API.DEMO.EXAMPLE:443/v1"},
        "demo": {"name": "Demo", "api": "https://api.demo.example/v2", "doc": "https://docs.demo.example"},
        "zai": {"name": "Z.AI", "api": "https://api.z.ai/api/paas/v4"},
        "local": {"name": "Local", "api": "http://localhost:11434"},
        "ip": {"name": "IP", "api": "https://127.0.0.1"},
        "host": {"name": "Template", "api": "https://${TENANT}.example"},
        "missing": {"name": "Missing", "doc": "https://docs.example"},
    }
    (tmp_path / "providers.json").write_text(json.dumps(data))
    run(tmp_path, "--models-dev", "providers.json")
    version, providers = cluster(tmp_path, "inference-provider")
    assert version == 2
    assert providers.keys() - before.keys() == {"Demo"}
    assert providers["Demo"]["meta"]["api-domains"] == ["api.demo.example"]
    assert providers["Demo"]["meta"]["synonyms"] == ["Demo Plan"]
    assert providers["Zhipu"]["uuid"] == before["Zhipu"]["uuid"]
    assert providers["Zhipu"]["meta"]["country"] == "CN"
    assert cluster(tmp_path, "ai-model")[0] == 1


@pytest.mark.parametrize(("flag", "bad"), [
    ("--ollama", "<html>Unexpected markup</html>"),
    ("--ollama-tags", '{"models": []}'),
    ("--openrouter", '{"data": [{"id": null}]}'),
    ("--models-dev", '{"broken": {"api": 1}}'),
    ("--models-dev", '{"error": "failed"}'),
])
def test_bad_input_preserves_all_outputs(tmp_path, flag, bad):
    run(tmp_path)
    files = {path: path.read_bytes() for path in tmp_path.glob("*/*.json")}
    (tmp_path / "bad").write_text(bad)
    (tmp_path / "good").write_text('<a href="/library/another-model">Another</a>')
    args = [] if flag == "--ollama" else ["--ollama", "good"]
    result = run(tmp_path, *args, flag, "bad", check=False)
    assert result.returncode != 0
    assert flag[2:] in result.stderr
    for path, content in files.items():
        assert path.read_bytes() == content
