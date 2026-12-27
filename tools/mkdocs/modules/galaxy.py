from modules.cluster import Cluster
from modules.catalog import search_panel
from html import escape
from typing import List
import json
import os


class Galaxy:
    def __init__(
        self,
        galaxy_name: str,
        json_file_name: str,
        authors: List[str],
        description: str,
        kill_chain_order=None,
        category="Other",
        sub_category=None,
    ):
        self.galaxy_name = galaxy_name
        self.json_file_name = json_file_name
        self.slug = json_file_name.removesuffix(".json")
        self.category = category
        self.sub_category = sub_category
        self.authors = authors
        self.description = description
        self.kill_chain_order = kill_chain_order or {}

        self.cards = set()
        self.clusters = {}  # Maps uuid to Cluster objects

    def add_cluster(self, uuid, description, value, meta):
        if uuid not in self.clusters:
            self.clusters[uuid] = Cluster(
                uuid=uuid, galaxy=self, description=description, value=value, meta=meta
            )

    def write_entry(self, path):
        galaxy_path = os.path.join(path, self.slug)
        if not os.path.exists(galaxy_path):
            os.mkdir(galaxy_path)
        with open(os.path.join(galaxy_path, "index.md"), "w") as index:
            index.write(self.generate_entry())

    def generate_entry(self):
        entry = ""
        entry += self._create_metadata_entry()
        entry += self._create_title_entry()
        entry += self._create_description_entry()
        entry += search_panel(scope=self.slug)
        entry += self._create_matrix_entry()
        entry += self._create_authors_entry()
        entry += self._create_clusters_entry()
        return entry

    def _create_metadata_entry(self):
        entry = ""
        entry += "---\n"
        if self.kill_chain_order:
            entry += "template: matrix.html\n"
        entry += f"title: {json.dumps(self.galaxy_name, ensure_ascii=False)}\n"
        entry += f"description: {json.dumps(self.description, ensure_ascii=False)}\n"
        entry += "---\n"
        return entry

    def _create_title_entry(self):
        entry = ""
        entry += "[All galaxies](../index.md#browse-galaxies)\n\n"
        entry += f"# {self.galaxy_name}\n\n"
        count = f"{len(self.clusters):,} clusters"
        if self.kill_chain_order and self.clusters:
            count = f"[{count}](#cluster-{next(iter(self.clusters))})"
        entry += f"{self.category} · {count} · "
        if self.kill_chain_order:
            entry += "[View matrix](#matrix-view) · "
        if self.cards:
            entry += f"[Browse {len(self.cards):,} illustrated cards](./cards/index.md) · "
        if any(c.inbound_relationships or c.outbound_relationships for c in self.clusters.values()):
            entry += f"[Explore relationships](../graph.md?galaxy={self.slug}) · "
        entry += f"[Edit cluster data](https://github.com/MISP/misp-galaxy/edit/main/clusters/{self.json_file_name})\n\n"
        return entry

    def _create_description_entry(self):
        entry = ""
        entry += f"{self.description}\n"
        return entry

    def _create_authors_entry(self):
        entry = ""
        if self.authors:
            entry += f"\n"
            entry += f'??? info "Authors"\n'
            entry += f"\n"
            entry += f"     | Authors and/or Contributors|\n"
            entry += f"     |----------------------------|\n"
            for author in self.authors:
                entry += f"     |{author}|\n"
        return entry

    def _matrix_clusters(self):
        mapped_clusters = {
            matrix: {phase: {} for phase in phases}
            for matrix, phases in self.kill_chain_order.items()
        }

        for cluster in self.clusters.values():
            if not isinstance(cluster.meta, dict):
                continue
            kill_chain_values = cluster.meta.get("kill_chain")
            # Tactics can define the phases themselves (e.g. SPARTA).
            if kill_chain_values is None and self.sub_category == "tactic" and len(mapped_clusters) == 1:
                phases = next(iter(mapped_clusters.values()))
                shortname = cluster.meta.get("shortname")
                if isinstance(shortname, str) and shortname in phases:
                    phases[shortname][cluster.uuid] = cluster
            if not isinstance(kill_chain_values, list):
                continue

            for kill_chain in kill_chain_values:
                parts = str(kill_chain).split(":")
                if len(parts) < 2:
                    continue

                matrix, phase = parts[-2:]
                if matrix not in mapped_clusters or phase not in mapped_clusters[matrix]:
                    continue

                mapped_clusters[matrix][phase][cluster.uuid] = cluster

        return mapped_clusters

    @staticmethod
    def _matrix_phase(phase, clusters, largest):
        label = escape(phase) or "Unnamed phase"
        share = len(clusters) / largest if largest else 0
        links = "".join(
            f'<li><a href="#cluster-{escape(cluster.uuid)}">{escape(cluster.value)}</a></li>\n'
            for cluster in sorted(clusters.values(), key=lambda cluster: cluster.value.lower())
        )
        if links:
            links = f'<ul aria-label="{label}">\n{links}</ul>\n'
        return (
            '<div class="matrix-phase">\n'
            f'<strong style="--share: {share:.2%}">{label} <span>{len(clusters)}</span></strong>\n'
            f'{links}</div>\n'
        )

    def _create_matrix_entry(self):
        if not self.kill_chain_order:
            return ""

        entry = "\n## Matrix view\n\n"
        entry += (
            '<div class="matrix-controls">\n'
            '<label><input type="checkbox"> Wrap columns</label>\n'
            '</div>\n\n'
        )
        for matrix, phases in self._matrix_clusters().items():
            if len(self.kill_chain_order) > 1:
                entry += f"### {escape(matrix)}\n\n"

            largest = max(map(len, phases.values()), default=0)
            entry += (
                f'<div class="galaxy-matrix" role="region" aria-label="{escape(matrix)}" '
                f'tabindex="0" style="--rows: {max(1, largest)}">\n'
            )
            for phase, clusters in phases.items():
                entry += self._matrix_phase(phase, clusters, largest)
            entry += "</div>\n\n"

        return entry

    def _create_clusters_entry(self):
        entry = ""
        for cluster in self.clusters.values():
            entry += cluster.generate_entry()
        return entry
