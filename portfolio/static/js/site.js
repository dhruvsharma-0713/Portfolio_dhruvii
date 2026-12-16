// Small bits of behaviour for dhruvii.dev. No libraries.
(function () {
  var calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  // Email is put together here so it isn't sitting in the HTML for scrapers.
  var mail = $("#email-link");
  if (mail) {
    var addr = mail.dataset.u + "@" + mail.dataset.h;
    mail.href = "mailto:" + addr;
    $(".at-text", mail).textContent = addr;
  }

  // Nav: solid background after scrolling, mobile menu, and the current section.
  var nav = $("#nav");
  var bar = $("#progress-bar");
  var menuBtn = $("#menu-btn");

  function onScroll() {
    var y = window.scrollY;
    nav.classList.toggle("scrolled", y > 20);
    var max = document.documentElement.scrollHeight - window.innerHeight;
    bar.style.transform = "scaleX(" + (max > 0 ? y / max : 0) + ")";
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  menuBtn.addEventListener("click", function () {
    var open = nav.classList.toggle("open");
    menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
  });
  $$("#nav-links a").forEach(function (a) {
    a.addEventListener("click", function () {
      nav.classList.remove("open");
      menuBtn.setAttribute("aria-expanded", "false");
    });
  });

  var links = {};
  $$("#nav-links a").forEach(function (a) {
    var id = a.getAttribute("href").split("#")[1];
    if (id) links[id] = a;
  });
  if ("IntersectionObserver" in window) {
    var sectionSpy = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        Object.keys(links).forEach(function (k) { links[k].classList.remove("active"); });
        if (links[e.target.id]) links[e.target.id].classList.add("active");
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    Object.keys(links).forEach(function (id) {
      var s = document.getElementById(id);
      if (s) sectionSpy.observe(s);
    });
  }

  // Fade sections in as they arrive.
  var reveals = $$(".reveal");
  if (calm || !("IntersectionObserver" in window)) {
    reveals.forEach(function (el) { el.classList.add("in"); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px" });
    reveals.forEach(function (el) { io.observe(el); });
  }

  // Replay a project card's preview on hover, once the last run has finished.
  if (!calm) {
    document.querySelectorAll(".proj").forEach(function (card) {
      var last = 0;
      card.addEventListener("pointerenter", function (e) {
        if (e.pointerType !== "mouse" || !card.classList.contains("in")) return;
        if (Date.now() - last < 4500) return;
        last = Date.now();
        card.classList.add("rewind");
        void card.offsetWidth;
        card.classList.remove("rewind");
      });
    });
  }

  // Rotate the last words of the hero headline.
  var rot = $("#rotator");
  if (rot && !calm) {
    var words = rot.dataset.words.split("|");
    var i = 0;
    setInterval(function () {
      rot.classList.add("out");
      setTimeout(function () {
        i = (i + 1) % words.length;
        rot.textContent = words[i];
        rot.classList.remove("out");
        rot.classList.add("pre");
        void rot.offsetWidth; // let the browser register the start position
        rot.classList.remove("pre");
      }, 380);
    }, 2800);
  }

  // Cards light up where the pointer is.
  $$(".spot").forEach(function (card) {
    card.addEventListener("pointermove", function (e) {
      var r = card.getBoundingClientRect();
      card.style.setProperty("--mx", (e.clientX - r.left) + "px");
      card.style.setProperty("--my", (e.clientY - r.top) + "px");
    });
  });

  // Hero background: drifting points joined to their near neighbours,
  // a bit like a k-nearest-neighbours plot. Pauses when off screen.
  var canvas = $("#net");
  if (canvas && canvas.getContext) {
    var ctx = canvas.getContext("2d");
    var pts = [], w = 0, h = 0, dpr = 1, running = false, visible = true;
    var mouse = { x: -9999, y: -9999 };
    var LINK = 130;

    function resize() {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      w = canvas.clientWidth; h = canvas.clientHeight;
      canvas.width = w * dpr; canvas.height = h * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var n = Math.min(90, Math.floor((w * h) / 16000));
      pts = [];
      for (var k = 0; k < n; k++) {
        pts.push({
          x: Math.random() * w, y: Math.random() * h,
          vx: (Math.random() - 0.5) * 0.35, vy: (Math.random() - 0.5) * 0.35
        });
      }
    }

    function frame() {
      ctx.clearRect(0, 0, w, h);
      for (var a = 0; a < pts.length; a++) {
        var p = pts[a];
        if (!calm) {
          p.x += p.vx; p.y += p.vy;
          if (p.x < 0 || p.x > w) p.vx *= -1;
          if (p.y < 0 || p.y > h) p.vy *= -1;
        }
        for (var b = a + 1; b < pts.length; b++) {
          var q = pts[b], dx = p.x - q.x, dy = p.y - q.y, d = dx * dx + dy * dy;
          if (d < LINK * LINK) {
            ctx.strokeStyle = "rgba(96,165,250," + (0.22 * (1 - Math.sqrt(d) / LINK)) + ")";
            ctx.lineWidth = 1;
            ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.stroke();
          }
        }
        var mx = p.x - mouse.x, my = p.y - mouse.y, md = Math.sqrt(mx * mx + my * my);
        if (md < 180) {
          ctx.strokeStyle = "rgba(45,212,191," + (0.5 * (1 - md / 180)) + ")";
          ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(mouse.x, mouse.y); ctx.stroke();
        }
        ctx.fillStyle = md < 180 ? "rgba(45,212,191,.95)" : "rgba(148,180,220,.55)";
        ctx.beginPath(); ctx.arc(p.x, p.y, md < 180 ? 2.2 : 1.6, 0, Math.PI * 2); ctx.fill();
      }
      if (running) requestAnimationFrame(frame);
    }

    function start() {
      if (running || calm || !visible || document.hidden) return;
      running = true;
      requestAnimationFrame(frame);
    }
    function stop() { running = false; }

    resize();
    frame();
    start();
    window.addEventListener("resize", function () { resize(); if (!running) frame(); });
    document.addEventListener("visibilitychange", function () { document.hidden ? stop() : start(); });
    canvas.parentElement.addEventListener("pointermove", function (e) {
      var r = canvas.getBoundingClientRect();
      mouse.x = e.clientX - r.left; mouse.y = e.clientY - r.top;
    });
    canvas.parentElement.addEventListener("pointerleave", function () { mouse.x = mouse.y = -9999; });
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        visible = entries[0].isIntersecting;
        visible ? start() : stop();
      }).observe(canvas);
    }
  }

  // The course Q&A demo.
  var form = $("#ask-form");
  if (!form) return;
  var input = $("#q");
  var out = $("#ask-out");
  var busy = false;

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }

  function show(data) {
    out.textContent = "";
    if (data.answer) out.appendChild(el("div", "answer", data.answer));
    else if (data.mode === "search-only")
      out.appendChild(el("div", "answer", "The answer model is unavailable right now. Here are the closest passages:"));
    (data.sources || []).forEach(function (s) {
      var box = el("div", "src");
      box.appendChild(el("strong", "", "Video " + s.video + " · " + s.title + " · " + s.start + "–" + s.end));
      box.appendChild(el("div", "", "“" + s.snippet + "…”"));
      out.appendChild(box);
    });
  }

  function thinking() {
    out.textContent = "";
    var t = el("p", "thinking");
    t.appendChild(el("i")); t.appendChild(el("i")); t.appendChild(el("i"));
    t.appendChild(document.createTextNode(" searching the transcript"));
    out.appendChild(t);
  }

  async function ask(q) {
    if (busy || !q.trim()) return;
    busy = true;
    thinking();
    try {
      var res = await fetch("/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: q })
      });
      var data = await res.json();
      if (!res.ok) { out.textContent = ""; out.appendChild(el("p", "err", data.error || "Something went wrong.")); }
      else show(data);
    } catch (e) {
      out.textContent = "";
      out.appendChild(el("p", "err", "Couldn't reach the server."));
    }
    busy = false;
  }

  form.addEventListener("submit", function (e) { e.preventDefault(); ask(input.value); });
  $$(".chip").forEach(function (b) {
    b.addEventListener("click", function () { input.value = b.dataset.q; ask(b.dataset.q); });
  });
})();
