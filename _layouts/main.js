/* Progressive enhancement only. Without JavaScript the navigation is a
 * plain list, code tabs show every panel with its label, the colour scheme
 * follows the system and the search is hidden: nothing here is
 * required to read the docs. */
(function () {
  "use strict";

  var root = document.documentElement;
  var doc = document.getElementById("main") || document.body;
  function label(name, otherwise) { return doc.getAttribute(name) || otherwise; }
  var labelCopy = label("data-label-copy", "Copy");
  var labelCopied = label("data-label-copied", "Copied");

  /* ---- measured masthead: scroll padding follows its real height ---- */
  var head = document.querySelector(".masthead");
  function syncChrome() {
    if (!head) return;
    var h = head.getBoundingClientRect().height;
    root.style.setProperty("--masthead-h", Math.ceil(h) + "px");
    root.style.setProperty("--masthead-pos", h > window.innerHeight * 0.25 ? "relative" : "sticky");
  }
  syncChrome();
  window.addEventListener("resize", syncChrome, { passive: true });

  /* 2.4.12: an element taller than the viewport is judged visible and not
   * scrolled, leaving its top under the sticky bar. */
  document.addEventListener("focusin", function (event) {
    var el = event.target;
    if (!el || !head || typeof el.getBoundingClientRect !== "function" || head.contains(el)) return;
    var pos = window.getComputedStyle(head).position;
    if (pos !== "sticky" && pos !== "fixed") return;
    var clear = head.getBoundingClientRect().bottom + 8;
    var top = el.getBoundingClientRect().top;
    if (top < clear) window.scrollBy(0, top - clear);
  });

  /* ---- disclosure: the menu on a phone ---- */
  function disclosure(btn, target, cls) {
    if (!btn || !target) return;
    btn.addEventListener("click", function () {
      var on = target.classList.toggle(cls);
      btn.setAttribute("aria-expanded", on ? "true" : "false");
      syncChrome();
    });
  }
  var find = document.querySelector("[data-find]");
  var findInput = document.querySelector("[data-find] input");
  disclosure(document.getElementById("nav-toggle"), document.getElementById("site-nav"), "is-open");

  /* ---- side navigation and contents fold on narrow screens ---- */
  function enableFolds(folds) {
    var narrow = window.matchMedia("(max-width: 56rem)");
    var mid = window.matchMedia("(max-width: 80rem)");
    function syncFolds() {
      for (var i = 0; i < folds.length; i++) {
        var q = folds[i].classList.contains("doc-toc") ? mid : narrow;
        folds[i].open = !q.matches;
        folds[i].classList.add("is-set");
      }
    }
    syncFolds();
    if (narrow.addEventListener) {
      narrow.addEventListener("change", syncFolds);
      mid.addEventListener("change", syncFolds);
    }
  }
  enableFolds(document.querySelectorAll("details.fold"));

  /* ---- search: the launcher of Beonux, loaded on first use ---- */
  var engine = null;
  var waiting = [];
  function loadEngine(then) {
    if (window.DocsFind) { if (then) then(); return; }
    if (then) waiting.push(then);
    if (engine) return;
    engine = document.createElement("script");
    engine.src = find.getAttribute("data-engine");
    engine.onload = function () { while (waiting.length) waiting.shift()(); };
    document.head.appendChild(engine);
  }
  function openFind() {
    loadEngine();
    if (!find.open) find.showModal();
    findInput.focus();
    findInput.select();
  }
  function isTyping(t) {
    return t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName));
  }
  /* Command or Control and K, and a slash where nobody is typing. */
  function opensFind(e) {
    if (e.key === "k" || e.key === "K") return e.metaKey || e.ctrlKey;
    return e.key === "/" && !isTyping(e.target) && !(e.metaKey || e.ctrlKey || e.altKey);
  }
  function enableFind() {
    document.querySelectorAll("[data-find-open]").forEach(function (opener) { opener.addEventListener("click", openFind); });
    if (/Mac|iPhone|iPad/.test(navigator.platform || "")) {
      document.querySelectorAll("[data-kbd]").forEach(function (key) { key.textContent = "\u2318 K"; });
    }
    document.addEventListener("keydown", function (e) {
      if (opensFind(e)) { e.preventDefault(); openFind(); }
    });
    document.querySelectorAll("[data-ask]").forEach(function (asker) {
      asker.addEventListener("click", function () {
        openFind();
        loadEngine(function () { window.DocsFind.ask(asker.getAttribute("data-ask")); });
      });
    });
  }
  if (findInput) enableFind();

  /* ---- copy buttons ---- */
  var live = document.createElement("p");
  live.className = "visually-hidden";
  live.setAttribute("aria-live", "polite");
  document.body.appendChild(live);

  function confirm(b, label) {
    b.textContent = labelCopied;
    live.textContent = labelCopied;
    setTimeout(function () { b.textContent = label; live.textContent = ""; }, 2000);
  }
  function copyButton(getText) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = "copy-btn";
    b.textContent = labelCopy;
    b.addEventListener("click", function () {
      if (!navigator.clipboard) return;
      navigator.clipboard.writeText(getText().replace(/\s+$/, "")).then(function () { confirm(b, labelCopy); });
    });
    return b;
  }

  /* Copy page: the Markdown copy the build script wrote beside the page. */
  function enablePageCopy(pageCopy) {
    pageCopy.addEventListener("click", function () {
      var label = pageCopy.textContent;
      fetch(pageCopy.getAttribute("data-copy-md"), { credentials: "same-origin" })
        .then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.text(); })
        .then(function (md) { return navigator.clipboard.writeText(md); })
        .then(function () { confirm(pageCopy, label); })
        .catch(function () { window.location.href = pageCopy.getAttribute("data-copy-md"); });
    });
  }
  document.querySelectorAll("[data-copy-md]").forEach(enablePageCopy);

  /* ---- code tabs: one tablist, panels hidden but for the selected ---- */
  document.querySelectorAll("[data-tabs]").forEach(buildTabs);

  function buildTab(panel, id) {
    var label = panel.querySelector(".tab-label");
    var t = document.createElement("button");
    t.type = "button";
    t.id = "tab-" + id;
    t.setAttribute("role", "tab");
    t.setAttribute("aria-controls", "panel-" + id);
    t.textContent = label ? label.textContent : String(Number(id.split("-")[1]) + 1);
    panel.id = "panel-" + id;
    panel.setAttribute("role", "tabpanel");
    panel.setAttribute("aria-labelledby", t.id);
    return t;
  }

  function buildTabs(set, n) {
    var panels = Array.from(set.querySelectorAll(".tab-panel"));
    var list = document.createElement("div");
    list.className = "tab-list";
    list.setAttribute("role", "tablist");
    var tabs = panels.map(function (panel, i) { return buildTab(panel, n + "-" + i); });
    tabs.forEach(function (tab) { list.appendChild(tab); });
    function select(idx) {
      tabs.forEach(function (tab, j) {
        tab.setAttribute("aria-selected", String(j === idx));
        tab.tabIndex = j === idx ? 0 : -1;
        panels[j].hidden = j !== idx;
      });
    }
    list.addEventListener("click", function (e) {
      var i = tabs.indexOf(e.target);
      if (i > -1) select(i);
    });
    list.addEventListener("keydown", function (e) {
      var i = tabs.indexOf(document.activeElement), step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (i < 0 || !step) return;
      i = (i + step + tabs.length) % tabs.length;
      select(i);
      tabs[i].focus();
      e.preventDefault();
    });
    // The copy button sits beside the tablist, not in it: a tablist may
    // only own tabs.
    var bar = document.createElement("div");
    bar.className = "tab-bar";
    bar.appendChild(list);
    bar.appendChild(copyButton(function () {
      var open = panels.find(function (panel) { return !panel.hidden; });
      return open ? open.querySelector("pre").textContent : "";
    }));
    set.insertBefore(bar, set.firstChild);
    set.classList.add("is-ready");
    select(0);
  }

  /* Every other code block gets a bar with its language and a copy button. */
  function codeBar(pre) {
    var wrap = document.createElement("div");
    wrap.className = "code-wrap";
    pre.parentNode.insertBefore(wrap, pre);
    var bar = document.createElement("div");
    bar.className = "code-bar";
    var code = pre.querySelector("code");
    var lang = document.createElement("span");
    lang.textContent = (code && code.getAttribute("data-lang")) || "";
    bar.appendChild(lang);
    wrap.appendChild(bar);
    wrap.appendChild(pre);
    return bar;
  }
  document.querySelectorAll(".prose pre, .term pre, .console-res pre").forEach(function (pre) {
    if (pre.closest("[data-tabs]")) return;
    var bar = pre.parentNode.querySelector(".term-bar") || codeBar(pre);
    bar.appendChild(copyButton(function () { return pre.textContent; }));
  });

  /* ---- contents: mark the section being read ---- */
  function markSections(links) {
    var byId = {};
    links.forEach(function (link) { byId[link.getAttribute("href").slice(1)] = link; });
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        links.forEach(function (link) { link.removeAttribute("aria-current"); });
        byId[entry.target.id].setAttribute("aria-current", "location");
      });
    }, { rootMargin: "0px 0px -70% 0px" });
    Object.keys(byId).forEach(function (id) {
      var target = document.getElementById(id);
      if (target) spy.observe(target);
    });
  }
  if ("IntersectionObserver" in window) markSections(Array.from(document.querySelectorAll(".toc-list a")));

  /* ---- colour scheme: system, light, dark ---- */
  /* "system" is kept as nothing at all: no attribute, and no stored value. */
  function keepTheme(next) {
    if (next === "system") root.removeAttribute("data-theme"); else root.setAttribute("data-theme", next);
    try {
      if (next === "system") localStorage.removeItem("docs-theme"); else localStorage.setItem("docs-theme", next);
    } catch (e) { /* Storage unavailable: the choice applies for this page only. */ }
  }
  function enableTheme(mode, state) {
    if (!mode || !state) return;
    var order = ["system", "light", "dark"];
    var labels = {
      system: state.textContent.trim(),
      light: mode.getAttribute("data-label-light") || "Light",
      dark: mode.getAttribute("data-label-dark") || "Dark"
    };
    function current() {
      var set = root.getAttribute("data-theme");
      return set === "light" || set === "dark" ? set : "system";
    }
    state.textContent = labels[current()];
    mode.addEventListener("click", function () {
      var next = order[(order.indexOf(current()) + 1) % order.length];
      keepTheme(next);
      state.textContent = labels[next];
    });
  }
  enableTheme(document.getElementById("mode-toggle"), document.getElementById("mode-state"));
})();

