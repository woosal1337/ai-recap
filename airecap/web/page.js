const POLL = 300;
const SPLASH = 1200;
const PATIENCE = 5000;
const HOLD = 220;
const COUNT = 1100;
const NUMBER = /^([$+−]?)(\d[\d,]*)(\.\d+)?([KMBT%]?)$/;
const WORDS = {
  read: "Reading your logs",
  git: "Counting your commits",
  story: "Drawing your cards",
  png: "Drawing your cards",
  done: "Your recap is ready",
  error: "The recap stopped",
};

const root = document.documentElement;
const app = document.querySelector(".app");
const views = {
  loading: document.querySelector(".loading"),
  story: document.querySelector(".player"),
  gallery: document.querySelector(".gallery"),
  failure: document.querySelector(".failure"),
};
const meter = document.querySelector(".meter");
const deck = document.querySelector(".deck");
const segmentRow = document.querySelector(".segments");
const stagefield = document.querySelector(".stagefield");
const caption = document.querySelector(".caption");
const grid = document.querySelector(".grid");
const notice = document.querySelector(".notice");
const tones = [...document.querySelectorAll(".backdrop i")];
const still = matchMedia("(prefers-reduced-motion: reduce)");

const state = {
  view: "loading",
  progress: null,
  data: null,
  asked: false,
  heard: false,
  opened: performance.now(),
  index: 0,
  paused: false,
  held: false,
  tone: 0,
  poll: 0,
  waiting: 0,
  holdTimer: 0,
  press: null,
  counters: [],
  slides: [],
  segments: [],
  saves: [],
};

const load = (file) => {
  const tag = document.createElement("script");
  tag.src = `${file}?v=${Date.now()}`;
  const drop = () => tag.remove();
  tag.addEventListener("load", drop);
  tag.addEventListener("error", drop);
  document.head.append(tag);
};

const show = (name) => {
  if (state.view === name) {
    return;
  }
  const leaving = views[state.view];
  leaving.classList.add("leaving");
  setTimeout(
    () => {
      leaving.hidden = true;
      leaving.classList.remove("leaving");
    },
    still.matches ? 0 : 360,
  );
  views[name].hidden = false;
  app.dataset.view = name;
  state.view = name;
  if (name === "story") {
    fit();
  }
  if (name === "gallery") {
    thumbs();
    views.gallery.scrollTop = 0;
  }
};

const write = (element, text) => {
  const parts = text.split(/(--[a-z][a-z-]*)/);
  element.replaceChildren(
    ...parts.map((part) => {
      if (!part.startsWith("--")) {
        return part;
      }
      const code = document.createElement("code");
      code.textContent = part;
      return code;
    }),
  );
};

const fail = (message, fix) => {
  write(views.failure.querySelector(".message"), message);
  write(views.failure.querySelector(".fix"), fix);
  show("failure");
};

const paint = (color) => {
  state.tone = 1 - state.tone;
  tones[state.tone].style.setProperty("--tone", color);
  tones[state.tone].classList.add("on");
  tones[1 - state.tone].classList.remove("on");
};

const heard = (progress) => {
  views.loading.querySelector(".stage").textContent =
    WORDS[progress.stage] ?? WORDS.read;
  const percent = Math.round(progress.fraction * 100);
  meter.firstElementChild.style.transform = `scaleX(${progress.fraction})`;
  meter.setAttribute("aria-valuenow", String(percent));
  views.loading.querySelector(".replies").textContent =
    progress.replies.toLocaleString("en-US");
  const commits = views.loading.querySelector(".commits");
  commits.hidden = !progress.commits;
  commits.querySelector("b").textContent = progress.commits.toLocaleString("en-US");
};

