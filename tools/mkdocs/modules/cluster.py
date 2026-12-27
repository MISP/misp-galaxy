from html import escape
import re

import validators


# Dataset descriptions can contain literal HTML examples. Escape tags that
# would make subsequent clusters parse as script, text, or a comment.
RAW_TEXT_MARKUP = re.compile(
    r"<(?=!--|/?(?:script|style|iframe|textarea|title|xmp|"
    r"noembed|noframes|noscript|plaintext)(?:[\s/>]|$))",
    re.IGNORECASE,
)


def _escape_table_cell(value):
    """Make a meta value safe to drop into a markdown table cell.

    A raw newline ends the row -- and, because these tables live inside an
    indented ``??? info`` admonition, it ends the admonition too -- while a
    raw ``|`` splits the row into extra columns. 223 meta values contain a
    newline and 76 contain a pipe.
    """
    text = str(value)
    text = text.replace("|", "\\|")
    return text.replace("\r\n", "<br>").replace("\n", "<br>").replace("\r", "<br>")


class Cluster:
    def __init__(self, uuid, galaxy, description=None, value=None, meta=None):
        self.uuid = uuid
        self.description = description
        self.value = value
        self.meta = meta

        self.galaxy = galaxy  # Reference to the Galaxy object this cluster belongs to
        self.outbound_relationships = set()
        self.inbound_relationships = set()
        self.relationship_types = {}

    def add_outbound_relationship(self, cluster, relation_type):
        self.outbound_relationships.add(cluster)
        if relation_type:
            self.relationship_types.setdefault(cluster, set()).add(relation_type)

    def add_inbound_relationship(self, cluster):
        self.inbound_relationships.add(cluster)

    def generate_entry(self):
        entry = ""
        entry += self._create_title_entry()
        if self.uuid in self.galaxy.cards:
            entry += f"[View illustrated card](./cards/{self.uuid}.svg)\n\n"
        entry += self._create_description_entry()
        entry += self._create_synonyms_entry()
        entry += self._create_uuid_entry()
        entry += self._create_refs_entry()
        entry += self._create_associated_metadata_entry()
        if self.outbound_relationships or self.inbound_relationships:
            entry += self._create_related_entry()
        return entry

    def _create_title_entry(self):
        entry = f'<span class="cluster-anchor" id="cluster-{escape(self.uuid, quote=True)}"></span>\n\n'
        entry += f"## {self.value}\n"
        entry += f"\n"
        return entry

    def _create_description_entry(self):
        entry = ""
        if self.description:
            # Rule examples include literal HTML and Markdown image syntax.
            if self.galaxy.slug == "agent-threat-rules":
                return f"<p>{escape(self.description)}</p>\n\n"
            entry += RAW_TEXT_MARKUP.sub("&lt;", self.description) + "\n"
        return entry

    def _create_synonyms_entry(self):
        entry = ""
        if isinstance(self.meta, dict) and self.meta.get("synonyms"):
            entry += f"\n"
            entry += f'??? info "Synonyms"\n'
            entry += f"\n"
            entry += f'     "synonyms" in the meta part typically refer to alternate names or labels that are associated with a particular {self.value}.\n\n'
            entry += f"    | Known Synonyms      |\n"
            entry += f"    |---------------------|\n"
            synonyms_count = 0
            for synonym in sorted(self.meta["synonyms"]):
                synonyms_count += 1
                entry += f"     | `{synonym}`      |\n"
        return entry

    def _create_uuid_entry(self):
        entry = ""
        if self.uuid:
            entry += f"\n"
            entry += f'??? tip "Internal MISP references"\n'
            entry += f"\n"
            entry += f"    UUID `{self.uuid}` which can be used as unique global reference for `{self.value}` in MISP communities and other software using the MISP galaxy\n"
            entry += f"\n"
        return entry

    def _create_refs_entry(self):
        entry = ""
        if isinstance(self.meta, dict) and self.meta.get("refs"):
            entry += f"\n"
            entry += f'??? info "External references"\n'
            entry += f"\n"

            for ref in self.meta["refs"]:
                if validators.url(ref):
                    entry += f"     - [{ref}]({ref}) - :material-archive: :material-arrow-right: [webarchive](https://web.archive.org/web/*/{ref})\n"
                else:
                    entry += f"     - {ref}\n"

            entry += f"\n"
        return entry

    def _create_associated_metadata_entry(self):
        entry = ""
        if isinstance(self.meta, dict):
            excluded_meta = ["synonyms", "refs"]
            entry += f"\n"
            entry += f'??? info "Associated metadata"\n'
            entry += f"\n"
            entry += f"    |Metadata key {{ .no-filter }}      |Value|\n"
            entry += f"    |-----------------------------------|-----|\n"
            for meta in sorted(self.meta.keys()):
                if meta not in excluded_meta:
                    entry += f'    | {meta} | {_escape_table_cell(self.meta[meta])} |\n'
        return entry

    def _create_related_entry(self):
        outgoing = len(self.outbound_relationships)
        incoming = len(self.inbound_relationships)
        return (
            f"\n[View relationships](./relations/{self.uuid}.md) "
            f"· {outgoing} outgoing · {incoming} incoming\n\n"
        )
