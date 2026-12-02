const POLL = 300;
const SPLASH = 1500;
const PATIENCE = 5000;
const HOLD = 220;
const COUNT = 1100;
const TURN = 2600;
const SETTLE = 750;
const LONG = 150;
const TAIL = 16;
const FILM = { card: 4000, fade: 420, tail: 1200 };
const FILMING = location.hash === "#film";
const film = new Map();
const EASE = "cubic-bezier(0.23, 1, 0.32, 1)";
const NUMBER = /^([$+−]?)(\d[\d,]*)(\.\d+)?([KMBT%]?)$/;

const root = document.documentElement;
const app = document.querySelector(".app");
const player = document.querySelector(".player");
const gallery = document.querySelector(".gallery");
const sections = { loading: player, story: player, failure: player, gallery };
const deck = document.querySelector(".deck");
const segmentRow = document.querySelector(".segments");
const controls = document.querySelector(".controls");
const stagefield = document.querySelector(".stagefield");
const caption = document.querySelector(".caption");
const status = document.querySelector(".status");
const grid = document.querySelector(".grid");
const notice = document.querySelector(".notice");
const clip = document.querySelector('[data-action="video"]');
const tones = [...document.querySelectorAll(".backdrop i")];
const glyphs = [...document.querySelector(".glyphs").content.children];
const opening = document.querySelector(".opening");
const stopped = document.querySelector(".stopped");
const ring = {
  card: opening.firstElementChild,
  ticks: [...opening.querySelectorAll(".art line")],
  months: [...opening.querySelectorAll(".art text")].slice(0, 12),
  sentence: opening.querySelector(".story"),
  worlds: JSON.parse(opening.dataset.worlds),
};
ring.rays = ring.ticks.map((tick) => {
  const [x, y, x2, y2] = ["x1", "y1", "x2", "y2"].map((name) =>
    Number(tick.getAttribute(name)),
  );
  const size = Math.hypot(x2 - x, y2 - y);
  return { x, y, dx: (x2 - x) / size, dy: (y2 - y) / size, size };
});
const still = matchMedia("(prefers-reduced-motion: reduce)");

