const $ = (id) => document.getElementById(id);
const config = await (await fetch("/studio/config")).json();
const sliders = [
  ["scaleX", "Width", 0.7, 1.3, 0.01, 1],
  ["scaleY", "Height", 0.7, 1.3, 0.01, 1],
  ["shear", "Slant", -0.25, 0.25, 0.01, 0],
  ["stroke", "Stroke", -16, 16, 1, 0],
  ["dx", "Horizontal", -100, 100, 1, 0],
  ["dy", "Vertical", -100, 100, 1, 0],
];
let revision,
  stem,
  token,
  seq = 0,
  timer;
const status = (s) => ($("status").textContent = s);
const name = () => {
  const value = $("glyph").value;
  if (/^U\+[0-9a-f]{1,6}$/i.test(value))
    return config.cmap[parseInt(value.slice(2), 16)];
  return Array.from(value).length === 1
    ? config.cmap[value.codePointAt(0)]
    : value;
};
const face = (family) =>
  "SebMono" +
  family +
  ($("edition").value === "Code" ? "Code" : "") +
  "-" +
  $("style").value;
for (const key of ["family", "style"]) {
  for (const item of config[key === "family" ? "families" : "styles"])
    $(key).add(new Option(item, item));
}
async function request(action, payload = {}) {
  const res = await fetch("/studio/" + action, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ stem, revision, ...payload }),
  });
  const data = await res.json();
  if (!res.ok) throw Error(data.error || "Request failed");
  return data;
}
function invalidate() {
  seq++;
  clearTimeout(timer);
  token = null;
  $("apply").disabled = true;
}
async function preview() {
  invalidate();
  const id = seq;
  if (!revision) return;
  const controls = Object.fromEntries(
    sliders.map(([k]) => [k, Number($(k).value)]),
  );
  status("Checking outlines…");
  try {
    const data = await request("preview", {
      name: name(),
      scope: $("scope").value,
      controls,
      sample: $("sample").value,
      feature: $("feature").value,
    });
    if (seq !== id) return;
    $("proofs").replaceChildren();
    $("lines").replaceChildren();
    for (const item of data.proofs) {
      const div = document.createElement("div");
      const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
      svg.setAttribute("viewBox", "-120 -920 " + (item.width + 240) + " 1140");
      for (const [path, color] of [
        [item.before, "#a2b3ad"],
        [item.after, "#00694f"],
      ]) {
        const p = document.createElementNS(svg.namespaceURI, "path");
        p.setAttribute("d", path);
        p.setAttribute("fill", color);
        p.setAttribute("transform", "scale(1 -1)");
        svg.append(p);
      }
      const [left, right, density] = item.metrics;
      const guides = document.createElementNS(svg.namespaceURI, "path");
      guides.setAttribute(
        "d",
        "M0 -900V200M" + item.width + " -900V200M-100 0H" + (item.width + 100),
      );
      guides.setAttribute("stroke", "#63877d");
      guides.setAttribute("stroke-width", "7");
      svg.append(guides);
      const label = document.createElement("strong");
      label.textContent = item.family;
      div.append(
        label,
        svg,
        "Left " + left + " · Right " + right + " · Ink " + density + "%",
      );
      if (item.conflicts.length) {
        div.className = "conflict";
        div.append(item.conflicts.join(" · "));
      }
      if (item.text)
        for (const state of ["before", "after"]) {
          const line = document.createElement("div");
          const caption = document.createElement("span");
          caption.textContent = item.family + " / " + state;
          const drawing = document.createElementNS(svg.namespaceURI, "svg");
          drawing.setAttribute(
            "viewBox",
            "-60 -1000 " + (item.text.width + 120) + " 1350",
          );
          drawing.style.width = (item.text.width + 120) / 1000 + "em";
          drawing.style.height = "1.35em";
          drawing.setAttribute("aria-label", $("sample").value);
          const path = document.createElementNS(svg.namespaceURI, "path");
          path.setAttribute("fill", "currentColor");
          path.setAttribute("transform", "scale(1 -1)");
          path.setAttribute("d", item.text[state]);
          drawing.append(path);
          line.append(caption, drawing);
          $("lines").append(line);
        }
      else if ($("sample").value) {
        const line = document.createElement("div");
        line.textContent = item.family + " · Build this face to preview text";
        $("lines").append(line);
      }
      $("proofs").append(div);
    }
    $("undo").disabled = !data.history;
    $("undo").textContent = "Undo last saved change (" + data.history + ")";
    token = data.token;
    $("apply").disabled = !token;
    status(
      data.conflicts.length
        ? data.conflicts.length + " conflicts. " + data.conflicts[0]
        : token
          ? data.count +
            (data.count === 1 ? " face" : " faces") +
            " will change. Cell widths stay fixed."
          : "Move points in Fontra, then preview your draft.",
    );
  } catch (e) {
    if (id === seq) status(e.message);
  }
}
function refresh() {
  invalidate();
  timer = setTimeout(preview, 160);
}
function reset() {
  for (const [key, , , , , initial] of sliders) {
    $(key).value = initial;
    $(key + "Value").value = initial;
  }
}
for (const [key, label, min, max, step, value] of sliders) {
  const caption = document.createElement("label");
  caption.htmlFor = key;
  const result = document.createElement("output");
  result.id = key + "Value";
  result.value = value;
  caption.append(label, result);
  const input = Object.assign(document.createElement("input"), {
    type: "range",
    id: key,
    min,
    max,
    step,
    value,
  });
  input.oninput = () => {
    result.value = input.value;
    refresh();
  };
  $("sliders").append(caption, input);
}
function show() {
  const editor = $("editor").contentWindow.editorController;
  $("name").textContent = name() || "Unknown character";
  if (!name()) {
    status("Enter a character or production glyph name.");
    return;
  }
  if (editor && name()) {
    editor.sceneSettings.text = "/" + name();
    setTimeout(() => {
      editor.sceneSettings.selectedGlyph = {
        lineIndex: 0,
        glyphIndex: 0,
        isEditing: true,
      };
    }, 200);
  }
  preview();
}
function renderLines() {
  $("px").value = $("size").value;
  $("lines").style.fontSize = $("size").value + "px";
}
function samples() {
  $("lines").replaceChildren();
  renderLines();
}
async function open() {
  invalidate();
  reset();
  revision = null;
  stem = face($("family").value);
  for (const key of ["family", "style", "edition"]) $(key).disabled = true;
  $("open").disabled = true;
  $("undo").disabled = true;
  $("proofs").replaceChildren();
  $("editor").src = "about:blank";
  status("Preparing editable UFO…");
  samples();
  try {
    const data = await request("open");
    revision = data.revision;
    $("editor").src =
      "/editor.html?project=" + encodeURIComponent(data.project);
    for (let i = 0; i < 1800; i++) {
      if ($("editor").contentWindow.editorController) {
        show();
        return;
      }
      await new Promise((resolve) => setTimeout(resolve, 100));
    }
    status("Fontra did not start. Reopen this face.");
  } catch (e) {
    status(e.message);
  } finally {
    $("open").disabled = false;
    for (const key of ["family", "style", "edition"]) $(key).disabled = false;
  }
}
for (const id of ["family", "style", "edition"])
  $(id).onchange = () => {
    invalidate();
    revision = null;
    $("undo").disabled = true;
    status("Open the selected face to edit it.");
  };
