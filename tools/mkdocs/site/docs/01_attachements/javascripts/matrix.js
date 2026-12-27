(() => {
    const controls = document.querySelector(".matrix-controls");
    const matrices = [...document.querySelectorAll(".galaxy-matrix")];
    if (!controls || !matrices.length) return;
    let active = matrices[0];

    // Keep MkDocs' original section links usable from the sidebar and shared URLs.
    if (matrices.length > 1) {
        const label = document.createElement("label");
        const select = document.createElement("select");
        label.append("Matrix ", select);
        controls.prepend(label);
        for (const matrix of matrices) {
            const heading = matrix.previousElementSibling;
            select.add(new Option(heading.textContent, heading.id));
            heading.hidden = true;
        }

        function showMatrix(index) {
            active = matrices[index];
            select.selectedIndex = index;
            matrices.forEach(matrix => matrix.hidden = matrix !== active);
        }

        function followHeading() {
            const index = [...select.options].findIndex(option => option.value === location.hash.slice(1));
            if (index < 0) return;
            showMatrix(index);
            document.getElementById("matrix-view").scrollIntoView();
        }

        select.addEventListener("change", () => {
            showMatrix(select.selectedIndex);
            history.replaceState(history.state, "", "#" + select.value);
        });
        window.addEventListener("hashchange", followHeading);
        showMatrix(0);
        followHeading();
    }

    const navigation = document.createElement("div");
    navigation.className = "matrix-navigation";
    navigation.innerHTML = `
        <button type="button" aria-label="Previous phases">←</button>
        <span></span>
        <button type="button" aria-label="Next phases">→</button>`;
    controls.lastElementChild.before(navigation);
    const [previous, next] = navigation.querySelectorAll("button");
    const count = navigation.querySelector("span");

    function updateNavigation() {
        const end = active.scrollWidth - active.clientWidth;
        navigation.hidden = end <= 1;
        previous.disabled = active.scrollLeft <= 1;
        next.disabled = active.scrollLeft >= end - 1;
        const phases = active.childElementCount;
        count.textContent = phases + (phases === 1 ? " phase" : " phases");
    }

    function scrollPhases(direction) {
        const [first, second] = active.children;
        const width = second ? second.offsetLeft - first.offsetLeft : active.clientWidth;
        const step = Math.max(1, Math.floor(active.clientWidth / width));
        active.scrollBy(direction * step * width, 0);
    }

    previous.addEventListener("click", () => scrollPhases(-1));
    next.addEventListener("click", () => scrollPhases(1));
    controls.querySelector("input").addEventListener("change", updateNavigation);
    const observer = new ResizeObserver(updateNavigation);

    // A cluster may appear in several phases of the same matrix.
    for (const matrix of matrices) {
        observer.observe(matrix);
        matrix.addEventListener("scroll", updateNavigation);
        const cells = new Map();
        for (const link of matrix.querySelectorAll("a")) {
            if (!cells.has(link.hash)) cells.set(link.hash, []);
            cells.get(link.hash).push(link);
        }
        for (const event of ["mouseover", "mouseout", "focusin", "focusout"]) {
            matrix.addEventListener(event, ({target, type}) => {
                for (const cell of cells.get(target.hash) || []) {
                    cell.classList.toggle("matrix-match", type === "mouseover" || type === "focusin");
                }
            });
        }
    }
})();