const saves = () => {
  const progress = state.progress;
  if (!progress || !state.data) {
    return;
  }
  const ready = progress.stage === "done" && progress.cards === state.data.cards.length;
  const over = progress.stage === "done" || progress.stage === "error";
  for (const link of state.saves) {
    link.hidden = over && !ready;
    link.setAttribute("aria-disabled", String(!ready));
    link.textContent = ready ? "Save PNG" : "Saving…";
    if (ready) {
      link.href = `cards/${link.dataset.slug}.png`;
    }
  }
  const words = [progress.message, progress.fix].filter(Boolean).join(" ");
  notice.hidden = !words;
  write(notice, words);
};

window.__airecapProgress = (progress) => {
  state.heard = true;
  state.progress = progress;
  heard(progress);
  if (["story", "png", "done"].includes(progress.stage) && !state.asked) {
    state.asked = true;
    load("recap-data.js");
    state.waiting = setTimeout(() => {
      if (!state.data) {
        fail(
          "The page could not read recap-data.js.",
          "Open index.html in the folder that the command wrote, or run the command again.",
        );
      }
    }, PATIENCE);
  }
  if (progress.stage === "done" || progress.stage === "error") {
    clearInterval(state.poll);
  }
  if (progress.stage === "error" && !state.data) {
    fail(progress.message, progress.fix);
  }
  saves();
};

const split = (node) => {
  for (const child of [...node.childNodes]) {
    if (child.nodeType === Node.TEXT_NODE) {
      const parts = child.textContent.split(/(\s+)/);
      const pieces = parts.map((part) => {
        if (!part.trim()) {
          return document.createTextNode(part);
        }
        const word = document.createElement("span");
        word.className = "w";
        word.textContent = part;
        return word;
      });
      child.replaceWith(...pieces);
    } else if (!child.classList.contains("ico")) {
      split(child);
    }
  }
};

const lines = (card) => {
  const story = card.querySelector(".story");
  let line = -1;
  let middle = Number.NEGATIVE_INFINITY;
  for (const word of story.querySelectorAll(".w, .ico")) {
    const center = word.offsetTop + word.offsetHeight / 2;
    if (center - middle > 24) {
      line += 1;
      middle = center;
    }
    word.style.setProperty("--line", String(line));
  }
  card.style.setProperty("--after", `${320 + (line + 1) * 90}ms`);
  for (const holder of card.querySelectorAll(".art, .stack, .tiles, .ranks")) {
    const marks = [...holder.children];
    holder.style.setProperty("--start", `${380 + (line + 1) * 90}ms`);
    holder.style.setProperty(
      "--step",
      `${Math.min(40, 900 / Math.max(marks.length, 1))}ms`,
    );
    marks.forEach((mark, index) => {
      mark.style.setProperty("--i", String(index));
    });
  }
  card.dataset.measured = "yes";
};

const ease = (time) => 1 - (1 - time) ** 3;

const count = (target, delay) => {
  const final = target.textContent;
  const found = final.match(NUMBER);
  if (!found) {
    return;
  }
  const [, sign, whole, fraction = "", unit] = found;
  const digits = whole + fraction;
  const goal = Number(digits.replaceAll(",", ""));
  const format = new Intl.NumberFormat("en-US", {
    minimumFractionDigits: Math.max(fraction.length - 1, 0),
    maximumFractionDigits: Math.max(fraction.length - 1, 0),
    useGrouping: whole.includes(","),
  });
  const ghost = document.createElement("span");
  ghost.className = "ghost";
  const counter = { target, final, frame: 0 };
  const draw = (value) => {
    const shown = format.format(value);
    ghost.textContent = digits.slice(0, Math.max(digits.length - shown.length, 0));
    target.replaceChildren(sign, ghost, shown + unit);
  };
  const begin = performance.now() + delay;
  const step = (now) => {
    const time = Math.min(Math.max((now - begin) / COUNT, 0), 1);
    if (time >= 1) {
      target.textContent = final;
      return;
    }
    draw(goal * ease(time));
    counter.frame = requestAnimationFrame(step);
  };
  draw(0);
  counter.frame = requestAnimationFrame(step);
  state.counters.push(counter);
};

const settle = () => {
  for (const counter of state.counters) {
    cancelAnimationFrame(counter.frame);
    counter.target.textContent = counter.final;
  }
  state.counters = [];
};

