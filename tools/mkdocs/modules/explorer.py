import json
from pathlib import Path


def graph_index(universe, colors):
    """Use node offsets for edge endpoints to avoid repeating UUIDs."""
    clusters = [
        node for node in universe.clusters_by_uuid.values()
        if node.inbound_relationships or node.outbound_relationships
    ]
    clusters.extend(universe.private_clusters.values())
    clusters.sort(key=lambda node: node.uuid)
    positions = {node: i for i, node in enumerate(clusters)}
    nodes = [
        [node.uuid, node.value, node.galaxy.slug if node.galaxy else None]
        for node in clusters
    ]
    edges = []
    for source in clusters:
        for target in sorted(source.outbound_relationships, key=lambda node: node.uuid):
            for kind in sorted(source.relationship_types.get(target) or {"Unspecified"}):
                edges.append([positions[source], positions[target], kind])
    return {
        "galaxies": {g.slug: [g.galaxy_name, colors[g]] for g in colors},
        "nodes": nodes,
        "edges": edges,
    }


def write_explorer(path, universe, colors):
    Path(path, "graph.md").write_text(
        "---\ntitle: Relationship graph\ntemplate: explorer.html\nhide: [navigation, toc]\n---\n",
        encoding="utf-8",
    )
    Path(path, "relationships.json").write_text(
        json.dumps(graph_index(universe, colors), ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