$("open").onclick = open;
$("select").onsubmit = (e) => {
  e.preventDefault();
  reset();
  show();
};
$("glyph").oninput = invalidate;
$("scope").onchange = refresh;
$("reset").onclick = () => {
  reset();
  preview();
};
$("preview").onclick = preview;
$("size").oninput = renderLines;
$("sample").oninput = $("feature").onchange = refresh;
const search = Object.entries(config.cmap).map(([cp, g]) => [
  g,
  "U+" +
    Number(cp).toString(16).padStart(4, "0").toUpperCase() +
    " " +
    String.fromCodePoint(cp) +
    " " +
    config.unicode[cp],
]);
for (const g of config.alternates) search.push([g, "Alternate"]);
$("glyph").oninput = () => {
  invalidate();
  const query = $("glyph").value.toLowerCase();
  const found = search
    .filter(([g, s]) => (g + " " + s).toLowerCase().includes(query))
    .slice(0, 30);
  $("suggestions").replaceChildren(...found.map(([g, s]) => new Option(s, g)));
};
for (const [tag, text] of Object.entries({
  zero: "Zero",
  frac: "Fraction",
  onum: "Old-style",
  lnum: "Lining",
}))
  $("feature").add(new Option(text, tag));
for (const [group, items] of Object.entries(config.features))
  for (const [tag, labels] of Object.entries(items))
    $("feature").add(
      new Option(tag + " · " + labels[group === "variants" ? 1 : 0], tag),
    );

const storage = "sebmono.experiments.v1";
function experiments() {
  try {
    return new Map(JSON.parse(localStorage.getItem(storage) || "[]"));
  } catch {
    return new Map();
  }
}
function menu() {
  $("experiments").length = 1;
  for (const key of experiments().keys())
    $("experiments").add(new Option(key, key));
}
menu();
$("remember").onclick = () => {
  if (!revision || !name()) return status("Open a face and select a glyph.");
  const key = prompt("Name this slider experiment")?.trim();
  if (!key) return;
  const all = experiments();
  if (all.has(key) && !confirm("Replace this experiment?")) return;
  const values = Object.fromEntries(
    ["glyph", "scope", "sample", "feature", ...sliders.map(([k]) => k)].map(
      (k) => [k, $(k).value],
    ),
  );
  all.set(key, { stem, revision, values });
  try {
    localStorage.setItem(storage, JSON.stringify([...all]));
    menu();
  } catch {
    status("Browser storage unavailable.");
  }
};
$("experiments").onchange = () => {
  const item = experiments().get($("experiments").value);
  if (!item) return;
  if (item.stem !== stem || item.revision !== revision)
    return status("Open " + item.stem + " with the matching design revision.");
  for (const k of [
    "glyph",
    "scope",
    "sample",
    "feature",
    ...sliders.map(([k]) => k),
  ])
    $(k).value = item.values[k];
  for (const [key] of sliders) $(key + "Value").value = $(key).value;
  show();
};
$("theme").onclick = () => {
  $("theme").textContent = $("lines").classList.toggle("light")
    ? "Dark sample"
    : "Light sample";
};
for (const action of ["apply", "undo"])
  $(action).onclick = async () => {
    if (
      action === "undo" &&
      !confirm("Undo the last saved change across all affected faces?")
    )
      return;
    const data = {
      token,
      name: name(),
      scope: $("scope").value,
      controls: Object.fromEntries(
        sliders.map(([k]) => [k, Number($(k).value)]),
      ),
    };
    invalidate();
    try {
      await request(action, data);
      await open();
    } catch (e) {
      status(e.message);
    }
  };
open();
