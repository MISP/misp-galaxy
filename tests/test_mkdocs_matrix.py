from pathlib import Path

import pytest


@pytest.fixture
def galaxy(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "tools" / "mkdocs"))
    from modules.galaxy import Galaxy

    return Galaxy("Example", "example.json", [], "Example galaxy")


def test_matrix_keeps_phase_order_and_links_to_clusters(galaxy):
    galaxy.kill_chain_order = {"First": ["Zulu", "Alpha", "Empty"], "Second": ["Zulu"]}
    galaxy.add_cluster("one", "", "One & <Two>", {
        "kill_chain": ["First:Zulu", "First:Zulu", "ns:First:Alpha", "Second:Zulu"]
    })
    galaxy.add_cluster("two", "", "Another", {"kill_chain": ["First:Zulu"]})
    galaxy.add_cluster("other", "", "Other", {"kill_chain": ["First:Unknown", "broken"]})
    galaxy.add_cluster("unmapped", "", "Unmapped", None)

    page = galaxy.generate_entry()
    assert "template: matrix.html" in page
    assert "[View matrix](#matrix-view)" in page
    first, second = page.split("### Second")
    assert first.index("Zulu <span>2") < first.index("Alpha <span>1") < first.index("Empty <span>0")
    assert first.index("Another</a>") < first.index("One &amp; &lt;Two&gt;</a>")
    assert first.count('href="#cluster-one"') == 2
    assert second.count('href="#cluster-one"') == 1
    assert 'id="cluster-one"' in second
    assert 'href="#cluster-other"' not in page
    assert 'href="#cluster-unmapped"' not in page
    assert 'id="cluster-unmapped"' in page


def test_tactic_shortname_only_fills_unambiguous_phases(galaxy):
    galaxy.kill_chain_order = {"Example": ["execution"]}
    galaxy.add_cluster("one", "", "Execution", {"shortname": "execution"})
    assert 'href="#cluster-one"' not in galaxy._create_matrix_entry()
    galaxy.sub_category = "tactic"
    assert 'href="#cluster-one"' in galaxy._create_matrix_entry()
    galaxy.kill_chain_order["Other"] = ["execution"]
    assert 'href="#cluster-one"' not in galaxy._create_matrix_entry()


def test_galaxy_without_matrix_keeps_regular_page(galaxy):
    galaxy.add_cluster("one", "", "One", {"kill_chain": ["Example:phase"]})
    page = galaxy.generate_entry()
    assert "matrix" not in page
    assert 'id="cluster-one"' in page


def test_directory_marks_galaxies_with_matrices(galaxy):
    from modules.catalog import galaxy_directory

    assert " · Matrix" not in galaxy_directory([galaxy])
    galaxy.kill_chain_order = {"Example": ["execution"]}
    assert " · Matrix" in galaxy_directory([galaxy])