const play = (card) => {
  settle();
  card.classList.remove("play");
  if (still.matches) {
    return;
  }
  if (!card.dataset.measured) {
    lines(card);
  }
  void card.offsetWidth;
  card.classList.add("play");
  for (const value of card.querySelectorAll(".story b")) {
    const word = value.querySelector(".w");
    const line = Number(word?.style.getPropertyValue("--line") || 0);
    if (word && !/^\d+ [A-Z]/.test(value.textContent)) {
      count(word, 260 + line * 90);
    }
  }
  const after = Number.parseFloat(card.style.getPropertyValue("--after")) || 600;
  for (const value of card.querySelectorAll(".chip b, .diff b, .tile strong")) {
    count(value, after);
  }
};

const restart = (segment) => {
  segment.classList.remove("now");
  void segment.offsetWidth;
  segment.classList.add("now");
};

const go = (index) => {
  const total = state.slides.length;
  const target = Math.min(Math.max(index, 0), total - 1);
  state.index = target;
  state.slides.forEach((slide, place) => {
    const on = place === target;
    slide.classList.toggle("on", on);
    slide.setAttribute("aria-hidden", String(!on));
    slide.inert = !on;
  });
  state.segments.forEach((segment, place) => {
    segment.classList.toggle("seen", place < target);
    segment.classList.remove("now");
    segment.setAttribute("aria-current", String(place === target));
  });
  restart(state.segments[target]);
  const card = state.data.cards[target];
  paint(card.background);
  const where = document.createElement("span");
  where.className = "sr";
  where.textContent = `Card ${target + 1} of ${total}: `;
  caption.replaceChildren(where, card.label);
  play(state.slides[target].firstElementChild);
  try {
    history.replaceState(null, "", `#${target + 1}`);
  } catch {
    return;
  }
};

const next = () => {
  if (state.index >= state.slides.length - 1) {
    show("gallery");
    return;
  }
  go(state.index + 1);
};

const previous = () => go(state.index - 1);

const pause = (paused) => {
  state.paused = paused;
  views.story.classList.toggle("paused", paused);
  const button = views.story.querySelector('[data-action="pause"]');
  button.setAttribute("aria-label", paused ? "Play" : "Pause");
  button.setAttribute("aria-pressed", String(paused));
};

const fit = () => {
  const width = stagefield.clientWidth;
  const height = stagefield.clientHeight;
  if (width && height) {
    root.style.setProperty("--scale", String(Math.min(width / 1080, height / 1920)));
  }
};

const thumbs = () => {
  const first = grid.querySelector(".thumb");
  if (first?.clientWidth) {
    grid.style.setProperty("--thumb", String(first.clientWidth / 1080));
  }
};

const start = () => {
  const asked = Number.parseInt(location.hash.slice(1), 10);
  show("story");
  pause(false);
  go(Number.isFinite(asked) ? asked - 1 : 0);
};

