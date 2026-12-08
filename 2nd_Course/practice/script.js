const book = document.getElementById("book");
const leftPage = document.getElementById("left-page");
const rightPage = document.getElementById("right-page");
const turnPaper = document.getElementById("turn-paper");
const turnPage = document.getElementById("turn-page");
const turnContent = document.getElementById("turn-content");
const prev = document.getElementById("prev");
const next = document.getElementById("next");
const pages = document.querySelectorAll(".book-page");
const bookmarks = document.querySelectorAll(".bookmark");
let currentPage = 0;
let isAnimating = false;
const frameDelay = 65;
const compactLayout = window.matchMedia("(max-width: 1000px), (max-aspect-ratio: 5/4), (max-height: 540px), (hover: none) and (pointer: coarse)");
const readingScroll = document.getElementById("reading-scroll");
const readingTitle = document.getElementById("reading-title");
const readingCount = document.getElementById("reading-count");

const images = [];

for (let i = 1; i <= 9; i++) {
    const image = new Image();
    image.src = `res/book/book${i}.png`;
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
    "text-decoration-color", "vertical-align", "width", "height", "min-width", "max-width", "aspect-ratio", "border-top-width", "border-right-width", "border-bottom-width", "border-left-width"];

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

const heroFrameCounts = { Nemor: 4, Rick: 5, Exul: 6, Orzeyn: 6 };
const heroFallbackCounts = { Nemor: 4, Rick: 6, Exul: 7, Orzeyn: 6 };
const heroAnimations = new Map();
const heroFrameDelays = { Nemor: 1000, Rick: 400, Exul: 400, Orzeyn: 400 };
const heroAnimationStart = performance.now();

function refreshHeroAnimations(root = document) {
    const elapsed = performance.now() - heroAnimationStart;
    root.querySelectorAll("img[data-hero]").forEach(img => {
        const name = img.dataset.hero;
        const frames = heroAnimations.get(name);
        if (!frames) return;
        const tick = Math.floor(elapsed / heroFrameDelays[name]);
        const src = frames[tick % frames.length];
        if (img.getAttribute("src") !== src) img.src = src;
    });
}

function preloadHeroFrame(src) {
    return new Promise(resolve => {
        const img = new Image();
        img.onload = () => resolve(img.naturalWidth === 97 && img.naturalHeight === 96 ? src : null);
        img.onerror = () => resolve(null);
        img.src = src;
    });
}

async function loadHeroFrames(name) {
    const fallbackPaths = Array.from({ length: heroFallbackCounts[name] }, (_, i) =>
        `res/heroes/previews/${name}/${name}-idle-anim${i + 1}.png?v=3`);
    const fallback = await Promise.all(fallbackPaths.map(preloadHeroFrame));
    if (fallback.every(Boolean)) {
        heroAnimations.set(name, fallback);
        refreshHeroAnimations();
    }
    if (name === "Nemor") return;
    const paths = Array.from({ length: heroFrameCounts[name] }, (_, i) =>
        `res/heroes/${name}/${name}-idle-anim${i + 1}.png`);
    const frames = await Promise.all(paths.map(preloadHeroFrame));
    if (frames.every(Boolean)) {
        heroAnimations.set(name, frames);
        refreshHeroAnimations();
    }
}

Object.keys(heroFrameCounts).forEach(loadHeroFrames);
setInterval(refreshHeroAnimations, 40);

function showPage(element, index) {
    element.replaceChildren();
    if (pages[index]) {
        element.appendChild(pages[index].content.cloneNode(true));
        refreshHeroAnimations(element);
    }
}

