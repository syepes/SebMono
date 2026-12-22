const samples = {
  Elixir: [
    "def active_ids(events, limit \\\\ 100) do",
    "  events |> Enum.filter(&(&1.active && &1.id != nil)) |> Enum.take(limit) |> Enum.map(& &1.id)",
    "end",
    "# 0OQ  1Il|  rn/m  5S  8B  []{}()  ~/src/logs/worker_01.ex",
  ],
  Operators: [
    "->   <-   =>   <=   >=   ==   !=   ===   !==   /=",
    "|>   <|   <=>  <->  <>   &&   ||   ++    --    ::",
    'if (age >= 18 && status !== "pending") return ids.map(x => x + 1)',
    'result = events |> Enum.map(& &1.name) |> Enum.join(", ")',
  ],
  Terminal: [
    "$ kubectl get pods -n production -o wide",
    "NAME                    READY   STATUS    RESTARTS    IP             NODE",
    "api-frontend-07f1       2/2     Running   0           10.11.0.81     node-07",
    "queue-worker-0110       1/1     Running   1           10.11.0.18     node-11",
  ],
  Logs: [
    "09:41:06.128  INFO   GET /api/v2/health   status=200  latency=12ms   trace=0O1lI7",
    "09:41:07.533  WARN   retry=2  delay=125ms  upstream=cache-01.internal:6379",
    "09:41:08.001  ERROR  ** (ArgumentError) invalid event_id in request",
    "                     (demo 1.0.0) lib/events/parse.ex:108: Events.parse/1",
  ],
  SQL: [
    "SELECT service_id, count(*) AS total, max(duration_ms) AS peak",
    "FROM request_logs",
    "WHERE status >= 500 AND region = 'eu-west-1'",
    "GROUP BY service_id ORDER BY total DESC LIMIT 20;",
  ],
  JSON: [
    "{",
    '  "id": "0O1Il-8B5S", "enabled": true,',
    '  "hosts": ["edge01.local", "edge02.local"], "timeout_ms": 1500',
    "}",
  ],
  YAML: [
    "apiVersion: apps/v1",
    "kind: Deployment",
    "metadata:",
    "  name: queue-worker-01",
    "  labels: { region: eu-west-1, tier: internal }",
  ],
  Prose: [
    "Hello,",
    "",
    "Let’s review observability across services and components. We’ll look at the new dashboard, compare alerts and check how each team receives notifications.",
    "",
    "Meeting notes",
    "• Compare response times across regions.",
    "• Review API errors and retry limits.",
    "• Confirm the next release date.",
  ],
  Readability: [
    "O0Q  1Il|!  8B  5S  2Z  6G  9g  rn m  cl d  vv w  () [] {}  .,:;",
    "ÀÉÎÖÜ  Çàèëñ  français  São Paulo  Ångström  Œuvre  déjà vu  10⁻³",
    "┌──────────────┬──────────────┐",
    "│ qypgj_ÁÉïçñ  │ 01:23:45.678 │",
    "└──────────────┴──────────────┘",
  ],
  "Fixed-width grid": [
    "|iiiiiiiiiiiiiiiiiiii|     |00000000000000000000|",
    "|WWWWWWWWWWWWWWWWWWWW|     |....................|",
    "|####################|     |                    |",
    "|->->->->->->->->->->|     |&&&&&&&&&&&&&&&&&&&&|",
  ],
  "Character variants": [
    "l I 1 a g i @ & * $   0OQ  1Il|!   rn mm mw ii il .. ,,",
    "align[i] = $1 + @args[i] * 0.25;  // 1/2   0123456789",
  ],
  Python: [
    "def latency_ms(samples: list[float]) -> float:",
    "    return sum(samples) / len(samples) if samples else 0.0",
  ],
  Rust: [
    "fn main() -> Result<(), Error> {",
    "    let ids: Vec<_> = items.iter().map(|x| x.id).collect();",
    "    Ok(())",
    "}",
  ],
  TypeScript: [
    'const active = (ids: string[]) => ids.filter(id => id !== "0O1l");',
    "await Promise.all(active(ids).map(fetchItem));",
  ],
  Terraform: [
    'resource "aws_instance" "worker_01" {',
    '  instance_type = "t3.micro"',
    '  tags = { Name = "worker-01" }',
    "}",
  ],
  "Prompt and progress": [
    " seb   main  ~/src  git status    12:48 ",
    "┌─ deploy ───────────────────┐",
    "│ ████████████▍░░░░░░░  62%  │",
    "└────────────────────────────┘  ⠋ ⠙ ⠹ ⠸ ⠼ ⠴ ⠦ ⠧ ⠇ ⠏",
  ],
  "European languages": [
    "Zażółć gęślą jaźń.  Straße  smørrebrød  Français  Dvořák",
    "Ελληνικά  Українська  Български  Íslenska  İstanbul  București",
    "é e\u0301  å a\u030a  ñ n\u0303  ǘ u\u0308\u0301",
  ],
  "Science and arrows": [
    "Σ xᵢ² = ∫ f(x) dx    μ = 10⁻³ ± 0.01 Ω    ∀ x ∈ ℝ",
    "⟵ ⟶ ⟷ ⟸ ⟹ ⟺ ⟻ ⟼ ⟽ ⟾ ⟿   ⤴ ⤵ ⤷   ⩵ ⩶",
  ],
  "Your text": [],
};
const $ = (id) => document.getElementById(id);
for (const name in samples) $("sample").add(new Option(name, name));
$("custom").value = samples.Elixir.join("\n");
function highlight(pre, text) {
  pre.replaceChildren();
  if (!["Elixir", "Operators", "JSON", "SQL"].includes($("sample").value)) {
    pre.textContent = text;
    return;
  }
  const tokens =
    /(#[^\n]*|"[^"\n]*"|'[^'\n]*'|\b(?:def|do|end|if|return|nil|true|SELECT|AS|FROM|WHERE|AND|GROUP BY|ORDER BY|DESC|LIMIT)\b|\b\d+\b|[<>!=&+|:\/\-]{2,})/g;
  for (const [i, part] of text.split(tokens).entries()) {
    if (i % 2 === 0) {
      pre.append(part);
      continue;
    }
    const span = document.createElement("span");
    span.className = part.startsWith("#")
      ? "cm"
      : /^["']/.test(part)
        ? "str"
        : /^\d/.test(part)
          ? "num"
          : /^[a-z]/i.test(part)
            ? "kw"
            : "op";
    span.textContent = part;
    pre.append(span);
  }
}

const widths = __FAMILIES__;
const refs = __REFERENCES__;
const stats = __STATS__;
const glyphs = __GLYPHS__;
const features = __FEATURES__;
const codepoint = (n) => "U+" + n.toString(16).toUpperCase().padStart(4, "0");
const check = (parent, id, text, checked = false) => {
  const label = document.createElement("label");
  const input = document.createElement("input");
  input.id = id;
  input.type = "checkbox";
  input.defaultChecked = checked;
  label.append(input, text);
  $(parent).append(label);
  return input;
};
for (const [id, [c, text]] of Object.entries(features.variants))
  check("tags", id, id + " · " + text);
for (const [id, [text]] of Object.entries(features.sets)) {
  check("tags", id, id + " · " + text);
  $("preset").add(new Option(text, id));
}
for (const [id, text] of Object.entries({
  zero: "Alternate zero",
  onum: "Old-style figures",
  lnum: "Lining figures",
  frac: "Fractions",
}))
  check("tags", id, id + " · " + text);
for (const [id, [text, tokens]] of Object.entries(features.operators)) {
  const input = check("groups", id, id + " · " + text);
  const key = text + " · Code";
  samples[key] = [
    tokens,
    ...Object.values(features.operators)
      .map((pair) => pair[1])
      .filter((x) => x !== tokens),
  ];
  $("sample").add(new Option(key, key));
  const example = document.createElement("button");
  example.textContent = tokens;
  example.onclick = () => {
    input.checked = true;
    $("liga").checked = false;
    $("edition").value = "Code";
    $("sample").value = key;
    render();
  };
  input.parentNode.after(example);
}
for (const el of document.querySelectorAll("[data-panel]")) {
  el.setAttribute("aria-controls", el.dataset.panel);
  el.setAttribute("aria-expanded", "false");
  el.onclick = () => {
    const active = $(el.dataset.panel).hidden;
    for (const button of document.querySelectorAll("[data-panel]")) {
      const show = active && el === button;
      $(button.dataset.panel).hidden = !show;
      button.setAttribute("aria-expanded", show);
    }
  };
}
for (const button of document.querySelectorAll("[data-sample]"))
  button.onclick = () => {
    $("sample").value = button.dataset.sample;
    render();
  };

const inspector = $("glyph");
const groups = {
  "European letters": "ÅÉÇÎÑÖßæœŁŹřșğøήΩЖї",
  "Combining marks":
    "\u0300\u0301\u0302\u0303\u0304\u0306\u0307\u0308\u030a\u030b\u030c\u0327\u0328",
  Mathematics: "±×÷≠≈≤≥∑∫√∞μΩ∂∆∇∈∉⊆⩵⩶",
  "Technical arrows": "←→↔⇐⇒⇔⟵⟶⟷⟸⟹⟺⟻⟼⟽⟾⟿⤴⤵⤷",
  Terminal: "┌┐└┘│─┤├╭╮╰╯▏▎▍▌▋▊▉█░▒▓⠋⠏",
  Powerline: "",
};
for (const name of Object.keys(groups)) $("range").add(new Option(name));
function characterGrid() {
  if ($("characters").dataset.range === $("range").value) return;
  $("characters").dataset.range = $("range").value;
  $("characters").replaceChildren();
  for (const char of groups[$("range").value]) {
    const button = document.createElement("button");
    button.textContent =
      ($("range").value === "Combining marks" ? "a" : "") + char;
    button.title = codepoint(char.codePointAt(0));
    button.setAttribute("aria-label", button.title);
    button.onclick = () => {
      inspector.value = char;
      inspect();
    };
    $("characters").append(button);
  }
}
const observer = new IntersectionObserver(
  (entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      observer.unobserve(entry.target);
      const row = rows.find((r) => r.box === entry.target);
      row.active = true;
      paint(row);
    }
  },
  { rootMargin: "80px" },
);
const rows = [...widths, ...refs].map((item, i) => {
  const ref = typeof item === "string";
  const name = ref ? item : item.name;
  const pick = check("picks", "font" + i, name, true);
  const box = document.createElement("article");
  box.className = "row";
  box.innerHTML =
    '<div class="meta"><h3></h3><span class="figures"></span></div><div class="scroll"><pre tabindex="0"></pre></div><small></small>';
  $(ref ? "others" : "primary").append(box);
  const pre = box.querySelector("pre");
  const scroll = box.querySelector(".scroll");
  const [advance, xHeight, points] = stats[name];
  if (ref) observer.observe(box);
  else $("family").add(new Option(name, name));
  return {
    item,
    ref,
    name,
    pick,
    box,
    pre,
    scroll,
    advance,
    xHeight,
    active: !ref,
    coverage: ref ? new Set(points) : null,
  };
});
for (const r of rows)
  for (const scroller of [r.scroll, r.pre]) {
    scroller.addEventListener("scroll", () => {
      if (!scroller.matches(":hover,:focus-within")) return;
      for (const other of rows) {
        const target = scroller === r.pre ? other.pre : other.scroll;
        if (target !== scroller) target.scrollLeft = scroller.scrollLeft;
      }
    });
  }
for (const id of ["all", "none"])
  $(id).onclick = () => {
    for (const row of rows) row.pick.checked = id === "all";
    if (id === "all") $("refs").checked = true;
    render();
  };
function settings() {
  const code = $("edition").value === "Code";
  const opts = { calt: code && $("liga").checked };
  for (const input of document.querySelectorAll(
    "#tags input:checked, #groups input:checked",
  )) {
    if (code || !features.operators[input.id]) opts[input.id] = true;
  }
  return opts;
}
function missing(row, cp) {
  return row.ref ? !row.coverage.has(cp) : !(cp in glyphs);
}
function inspect() {
  const text = $("glyph").value;
  const cp = /^U\+[\da-f]{1,6}$/i.test(text)
    ? parseInt(text.slice(2), 16)
    : text.codePointAt(0);
  const valid = cp <= 0x10ffff && !(cp >= 0xd800 && cp <= 0xdfff);
  $("probe").disabled = !valid;
  $("info").textContent = valid
    ? codepoint(cp) +
      " · " +
      (glyphs[cp] || "Absent from SebMono") +
      " · " +
      Object.keys(glyphs).length.toLocaleString("en") +
      " mapped characters per face"
    : "Enter one character or a Unicode value.";
  $("coverage").textContent = valid
    ? rows
        .filter((row) => missing(row, cp))
        .map((r) => r.name)
        .join(", ") || "Available in all fonts."
    : "";
  if (valid && $("coverage").textContent !== "Available in all fonts.")
    $("coverage").prepend("Missing in ");
  $("probe").onclick = () => {
    $("custom").value =
      String.fromCodePoint(cp).repeat(8) + "   " + codepoint(cp);
    $("sample").value = "Your text";
    render();
  };
}
function measure(r) {
  if (!r.pre.clientWidth || !r.active) return;
  const cell = r.pre.getBoundingClientRect().width;
  const span = document.createElement("span");
  span.style.cssText =
    "position:absolute;visibility:hidden;white-space:pre;left:0;top:0;line-height:inherit";
  span.textContent = "0".repeat(100) + "\nx";
  r.pre.append(span);
  const rect = span.getBoundingClientRect();
  span.remove();
  const advance = rect.width / 100;
  const line = rect.height / 2;
  const columns = Math.floor((cell + 0.001) / advance);
  r.pre.style.setProperty("--step", advance + "px");
  r.pre.style.setProperty("--row", line + "px");
  r.pre.style.setProperty("--guide", advance * Number($("guide").value) + "px");
  const device =
    $("dpi").value === "96"
      ? ""
      : " · " +
        ((advance * Number($("dpi").value)) / 96).toFixed(2) +
        " device px";
  r.box.querySelector(".figures").innerHTML =
    "<b>" +
    columns +
    " cols</b> · " +
    advance.toFixed(2) +
    " px/cell · " +
    line.toFixed(1) +
    " px/row" +
    device;
}
async function paint(r) {
  const { box, pre, item, ref, name, xHeight } = r;
  box.hidden = !r.pick.checked || (ref && !$("refs").checked);
  if (box.hidden) return;
  box.querySelector("h3").textContent = ref ? name : item[$("edition").value];
  const content = $("custom").hidden
    ? samples[$("sample").value].join("\n")
    : $("custom").value;
  highlight(pre, content);
  const size =
    Number($("size").value) *
    ($("equal").checked && xHeight ? stats[widths[0].name][1] / xHeight : 1);
  pre.style.fontSize = size + "px";
  pre.style.lineHeight = $("height").value;
  pre.style.width = Number($("viewport").value)
    ? $("viewport").value + "px"
    : "100%";
  if (!r.active) return;
  const family = ref ? "Ref " + name : item[$("edition").value];
  const weight = ref ? 400 : $("weight").value;
  const slope = !ref && $("italic").checked ? "italic" : "normal";
  const opts = settings();
  pre.style.fontFamily = '"' + family + '", monospace';
  pre.style.fontWeight = weight;
  pre.style.fontStyle = slope;
  pre.style.fontFeatureSettings = Object.entries(
    ref ? { calt: opts.calt, liga: opts.calt, clig: opts.calt } : opts,
  )
    .map(([k, v]) => '"' + k + '" ' + Number(v))
    .join(",");
  const absent = [...new Set(content)].filter(
    (c) => !/[\n\r\t]/.test(c) && missing(r, c.codePointAt(0)),
  );
  const warnings = [];
  if ($("equal").checked)
    warnings.push(xHeight ? size.toFixed(2) + " px" : "No x-height available");
  if (absent.length)
    warnings.push(
      "Fallback possible · " +
        absent
          .slice(0, 8)
          .map((c) => codepoint(c.codePointAt(0)))
          .join(" ") +
        (absent.length > 8 ? " …" : ""),
    );
  box.querySelector("small").textContent = warnings.join(" · ");
  const job = (r.job = Symbol());
  try {
    const loaded = await document.fonts.load(
      slope + " " + weight + ' 16px "' + family + '"',
    );
    if (r.job !== job) return;
    if (!loaded.length) throw Error();
    box.dataset.loaded = "true";
    measure(r);
  } catch {
    if (r.job !== job) return;
    box.dataset.loaded = "false";
    box.querySelector(".figures").textContent = "Font unavailable";
  }
}
const apps = [
  "WezTerm",
  "Zellij",
  "Zed",
  "VS Code",
  "Ghostty",
  "Kitty",
  "Alacritty",
];
for (const name of apps) $("app").add(new Option(name));
function configuration() {
  const code = $("edition").value === "Code";
  const family = $("family").value + (code ? " Code" : "");
  const ps = family.replaceAll(" ", "") + "-Regular";
  const opts = settings();
  const tokens = Object.entries(opts).map(([k, v]) => (v ? "+" : "-") + k);
  const flags = Object.entries(opts).map(([k, v]) => k + "=" + Number(v));
  const css = Object.entries(opts)
    .map(([k, v]) => "'" + k + "' " + Number(v))
    .join(", ");
  const json = (o) => JSON.stringify(o, null, 2);
  const app = $("app").value;
  const configs = {
    WezTerm:
      'local wezterm = require "wezterm"\nreturn {\n  font = wezterm.font_with_fallback({ "' +
      family +
      '", "Symbols Nerd Font Mono" }),\n  harfbuzz_features = { "' +
      flags.join('", "') +
      '" },\n}',
    Zellij:
      'terminal {\n    font "' +
      family +
      '"\n    font_weight "regular"\n    ligatures ' +
      opts.calt +
      "\n}",
    Zed: json({
      ui_font_family: family,
      ui_font_features: opts,
      buffer_font_family: family,
      buffer_font_features: opts,
      terminal: { font_family: family, font_features: opts },
    }),
    "VS Code": json({
      "editor.fontFamily": "'" + family + "', monospace",
      "editor.fontLigatures": css,
      "terminal.integrated.fontFamily":
        "'" + family + "', 'Symbols Nerd Font Mono', monospace",
      "terminal.integrated.fontLigatures.enabled": opts.calt,
    }),
    Ghostty:
      "font-family = " +
      family +
      "\nfont-family = Symbols Nerd Font Mono\nfont-feature = " +
      tokens.join(", "),
    Kitty:
      "font_family " +
      family +
      "\nfont_features " +
      ps +
      " " +
      tokens.join(" "),
    Alacritty: '[font.normal]\nfamily = "' + family + '"\nstyle = "Regular"',
  };
  $("hint").textContent =
    "Regular face · " +
    ({
      Zellij:
        "Built-in terminal only. For a multiplexer, set the host font. Only the ligature switch applies.",
      "VS Code":
        "Feature tags apply to the editor. The terminal uses its ligature switch.",
      Alacritty:
        "Family selection only. Individual OpenType controls are unavailable.",
      Kitty: "Feature tags target this upright PostScript name.",
    }[app] ||
      "Install the selected font first. Symbols Nerd Font Mono is an optional separate fallback.");
  $("snippet").textContent = configs[app];
}
function render() {
  const code = $("edition").value === "Code";
  $("ligaLabel").hidden = !code;
  $("sizeOut").value = $("size").value + " px";
  $("custom").hidden = $("sample").value !== "Your text";
  document.body.classList.toggle("wrap", $("wrap").checked);
  document.body.classList.toggle("grid", $("cells").checked);
  document.body.classList.toggle("guide", Number($("guide").value) > 0);
  rows.forEach(paint);
  for (const [id, ref] of [
    ["primary", false],
    ["reference", true],
  ])
    $(id).hidden = !rows.some((r) => r.ref === ref && !r.box.hidden);
  $("problem").hidden = !$("primary").hidden || !$("reference").hidden;
  $("problem").textContent = "Choose at least one visible font under Fonts.";
  characterGrid();
  inspect();
  configuration();
}
const fields = [...document.querySelectorAll("input:not(#glyph),select")];
for (const el of [...fields, $("glyph"), $("custom")])
  el.oninput = () => {
    if (el.id === "preset")
      for (const c of document.querySelectorAll("#tags input"))
        c.checked = c.id === el.value;
    if (el.closest("#tags")) $("preset").value = "";
    if (["onum", "lnum"].includes(el.id) && el.checked)
      $(el.id === "onum" ? "lnum" : "onum").checked = false;
    if (el.closest("#groups") && el.checked) {
      $("edition").value = "Code";
      $("liga").checked = false;
    }
    if (el.id === "liga" && el.checked)
      for (const c of document.querySelectorAll("#groups input"))
        c.checked = false;
    if (
      el.closest("#picks") &&
      el.checked &&
      rows.some((r) => r.pick === el && r.ref)
    )
      $("refs").checked = true;
    render();
  };
function theme(dark) {
  document.documentElement.classList.toggle("dark", dark);
  $("theme").textContent = dark ? "Light mode" : "Dark mode";
}
$("theme").onclick = () =>
  theme(!document.documentElement.classList.contains("dark"));
function restore(hash) {
  const params = new URLSearchParams(hash);
  for (const f of fields) {
    const value = params.get(f.id);
    if (f.type === "checkbox")
      f.checked = value === null ? f.defaultChecked : value === "1";
    else if (f.tagName === "SELECT") {
      f.selectedIndex = 0;
      if ([...f.options].some((o) => o.value === value)) f.value = value;
    } else f.value = value ?? f.defaultValue;
  }
  theme(params.get("dark") === "1");
  render();
}
async function copy(value) {
  try {
    await navigator.clipboard.writeText(value);
    $("status").textContent = "Copied";
    setTimeout(() => ($("status").textContent = ""), 2400);
  } catch {
    window.prompt("Copy this text", value);
  }
}
$("copy").onclick = () => copy($("snippet").textContent);
$("share").onclick = () => {
  const params = new URLSearchParams();
  for (const f of fields) {
    if (f.type === "checkbox") {
      if (f.checked !== f.defaultChecked) params.set(f.id, Number(f.checked));
    } else if (
      f.value !== "Your text" &&
      f.value !== (f.defaultValue ?? f.options[0].value)
    )
      params.set(f.id, f.value);
  }
  if (document.documentElement.classList.contains("dark"))
    params.set("dark", 1);
  const url = new URL(location.href);
  url.hash = params.toString();
  history.replaceState(null, "", url);
  copy(url.href);
};
$("reset").onclick = () => {
  $("grid").open = false;
  $("glyph").value = "0";
  history.replaceState(null, "", location.pathname);
  restore("");
};
window.onhashchange = () => restore(location.hash.slice(1));
new ResizeObserver(() => rows.forEach(measure)).observe(document.body);
restore(location.hash.slice(1));
