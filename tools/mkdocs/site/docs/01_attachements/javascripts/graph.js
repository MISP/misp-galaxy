(() => {
    const panel = document.querySelector("#relationship-graph");
    if (!panel || !window.Pivotick) return;

    const canvas = panel.querySelector("#network");
    const legend = panel.querySelector("#galaxy-legend");
    const hiddenGalaxies = new Set();
    const selection = panel.querySelector("#selection");
    const search = panel.querySelector("input");
    const [direction, type] = panel.querySelectorAll("select");
    const previous = panel.querySelector("#previous");
    const next = panel.querySelector("#next");
    const collapse = panel.querySelector("#collapse");
    const pageSize = 12;
    let timer;
    let offset = 0;
    let graph;
    let visibleRows;

    // Read the same links as the static table, including the MkDocs URL prefix.
    function readRows(container, base) {
        return Array.from(container.querySelectorAll(".relationships tbody tr"), row => {
            const [side, kind, cluster, galaxy, explore] = row.cells;
            const href = cluster.querySelector("a")?.getAttribute("href");
            const path = explore.querySelector("a")?.getAttribute("href");
            const label = cluster.textContent.trim();
            const id = href ? href.split("#cluster-")[1] : label;
            const node = {
                id, label, galaxy: galaxy.textContent.trim(),
                color: galaxy.querySelector("a")?.dataset.color ?? "#808b98",
                url: href && new URL(href, base).href,
                explore: path && new URL(path, base).href
            };
            return { row, node, side: side.textContent.trim(), kinds: kind.textContent.trim().split(", ") };
        });
    }

    const rows = readRows(document, location.href);
    const originLink = document.querySelector("#origin");
    const originGalaxy = document.querySelector("#origin-galaxy");
    const origin = {
        id: originLink.hash.slice("#cluster-".length),
        label: document.querySelector(".relationships h1").textContent,
        galaxy: originGalaxy.textContent,
        color: originGalaxy.dataset.color,
        url: originLink.href
    };

    function graphData(center, links) {
        const nodes = new Map([[center.id, center]]);
        const edges = [];
        for (const { node, side, kinds } of links) {
            nodes.set(node.id, node);
            const outgoing = side === "Outgoing";
            edges.push({
                from: outgoing ? center.id : node.id,
                to: outgoing ? node.id : center.id,
                data: { label: kinds.join(", ") }
            });
        }
        return { nodes: Array.from(nodes.values(), data => ({ id: data.id, data })), edges };
    }

    function link(text, href) {
        const anchor = document.createElement("a");
        anchor.href = href;
        anchor.textContent = text;
        return anchor;
    }

    function describe(node) {
        const name = document.createElement("strong");
        name.textContent = node.label;
        selection.replaceChildren(name, node.galaxy);
        if (node.url) selection.append(link("View cluster", node.url));
        if (node.explore) {
            if (visibleRows.some(item => item.node.id === node.id)) {
                const expand = document.createElement("button");
                expand.textContent = "Show connections";
                expand.onclick = () => expandNode(node, expand);
                selection.append(expand);
            }
            selection.append(link("Explore relationships →", node.explore));
        }
    }

    // Load one additional hop only when requested, from the linked static page.
    async function expandNode(node, button) {
        button.disabled = true;
        button.textContent = "Loading…";
        try {
            const response = await fetch(node.explore);
            if (!response.ok) throw new Error(response.statusText);
            const html = await response.text();
            if (!button.isConnected) return;
            const doc = new DOMParser().parseFromString(html, "text/html");
            const others = readRows(doc, response.url).filter(item => item.node.id !== origin.id);
            if (!others.length) {
                button.textContent = "No further connections";
                return;
            }
            const extra = graphData(node, others.slice(0, pageSize));
            const data = graphData(origin, visibleRows);
            const ids = new Set(data.nodes.map(item => item.id));
            data.nodes.push(...extra.nodes.filter(item => !ids.has(item.id)));
            data.edges.push(...extra.edges);
            draw(data);
            button.remove();
            collapse.hidden = false;
            collapse.textContent = `Collapse ${node.label} (${extra.edges.length} of ${others.length})`;
        } catch {
            button.textContent = "Could not load connections";
        }
    }

    function showHint() {
        selection.textContent = legend.querySelector('[aria-pressed="true"]')
            ? "Select a node to explore its relationships. Select a galaxy above to hide or show it."
            : "All galaxies are hidden. Select a galaxy above to show its nodes.";
    }

    function theme() {
        return document.body.dataset.mdColorScheme === "slate" ? "dark" : "light";
    }

    function showLegend(nodes) {
        const galaxies = new Map(nodes.map(({ data }) => [data.galaxy, data.color]));
        legend.replaceChildren();
        for (const [name, color] of galaxies) {
            const item = document.createElement("li");
            const button = document.createElement("button");
            button.type = "button";
            button.style.setProperty("--galaxy-color", color);
            button.textContent = name;
            button.setAttribute("aria-pressed", !hiddenGalaxies.has(name));
            button.onclick = () => {
                if (!hiddenGalaxies.delete(name)) hiddenGalaxies.add(name);
                button.setAttribute("aria-pressed", !hiddenGalaxies.has(name));
                applyLegend();
            };
            item.append(button);
            legend.append(item);
        }
    }

    function applyLegend() {
        if (hiddenGalaxies.size) {
            graph.queryEngine.setFilter("galaxy", { value: [...hiddenGalaxies], negate: true });
        } else {
            graph.queryEngine.removeFilter("galaxy");
        }
        showHint();
    }

    function draw(data) {
        graph?.destroy();
        canvas.replaceChildren();
        showLegend(data.nodes);
        graph = new Pivotick(canvas, data, {
            isDirected: true,
            UI: {
                mode: "viewer", theme: theme(),
                contextMenu: { enabled: false }, tooltip: { enabled: false }
            },
            render: {
                minLabelFontSize: 6,
                defaultNodeStyle: {
                    size: node => node.id === origin.id ? 22 : 14,
                    color: node => node.getData().color,
                    strokeColor: node => node.id === origin.id ? "var(--misp-ink)" : "var(--md-default-bg-color)",
                    text: node => node.getData().label,
                    textColor: "var(--misp-ink)", textVerticalShift: -1.35,
                    textMaxWidth: canvas.clientWidth > 640 ? 165 : 106, textFontSize: 16
                },
                defaultEdgeStyle: { strokeColor: "#8299a8" },
                defaultLabelStyle: {
                    color: "var(--misp-ink)", backgroundColor: "var(--md-default-bg-color)"
                }
            },
            layout: { type: "structured", gap: 76, groupMin: 30, labelSides: canvas.clientWidth > 640 },
            callbacks: {
                onNodeClick: (_, node) => describe(node.getData()),
                onCanvasClick: showHint
            }
        });
        if (hiddenGalaxies.size) applyLegend();
    }

    function update(start = 0) {
        clearTimeout(timer);
        collapse.hidden = true;
        offset = start;
        const query = search.value.toLowerCase().trim();
        const matches = rows.filter(({ row, node, side, kinds }) => {
            const text = [node.label, node.galaxy, node.id].join(" ").toLowerCase();
            row.hidden = (direction.value && side !== direction.value)
                || (type.value && !kinds.includes(type.value)) || !text.includes(query);
            return !row.hidden;
        });
        visibleRows = matches.slice(offset, offset + pageSize);
        previous.hidden = !offset;
        next.hidden = offset + visibleRows.length >= matches.length;
        const summary = panel.querySelector('[role="status"]');
        canvas.hidden = !visibleRows.length;
        legend.hidden = !visibleRows.length;
        selection.hidden = !visibleRows.length;
        summary.textContent = visibleRows.length
            ? `Showing ${offset + 1}–${offset + visibleRows.length} of ${matches.length} relationships`
            : "No matching relationships";
        if (visibleRows.length) draw(graphData(origin, visibleRows));
        showHint();
    }

    for (const kind of [...new Set(rows.flatMap(item => item.kinds))].sort()) {
        type.add(new Option(kind, kind));
    }

    search.addEventListener("input", () => {
        clearTimeout(timer);
        timer = setTimeout(() => update(), 200);
    });
    direction.onchange = type.onchange = () => update();
    previous.onclick = () => update(offset - pageSize);
    collapse.onclick = () => update(offset);
    next.onclick = () => update(offset + pageSize);
    panel.querySelector("#reset-graph").onclick = () => {
        hiddenGalaxies.clear();
        direction.value = type.value = search.value = "";
        update();
    };
    new MutationObserver(() => {
        const view = canvas.querySelector(".pivotick");
        if (view) view.dataset.theme = theme();
    }).observe(document.body, { attributes: true, attributeFilter: ["data-md-color-scheme"] });
    panel.hidden = false;
    update();
})();
