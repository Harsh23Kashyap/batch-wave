import { evidenceHash } from "./integrity.js";
const $ = (id) => document.getElementById(id),
  NS = "http://www.w3.org/2000/svg";
const names = {
  individual: "Individual",
  family_screen: "Family screen",
  global_bsa: "Global binary split",
  global_tree: "Global parallel tree",
  community_r1: "Community R=1",
  community_all: "Community R=M",
};
let data,
  timer = null,
  undo = null,
  playing = false,
  ready = false,
  loadEpoch = 0,
  deskObserver,
  figureObserver;
const noteCache = new Map(),
  motionPreference = matchMedia("(prefers-reduced-motion: reduce)");
const fmt = (n) => n.toLocaleString("en-US", { maximumFractionDigits: 3 });
const quantity = (n, unit) => fmt(n) + " " + unit + (n === 1 ? "" : "s");
const option = (value, text) => {
  const o = document.createElement("option");
  o.value = value;
  o.textContent = text;
  return o;
};
const svg = (tag, attrs, text) => {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text !== undefined) e.textContent = text;
  return e;
};
const current = () => data.cases.find((c) => c.id === $("case").value);
const trace = () => current().policies[$("arm").value];
const cost = (t, c) =>
  t.batch_sizes.reduce((sum, n) => sum + Math.ceil(n / c), 0);
const key = () =>
  ["batch-wave-v1", current().id, $("arm").value, $("capacity").value].join(
    ":",
  );