function renderPages() {
    showPage(leftPage, currentPage);
    showPage(rightPage, currentPage + 1);

    prev.disabled = currentPage === 0;
    next.disabled = currentPage + 2 >= pages.length;

    updateBookmarks();
    const tab = Array.from(bookmarks).find(button => Number(button.dataset.page) === currentPage);
    readingTitle.textContent = tab?.getAttribute("aria-label") || "";
    readingCount.textContent = `${currentPage / 2 + 1} / ${Math.ceil(pages.length / 2)}`;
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

function openCompactPage(targetPage) {
    if (currentPage === targetPage || isAnimating) return;
    closeSkillNote();
    currentPage = targetPage;
    renderPages();
    readingScroll.scrollTop = 0;
    readingScroll.classList.remove("is-entering");
    void readingScroll.offsetWidth;
    readingScroll.classList.add("is-entering");
}
readingScroll.addEventListener("animationend", () => readingScroll.classList.remove("is-entering"));
compactLayout.addEventListener("change", () => {
    readingScroll.classList.remove("is-entering");
    readingScroll.scrollTop = 0;
    turnGeometry = null;
});

async function flip(direction) {
    if (isAnimating) return;

    const targetPage = currentPage + direction * 2;

    if (targetPage < 0 || targetPage >= pages.length) {
        return;
    }

    if (compactLayout.matches) {
        openCompactPage(targetPage);
        return;
    }

    closeSkillNote();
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
            if (compactLayout.matches) break;
            renderFrame(i, basePage);
            await sleep(frameDelay);
        }
    } else {
        for (let i = frames.length - 1; i >= 0; i--) {
            if (compactLayout.matches) break;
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

function updateBookmarks() {
    bookmarks.forEach(button => {
        const active = Number(button.dataset.page) === currentPage;
        button.classList.toggle("is-active", active);

        if (active) button.setAttribute("aria-current", "page");
        else button.removeAttribute("aria-current");
    });
}

async function goToPage(targetPage) {
    if (isAnimating || !Number.isInteger(targetPage) || targetPage % 2 !== 0 ||
        targetPage < 0 || targetPage >= pages.length) return;

    if (compactLayout.matches) {
        openCompactPage(targetPage);
        return;
    }
    while (currentPage !== targetPage) {
        if (compactLayout.matches) { openCompactPage(targetPage); break; }
        await flip(targetPage > currentPage ? 1 : -1);
    }
}

bookmarks.forEach(button => {
    button.addEventListener("click", () => goToPage(Number(button.dataset.page)));
});

[leftPage, rightPage].forEach(page => {
    page.addEventListener("click", event => {
        const button = event.target.closest(".page-link[data-page]");
        if (button) goToPage(Number(button.dataset.page));
    });
});

next.addEventListener("click", () => flip(1));
prev.addEventListener("click", () => flip(-1));
document.addEventListener("keydown", event => {
    if (event.altKey || event.ctrlKey || event.metaKey || event.target.closest?.("#skill-note, input, textarea, select")) return;
    if (event.key === "ArrowRight") { event.preventDefault(); flip(1); }
    if (event.key === "ArrowLeft") { event.preventDefault(); flip(-1); }
});

let readingTouch = null;
readingScroll.addEventListener("touchstart", event => {
    if (!compactLayout.matches || event.touches.length !== 1 || event.target.closest("button, a") || document.getElementById("skill-note").classList.contains("is-open")) { readingTouch = null; return; }
    const t = event.touches[0];
    readingTouch = { x: t.clientX, y: t.clientY };
}, { passive: true });
readingScroll.addEventListener("touchcancel", () => { readingTouch = null; }, { passive: true });
readingScroll.addEventListener("touchend", event => {
    if (!readingTouch || !event.changedTouches.length) return;
    const t = event.changedTouches[0], dx = t.clientX - readingTouch.x, dy = t.clientY - readingTouch.y;
    readingTouch = null;
    if (Math.abs(dx) > 65 && Math.abs(dx) > 1.6 * Math.abs(dy)) flip(dx < 0 ? 1 : -1);
}, { passive: true });

renderPages();

const skillData = {
    "nemor-roots": {
        "hero": "Nemor",
        "title": "Коріння варти",
        "type": "Активна здібність",
        "description": "Обери ворожого юніта в межах двох клітинок. Коріння сковує його: до кінця його наступного ходу він не може переміщатися, але може атакувати."
    },
    "nemor-grove": {
        "hero": "Nemor",
        "title": "Поклик гаю",
        "type": "Активна здібність",
        "description": "Призиває лісового вартового зі світу Немора на вільну сусідню лісову клітинку. Вартовий стає підконтрольним Немору юнітом."
    },
    "nemor-canopy": {
        "hero": "Nemor",
        "title": "Захист крони",
        "type": "Пасивна здібність",
        "description": "Немор отримує менше шкоди від атак, коли перебуває на лісовій клітинці. Союзники на сусідніх із ним лісових клітинках також отримують цей захист."
    },
    "rick-rush": {
        "hero": "Rick",
        "title": "Королівський наскок",
        "type": "Активна здібність",
        "description": "Рік переміщується до двох клітинок вільним шляхом і завдає удару сусідньому ворогові. Дозволяє швидко прорватися до цілі."
    },
    "rick-raid": {
        "hero": "Rick",
        "title": "Наліт зграї",
        "type": "Активна здібність",
        "description": "Рік призиває розбійника зі свого королівства на вільну сусідню клітинку. Новий приспішник може переміщуватися, але атакує лише з наступного ходу."
    },
    "rick-loot": {
        "hero": "Rick",
        "title": "Здобич переможця",
        "type": "Пасивна здібність",
        "description": "Коли Рік або його приспішник долає ворога на сусідній із Ріком клітинці, Рік отримує одну додаткову клітинку переміщення цього ходу. Спрацьовує не частіше одного разу за хід."
    },
    "exul-anvil": {
        "hero": "Exul",
        "title": "Удар ковадла",
        "type": "Активна здібність",
        "description": "Ексул обрушує булаву на сусіднього ворога та відштовхує його на одну клітинку, якщо позаду є вільне місце. Якщо шлях перекритий, ворог залишається на місці."
    },
    "exul-dread": {
        "hero": "Exul",
        "title": "Виклик кошмару",
        "type": "Активна здібність",
        "description": "До кінця наступного ходу сусідні вороги, які атакують і можуть дістати Ексула, повинні обирати його своєю ціллю."
    },
    "exul-unyielding": {
        "hero": "Exul",
        "title": "Незламний",
        "type": "Пасивна здібність",
        "description": "Ексул не піддається примусовому переміщенню. Коли його здоров’я падає нижче половини, він отримує менше шкоди від ворожих атак."
    },
    "orzeyn-cleave": {
        "hero": "Orzeyn",
        "title": "Розсікання",
        "type": "Активна здібність",
        "description": "Орзейн завдає удару величезним мечем уздовж одного напрямку, вражаючи ворогів на двох послідовних клітинках перед собою."
    },
    "orzeyn-mend": {
        "hero": "Orzeyn",
        "title": "Зрощення лат",
        "type": "Активна здібність",
        "description": "Живі обладунки стягують пошкоджені ділянки, відновлюючи частину здоров’я Орзейна. Здібність витрачає його дію цього ходу."
    },
    "orzeyn-adapt": {
        "hero": "Orzeyn",
        "title": "Адаптація",
        "type": "Пасивна здібність",
        "description": "Якщо Орзейн отримує повторний удар від того самого ворога протягом одного ходу, живі лати послаблюють шкоду від цього удару. На початку нового ходу адаптація скидається."
    }
};

const skillNote = document.getElementById("skill-note");
let activeSkillButton = null;
function closeSkillNote(restoreFocus = false) {
    skillNote.classList.remove("is-open");
    skillNote.setAttribute("aria-hidden", "true");
    skillNote.inert = true;
    if (activeSkillButton) {
        activeSkillButton.setAttribute("aria-expanded", "false");
        if (restoreFocus && activeSkillButton.isConnected) activeSkillButton.focus();
    }
    activeSkillButton = null;
}
function openSkillNote(button) {
    const key = button.dataset.skill;
    const skill = skillData[key];
    if (!skill || isAnimating) return;
    if (activeSkillButton === button) { closeSkillNote(); return; }
    closeSkillNote();
    activeSkillButton = button;
    button.setAttribute("aria-expanded", "true");
    document.getElementById("skill-note-icon").src = `res/skills/${key}.png`;
    document.getElementById("skill-note-hero").textContent = skill.hero;
    document.getElementById("skill-note-type").textContent = skill.type;
    document.getElementById("skill-note-title").textContent = skill.title;
    document.getElementById("skill-note-description").textContent = skill.description;
    skillNote.inert = false;
    skillNote.setAttribute("aria-hidden", "false");
    skillNote.classList.add("is-open");
}
document.addEventListener("click", event => {
    const button = event.target.closest(".skill-button[data-skill]");
    if (button && button.closest(".page")) { openSkillNote(button); return; }
    if (!skillNote.contains(event.target)) closeSkillNote();
});
skillNote.querySelector(".skill-note-close").addEventListener("click", () => closeSkillNote(true));
document.addEventListener("keydown", event => {
    if (event.key === "Escape" && activeSkillButton) closeSkillNote(true);
});
