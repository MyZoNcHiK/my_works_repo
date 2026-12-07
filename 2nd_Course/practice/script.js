const book = document.getElementById("book");
const leftPage = document.getElementById("left-page");
const rightPage = document.getElementById("right-page");
const turnPaper = document.getElementById("turn-paper");
const turnPage = document.getElementById("turn-page");
const turnContent = document.getElementById("turn-content");
const prev = document.getElementById("prev");
const next = document.getElementById("next");
const pages = document.querySelectorAll(".book-page");
let currentPage = 0;
let isAnimating = false;
const frameDelay = 65;

const images = [];

for (let i = 1; i <= 9; i++) {
    const image = new Image();
    image.src = `book${i}.png`;
    images.push(image);
}

const frames = [
    {
        side: 0,
        face: [[50, 8], [85, 4], [85, 89], [50, 93]],
        clip: "polygon(50% 8%, 85% 4%, 85% 89%, 50% 93%)"
    },
    {
        side: 0,
        face: [[50, 8], [85, 5], [83, 89], [50, 93]],
        clip: "polygon(50% 8%, 60% 1%, 73% 0%, 85% 5%, 85% 77%, 83% 89%, 66% 83%, 50% 93%)"
    },
    {
        side: 0,
        face: [[49, 8], [84, 2], [82, 87], [49, 93]],
        clip: "polygon(49% 8%, 52% 0%, 64% 0%, 73% 4%, 84% 2%, 82% 87%, 66% 88%, 56% 82%, 49% 93%)"
    },
    {
        side: 0,
        face: [[45, 0], [79, 2], [76, 89], [44, 87]],
        clip: "polygon(45% 0%, 56% 0%, 66% 5%, 79% 2%, 76% 89%, 60% 88%, 47% 80%, 44% 87%)"
    },
    {
        side: 0,
        face: [[41, 0], [73, 2], [71, 85], [40, 86]],
        clip: "polygon(41% 0%, 53% 0%, 65% 3%, 73% 2%, 71% 85%, 66% 88%, 49% 81%, 40% 86%)"
    },
    {
        side: 0,
        face: [[36, 0], [54, 3], [51, 79], [35, 83]],
        clip: "polygon(36% 0%, 47% 0%, 54% 3%, 51% 79%, 40% 74%, 35% 80%, 35% 83%)"
    },
    {
        side: 1,
        face: [[35, 5], [50, 9], [50, 93], [35, 86]],
        clip: "polygon(31% 2%, 35% 0%, 35% 5%, 42% 2%, 48% 4%, 50% 9%, 50% 93%, 41% 84%, 32% 87%, 29% 78%)",
        textClip: "polygon(35% 5%, 42% 2%, 48% 4%, 50% 9%, 50% 93%, 41% 84%, 35% 86%)"
    },
    {
        side: 1,
        face: [[23, 1], [48, 5], [49, 93], [23, 86]],
        clip: "polygon(21% 1%, 40% 1%, 48% 5%, 50% 9%, 49% 93%, 40% 86%, 25% 86%, 20% 80%)",
        textClip: "polygon(23% 1%, 40% 1%, 48% 5%, 50% 9%, 49% 93%, 40% 86%, 25% 86%, 23% 83%)"
    },
    {
        side: 1,
        face: [[17, 5], [48, 6], [49, 93], [17, 89]],
        clip: "polygon(17% 5%, 31% 1%, 43% 3%, 48% 6%, 49% 93%, 38% 85%, 17% 89%)"
    }
];

function quadMatrix([[x0, y0], [x1, y1], [x2, y2], [x3, y3]]) {
    const dx1 = x1 - x2, dx2 = x3 - x2, dx3 = x0 - x1 + x2 - x3;
    const dy1 = y1 - y2, dy2 = y3 - y2, dy3 = y0 - y1 + y2 - y3;
    const det = dx1 * dy2 - dx2 * dy1;
    const g = (dx3 * dy2 - dx2 * dy3) / det;
    const h = (dx1 * dy3 - dx3 * dy1) / det;
    return [
        [x1 - x0 + g * x1, x3 - x0 + h * x3, x0],
        [y1 - y0 + g * y1, y3 - y0 + h * y3, y0],
        [g, h, 1]
    ];
}

