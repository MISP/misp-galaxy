import json
import operator
from collections import defaultdict
from html import escape
from itertools import count


GALAXY_COLORS = (
    "#008596", "#4267ce", "#c64870", "#dc7216", "#329558", "#ae579c",
    "#8054c4", "#957035", "#2588bf", "#b74740", "#789329", "#207866",
    "#53629a", "#a6522a", "#b38600", "#ba4986", "#648398", "#558274",
    "#c44353", "#5a65ac", "#5e922e",
)


def get_top_x(dict, x, big_to_small=True):
    sorted_dict = sorted(
        dict.items(), key=operator.itemgetter(1), reverse=big_to_small
    )[:x]
    top_x = {key: value for key, value in sorted_dict}
    return top_x


def link_label(text):
    return escape(text).replace("[", "&#91;").replace("]", "&#93;").replace("|", "&#124;")


def create_bar_chart(x_axis, y_axis, values, log=False, galaxy=False):
    if not log:
        chart = f"| No. | {x_axis} | {y_axis} {{ .bar-chart }}|\n"
    else:
        chart = f"| No. | {x_axis} | {y_axis} {{ .log-bar-chart }}|\n"
    chart += f"|----|--------|-------|\n"
    for i, (x, y) in enumerate(values.items()):
        if galaxy:
            chart += f"| {i+1} | {galaxy_transform_to_link(x, root='./')} | {y} |\n"
        else:
            chart += f"| {i+1} | {cluster_transform_to_link(x, root='./')} | {y} |\n"
    chart += "\n"
    return chart


def create_pie_chart(sector, unit, values):
    chart = f"| No. | {sector} | {unit} {{ .pie-chart }}|\n"
    chart += f"|----|--------|-------|\n"
    for i, (x, y) in enumerate(values.items()):
        chart += f"| {i+1} | {x} | {y} |\n"
    chart += "\n"
    return chart


def cluster_transform_to_link(cluster, root="../../"):
    label = link_label(cluster.value)
    return f"[{label}]({root}{cluster.galaxy.slug}/index.md#cluster-{cluster.uuid})"


def galaxy_transform_to_link(galaxy, root="../../"):
    return f"[{link_label(galaxy.galaxy_name)}]({root}{galaxy.slug}/index.md)"


def relationship_colors(galaxies):
    """Keep a galaxy's color across pages, reusing colors only for disjoint views."""
    neighbors = {
        cluster: cluster.inbound_relationships | cluster.outbound_relationships
        for galaxy in galaxies
        for cluster in galaxy.clusters.values()
        if cluster.inbound_relationships or cluster.outbound_relationships
    }
    groups = {
        cluster: {cluster.galaxy} | {node.galaxy for node in nodes if node.galaxy}
        for cluster, nodes in neighbors.items()
    }
    # A view can include the direct group plus one expanded neighbor's group.
    conflicts = defaultdict(set)
    for cluster, group in groups.items():
        expanded = group.union(*(groups[node] for node in neighbors[cluster] if node.galaxy))
        for galaxy in group:
            conflicts[galaxy].update(expanded)

    # Assign the most constrained galaxies first, breaking ties by slug.
    slots = {}
    for galaxy in sorted(conflicts, key=lambda g: (-len(conflicts[g]), g.slug)):
        used = {slots.get(other) for other in conflicts[galaxy]}
        slots[galaxy] = next(i for i in count() if i not in used)
    return {
        galaxy: GALAXY_COLORS[i] if i < len(GALAXY_COLORS) else f"hsl({i * 137.5} 60% 43%)"
        for galaxy, i in slots.items()
    }


def generate_relations_table(cluster, colors):
    metadata = {
        "template": "relationships.html",
        "title": f"{cluster.value} relationships",
        "cluster": cluster.value,
        "uuid": cluster.uuid,
        "galaxy": cluster.galaxy.galaxy_name,
        "color": colors[cluster.galaxy],
        "slug": cluster.galaxy.slug,
    }
    markdown = "---\n"
    for key, value in metadata.items():
        markdown += f"{key}: {json.dumps(value, ensure_ascii=False)}\n"
    markdown += "---\n\n## Direct relationships\n\n"
    markdown += "| Direction | Type | Cluster | Galaxy | Relationships |\n"
    markdown += "| --- | --- | --- | --- | --- |\n"
    for direction, neighbors in (
        ("Outgoing", cluster.outbound_relationships),
        ("Incoming", cluster.inbound_relationships),
    ):
        for neighbor in sorted(neighbors, key=lambda item: (item.value.casefold(), item.uuid)):
            source, target = (cluster, neighbor) if direction == "Outgoing" else (neighbor, cluster)
            types = ", ".join(sorted(source.relationship_types.get(target, ()))) or "Unspecified"
            if neighbor.galaxy:
                target_label = cluster_transform_to_link(neighbor)
                galaxy = galaxy_transform_to_link(neighbor.galaxy)
                galaxy += f'{{ data-color="{colors[neighbor.galaxy]}" }}'
                explore = f"[Explore](../../{neighbor.galaxy.slug}/relations/{neighbor.uuid}.md)"
            else:
                target_label = f"`{neighbor.uuid}`"
                galaxy = "Unavailable"
                explore = "—"
            markdown += f"| {direction} | {link_label(types)} | {target_label} | {galaxy} | {explore} |\n"
    return markdown