/* lang-switch:start
   The language selector every theme shares. Source:
   shared/lang-switch/lang-switch.js; `python3 scripts/lang_switch.py sync`
   copies it here. The menu is a <details> that works without script; this
   adds what a disclosure lacks: Escape closes it and returns focus to the
   toggle, and a click or tap outside closes it. Each entry also takes the
   page's own same-origin hreflang alternate, so a theme built without the
   i18n plugin (which rewrites data-lang entries) still links to this page's
   translation rather than the locale home. When the menu opens it is
   nudged sideways, if need be, to stay inside the viewport: where the
   toggle sits in a header row varies by theme and by width. */
(function langSwitch() {
  "use strict";
  var boxes = Array.prototype.slice.call(document.querySelectorAll("details.ap-lang"));
  if (!boxes.length) return;
  var alternates = {};
  document.querySelectorAll('link[rel="alternate"][hreflang]').forEach(function (link) {
    var code = (link.getAttribute("hreflang") || "").slice(0, 2).toLowerCase();
    if (!code || code === "x-" || alternates[code]) return;
    try {
      var url = new URL(link.getAttribute("href"), window.location.href);
      if (url.origin === window.location.origin) alternates[code] = url.pathname + url.search + url.hash;
    } catch (err) { /* keep the entry's own link */ }
  });
  boxes.forEach(function (box) {
    box.querySelectorAll(".ap-lang-item[data-lang]").forEach(function (item) {
      var target = alternates[item.getAttribute("data-lang")];
      if (target) item.setAttribute("href", target);
    });
  });
  function keepInView(box) {
    var menu = box.querySelector(".ap-lang-menu");
    if (!menu) return;
    menu.style.removeProperty("translate");
    if (!box.open) return;
    var rect = menu.getBoundingClientRect();
    var edge = 8;
    var shift = 0;
    if (rect.left < edge) shift = edge - rect.left;
    else if (rect.right > window.innerWidth - edge) shift = window.innerWidth - edge - rect.right;
    if (shift) menu.style.setProperty("translate", Math.round(shift) + "px 0");
  }
  boxes.forEach(function (box) {
    box.addEventListener("toggle", function () { keepInView(box); });
  });
  window.addEventListener("resize", function () { boxes.forEach(keepInView); });
  document.addEventListener("click", function (event) {
    boxes.forEach(function (box) {
      if (box.open && !box.contains(event.target)) box.open = false;
    });
  });
  document.addEventListener("keydown", function (event) {
    if (event.key !== "Escape") return;
    boxes.forEach(function (box) {
      if (!box.open) return;
      var inside = box.contains(document.activeElement);
      box.open = false;
      if (inside) {
        var toggle = box.querySelector("summary");
        if (toggle) toggle.focus();
      }
    });
  });
})();
/* lang-switch:end */