function stop() {
  clearTimeout(timer);
  timer = null;
  playing = false;
  if ($("play")) $("play").textContent = "Play up to 12 batches";
}
function noteRead() {
  const k = key();
  if (!noteCache.has(k)) {
    try {
      noteCache.set(k, { value: localStorage.getItem(k) || "", saved: true });
    } catch {
      noteCache.set(k, { value: "", saved: false });
    }
  }
  const note = noteCache.get(k);
  $("note").value = note.value;
  $("note-status").textContent = note.saved
    ? "Notes stay on this device."
    : "Storage unavailable. Download this review to keep your note.";
  $("undo").hidden = !undo || undo.key !== k;
}
function noteSave() {
  if (!ready) return;
  const note = { value: $("note").value, saved: false };
  noteCache.set(key(), note);
  try {
    localStorage.setItem(key(), note.value);
    note.saved = true;
    $("note-status").textContent = "Saved on this device.";
  } catch {
    $("note-status").textContent =
      "Could not save locally. Download this review to keep your note.";
  }
}
function updateMotion() {
  stop();
  if ($("play")) $("play").disabled = !ready || motionPreference.matches || (ready && $("batch").options.length > 0 && Number($("batch").value) >= trace().batch_sizes.length - 1);
  if ($("motion-note")) $("motion-note").hidden = !motionPreference.matches;
}
function setReady(value) {
  ready = value;
  $("workspace").hidden = !value;
  document
    .querySelectorAll("#workspace select,#workspace button,#workspace textarea")
    .forEach((e) => (e.disabled = !value));
  updateMotion();
}
function tableRows(target, rows) {
  $(target).replaceChildren(
    ...rows.map((values) => {
      const tr = document.createElement("tr");
      for (const v of values) {
        const td = document.createElement("td");
        td.textContent = v;
        tr.append(td);
      }
      return tr;
    }),
  );
}
function draw() {
  if (!ready) return;
  const t = trace(),
    capacity = +$("capacity").value,
    index = +$("batch").value,
    drawing = $("wave");
  drawing.replaceChildren();
  const width = drawing.getBoundingClientRect().width;
  if (width < 100) return;
  drawing.setAttribute("viewBox", `0 0 ${width} 210`);
  const left = 12,
    right = width - 12,
    max = Math.max(...t.batch_sizes),
    barWidth = (right - left) / t.batch_sizes.length;
  drawing.append(
    svg("line", { x1: left, y1: 170, x2: right, y2: 170, stroke: "#768b7a" }),
  );
  t.batch_sizes.forEach((n, i) => {
    const height = 140 * Math.sqrt(n / max);
    drawing.append(
      svg("rect", {
        x: left + i * barWidth,
        y: 170 - height,
        width: barWidth * 0.86,
        height,
        fill: i === index ? "#375b47" : "#6e8375",
        "data-batch": i,
        "data-tests": n,
      }),
    );
  });
  drawing.append(
    svg("line", {
      x1: left + (index + 0.5) * barWidth,
      y1: 20,
      x2: left + (index + 0.5) * barWidth,
      y2: 175,
      stroke: "#7c352c",
      "stroke-width": 2,
      "data-selected": index,
    }),
    svg(
      "text",
      { x: left, y: 199, "font-size": 14, fill: "#536158" },
      "Batch 1",
    ),
    svg(
      "text",
      {
        x: right,
        y: 199,
        "font-size": 14,
        "text-anchor": "end",
        fill: "#536158",
      },
      "Batch " + t.batch_sizes.length,
    ),
  );
  const n = t.batch_sizes[index],
    rounds = Math.ceil(n / capacity),
    before = t.batch_sizes
      .slice(0, index)
      .reduce((sum, n) => sum + Math.ceil(n / capacity), 0);
  $("batch-detail").textContent =
    `Batch ${index + 1} of ${t.batch_sizes.length}: ${quantity(n, "test")}, ${quantity(t.batch_positive[index], "positive test result")}; ${quantity(rounds, "round")} at capacity ${capacity}. Cumulative rounds ${before + rounds}.`;
  drawing.setAttribute(
    "aria-label",
    $("batch-detail").textContent +
      " Columns use square-root-scaled test counts; the rust line marks the inspected batch. Dense batches may be narrower than a pixel. Exact values follow.",
  );
  $("previous").disabled = index === 0;
  $("next").disabled = index === t.batch_sizes.length - 1;
  if (playing && index === t.batch_sizes.length - 1) stop();
  $("play").disabled =
    motionPreference.matches || index === t.batch_sizes.length - 1;
  const url = new URL(location.href);
  url.searchParams.set("case", current().id);
  url.searchParams.set("arm", $("arm").value);
  url.searchParams.set("capacity", capacity);
  url.searchParams.set("batch", index + 1);
  history.replaceState(null, "", url);
}
function drawOverview() {
  const drawing = document.querySelector(".opening-figure svg");
  if (!drawing) return;
  const width = drawing.getBoundingClientRect().width;
  if (width < 100) return;
  drawing.replaceChildren();
  drawing.setAttribute("viewBox", `0 0 ${width} 220`);
  drawing.append(
    svg(
      "title",
      { id: "overview-title" },
      "Capacity eight: family screen 174.875 tests, 22.529 rounds; community R=M 111.669 tests, 55.323 rounds on average.",
    ),
  );
  for (const [label, value, y, color, count] of [
    ["Family screen", "22.5 rounds", 0, "#375b47", 5],
    ["Community R=M", "55.3 rounds", 110, "#6e8173", 14],
  ]) {
    drawing.append(
      svg(
        "text",
        { x: 12, y: y + 20, "font-size": 14, fill: "#26332e" },
        label,
      ),
      svg(
        "text",
        { x: 12, y: y + 52, "font-size": 24, fill: "#26332e" },
        value,
      ),
    );
    const slot = (width - 24) / count;
    for (let i = 0; i < count; i++)
      drawing.append(
        svg("rect", {
          x: 12 + i * slot,
          y: y + 66,
          width: slot * (count === 5 ? 0.75 : 0.35),
          height: 22,
          fill: color,
        }),
      );
  }
}
function casesChanged() {
  if (!ready) return;
  stop();
  const chosen = $("stratum").value,
    list = data.cases.filter((c) => c.stratum === chosen);
  $("case").replaceChildren(
    ...list.map((c, i) => option(c.id, "Case " + (i + 1))),
  );
  render();
}
function render(keepBatch = false) {
  if (!ready) return;
  const inspected = keepBatch ? Number($("batch").value) : 0;
  stop();
  const c = current(),
    capacity = +$("capacity").value,
    arm = $("arm").value,
    t = trace();
  $("case-detail").textContent =
    `${c.id} · ${c.F} groups × ${c.M} components · group activation q=${c.q}, within-group p=${c.p} · ${quantity(c.positive_components,"positive component")}. Known truth is used only for audit.`;
  $("trace-title").textContent =
    `${quantity(t.tests, "test")} / ${quantity(cost(t, capacity), "round")}`;
  $("batch").replaceChildren(...t.batch_sizes.map((n, i) => option(i, i + 1)));
  $("batch").value = String(
    Math.min(Math.max(0, inspected), t.batch_sizes.length - 1),
  );
  let cumulative = 0;
  tableRows(
    "batches",
    t.batch_sizes.map((n, i) => {
      const r = Math.ceil(n / capacity);
      cumulative += r;
      return [i + 1, n, t.batch_positive[i], r, cumulative];
    }),
  );
  const max = Math.max(
    ...Object.values(c.policies).map((t) => cost(t, capacity)),
  );
  $("bars").replaceChildren(
    ...Object.entries(c.policies).map(([a, t]) => {
      const row = document.createElement("div");
      row.className = "bar-row" + (a === arm ? " selected" : "");
      const label = document.createElement("div");
      label.className = "bar-label";
      const name = document.createElement("span");
      name.textContent = names[a];
      const value = document.createElement("strong");
      value.textContent = quantity(cost(t, capacity), "round");
      label.append(name, value);
      const track = document.createElement("div");
      track.className = "track";
      const fill = document.createElement("div");
      fill.className = "fill";
      fill.style.width = (100 * cost(t, capacity)) / max + "%";
      track.append(fill);
      const count = document.createElement("small");
      count.textContent = quantity(t.tests, "test");
      row.append(label, track, count);
      return row;
    }),
  );
  $("selection-detail").textContent =
    `Calibration-only choice at capacity ${capacity}: ${names[data.choices[capacity]]}. Selected before held-out execution.`;
  tableRows(
    "means",
    data.summary
      .filter((r) => r.capacity === capacity)
      .map((r) => [names[r.arm], fmt(r.mean_tests), fmt(r.mean_rounds)]),
  );
  tableRows(
    "strata-values",
    data.strata
      .filter((r) => r.capacity === capacity && r.arm === arm)
      .map((r) => [r.stratum, r.cases, fmt(r.mean_tests), fmt(r.mean_rounds)]),
  );
  noteRead();
  draw();
}
function payload() {
  if (!ready) return null;
  const c = current(),
    capacity = +$("capacity").value;
  return {
    case_id: c.id,
    workload: {
      F: c.F,
      M: c.M,
      q: c.q,
      p: c.p,
      positive_components: c.positive_components,
    },
    capacity,
    policy: $("arm").value,
    trace_projection: trace(),
    inspected_batch: {
      index: Number($("batch").value),
      tests: trace().batch_sizes[Number($("batch").value)],
      positive_tests: trace().batch_positive[Number($("batch").value)],
      rounds: Math.ceil(
        trace().batch_sizes[Number($("batch").value)] / capacity,
      ),
      cumulative_rounds: trace()
        .batch_sizes.slice(0, Number($("batch").value) + 1)
        .reduce((sum, n) => sum + Math.ceil(n / capacity), 0),
    },
    rounds: cost(trace(), capacity),
    all_controls: Object.entries(c.policies).map(([arm, t]) => ({
      arm,
      tests: t.tests,
      rounds: cost(t, capacity),
    })),
    primary: data.primary,
    calibration_choices: data.choices,
    review_note: $("note").value,
    limits: data.limits,
    analysis_sha256: data.analysis_sha256,
    source:
      "Nikolopoulos et al., Group testing for connected communities, AISTATS2021; independent finite-capacity extension",
  };
}
function download(ext, contents, type) {
  if (!ready) return;
  const url = URL.createObjectURL(new Blob([contents], { type })),
    a = document.createElement("a");
  a.href = url;
  a.download = `batch-wave-${current().id}-${$("arm").value}-c${$("capacity").value}.${ext}`;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 30000);
  $("export-status").textContent =
    "Download requested with evidence and limitations.";
}
async function load() {
  const epoch = ++loadEpoch,
    params = new URL(location.href).searchParams,
    retryFocused = document.activeElement === $("retry");
  setReady(false);
  $("retry").hidden = true;
  $("status").textContent = "Loading saved evidence…";
  try {
    const response = await fetch("evidence.json", { cache: "no-store" });
    if (!response.ok)
      throw Error("Evidence download returned " + response.status);
    const bytes = await response.arrayBuffer(),
      hash = [...new Uint8Array(await crypto.subtle.digest("SHA-256", bytes))]
        .map((n) => n.toString(16).padStart(2, "0"))
        .join("");
    if (hash !== evidenceHash) throw Error("Evidence integrity check failed.");
    const result = JSON.parse(new TextDecoder().decode(bytes));
    if (epoch !== loadEpoch) return;
    if (result.cases.length !== 480 || result.strata.length !== 288)
      throw Error("Saved evidence inventory is incomplete.");
    data = result;
    $("stratum").replaceChildren(
      ...[...new Set(data.cases.map((c) => c.stratum))].map((s) =>
        option(s, s),
      ),
    );
    $("arm").replaceChildren(
      ...Object.keys(names).map((a) => option(a, names[a])),
    );
    $("arm").value = Object.hasOwn(names, params.get("arm"))
      ? params.get("arm")
      : "family_screen";
    $("capacity").replaceChildren(...data.capacities.map((c) => option(c, c)));
    $("capacity").value = data.capacities.includes(+params.get("capacity"))
      ? params.get("capacity")
      : "8";
    const saved = data.cases.find((c) => c.id === params.get("case"));
    if (saved) $("stratum").value = saved.stratum;
    const list = data.cases.filter((c) => c.stratum === $("stratum").value);
    $("case").replaceChildren(
      ...list.map((c, i) => option(c.id, "Case " + (i + 1))),
    );
    if (saved) $("case").value = saved.id;
    $("limits").replaceChildren(
      ...data.limits.map((text) => {
        const li = document.createElement("li");
        li.textContent = text;
        return li;
      }),
    );
    $("provenance").textContent =
      "Saved analysis SHA-256 " + data.analysis_sha256;
    setReady(true);
    render();
    const batch = Number(params.get("batch"));
    if (
      Number.isInteger(batch) &&
      batch >= 1 &&
      batch <= trace().batch_sizes.length
    ) {
      $("batch").value = batch - 1;
      draw();
    }
    $("status").textContent =
      "480 held-out cases · 2,880 saved policy traces · evidence verified.";
    if (retryFocused && document.activeElement === document.body)
      $("case").focus();
  } catch (e) {
    if (epoch !== loadEpoch) return;
    setReady(false);
    $("retry").hidden = false;
    $("status").textContent =
      e.message + " Retry before reviewing or downloading.";
    if (retryFocused && document.activeElement === document.body)
      $("retry").focus();
  }
}
function bindControls() {
  $("stratum").onchange = casesChanged;
  $("case").onchange = () => render();
  $("arm").onchange = () => render();
  $("capacity").onchange = () => render(true);
  $("batch").onchange = () => {
    if (!ready) return;
    stop();
    draw();
  };
  $("previous").onclick = () => {
    if (!ready) return;
    stop();
    $("batch").value = Math.max(0, Number($("batch").value) - 1);
    draw();
  };
  $("next").onclick = () => {
    if (!ready) return;
    stop();
    $("batch").value = Math.min(
      trace().batch_sizes.length - 1,
      Number($("batch").value) + 1,
    );
    draw();
  };
  $("play").onclick = () => {
    if (!ready) return;
    if (playing) {
      stop();
      return;
    }
    if (motionPreference.matches) return;
    playing = true;
    $("play").textContent = "Stop playback";
    let remaining = 12;
    const tick = () => {
      if (!ready || motionPreference.matches) {
        stop();
        return;
      }
      const i = Number($("batch").value);
      if (i >= trace().batch_sizes.length - 1 || remaining-- === 0) {
        stop();
        return;
      }
      $("batch").value = i + 1;
      draw();
      if (playing) timer = setTimeout(tick, 600);
    };
    timer = setTimeout(tick, 600);
  };
  deskObserver?.disconnect();
  deskObserver = new IntersectionObserver((entries) => {
    if (!entries[0].isIntersecting) stop();
  });
  deskObserver.observe($("desk"));
  figureObserver?.disconnect();
  let lastWidth = 0;
  figureObserver = new ResizeObserver(() => {
    drawOverview();
    const width = $("wave").getBoundingClientRect().width;
    if (width !== lastWidth) {
      lastWidth = width;
      if (ready) {
        stop();
        draw();
      }
    }
  });
  figureObserver.observe($("wave"));
  figureObserver.observe(document.querySelector(".opening-figure svg"));
  for (const element of document.querySelectorAll("summary,.table-wrap"))
    element.addEventListener("focus", stop);
  $("note").onfocus = stop;
  $("note").oninput = noteSave;
  $("clear").onclick = () => {
    if (!ready) return;
    stop();
    undo = { key: key(), value: $("note").value };
    $("note").value = "";
    noteSave();
    $("undo").hidden = false;
  };
  $("undo").onclick = () => {
    if (!ready || !undo || undo.key !== key()) return;
    $("note").value = undo.value;
    noteSave();
    undo = null;
    $("undo").hidden = true;
  };
  $("record").onclick = () => {
    if (ready)
      download(
        "json",
        JSON.stringify(payload(), null, 2) + "\n",
        "application/json",
      );
  };
  $("memo").onclick = () => {
    const p = payload();
    if (!p) return;
    download(
      "md",
      [
        "# Batch Wave review",
        "",
        `Case: ${p.case_id}; capacity: ${p.capacity}; policy: ${names[p.policy]}`,
        `${quantity(p.trace_projection.tests,"test")}; ${quantity(p.rounds,"round")} under fixed batch barriers.`,
        `Inspected batch: ${p.inspected_batch.index + 1}; ${p.inspected_batch.tests} tests; ${p.inspected_batch.rounds} rounds; cumulative ${p.inspected_batch.cumulative_rounds}.`,
        p.review_note || "(No note.)",
        "",
        "## Controls",
        ...p.all_controls.map(
          (r) => `- ${names[r.arm]}: ${r.tests} tests; ${r.rounds} rounds`,
        ),
        "",
        "## Boundaries",
        ...p.limits.map((t) => "- " + t),
        "",
        `Analysis SHA-256: ${p.analysis_sha256}`,
        "",
      ].join("\n"),
      "text/markdown",
    );
  };
  $("retry").onclick = load;
}
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
motionPreference.addEventListener("change", updateMotion);
window.addEventListener("batch-wave-edit-start", () => {
  loadEpoch++;
  ready = false;
  stop();
});
window.addEventListener("batch-wave-rebind", () => {
  if ($("ui-content").isContentEditable) return;
  bindControls();
  load();
});
bindControls();
drawOverview();
load();
