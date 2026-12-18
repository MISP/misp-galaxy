from modules.galaxy import Galaxy
from modules.cluster import Cluster

from collections import deque

GRAPH_DEPTH = 2
GRAPH_EDGE_LIMIT = 60


class Universe:
    def __init__(self):
        self.galaxies = {}  # Maps galaxy_name to Galaxy objects
        self.private_clusters = {}
        self.clusters_by_uuid = {}

    def add_galaxy(
        self,
        galaxy_name,
        json_file_name,
        authors,
        description,
        kill_chain_order=None,
        category="Other",
    ):
        if galaxy_name not in self.galaxies:
            self.galaxies[galaxy_name] = Galaxy(
                galaxy_name=galaxy_name,
                json_file_name=json_file_name,
                authors=authors,
                description=description,
                kill_chain_order=kill_chain_order,
                category=category,
            )

    def add_cluster(self, galaxy_name, uuid, description, value, meta):
        if galaxy_name in self.galaxies:
            self.galaxies[galaxy_name].add_cluster(
                uuid=uuid, description=description, value=value, meta=meta
            )
            self.clusters_by_uuid.setdefault(uuid, self.galaxies[galaxy_name].clusters[uuid])

    def define_relationship(self, cluster_a_id, cluster_b_id, relation_type=None):
        if cluster_a_id == cluster_b_id:
            return

        cluster_a = self.clusters_by_uuid[cluster_a_id]
        cluster_b = self.clusters_by_uuid.get(cluster_b_id)
        if cluster_b:
            cluster_b.add_inbound_relationship(cluster_a)
        else:
            cluster_b = self.private_clusters.get(cluster_b_id)
            if cluster_b is None:
                cluster_b = Cluster(
                    uuid=cluster_b_id,
                    galaxy=None,
                    value="Private Cluster",
                )
                self.private_clusters[cluster_b_id] = cluster_b
        cluster_a.add_outbound_relationship(cluster_b, relation_type)

    def graph_relationships(self, start_cluster):
        visited = {start_cluster}
        queue = deque([(start_cluster, 0)])
        relationships = []
        while queue:
            source, level = queue.popleft()
            for target in sorted(source.outbound_relationships, key=lambda cluster: (cluster.value.casefold(), cluster.uuid)):
                relationships.append((source, target, level + 1))
                if len(relationships) == GRAPH_EDGE_LIMIT:
                    return relationships
                if level + 1 < GRAPH_DEPTH and target.galaxy and target not in visited:
                    visited.add(target)
                    queue.append((target, level + 1))
        return relationships
