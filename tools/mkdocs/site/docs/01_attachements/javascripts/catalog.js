(() => {
    const normalize = value => value.normalize("NFKC").toLowerCase();
    const limit = 30;

    function findMatches(galaxies, query, selectedCategory, scope) {
        const words = query.split(/\s+/);
        const matches = [];

        function addMatch(label, context, path, terms, galaxy = false) {
            const name = normalize(label);
            const fields = [name, ...terms.map(normalize)];
            if (!words.every(word => fields.some(field => field.includes(word)))) return;

            let rank = 3;
            if (name === query) rank = 0;
            else if (name.startsWith(query)) rank = 1;
            else if (name.includes(query)) rank = 2;
            if (galaxy) rank -= 0.5;
            matches.push({label, context, path, rank});
        }

        for (const [slug, name, group, clusters] of galaxies) {
            if (scope && slug !== scope) continue;
            if (selectedCategory && group !== selectedCategory) continue;
            if (!scope) addMatch(name, `${group} · Galaxy`, `${slug}/`, [slug], true);
            for (const [label, uuid, terms] of clusters) {
                const alias = terms.find(term => normalize(term).includes(query));
                const context = alias ? `${name} · ${alias}` : name;
                addMatch(label, context, `${slug}/#cluster-${uuid}`, [uuid, ...terms]);
            }
        }
        return matches.sort((a, b) => a.rank - b.rank || a.label.localeCompare(b.label));
    }

    function updateUrl(searchText, selectedCategory) {
        const url = new URL(location.href);
        for (const [key, value] of [["q", searchText], ["category", selectedCategory]]) {
            if (value) url.searchParams.set(key, value);
            else url.searchParams.delete(key);
        }
        if (url.href !== location.href) history.replaceState(history.state, "", url);
    }

    document$.subscribe(() => {
        const panel = document.querySelector(".galaxy-search");
        if (!panel) return;

        const input = panel.querySelector("input");
        const category = panel.querySelector("[data-category]");
        const status = panel.querySelector('[role="status"]');
        const results = panel.querySelector(".galaxy-search-results");
        const directory = document.querySelector("[data-galaxy-directory]");
        const cards = directory?.querySelectorAll("[data-galaxy-category]");
        const root = new URL(panel.dataset.root, document.baseURI);
        const scope = panel.dataset.scope;
        const locationParams = new URLSearchParams(location.search);
        let index;
        let revision = 0;

        function loadIndex() {
            index ??= fetch(new URL("galaxy-search.json", root)).then(response => {
                if (!response.ok) throw new Error("Search index unavailable");
                return response.json();
            }).catch(error => {
                index = undefined;
                throw error;
            });
            return index;
        }

        function render(matches) {
            const items = matches.slice(0, limit).map(match => {
                const item = document.createElement("li");
                const link = document.createElement("a");
                const context = document.createElement("span");
                link.href = new URL(match.path, root);
                link.textContent = match.label;
                context.textContent = match.context;
                item.append(link, context);
                return item;
            });
            results.replaceChildren(...items);
            if (!matches.length) {
                status.textContent = "No matches.";
            } else if (matches.length > limit) {
                status.textContent = `Showing ${limit} of ${matches.length.toLocaleString()} matches. Refine your search to see fewer results.`;
            } else {
                status.textContent = `${matches.length} ${matches.length === 1 ? "match" : "matches"}.`;
            }
        }

        function renderDirectory(selectedCategory) {
            if (!cards) {
                status.textContent = "";
                return;
            }
            let visible = 0;
            for (const card of cards) {
                card.hidden = Boolean(selectedCategory && card.dataset.galaxyCategory !== selectedCategory);
                if (!card.hidden) visible++;
            }
            status.textContent = `${visible} ${visible === 1 ? "galaxy" : "galaxies"}`;
        }

        async function update() {
            const current = ++revision;
            const searchText = input.value.trim();
            const selectedCategory = category?.value || "";
            updateUrl(searchText, selectedCategory);
            results.replaceChildren();
            if (directory) directory.hidden = Boolean(searchText);
            if (!searchText) {
                renderDirectory(selectedCategory);
                return;
            }

            status.textContent = "Searching…";
            try {
                const galaxies = await loadIndex();
                if (current !== revision) return;
                render(findMatches(galaxies, normalize(searchText), selectedCategory, scope));
            } catch {
                if (current !== revision) return;
                if (directory) directory.hidden = false;
                status.textContent = "Search is unavailable. Use the galaxy directory or the page navigation.";
            }
        }

        input.value = locationParams.get("q") || "";
        if (category) category.value = locationParams.get("category") || "";
        input.addEventListener("input", update);
        category?.addEventListener("change", update);
        panel.hidden = false;
        update();
    });
})();
