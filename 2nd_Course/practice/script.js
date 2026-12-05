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
        x: 53, y: 10, w: 29, h: 74,
        side: 0,
        clip: "polygon(50% 8%, 85% 4%, 85% 89%, 50% 93%)"
    },
    {
        x: 53, y: 7, w: 28, h: 72,
        side: 0,
        clip: "polygon(50% 8%, 60% 1%, 73% 0%, 85% 5%, 85% 77%, 83% 89%, 66% 83%, 50% 93%)"
    },
    {
        x: 51, y: 4, w: 27, h: 74,
        side: 0,
        clip: "polygon(49% 8%, 52% 0%, 64% 0%, 73% 4%, 84% 2%, 82% 87%, 66% 88%, 56% 82%, 49% 93%)"
    },
    {
        x: 47, y: 4, w: 29, h: 72,
        side: 0,
        clip: "polygon(45% 0%, 56% 0%, 66% 5%, 79% 2%, 76% 89%, 60% 88%, 47% 80%, 44% 87%)"
    },
    {
        x: 43, y: 4, w: 27, h: 70,
        side: 0,
        clip: "polygon(41% 0%, 53% 0%, 65% 3%, 73% 2%, 71% 85%, 66% 88%, 49% 81%, 40% 86%)"
    },
    {
        x: 37, y: 4, w: 15, h: 68,
        side: 0,
        clip: "polygon(36% 0%, 47% 0%, 54% 3%, 51% 79%, 40% 74%, 35% 80%, 35% 83%)"
    },
    {
        x: 35, y: 7, w: 11, h: 72,
        side: 1,
        clip: "polygon(31% 2%, 35% 0%, 35% 5%, 42% 2%, 48% 4%, 50% 9%, 50% 93%, 41% 84%, 32% 87%, 29% 78%)"
    },
    {
        x: 23, y: 6, w: 23, h: 73,
        side: 1,
        clip: "polygon(21% 1%, 40% 1%, 48% 5%, 50% 9%, 49% 93%, 40% 86%, 25% 86%, 20% 80%)"
    },
    {
        x: 19, y: 9, w: 27, h: 74,
        side: 1,
        clip: "polygon(17% 5%, 31% 1%, 43% 3%, 48% 6%, 49% 93%, 38% 85%, 17% 89%)"
    }
];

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

    if (turnContent.dataset.page !== String(pageIndex)) {
        showPage(turnContent, pageIndex);
        turnContent.dataset.page = pageIndex;
    }

    turnPage.style.left = frame.x + "%";
    turnPage.style.top = frame.y + "%";

    turnPage.style.width = frame.w + "%";
    turnPage.style.height = frame.h + "%";

    const scaleX = frame.w / 29;
    const scaleY = frame.h / 74;

    turnContent.style.transform = `scale(${scaleX}, ${scaleY})`;
}

async function flip(direction) {
    if (isAnimating) return;

    const targetPage = currentPage + direction * 2;

    if (targetPage < 0 || targetPage >= pages.length) {
        return;
    }

    isAnimating = true;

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

    renderPages();

    isAnimating = false;
}

next.addEventListener("click", () => flip(1));
prev.addEventListener("click", () => flip(-1));

document.addEventListener("keydown", event => {
    if (event.key === "ArrowRight") {
        flip(1);
    }

    if (event.key === "ArrowLeft") {
        flip(-1);
    }
});

renderPages();