const state = {
  view: "loading",
  progress: null,
  data: null,
  asked: false,
  heard: false,
  clip: "",
  fetching: false,
  worked: false,
  ready: false,
  handover: false,
  opened: performance.now(),
  clock: performance.now(),
  turned: performance.now(),
  world: 0,
  shown: 0,
  target: 0,
  lit: 0,
  leave: 0,
  frame: 0,
  phrase: "",
  index: 0,
  paused: false,
  held: false,
  tone: 0,
  poll: 0,
  waiting: 0,
  holdTimer: 0,
  press: null,
  counters: [],
  ticker: 0,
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
  const leaving = sections[state.view];
  const entering = sections[name];
  if (leaving !== entering) {
    leaving.classList.add("leaving");
    setTimeout(
      () => {
        leaving.hidden = true;
        leaving.classList.remove("leaving");
      },
      still.matches ? 0 : 360,
    );
    entering.hidden = false;
  }
  app.dataset.view = name;
  state.view = name;
  if (name === "story") {
    fit();
  }
  if (name === "gallery") {
    thumbs();
    gallery.scrollTop = 0;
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

const paint = (tone, glow) => {
  state.tone = 1 - state.tone;
  const layer = tones[state.tone];
  layer.style.setProperty("--tone", tone);
  layer.style.setProperty("--glow", glow);
  layer.classList.add("on");
  tones[1 - state.tone].classList.remove("on");
};

const fail = (message, fix) => {
  cancelAnimationFrame(state.frame);
  write(stopped.querySelector(".message"), message);
  write(stopped.querySelector(".note"), fix);
  const world = getComputedStyle(stopped.firstElementChild);
  paint(world.getPropertyValue("--bg"), world.getPropertyValue("--accent"));
  stopped.hidden = false;
  void stopped.offsetWidth;
  stopped.classList.add("on");
  opening.classList.remove("on");
  show("failure");
};

const turn = (index, now) => {
  const [background, accent, tint] = ring.worlds[index];
  ring.card.style.setProperty("--bg", background);
  ring.card.style.setProperty("--accent", accent);
  ring.card.style.setProperty("--tint", tint);
  paint(background, accent);
  state.world = index;
  state.turned = now;
};

const phrase = (progress) => {
  const plain = (key, before) => ({ key, before, glyph: 0, value: "", after: "" });
  if (progress.stage === "read") {
    const replies = `${progress.replies.toLocaleString("en-US")} replies`;
    return progress.replies
      ? {
          key: "read",
          before: "Reading your logs. ",
          glyph: 0,
          value: replies,
          after: " so far.",
        }
      : plain("look", "Reading your logs.");
  }
  if (progress.stage === "git") {
    const commits = `${progress.commits.toLocaleString("en-US")} commits`;
    return progress.commits
      ? {
          key: "git",
          before: "Counting your commits. ",
          glyph: 1,
          value: commits,
          after: " so far.",
        }
      : plain("seek", "Counting your commits.");
  }
  return state.worked
    ? { key: "draw", before: "Drawing ", glyph: 2, value: "your cards", after: "." }
    : { key: "open", before: "Opening ", glyph: 2, value: "your recap", after: "." };
};

const say = (progress) => {
  const words = phrase(progress);
  if (words.key === state.phrase) {
    const value = ring.sentence.querySelector("b");
    if (value) {
      value.textContent = words.value;
    }
    return;
  }
  state.phrase = words.key;
  const parts = [words.before];
  if (words.value) {
    const hold = document.createElement("span");
    hold.className = "val";
    const value = document.createElement("b");
    value.textContent = words.value;
    hold.append(glyphs[words.glyph].cloneNode(true), value);
    parts.push(hold, words.after);
  }
  ring.sentence.replaceChildren(...parts);
  status.textContent = `${words.before}${words.value}`.trim();
  if (!still.matches) {
    ring.sentence.animate(
      [
        { opacity: 0, transform: "translateY(0.18em)" },
        { opacity: 1, transform: "none" },
      ],
      { duration: 560, easing: EASE },
    );
  }
};

const reach = (index, grown) => {
  const ray = ring.rays[index];
  const length = ray.size + (LONG - ray.size) * grown;
  ring.ticks[index].setAttribute("x2", (ray.x + ray.dx * length).toFixed(1));
  ring.ticks[index].setAttribute("y2", (ray.y + ray.dy * length).toFixed(1));
};

const sweep = (now) => {
  const elapsed = Math.min(now - state.clock, 64);
  state.clock = now;
  const gap = state.target - state.shown;
  const pull = 1 - Math.exp(-elapsed / (state.ready ? 160 : 300));
  state.shown = gap < 0.0005 ? state.target : state.shown + gap * pull;
  const lit = Math.round(state.shown * ring.ticks.length);
  if (lit > state.lit) {
    ring.ticks[state.lit - 1]?.classList.remove("head");
    for (let index = state.lit; index < lit; index += 1) {
      ring.ticks[index].classList.add("lit");
    }
    for (let index = Math.max(state.lit - TAIL, 0); index < lit; index += 1) {
      reach(index, Math.min((lit - index) / TAIL, 1));
    }
    ring.ticks[lit - 1].classList.add("head");
    const month = Math.min(Math.floor(state.shown * 12), 11);
    ring.months.forEach((letter, place) => {
      letter.classList.toggle("now", place === month);
    });
    opening.setAttribute("aria-valuenow", String(Math.round(state.shown * 100)));
    state.lit = lit;
  }
  if (state.ready) {
    if (state.shown >= 0.999 && now >= state.leave) {
      start();
      return;
    }
  } else if (!still.matches && now - state.turned > TURN) {
    const last = ring.worlds.length - 2;
    const next = Math.min(Math.floor(state.shown * (last + 1)), last);
    if (next !== state.world) {
      turn(next, now);
    }
  }
  state.frame = requestAnimationFrame(sweep);
};

const finish = () => {
  const now = performance.now();
  const home = ring.worlds.length - 1;
  state.leave = now + (state.world === home ? 320 : SETTLE);
  if (state.world !== home) {
    opening.classList.add("settling");
    turn(home, now);
  }
  const place = (art) => {
    const frame = art.closest(".card").getBoundingClientRect();
    return ((art.getBoundingClientRect().top - frame.top) * 1080) / frame.width;
  };
  const mine = opening.querySelector(".art");
  const cover = state.slides[0]?.querySelector(".card-cover .art");
  if (cover) {
    mine.style.transform = `translateY(${(place(cover) - place(mine)).toFixed(1)}px)`;
  }
  state.target = 1;
  state.ready = true;
};

const saves = () => {
  const progress = state.progress;
  if (!progress || !state.data) {
    return;
  }
  const ready = progress.cards === state.data.cards.length;
  const over = progress.stage === "done" || progress.stage === "error";
  for (const link of state.saves) {
    link.hidden = over && !ready;
    link.setAttribute("aria-disabled", String(!ready));
    link.title = ready ? "Open the PNG" : "The PNG is not ready yet";
    if (ready) {
      link.href = `cards/${link.dataset.slug}.png`;
    }
  }
  const filmed = progress.video === "ready";
  const share = Math.min(Math.max((progress.fraction - 0.9) / 0.08, 0), 1);
  clip.hidden = !filmed && progress.video !== "making";
  clip.setAttribute("aria-disabled", String(!filmed));
  clip.lastElementChild.textContent = filmed
    ? "Save video"
    : `Making the video ${Math.round(share * 100)}%`;
  const words = [progress.message, progress.fix].filter(Boolean).join(" ");
  notice.hidden = !words;
  write(notice, words);
};

window.__airecapProgress = (progress) => {
  state.heard = true;
  state.progress = progress;
  if (progress.stage === "read" || progress.stage === "git") {
    state.worked = true;
  }
  if (progress.stage !== "error" && !state.ready) {
    state.target = Math.max(state.target, Math.min(progress.fraction, 0.985));
    say(progress);
  }
  if (["story", "png", "video", "done"].includes(progress.stage) && !state.asked) {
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

const gauge = (target, delay) => {
  const final = target.textContent;
  const found = final.match(NUMBER);
  if (!found) {
    return null;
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
  return (time) => {
    const part = Math.min(Math.max((time - delay) / COUNT, 0), 1);
    if (part >= 1) {
      target.textContent = final;
      return true;
    }
    const shown = format.format(goal * ease(part));
    ghost.textContent = digits.slice(0, Math.max(digits.length - shown.length, 0));
    target.replaceChildren(sign, ghost, shown + unit);
    return false;
  };
};

const gauges = (card) => {
  const found = [];
  for (const value of card.querySelectorAll(".story b")) {
    const word = value.querySelector(".w");
    const line = Number(word?.style.getPropertyValue("--line") || 0);
    if (word && !/^\d+ [A-Z]/.test(value.textContent)) {
      found.push(gauge(word, 260 + line * 90));
    }
  }
  const after = Number.parseFloat(card.style.getPropertyValue("--after")) || 600;
  for (const value of card.querySelectorAll(".chip b, .diff b, .tile strong")) {
    found.push(gauge(value, after));
  }
  return found.filter(Boolean);
};

const settle = () => {
  cancelAnimationFrame(state.ticker);
  for (const show of state.counters) {
    show(Number.POSITIVE_INFINITY);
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
  card.classList.toggle("handed", state.handover);
  state.handover = false;
  void card.offsetWidth;
  card.classList.add("play");
  state.counters = gauges(card);
  const began = performance.now();
  const step = (now) => {
    const busy = state.counters.map((show) => show(now - began)).includes(false);
    if (busy) {
      state.ticker = requestAnimationFrame(step);
    }
  };
  step(began);
};

const pose = (card, time) => {
  if (!film.has(card)) {
    lines(card);
    card.classList.add("play");
    film.set(card, gauges(card));
  }
  for (const animation of card.getAnimations({ subtree: true })) {
    animation.pause();
    animation.currentTime = time;
  }
  for (const show of film.get(card)) {
    show(time);
  }
};

const frame = (time) => {
  const index = Math.min(Math.floor(time / FILM.card), state.slides.length - 1);
  const local = time - index * FILM.card;
  state.slides.forEach((slide, place) => {
    const under = place === index - 1 && local < FILM.fade;
    if (place !== index && !under) {
      slide.style.opacity = "0";
      return;
    }
    const entering = place === index && index > 0;
    slide.style.opacity = entering ? String(ease(Math.min(local / FILM.fade, 1))) : "1";
    pose(slide.firstElementChild, under ? FILM.card + local : local);
  });
};

const screen = () => {
  state.view = "film";
  app.dataset.view = "film";
  opening.remove();
  stopped.remove();
  root.style.setProperty("--scale", "1");
  window.__airecapFilm = {
    length: state.slides.length * FILM.card + FILM.tail,
    frame,
  };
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
    slide.classList.toggle("steady", on && state.handover);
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
  paint(card.background, card.accent);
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
  player.classList.toggle("paused", paused);
  const button = player.querySelector('[data-action="pause"]');
  button.setAttribute("aria-label", paused ? "Play" : "Pause");
  button.setAttribute("aria-pressed", String(paused));
};

const fit = () => {
  if (FILMING) {
    return;
  }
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
  cancelAnimationFrame(state.frame);
  const asked = Number.parseInt(location.hash.slice(1), 10);
  segmentRow.inert = false;
  controls.inert = false;
  state.handover = true;
  show("story");
  pause(false);
  go(Number.isFinite(asked) ? asked - 1 : 0);
  opening.classList.remove("on");
  setTimeout(() => opening.remove(), 900);
};

const build = (data) => {
  document.title = `AI Recap ${data.recap.year}`;
  clip.prepend(glyphs[3].cloneNode(true).firstElementChild);
  gallery.querySelector(".year").textContent = data.recap.year;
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
    save.append(glyphs[4].cloneNode(true).firstElementChild);
    save.dataset.slug = card.slug;
    save.download = `${card.slug}.png`;
    save.setAttribute("aria-label", `Open card ${index + 1} as a PNG file`);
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
  if (FILMING) {
    screen();
    return;
  }
  const wait = Math.max(0, SPLASH - (performance.now() - state.opened));
  setTimeout(still.matches ? start : finish, wait);
};

player.addEventListener("click", (event) => {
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

const hand = () => {
  const link = document.createElement("a");
  link.href = state.clip;
  link.download = `ai-recap-${state.data.recap.year}.mp4`;
  link.click();
};

window.__airecapVideo = (encoded) => {
  const bytes = Uint8Array.fromBase64
    ? Uint8Array.fromBase64(encoded)
    : Uint8Array.from(atob(encoded), (character) => character.charCodeAt(0));
  state.clip = URL.createObjectURL(new Blob([bytes], { type: "video/mp4" }));
  hand();
};

clip.addEventListener("click", () => {
  if (state.clip) {
    hand();
    return;
  }
  if (state.fetching) {
    return;
  }
  state.fetching = true;
  load("recap-video.js");
  setTimeout(() => {
    state.fetching = false;
    if (!state.clip) {
      notice.hidden = false;
      write(
        notice,
        "The page could not read recap-video.js. The video is the file recap.mp4 in this folder.",
      );
    }
  }, PATIENCE);
});

gallery.querySelector('[data-action="replay"]').addEventListener("click", () => {
  show("story");
  pause(false);
  go(0);
});

stagefield.addEventListener("pointerdown", (event) => {
  if (event.button !== 0 || state.view !== "story") {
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

if (FILMING) {
  load("recap-data.js");
} else {
  paint(ring.worlds[0][0], ring.worlds[0][1]);
  state.poll = setInterval(() => load("progress.js"), POLL);
  load("progress.js");
  state.frame = requestAnimationFrame(sweep);
  setTimeout(() => {
    if (!state.heard) {
      fail(
        "The page found no progress file next to it.",
        "Run python3 -m airecap, then open the index.html that it writes.",
      );
    }
  }, PATIENCE);
}
