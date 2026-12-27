from modules.universe import Universe
from modules.catalog import write_search_index
from modules.cards import remove_gallery, write_gallery
from modules.explorer import write_explorer
from modules.site import IndexSite, StatisticsSite
from utils.helper import generate_relations_table, relationship_colors

import argparse
import json
import os
import shutil
import time
import sys

sys.setrecursionlimit(10000)

FILES_TO_IGNORE = []
CLUSTER_PATH = "../../clusters"
SITE_PATH = "./site/docs"
GALAXY_PATH = "../../galaxies"


def write_relations_table(cluster, path, colors):
    with open(os.path.join(path, f"{cluster.uuid}.md"), "w", encoding="utf-8") as page:
        page.write(generate_relations_table(cluster, colors))


def get_deprecated_galaxy_files():
    deprecated_galaxy_files = []
    for f in os.listdir(GALAXY_PATH):
        with open(os.path.join(GALAXY_PATH, f)) as fr:
            galaxy_json = json.load(fr)
            if "namespace" in galaxy_json and galaxy_json["namespace"] == "deprecated":
                deprecated_galaxy_files.append(f)

    return deprecated_galaxy_files


def get_galaxy_metadata():
    metadata = {}
    for f in os.listdir(GALAXY_PATH):
        if not f.endswith(".json"):
            continue
        with open(os.path.join(GALAXY_PATH, f)) as fr:
            galaxy_json = json.load(fr)
            metadata[f] = galaxy_json
    return metadata


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate the MISP Galaxy MkDocs sources.", allow_abbrev=False
    )
    parser.add_argument(
        "--with-threat-actor-cards", action="store_true",
        help="Include the threat actor card gallery and links using cached portraits.",
    )
    args = parser.parse_args()
    start_time = time.time()
    universe = Universe()
    galaxy_metadata = get_galaxy_metadata()

    FILES_TO_IGNORE.extend(get_deprecated_galaxy_files())
    galaxies_fnames = []
    for f in os.listdir(CLUSTER_PATH):
        if ".json" in f and f not in FILES_TO_IGNORE:
            galaxies_fnames.append(f)
    galaxies_fnames.sort()

    # Create the universe of clusters and galaxies
    for galaxy in galaxies_fnames:
        with open(os.path.join(CLUSTER_PATH, galaxy)) as fr:
            galaxy_json = json.load(fr)
            universe.add_galaxy(
                galaxy_name=galaxy_json["name"],
                json_file_name=galaxy,
                authors=galaxy_json["authors"],
                description=galaxy_json["description"],
                kill_chain_order=galaxy_metadata.get(galaxy, {}).get(
                    "kill_chain_order", {}
                ),
                sub_category=galaxy_metadata.get(galaxy, {}).get("sub_category"),
                category=galaxy_metadata.get(galaxy, {}).get("category")
                or galaxy_json.get("category") or "Other",
            )
            for cluster in galaxy_json["values"]:
                universe.add_cluster(
                    galaxy_name=galaxy_json.get("name", None),
                    uuid=cluster.get("uuid", None),
                    description=cluster.get("description", None),
                    value=cluster.get("value", None),
                    meta=cluster.get("meta", None),
                )

    # Define the relationships between clusters
    for galaxy in galaxies_fnames:
        with open(os.path.join(CLUSTER_PATH, galaxy)) as fr:
            galaxy_json = json.load(fr)
            for cluster in galaxy_json["values"]:
                if "related" in cluster:
                    for related in cluster["related"]:
                        universe.define_relationship(
                            cluster["uuid"], related["dest-uuid"], related.get("type")
                        )

    print(f"Finished relations in {time.time() - start_time} seconds")

    # Write output
    if not os.path.exists(SITE_PATH):
        os.mkdir(SITE_PATH)

    shutil.copy("../../doc/images/misp-galaxy-logo.png", SITE_PATH)

    index = IndexSite(SITE_PATH)
    index.add_content(
        "# MISP Galaxy\n\nExplore threat actors, software, techniques and other public clusters "
        "that can be attached to events and attributes in [MISP](https://www.misp-project.org/).\n\n"
        "[Explore the relationship graph](./graph.md)\n"
    )
    galaxies = sorted(universe.galaxies.values(), key=lambda galaxy: galaxy.galaxy_name.casefold())
    index.add_toc(galaxies)
    write_search_index(SITE_PATH, galaxies)
    index.add_content(
        "[Statistics](./statistics.md) · [Contribute to MISP Galaxy](https://github.com/MISP/misp-galaxy/blob/main/CONTRIBUTE.md)\n"
    )
    index.write_entry()

    statistics = StatisticsSite(SITE_PATH)
    statistics.add_content("# MISP Galaxy Statistics\n\n")
    statistics.add_cluster_statistics(
        len(
            [
                cluster
                for galaxy in universe.galaxies.values()
                for cluster in galaxy.clusters.values()
            ]
        ),
        len(universe.private_clusters),
    )
    statistics.add_galaxy_statistics(universe.galaxies.values())
    statistics.add_relation_statistics(
        [
            cluster
            for galaxy in universe.galaxies.values()
            for cluster in galaxy.clusters.values()
        ]
    )
    statistics.add_synonym_statistics(
        [
            cluster
            for galaxy in universe.galaxies.values()
            for cluster in galaxy.clusters.values()
        ]
    )
    statistics.write_entry()

    colors = relationship_colors(galaxies)
    write_explorer(SITE_PATH, universe, colors)
    if not args.with_threat_actor_cards:
        remove_gallery(SITE_PATH)
    for galaxy in universe.galaxies.values():
        if args.with_threat_actor_cards and galaxy.slug == "threat-actor":
            with open(os.path.join(CLUSTER_PATH, galaxy.json_file_name), encoding="utf-8") as source:
                galaxy.cards = write_gallery(json.load(source)["values"], SITE_PATH)
        galaxy.write_entry(SITE_PATH)

    for galaxy in universe.galaxies.values():
        galaxy_path = os.path.join(
            SITE_PATH, f"{galaxy.json_file_name}".replace(".json", "")
        )
        if not os.path.exists(galaxy_path):
            os.mkdir(galaxy_path)
        relation_path = os.path.join(galaxy_path, "relations")
        if not os.path.exists(relation_path):
            os.mkdir(relation_path)
        with open(os.path.join(relation_path, ".pages"), "w") as index:
            index.write(f"hide: true\n")

        for cluster in galaxy.clusters.values():
            if cluster.outbound_relationships or cluster.inbound_relationships:
                write_relations_table(cluster, relation_path, colors)

    print(f"Finished in {time.time() - start_time} seconds")
