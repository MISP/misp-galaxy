(() => {
    const explorer = document.querySelector("#explorer");
    const canvas = explorer.querySelector("#global-network");
    const form = explorer.querySelector("#scope");
    const galaxy = form.elements.galaxy;
    const search = form.elements.cluster;
    const status = explorer.querySelector('[role="status"]');
    const focus = explorer.querySelector("#focus");
    const table = explorer.querySelector("#rows");
    const root = new URL(explorer.dataset.root + "/", location.href);
    let graph;

    function unpack(index) {
        const nodes = index.nodes.map(([id, label, slug]) => {
            const [name, color] = index.galaxies[slug] || ["Unavailable", "#808b98"];
            return { id, data: { label: slug ? label : id, galaxy: name, uuid: id, color, slug } };
        });
        const edges = index.edges.map(([source, target, type], i) => ({
            id: "relation-" + i, from: nodes[source].id, to: nodes[target].id, data: { label: type }
        }));
        return { nodes, edges };
    }

    // Match either endpoint, keeping direction, parallel types and cross-galaxy neighbors.
    function incident(network, ids) {
        const included = new Set();
        const edges = network.edges.filter(({ from, to }) => {
            if (!ids.has(from) && !ids.has(to)) return false;
            included.add(from);
            included.add(to);
            return true;
        });
        return { nodes: network.nodes.filter(node => included.has(node.id)), edges };
    }

    function scopedData(network) {
        const query = search.value.trim().toLowerCase();
        if (!galaxy.value && !query) return network;
        const matches = network.nodes.filter(({ id, data }) =>
            (!galaxy.value || data.slug === galaxy.value) &&
            (!query || data.label.toLowerCase().includes(query) || id.includes(query)));
        return incident(network, new Set(matches.map(node => node.id)));
    }

    function theme() {
        return document.body.dataset.mdColorScheme === "slate" ? "dark" : "light";
    }

    function simplification(grouped) {
        const byGalaxy = {
            kind: "custom", id: "galaxy", label: "Group by galaxy", enabled: grouped,
            description: "Fold clusters from the same galaxy into one node.",
            partition: view => new Map(view.nodes.map(node => [node.id, node.getData().galaxy])),
            title: (name, group) => `${name} (${group.members.length})`
        };
        const builtins = ["neighbours", "chains", "degree", "kcore", "communities"];
        return {
            rules: [byGalaxy, ...builtins.map(kind => ({ kind, enabled: false }))],
            colorOf: node => node.getData().color
        };
    }

    function showLinks(node) {
        focus.replaceChildren();
        const { slug, label } = node.getData();
        if (!slug) return;
        const cluster = document.createElement("a");
        cluster.textContent = label;
        cluster.href = new URL(`${slug}/#cluster-${node.id}`, root);
        const detail = document.createElement("a");
        detail.textContent = "View relationships";
        detail.href = new URL(`${slug}/relations/${node.id}/`, root);
        focus.append(cluster, " · ", detail);
    }

    function edgeColumns() {
        const columns = [
            ["source", "Source", edge => edge.from.getData().label],
            ["sourceGalaxy", "Source galaxy", edge => edge.from.getData().galaxy],
            ["relationship", "Relationship", edge => edge.getData().label],
            ["target", "Target", edge => edge.to.getData().label],
            ["targetGalaxy", "Target galaxy", edge => edge.to.getData().galaxy],
            ["sourceUuid", "Source UUID", edge => edge.from.id],
            ["targetUuid", "Target UUID", edge => edge.to.id]
        ];
        return columns.map(([key, label, accessor]) => ({
            key, label, accessor, type: "text", filterable: true
        }));
    }

    function options(network, count) {
        const compact = canvas.clientWidth < 700;
        return {
            isDirected: true,
            UI: {
                mode: "full", theme: theme(), sidebar: { collapsed: true },
                legend: { key: "galaxy", title: "Galaxies", maxVisibleEntries: 6, collapsed: compact },
                simplify: simplification(count > 100),
                table: { edgeColumns: edgeColumns() },
                export: { enabled: true },
                inspector: { enabled: true },
                filter: {
                    excludeKeys: ["color", "slug"],
                    edgeFacets: [{ key: "label", label: "Relationship" }]
                }
            },
            render: {
                minLabelFontSize: compact ? 6 : 9,
                nodeTypeAccessor: node => node.getData().galaxy,
                groupStyle: group => ({
                    textFontSize: count > 1000 && group.members.length > 800 ? 32 : 14,
                    textMaxWidth: count > 1000 ? 360 : 160,
                    textTruncate: true
                }),
                defaultNodeStyle: {
                    color: node => node.getData().color,
                    text: node => node.getData().label,
                    size: 12, textVerticalShift: -1.35, textMaxWidth: compact ? 112 : 170, textFontSize: 15
                }
            },
            layout: count < 35 ? { type: "structured", gap: 90, groupMin: 35, labelSides: !compact } : { type: "force" },
            simulation: { physics: "manual", d3LinkDistance: 300, d3ManyBodyStrength: -480,
                d3CollideRadiusMultiplier: 2, warmupTicks: 200 },
            pivots: [{
                id: "relationships", label: "MISP relationships",
                fetch: nodes => incident(network, new Set(nodes.map(node => node.id)))
            }],
            callbacks: {
                onNodeClick: (_, node) => showLinks(node),
                onCanvasClick: () => focus.replaceChildren()
            }
        };
    }

    function draw(network) {
        const data = scopedData(network);
        graph?.destroy();
        graph = null;
        canvas.replaceChildren();
        focus.replaceChildren();
        canvas.hidden = table.disabled = !data.edges.length;
        if (!data.edges.length) {
            status.textContent = "No matching relationships. Try another galaxy or cluster.";
            return;
        }
        graph = new Pivotick(canvas, data, options(network, data.nodes.length));
        if (graph.simplify.getGroups().length === 1 && data.nodes.length > 100) {
            showTable();
        }
        status.textContent = `${data.nodes.length.toLocaleString()} clusters · ${data.edges.length.toLocaleString()} relationships`;
    }

    function showTable() {
        graph.openTable();
        graph.UIManager.dock.setCollapsed(false);
        // Pivotick opens on nodes and has no option for the initial tab.
        canvas.querySelector('.pvt-dock-view[data-tab="edges"]')?.click();
    }

    function updateUrl() {
        const url = new URL(location.href);
        for (const [key, value] of new FormData(form)) {
            if (value) url.searchParams.set(key, value);
            else url.searchParams.delete(key);
        }
        history.replaceState(history.state, "", url);
    }

    function suggestClusters(network) {
        const list = form.querySelector("datalist");
        list.replaceChildren();
        if (!galaxy.value) return;
        const names = network.nodes.filter(node => node.data.slug === galaxy.value)
            .map(node => node.data.label).sort((a, b) => a.localeCompare(b));
        for (const name of names) list.append(new Option(name));
    }

    function bindControls(network) {
        const params = new URLSearchParams(location.search);
        galaxy.value = params.get("galaxy") || "";
        if (galaxy.selectedIndex < 0) galaxy.selectedIndex = 0;
        search.value = params.get("cluster") || "";
        galaxy.disabled = form.querySelector('[type="submit"]').disabled = false;
        form.onsubmit = event => {
            event.preventDefault();
            updateUrl();
            draw(network);
        };
        suggestClusters(network);
        galaxy.onchange = () => {
            search.value = "";
            suggestClusters(network);
            form.requestSubmit();
        };
        form.onreset = () => setTimeout(() => {
            suggestClusters(network);
            form.requestSubmit();
        }, 0);
        table.onclick = () => {
            const dock = graph.UIManager.dock;
            if (dock.isOpen() && !dock.isCollapsed()) graph.closeTable();
            else showTable();
        };
        new MutationObserver(() => {
            const view = canvas.querySelector(".pivotick");
            if (view) view.dataset.theme = theme();
        }).observe(document.body, { attributes: true, attributeFilter: ["data-md-color-scheme"] });
    }

    async function init() {
        const response = await fetch(explorer.querySelector("a[download]").href);
        if (!response.ok) throw new Error(response.statusText);
        const index = await response.json();
        const network = unpack(index);
        const entries = Object.entries(index.galaxies).sort((a, b) => a[1][0].localeCompare(b[1][0]));
        for (const [slug, [name]] of entries) galaxy.add(new Option(name, slug));
        bindControls(network);
        draw(network);
    }

    init().catch(error => {
        status.textContent = "Could not load the graph. Reload to try again.";
        console.error(error);
    });
})();
