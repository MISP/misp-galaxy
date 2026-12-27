from pathlib import Path
from unittest.mock import Mock


def test_relationship_index_preserves_direction_and_types(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "tools" / "mkdocs"))
    from modules.explorer import graph_index

    galaxy = Mock(slug="example", galaxy_name="Example")

    def cluster(uuid, owner=galaxy):
        return Mock(
            uuid=uuid, value=uuid.upper(), galaxy=owner,
            inbound_relationships=set(), outbound_relationships=set(), relationship_types={},
        )

    source, target, isolated = cluster("b"), cluster("a"), cluster("c")
    missing = cluster("d", None)
    source.outbound_relationships.update([target, missing])
    target.inbound_relationships.add(source)
    source.relationship_types[target] = {"uses", "targets"}
    universe = Mock(
        clusters_by_uuid={"b": source, "a": target, "c": isolated},
        private_clusters={"d": missing},
    )

    assert graph_index(universe, {galaxy: "#008596"}) == {
        "galaxies": {"example": ["Example", "#008596"]},
        "nodes": [["a", "A", "example"], ["b", "B", "example"], ["d", "D", None]],
        "edges": [[1, 0, "targets"], [1, 0, "uses"], [1, 2, "Unspecified"]],
    }
