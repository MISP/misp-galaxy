(() => {
    const deck = document.querySelector(".actor-deck");
    if (!deck) return;
    const input = deck.querySelector("input");
    const count = deck.querySelector("output");
    const normalize = value => value.normalize("NFKC").toLowerCase();
    const cards = [...deck.querySelectorAll("[data-card]")].map(
        card => [card, normalize(card.dataset.card)]
    );
    function filter() {
        const words = normalize(input.value).trim().split(/\s+/);
        let visible = 0;
        for (const [card, terms] of cards) {
            card.hidden = !words.every(word => terms.includes(word));
            if (!card.hidden) visible++;
        }
        count.textContent = visible.toLocaleString() + (visible === 1 ? " card" : " cards");
    }
    input.addEventListener("input", filter);
    deck.querySelector(".actor-filter").hidden = false;
    filter();
})();
