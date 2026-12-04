document.addEventListener('DOMContentLoaded', async () => {
    const pictogramContainer = document.querySelector('[data-arasaac-word]');
    if (!pictogramContainer) return;

    const word = pictogramContainer.dataset.arasaacWord.trim();
    const image = pictogramContainer.querySelector('.arasaac-image');
    const status = pictogramContainer.querySelector('.arasaac-status');
    if (!word || !image || !status) return;

    try {
        const searchUrl = `https://api.arasaac.org/v1/pictograms/es/search/${encodeURIComponent(word)}`;
        const response = await fetch(searchUrl);
        if (!response.ok) throw new Error('La búsqueda de pictogramas no respondió correctamente.');

        const pictograms = await response.json();
        const pictogram = Array.isArray(pictograms)
            ? pictograms.find((item) => Number.isInteger(item._id))
            : null;

        if (!pictogram) {
            status.textContent = `No se encontró un pictograma para «${word}».`;
            return;
        }

        image.alt = `Pictograma relacionado con «${word}»`;
        image.addEventListener('load', () => {
            image.hidden = false;
            status.hidden = true;
        }, { once: true });
        image.addEventListener('error', () => {
            status.textContent = 'No se pudo cargar el pictograma en este momento.';
        }, { once: true });

        image.src = `https://static.arasaac.org/pictograms/${pictogram._id}/${pictogram._id}_500.png`;
    } catch (error) {
        status.textContent = 'No se pudo cargar el apoyo visual en este momento.';
    }
});
