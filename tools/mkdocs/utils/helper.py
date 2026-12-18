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


def cluster_transform_to_link(cluster, uuid=False, root="../../"):
    label = link_label(cluster.value)
    if uuid:
        label = f"{label} ({cluster.uuid})"
    return f"[{label}]({root}{cluster.galaxy.slug}/index.md#cluster-{cluster.uuid})"


def galaxy_transform_to_link(galaxy, root="../../"):
    return f"[{link_label(galaxy.galaxy_name)}]({root}{galaxy.slug}/index.md)"


def generate_relations_table(cluster, relationships):
    markdown = f"{galaxy_transform_to_link(cluster.galaxy)} / {cluster_transform_to_link(cluster)}\n\n"
    markdown += f"# {link_label(cluster.value)} ({cluster.uuid})\n\n"
    markdown += "## Direct relationships\n\n"
    markdown += "| Direction | Type | Cluster | Galaxy |\n"
    markdown += "| --- | --- | --- | --- |\n"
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
            else:
                target_label = f"`{neighbor.uuid}`"
                galaxy = "Unavailable"
            markdown += f"| {direction} | {link_label(types)} | {target_label} | {galaxy} |\n"

    if not relationships:
        return markdown

    markdown += "\n## Relationship graph\n\n"
    markdown += "This preview shows up to 60 outgoing links within two hops. Follow a cluster link to explore further.\n\n"
    markdown += "|Cluster A | Galaxy A | Cluster B | Galaxy B | Level { .graph } |\n"
    markdown += "| --- | --- | --- | --- | --- |\n"
    for from_cluster, to_cluster, level in relationships:
        from_galaxy = from_cluster.galaxy
        if to_cluster.galaxy:
            to_galaxy = to_cluster.galaxy
            markdown += f"{cluster_transform_to_link(from_cluster, uuid=True)} | {galaxy_transform_to_link(from_galaxy)} | {cluster_transform_to_link(to_cluster, uuid=True)} | {galaxy_transform_to_link(to_galaxy)} | {level}\n"
        else:
            markdown += f"{cluster_transform_to_link(from_cluster, uuid=True)} | {galaxy_transform_to_link(from_galaxy)} | {to_cluster.value} ({to_cluster.uuid}) | Unknown | {level}\n"
    return markdown