function multiply(a, b) {
    return a.map(row => b[0].map((_, j) =>
        row.reduce((sum, value, k) => sum + value * b[k][j], 0)
    ));
}

function inverse([[a, b, c], [d, e, f], [g, h, i]]) {
    const det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g);
    return [
        [e * i - f * h, c * h - b * i, b * f - c * e],
        [f * g - d * i, a * i - c * g, c * d - a * f],
        [d * h - e * g, b * g - a * h, a * e - b * d]
    ].map(row => row.map(value => value / det));
}

function cssMatrix([[a, b, c], [d, e, f], [g, h, i]]) {
    return `matrix3d(${[a, d, 0, g, b, e, 0, h, 0, 0, 1, 0, c, f, 0, i].join(",")})`;
}

const layoutProperties = [
    "display", "direction", "writing-mode", "color", "font-family", "font-size",
    "font-style", "font-weight", "font-variant", "line-height", "letter-spacing",
    "word-spacing", "text-align", "text-indent", "text-transform", "white-space",
    "overflow-wrap", "word-break", "hyphens", "padding-top", "padding-right",
    "padding-bottom", "padding-left", "flex-direction", "flex-wrap", "align-items",
    "justify-content", "align-content", "row-gap", "column-gap",
    "grid-template-columns", "grid-template-rows", "grid-auto-flow", "list-style-type",
    "list-style-position"
];
const childProperties = [...layoutProperties, "margin-top", "margin-right",
    "margin-bottom", "margin-left", "box-sizing", "text-decoration-line",
    "text-decoration-color", "vertical-align"];

function copyStyles(source, target, properties) {
    const styles = getComputedStyle(source);
    for (const property of properties) {
        const value = styles.getPropertyValue(property);
        if (value) target.style.setProperty(property, value);
    }
}

let turnGeometry = null;

function prepareTurnContent(side, pageIndex) {
    const source = side === 0 ? rightPage : leftPage;
    const originalNodes = [...source.childNodes];
    try {
        showPage(source, pageIndex);
        copyStyles(source, turnContent, layoutProperties);
        const clones = [...source.childNodes].map(node => node.cloneNode(true));
        turnContent.replaceChildren(...clones);
        const originals = source.querySelectorAll("*");
        const copies = turnContent.querySelectorAll("*");
        originals.forEach((node, index) => {
            if (copies[index]?.style) copyStyles(node, copies[index], childProperties);
        });
        const width = source.offsetWidth || source.getBoundingClientRect().width;
        const height = source.offsetHeight || source.getBoundingClientRect().height;
        Object.assign(turnContent.style, {
            position: "absolute", left: "0px", top: "0px", right: "auto", bottom: "auto",
            width: `${width}px`, height: `${height}px`,
            minWidth: "0", minHeight: "0", maxWidth: "none", maxHeight: "none",
            boxSizing: "border-box", margin: "0", transformOrigin: "0 0",
            transition: "none", translate: "none", rotate: "none", scale: "none"
        });
        turnContent.dataset.page = String(pageIndex);
        return { sourceRect: source.getBoundingClientRect(), width, height };
    } finally {
        source.replaceChildren(...originalNodes);
    }
}

