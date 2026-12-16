// Interactive parts of the project demos. Every chart is already drawn by the
// server; this file only makes it respond. Loaded on project pages only.
(function () {
  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  var fmtInt = new Intl.NumberFormat("en-IN");
  function pct(v) { return (v * 100).toFixed(1) + "%"; }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }

  // ---- tooltips for anything with data-tip (chart rows) -------------------
  var tip = el("div", "tip");
  tip.setAttribute("role", "status");
  document.body.appendChild(tip);
  function showTip(target, x, y) {
    tip.textContent = target.getAttribute("data-tip");
    tip.classList.add("on");
    var w = tip.offsetWidth, h = tip.offsetHeight;
    tip.style.left = Math.min(window.innerWidth - w - 12, Math.max(12, x + 14)) + "px";
    tip.style.top = Math.max(12, y - h - 12) + "px";
  }
  function bindTips(root) {
    $$("[data-tip]", root).forEach(function (t) {
      t.addEventListener("pointermove", function (e) { showTip(t, e.clientX, e.clientY); });
      t.addEventListener("pointerleave", function () { tip.classList.remove("on"); });
      t.addEventListener("focus", function () {
        var r = t.getBoundingClientRect();
        showTip(t, r.left + r.width / 2, r.top);
      });
      t.addEventListener("blur", function () { tip.classList.remove("on"); });
    });
  }
  bindTips(document);

  // ---- KV-Engine playground ------------------------------------------------
  var kv = $("#kv");
  if (kv) {
    var KEY = "kv-demo-state";
    var log = $("#kv-log"), input = $("#kv-in"), keys = $("#kv-keys"), count = $("#kv-count");
    var raw = $("#kv-raw");
    var state = JSON.parse(sessionStorage.getItem(KEY) || '{"data":{},"expiry":{}}');
    var history = [], hpos = 0, busy = false;

    function drawStore() {
      keys.textContent = "";
      var names = Object.keys(state.data);
      count.textContent = names.length;
      if (!names.length) {
        var empty = el("tr"); var td = el("td", "muted", "empty"); td.colSpan = 3;
        empty.appendChild(td); keys.appendChild(empty); return;
      }
      var now = Date.now() / 1000;
      names.forEach(function (k) {
        var tr = el("tr");
        tr.appendChild(el("td", "", k));
        tr.appendChild(el("td", "", state.data[k]));
        var exp = state.expiry[k];
        var left = exp ? Math.round(exp - now) : null;
        tr.appendChild(el("td", exp ? "exp" : "muted", exp ? (left > 0 ? left + "s" : "expired") : "–"));
        keys.appendChild(tr);
      });
    }

    function write(cmd, data) {
      var hint = $(".kv-hint", log);
      if (hint) hint.remove();
      var line = el("p", "kv-line");
      line.appendChild(el("span", "kv-pr", "127.0.0.1:1234>"));
      line.appendChild(document.createTextNode(cmd));
      log.appendChild(line);
      if (data.error) log.appendChild(el("p", "kv-err", "(demo) " + data.error));
      else {
        log.appendChild(el("p", "kv-out", data.reply));
        if (raw.checked) log.appendChild(el("p", "kv-raw", JSON.stringify(data.raw)));
      }
      log.scrollTop = log.scrollHeight;
    }

    async function run(cmd) {
      cmd = cmd.trim();
      if (!cmd || busy) return;
      busy = true;
      history.push(cmd); hpos = history.length;
      try {
        var res = await fetch("/api/kv", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ command: cmd, state: state })
        });
        var data = await res.json();
        if (res.ok) {
          state = data.state;
          sessionStorage.setItem(KEY, JSON.stringify(state));
          drawStore();
        }
        write(cmd, data);
      } catch (e) {
        write(cmd, { error: "couldn't reach the server" });
      }
      busy = false;
    }

    $("#kv-form").addEventListener("submit", function (e) {
      e.preventDefault(); run(input.value); input.value = "";
    });
    input.addEventListener("keydown", function (e) {
      if (e.key === "ArrowUp" && hpos > 0) { hpos--; input.value = history[hpos]; e.preventDefault(); }
      if (e.key === "ArrowDown") {
        hpos = Math.min(history.length, hpos + 1);
        input.value = history[hpos] || ""; e.preventDefault();
      }
    });
    $$("[data-kv]").forEach(function (b) {
      b.addEventListener("click", function () { run(b.getAttribute("data-kv")); input.focus(); });
    });
    $("#kv-reset").addEventListener("click", function () {
      state = { data: {}, expiry: {} };
      sessionStorage.removeItem(KEY);
      drawStore();
      write("(store reset in this tab)", { reply: "OK" });
    });
    drawStore();
    setInterval(function () { if (Object.keys(state.expiry).length) drawStore(); }, 1000);
  }

  // ---- BA model lab ---------------------------------------------------------
  var lab = $("#ba-lab");
  if (lab) {
    var M = JSON.parse(lab.getAttribute("data-m")); // [tp, fp, fn, tn] per threshold 0.00..1.00
    var pad = +lab.getAttribute("data-pad"), inner = +lab.getAttribute("data-inner"), size = +lab.getAttribute("data-size");
    var slider = $("#ba-t"), out = $("#ba-t-out"), dot = $("#roc-dot");
    function set(id, v) { $("#" + id).textContent = v; }
    function update() {
      var i = +slider.value, m = M[i];
      var tp = m[0], fp = m[1], fn = m[2], tn = m[3];
      var precision = tp + fp ? tp / (tp + fp) : 0;
      var recall = tp + fn ? tp / (tp + fn) : 0;
      var f1 = precision + recall ? 2 * precision * recall / (precision + recall) : 0;
      out.textContent = (i / 100).toFixed(2);
      set("ba-precision", tp + fp ? pct(precision) : "–");
      set("ba-recall", pct(recall));
      set("ba-f1", f1.toFixed(3));
      set("ba-accuracy", pct((tp + tn) / (tp + fp + fn + tn)));
      set("ba-tp", fmtInt.format(tp)); set("ba-fp", fmtInt.format(fp));
      set("ba-fn", fmtInt.format(fn)); set("ba-tn", fmtInt.format(tn));
      var fpr = fp + tn ? fp / (fp + tn) : 0;
      dot.setAttribute("cx", (pad + fpr * inner).toFixed(1));
      dot.setAttribute("cy", (size - pad - recall * inner).toFixed(1));
    }
    slider.addEventListener("input", update);

    var region = $("#lounge-region"), time = $("#lounge-time");
    function pickLounge() {
      $$(".lounge-fig").forEach(function (f) {
        f.classList.toggle("on", f.getAttribute("data-region") === region.value &&
                                 f.getAttribute("data-time") === time.value);
      });
    }
    region.addEventListener("change", pickLounge);
    time.addEventListener("change", pickLounge);
  }

  // ---- Tata explorer tabs ---------------------------------------------------
  var tabs = $$(".tab[data-feature]");
  tabs.forEach(function (t) {
    t.addEventListener("click", function () {
      var name = t.getAttribute("data-feature");
      tabs.forEach(function (o) {
        o.classList.toggle("on", o === t);
        o.setAttribute("aria-selected", o === t ? "true" : "false");
      });
      $$(".tata-fig").forEach(function (f) { f.classList.toggle("on", f.getAttribute("data-feature") === name); });
    });
  });

  // ---- Cities pipeline --------------------------------------------------------
  var runBtn = $("#cities-run");
  if (runBtn) {
    var NS = "http://www.w3.org/2000/svg";
    function svg(tag, attrs, text) {
      var e = document.createElementNS(NS, tag);
      Object.keys(attrs).forEach(function (k) { e.setAttribute(k, attrs[k]); });
      if (text !== undefined) e.textContent = text;
      return e;
    }
    // Same drawing as the hbars macro in templates/charts.html.
    function drawBars(ch) {
      var s = svg("svg", { "class": "chart", viewBox: "0 0 " + ch.width + " " + ch.height, role: "img",
                           "aria-label": "Top 10 most populous cities" });
      ch.bars.forEach(function (b) {
        var g = svg("g", { "class": "ch-row", "data-tip": b.tip, tabindex: "0" });
        g.appendChild(svg("title", {}, b.tip));
        g.appendChild(svg("rect", { "class": "ch-hit", x: 0, y: b.row_y, width: ch.width, height: b.row_h }));
        g.appendChild(svg("text", { "class": "ch-label", x: ch.x0 - 12, y: b.text_y, "text-anchor": "end" }, b.label));
        g.appendChild(svg("path", { "class": "ch-bar", d: b.path }));
        g.appendChild(svg("text", { "class": "ch-value", x: b.value_x, y: b.text_y }, b.value));
        s.appendChild(g);
      });
      return s;
    }
    var logBox = $("#cities-log"), chartBox = $("#cities-chart"), source = $("#cities-source"), rows = $("#cities-rows");
    runBtn.addEventListener("click", async function () {
      runBtn.disabled = true;
      logBox.textContent = "Phase 1: asking Wikipedia for the page…\n";
      try {
        var res = await fetch("/api/cities?fresh=1");
        var data = await res.json();
        if (!res.ok) throw new Error(data.error || "failed");
        logBox.textContent = data.log.join("\n") + (data.cached ? "\n(ran less than 10 minutes ago, so this is the cached result)" : "");
        source.textContent = (data.source === "live" ? "live run · " : "saved snapshot · ") + data.fetched_at;
        chartBox.textContent = "";
        chartBox.appendChild(drawBars(data.chart));
        bindTips(chartBox);
        rows.textContent = "";
        data.rows.forEach(function (r, i) {
          var tr = el("tr");
          [String(i + 1), r.city, r.country, fmtInt.format(r.population)].forEach(function (v) { tr.appendChild(el("td", "", v)); });
          rows.appendChild(tr);
        });
      } catch (e) {
        logBox.textContent += "Couldn't run it: " + e.message;
      }
      runBtn.disabled = false;
    });
  }
})();
