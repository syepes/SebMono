const $ = (id) => document.getElementById(id);
const config = await (await fetch("/studio/config")).json();
const sliders = [
  ["scaleX", "Width", 0.7, 1.3, 0.01, 1],
  ["scaleY", "Height", 0.7, 1.3, 0.01, 1],
  ["shear", "Slant", -0.25, 0.25, 0.01, 0],
  ["dx", "Horizontal", -100, 100, 1, 0],
  ["dy", "Vertical", -100, 100, 1, 0],
];
let revision,
  stem,
  token,
  seq = 0,
  timer,
  fontId = 0;
const fonts = new Map();
const status = (s) => ($("status").textContent = s);
const name = () => {
  const value = $("glyph").value;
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
    });
    if (seq !== id) return;
    $("proofs").replaceChildren();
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
      div.append(svg, item.family);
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
  for (const line of $("lines").children)
    if (!line.dataset.missing) line.lastChild.textContent = $("sample").value;
}
function samples() {
  $("lines").replaceChildren();
  renderLines();
  for (const family of config.families) {
    const line = document.createElement("div");
    const label = document.createElement("span");
    label.textContent = family;
    line.append(label, document.createTextNode($("sample").value));
    $("lines").append(line);
    const key = face(family);
    if (!config.built.includes(key)) {
      line.textContent = "";
      line.append(label, "Build this face to load a sample");
      line.dataset.missing = "1";
      continue;
    }
    if (!fonts.has(key))
      fonts.set(
        key,
        new FontFace("Proof" + ++fontId, "url(/studio/proof/" + key + ")"),
      );
    const font = fonts.get(key);
    font
      .load()
      .then((f) => {
        document.fonts.add(f);
        line.style.fontFamily = f.family;
      })
      .catch(() => {
        line.lastChild.textContent = "Build this face to load a sample";
      });
  }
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
$("size").oninput = $("sample").oninput = renderLines;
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
