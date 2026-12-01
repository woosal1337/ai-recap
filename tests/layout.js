const failures = [];
const pen = document.createElement("canvas").getContext("2d");
const tolerance = 0.5;
const clearance = 24;

const describe = (element) => {
  const kind = element.getAttribute("class")?.split(" ")[0];
  const words = element.textContent.trim().slice(0, 24);
  return `${element.tagName.toLowerCase()}${kind ? `.${kind}` : ""}${words ? ` "${words}"` : ""}`;
};

const ownText = (element) =>
  [...element.childNodes].some(
    (node) => node.nodeType === Node.TEXT_NODE && node.textContent.trim(),
  );

const outside = (rect, box) =>
  rect.left < box.left - tolerance ||
  rect.right > box.right + tolerance ||
  rect.top < box.top - tolerance ||
  rect.bottom > box.bottom + tolerance;

const capMiddle = (tile) => {
  const probe = document.createElement("span");
  probe.style.cssText =
    "display:inline-block;width:0;height:0;vertical-align:baseline";
  tile.after(probe);
  const baseline = probe.getBoundingClientRect().bottom;
  probe.remove();
  const style = getComputedStyle(tile.parentElement);
  pen.font = `${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;
  return baseline - pen.measureText("H").actualBoundingBoxAscent / 2;
};

const opaqueTop = (element, rect) => {
  const art = element.closest(".art");
  if (!art) {
    return rect.top;
  }
  const fade = Number.parseFloat(getComputedStyle(art).getPropertyValue("--fade")) || 0;
  return Math.max(rect.top, art.getBoundingClientRect().top + fade / 2);
};

for (const card of document.querySelectorAll(".card")) {
  const slug = card.className.split("card-")[1];
  const box = card.getBoundingClientRect();
  const report = (element, problem) =>
    failures.push(`${slug}: ${describe(element)} ${problem}`);

  for (const element of card.querySelectorAll("*")) {
    const rect = element.getBoundingClientRect();
    if (!rect.width && !rect.height) {
      continue;
    }
    if (outside(rect, box)) {
      report(element, "reaches outside the card");
    }
    if (ownText(element)) {
      const scale =
        element instanceof SVGElement ? element.getScreenCTM().a : 1;
      const size = Number.parseFloat(getComputedStyle(element).fontSize) * scale;
      if (size < 32 - tolerance) {
        report(element, `has ${size.toFixed(1)} px text`);
      }
    }
  }

  for (const tile of card.querySelectorAll(".story .ico")) {
    const rect = tile.getBoundingClientRect();
    const offset = (rect.top + rect.bottom) / 2 - capMiddle(tile);
    if (Math.abs(offset) > 2) {
      report(tile, `sits ${offset.toFixed(1)} px from the middle of the capitals`);
    }
  }

  const copy = card.querySelector(".copy").getBoundingClientRect();
  for (const element of card.querySelectorAll(
    ".visual svg *:not(g), .visual .word, .visual .tile, .visual .rank",
  )) {
    const rect = element.getBoundingClientRect();
    const overlaps =
      rect.width > 0 &&
      opaqueTop(element, rect) < copy.bottom + clearance &&
      rect.bottom > copy.top &&
      rect.left < copy.right &&
      rect.right > copy.left;
    if (overlaps) {
      report(element, "comes within 24 px of the text");
    }
  }
}

const result = document.createElement("pre");
result.id = "layout";
result.textContent = JSON.stringify(failures);
document.body.append(result);