function alignTurnLayer() {
    const paper = turnPaper.getBoundingClientRect();
    Object.assign(turnPage.style, {
        position: "absolute", left: "0px", top: "0px", right: "auto", bottom: "auto",
        width: "100%", height: "100%", margin: "0", padding: "0", border: "0",
        boxSizing: "border-box", maxWidth: "none", maxHeight: "none",
        minWidth: "0", minHeight: "0", transform: "none", transformOrigin: "0 0",
        translate: "none", rotate: "none", scale: "none", transition: "none"
    });
    const anchor = turnPage.getBoundingClientRect();
    const sx = anchor.width / (turnPage.offsetWidth || 1) || 1;
    const sy = anchor.height / (turnPage.offsetHeight || 1) || 1;
    Object.assign(turnPage.style, {
        left: `${(paper.left - anchor.left) / sx}px`,
        top: `${(paper.top - anchor.top) / sy}px`,
        width: `${paper.width / sx}px`, height: `${paper.height / sy}px`
    });
    return turnPage.getBoundingClientRect();
}

function showPage(element, index) {
    element.replaceChildren();
    if (pages[index]) {
        element.appendChild(pages[index].content.cloneNode(true));
    }
}

function renderPages() {
    showPage(leftPage, currentPage);
    showPage(rightPage, currentPage + 1);

    prev.disabled = currentPage === 0;
    next.disabled = currentPage + 2 >= pages.length;
}

function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}

function renderFrame(index, basePage) {
    const frame = frames[index];
    book.src = images[index].src;
    turnPaper.src = images[index].src;
    turnPaper.style.clipPath = frame.clip;

    const pageIndex = basePage + 1 + frame.side;
    if (!turnGeometry || turnGeometry.pageIndex !== pageIndex) {
        turnGeometry = { ...prepareTurnContent(frame.side, pageIndex), pageIndex };
    }

    const layer = alignTurnLayer();
    turnPage.style.clipPath = frame.textClip || frame.clip;
    const { sourceRect } = turnGeometry;
    const { width, height } = turnGeometry;
    if (!layer.width || !layer.height || !width || !height) return;

    const fromContent = [
        [100 * sourceRect.width / (width * layer.width), 0, 100 * (sourceRect.left - layer.left) / layer.width],
        [0, 100 * sourceRect.height / (height * layer.height), 100 * (sourceRect.top - layer.top) / layer.height],
        [0, 0, 1]
    ];
    const referenceFace = frames[frame.side === 0 ? 0 : frames.length - 1].face;
    const turnTransform = multiply(quadMatrix(frame.face), inverse(quadMatrix(referenceFace)));
    const toLayer = [
        [turnPage.offsetWidth / 100, 0, 0],
        [0, turnPage.offsetHeight / 100, 0],
        [0, 0, 1]
    ];
    turnContent.style.transform = cssMatrix(multiply(toLayer, multiply(turnTransform, fromContent)));
}

async function flip(direction) {
    if (isAnimating) return;

    const targetPage = currentPage + direction * 2;

    if (targetPage < 0 || targetPage >= pages.length) {
        return;
    }

    isAnimating = true;
    turnGeometry = null;

    prev.disabled = true;
    next.disabled = true;

    const basePage = Math.min(currentPage, targetPage);

    showPage(leftPage, basePage);
    showPage(rightPage, basePage + 3);

    turnPaper.style.display = "block";
    turnPage.style.display = "block";

    if (direction === 1) {
        for (let i = 0; i < frames.length; i++) {
            renderFrame(i, basePage);
            await sleep(frameDelay);
        }
    } else {
        for (let i = frames.length - 1; i >= 0; i--) {
            renderFrame(i, basePage);
            await sleep(frameDelay);
        }
    }

    currentPage = targetPage;

    book.src = images[0].src;

    turnPaper.style.display = "none";
    turnPage.style.display = "none";
    turnGeometry = null;

    renderPages();

    isAnimating = false;
}

next.addEventListener("click", () => flip(1));
prev.addEventListener("click", () => flip(-1));
document.addEventListener("keydown", event => {
    if (event.key === "ArrowRight"){flip(1);}
    if (event.key === "ArrowLeft"){flip(-1);}
});

renderPages();