const build = (data) => {
  document.title = `AI Recap ${data.recap.year}`;
  views.gallery.querySelector("h1").textContent = `AI Recap ${data.recap.year}`;
  data.cards.forEach((card, index) => {
    const number = String(index + 1).padStart(2, "0");
    const segment = document.createElement("button");
    segment.type = "button";
    segment.className = "segment";
    segment.setAttribute("aria-label", `Card ${index + 1}: ${card.label}`);
    segment.append(document.createElement("i"));
    segment.firstElementChild.append(document.createElement("b"));
    segment.addEventListener("click", () => go(index));
    segment.firstElementChild.firstElementChild.addEventListener("animationend", () => {
      if (state.index === index && state.view === "story") {
        next();
      }
    });
    segmentRow.append(segment);
    state.segments.push(segment);

    const slide = document.createElement("div");
    slide.className = "slide";
    slide.setAttribute("role", "group");
    slide.setAttribute("aria-roledescription", "card");
    slide.setAttribute(
      "aria-label",
      `${index + 1} of ${data.cards.length}: ${card.label}`,
    );
    slide.innerHTML = card.html;
    split(slide.querySelector(".story"));
    deck.append(slide);
    state.slides.push(slide);

    const item = document.createElement("li");
    item.className = "tile-card";
    item.style.setProperty("--i", String(index));
    const thumb = document.createElement("button");
    thumb.type = "button";
    thumb.className = "thumb";
    thumb.setAttribute("aria-label", `Play from card ${index + 1}: ${card.label}`);
    thumb.innerHTML = card.html;
    thumb.addEventListener("click", () => {
      show("story");
      pause(false);
      go(index);
    });
    const meta = document.createElement("p");
    meta.className = "meta";
    const name = document.createElement("span");
    const digits = document.createElement("b");
    digits.textContent = number;
    name.append(digits, card.label);
    const save = document.createElement("a");
    save.className = "save";
    save.dataset.slug = card.slug;
    save.download = `${card.slug}.png`;
    save.setAttribute("aria-label", `Save card ${index + 1} as a PNG file`);
    meta.append(name, save);
    item.append(thumb, meta);
    grid.append(item);
    state.saves.push(save);
  });
  saves();
};

window.__airecapData = (data) => {
  if (state.data) {
    return;
  }
  clearTimeout(state.waiting);
  state.data = data;
  build(data);
  const wait = Math.max(0, SPLASH - (performance.now() - state.opened));
  setTimeout(start, wait);
};

views.story.addEventListener("click", (event) => {
  const action = event.target.closest("[data-action]")?.dataset.action;
  if (action === "previous") {
    previous();
  } else if (action === "next") {
    next();
  } else if (action === "pause") {
    pause(!state.paused);
  } else if (action === "grid") {
    show("gallery");
  }
});

views.gallery.querySelector('[data-action="replay"]').addEventListener("click", () => {
  show("story");
  pause(false);
  go(0);
});

stagefield.addEventListener("pointerdown", (event) => {
  if (event.button !== 0) {
    return;
  }
  state.press = { x: event.clientX, wasPaused: state.paused };
  state.held = false;
  state.holdTimer = setTimeout(() => {
    state.held = true;
    pause(true);
  }, HOLD);
});

stagefield.addEventListener("pointerup", (event) => {
  clearTimeout(state.holdTimer);
  if (!state.press) {
    return;
  }
  const { wasPaused } = state.press;
  state.press = null;
  if (state.held) {
    pause(wasPaused);
    return;
  }
  const box = stagefield.getBoundingClientRect();
  if (event.clientX < box.left + box.width / 2) {
    previous();
  } else {
    next();
  }
});

stagefield.addEventListener("pointercancel", () => {
  clearTimeout(state.holdTimer);
  if (state.press && state.held) {
    pause(state.press.wasPaused);
  }
  state.press = null;
});

document.addEventListener("keydown", (event) => {
  if (event.metaKey || event.ctrlKey || event.altKey) {
    return;
  }
  const onControl = event.target.closest?.("button, a");
  if (state.view === "story") {
    if (event.key === "ArrowRight") {
      next();
    } else if (event.key === "ArrowLeft") {
      previous();
    } else if (event.key === " " && !onControl) {
      event.preventDefault();
      pause(!state.paused);
    } else if (event.key === "g" || event.key === "G") {
      show("gallery");
    }
  } else if (state.view === "gallery" && event.key === "Escape") {
    show("story");
    go(state.index);
  }
});

new ResizeObserver(fit).observe(stagefield);
new ResizeObserver(thumbs).observe(grid);
still.addEventListener("change", () => {
  if (state.view === "story") {
    go(state.index);
  }
});

state.poll = setInterval(() => load("progress.js"), POLL);
load("progress.js");
setTimeout(() => {
  if (!state.heard) {
    fail(
      "The page found no progress file next to it.",
      "Run python3 -m airecap, then open the index.html that it writes.",
    );
  }
}, PATIENCE);