/* The opening: the laptop and the display from beonux.com, with a button that stops them. */
(function opening() {
  'use strict';

  /* A button that holds moving pictures still, and remembers that it was asked to. */
  function pauseButton(button, onChange) {
    button.hidden = false;
    button.addEventListener('click', function () {
      var paused = button.getAttribute('aria-pressed') !== 'true';
      button.setAttribute('aria-pressed', String(paused));
      onChange(paused);
    });
  }

  /* One motion drives both screens; it rests when nobody can see it. */
  function enableStage(stage) {
    var held = false;
    var seen = false;
    function settle() { stage.classList.toggle('paused', held || !seen); }
    pauseButton(stage.querySelector('.motion-toggle'), function (value) { held = value; settle(); });
    new IntersectionObserver(function (entries) { seen = entries[0].isIntersecting; settle(); }).observe(stage);
    /* The row leaves when every window is there, so that none arrives empty. The windows of the other theme wait. */
    var windows = Array.from(stage.querySelectorAll('.win img')).filter(function (image) { return getComputedStyle(image).display !== 'none'; });
    Promise.all(windows.map(function (image) {
      image.loading = 'eager';
      return image.decode().catch(function () { /* A window without its picture does not hold the others. */ });
    })).then(function () { stage.classList.add('moving'); });
  }

  var stage = document.querySelector('[data-stage]');
  var moves = window.matchMedia('(prefers-reduced-motion: no-preference)').matches;
  if (stage && moves && 'IntersectionObserver' in window) enableStage(stage);
})();
