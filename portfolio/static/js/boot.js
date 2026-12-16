// Runs before the page paints. Marks that JS is available, so the scroll
// animations can start hidden. Without JS everything is simply visible.
document.documentElement.classList.add("js");
