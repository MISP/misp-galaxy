import json
import operator
from html import escape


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


def generate_relations_table(cluster):
    metadata = {
        "template": "relationships.html",
        "title": f"{cluster.value} relationships",
        "cluster": cluster.value,
        "uuid": cluster.uuid,
        "galaxy": cluster.galaxy.galaxy_name,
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
                explore = f"[Explore](../../{neighbor.galaxy.slug}/relations/{neighbor.uuid}.md)"
            else:
                target_label = f"`{neighbor.uuid}`"
                galaxy = "Unavailable"
                explore = "—"
            markdown += f"| {direction} | {link_label(types)} | {target_label} | {galaxy} | {explore} |\n"
    return markdown
