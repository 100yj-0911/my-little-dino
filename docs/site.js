// headRow는 그림에서 머리가 시작하는 줄이다. 작은 공룡도 말풍선이 머리 가까이에 뜨게 한다.
const STAGES = [
  { id: "egg", name: "알", prefix: "egg_", headRow: 10, step: 0 },
  { id: "baby", name: "아기", prefix: "baby_", headRow: 8, step: 2, line: "삐약... 아니, 크앙!" },
  { id: "child", name: "어린이", prefix: "", headRow: 0, step: 4, line: "나 이제 뛸 수 있어!" },
  { id: "adult", name: "어른", prefix: "", headRow: 0, step: 4, line: "크아앙!" },
];
const TICK_MS = 60;

const pet = document.getElementById("pet");
const dino = document.getElementById("dino");
const dinoImage = dino.querySelector("img");
const heart = document.getElementById("heart");
const bubble = document.getElementById("bubble");
const sections = [...document.querySelectorAll("[data-stage]")];
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");

let stage = 0;
let state = "sit";
let ticksLeft = 60;
let direction = 1;
let x = innerWidth * 0.12;
let age = 0;
let bubbleTicks = 0;

// 처음 쓰는 순간에 불러오면 그림이 깜빡이므로 미리 받아 둔다.
const images = {};
for (const name of [
  "egg_1", "egg_1_left", "egg_1_right", "hatch_1", "hatch_2",
  ...["", "baby_"].flatMap((prefix) =>
    ["sit", "sit_blink", "walk_1", "walk_2", "walk_3", "walk_4"].map((pose) => prefix + pose)
  ),
]) {
  images[name] = new Image();
  images[name].src = `assets/${name}.png`;
}

function pixelSize() {
  const adult = innerWidth <= 760 ? 4 : 6;
  return STAGES[stage].id === "child" ? adult - 1 : adult;
}

function start(nextState, ticks) {
  state = nextState;
  ticksLeft = ticks;
}

function say(text) {
  bubble.textContent = text;
  bubble.hidden = false;
  bubbleTicks = 45;
}

/** 지금 읽고 있는 부분에 맞는 단계의 번호. */
function stageOnScreen() {
  const passed = sections.filter((section) => section.getBoundingClientRect().top < innerHeight * 0.6);
  return Math.max(0, passed.length - 1);
}

function changeState() {
  if (stage === 0) return start("sit", 60);
  if (state === "sit" && !reducedMotion.matches) {
    direction = Math.random() < 0.5 ? -1 : 1;
    const canRun = stage >= 2 && Math.random() < 0.4;
    return start(canRun ? "run" : "walk", 50 + Math.random() * 60);
  }
  start("sit", 30 + Math.random() * 50);
}

function imageName() {
  if (state === "hatch") return ticksLeft > 15 ? "hatch_1" : "hatch_2";
  if (stage === 0) {
    const tilt = ["", "_left", "", "_right"][Math.floor(age / 4) % 4];
    return age % 60 < 16 && !reducedMotion.matches ? `egg_1${tilt}` : "egg_1";
  }
  const { prefix } = STAGES[stage];
  if (state === "walk") return `${prefix}walk_${(Math.floor(age / 3) % 4) + 1}`;
  if (state === "run") return `${prefix}walk_${(Math.floor(age / 2) % 4) + 1}`;
  const blinking = state === "happy" || age % 70 < 3;
  return `${prefix}sit${blinking ? "_blink" : ""}`;
}

function tick() {
  age += 1;
  ticksLeft -= 1;
  if (ticksLeft <= 0) changeState();

  // 앱처럼 한 단계씩만 자라고, 스크롤을 다시 올려도 어려지지 않는다.
  const growing = state === "hatch" || state === "grow";
  if (!growing && stage < stageOnScreen()) {
    stage += 1;
    start(stage === 1 ? "hatch" : "grow", 30);
    say(STAGES[stage].line);
  }

  const step = STAGES[stage].step * (state === "run" ? 2.5 : 1);
  if (state === "walk" || state === "run") x += direction * step;
  const right = document.documentElement.clientWidth - pet.offsetWidth;
  if (x <= 0) direction = 1;
  if (x >= right) direction = -1;
  x = Math.max(0, Math.min(x, right));

  bubbleTicks -= 1;
  if (bubbleTicks <= 0) bubble.hidden = true;
  draw();
}

function draw() {
  const size = pixelSize();
  const headHeight = (24 - STAGES[stage].headRow) * size;
  dinoImage.src = images[imageName()].src;
  dinoImage.width = dinoImage.height = 24 * size;
  dinoImage.style.transform = `scaleX(${direction})`;
  pet.style.transform = `translateX(${Math.round(x)}px)`;
  bubble.style.bottom = `${headHeight}px`;
  // 화면 끝에서도 말풍선이 잘리지 않게 안쪽으로 민다.
  const centered = x + (pet.offsetWidth - bubble.offsetWidth) / 2;
  const bubbleX = Math.max(8, Math.min(centered, document.documentElement.clientWidth - bubble.offsetWidth - 8));
  bubble.style.left = `${Math.round(bubbleX - x)}px`;
  heart.style.bottom = `${headHeight - 2 * size}px`;

  document.getElementById("stage-name").textContent = STAGES[stage].name;
  const scrolled = scrollY / Math.max(1, sections.at(-1).offsetTop);
  document.getElementById("growth-bar").style.width = `${Math.min(100, scrolled * 100)}%`;
}

dino.addEventListener("click", () => {
  if (state === "hatch" || state === "grow") return;
  start("happy", 25);
  heart.hidden = false;
  // 클래스를 뺐다 다시 넣어야 연달아 클릭해도 하트가 처음부터 떠오른다.
  heart.classList.remove("rising");
  void heart.offsetWidth;
  heart.classList.add("rising");
  clearTimeout(heart.timer);
  heart.timer = setTimeout(() => (heart.hidden = true), 1200);
});

draw();
setInterval(tick, TICK_MS);
