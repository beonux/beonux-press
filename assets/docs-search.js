/* Docs search and Ask the docs. Loaded by main.js the first time the
 * search field is used, so pages that never search never pay for it.
 *
 * Everything runs here, in the browser, against assets/search-<lang>.json,
 * which themes/docs/tools/build_search.py writes from the Markdown pages.
 * No query, keystroke or result leaves the page.
 *
 * Ranking: BM25 over heading sections. The query is folded, stripped of
 * stop words and stemmed with the rules shipped in the index (the same
 * table the build script used), then widened with misspelling repair
 * (letter trigrams), the synonym vocabulary and each term's nearest
 * neighbours from the build-time word vectors, each at a lower weight.
 *
 * Answers are extractive: sentences from the best sections, chosen by how
 * much of the question they cover, each with a link to its section. When
 * the best section covers too little of the question, the panel says the
 * docs do not answer it rather than quoting something loosely related. */
(function () {
  "use strict";

  var box = document.querySelector("[data-find]");
  if (!box) return;
  var input = box.querySelector("input");
  var panel = document.getElementById("find-panel");
  var L = box.dataset;
  var idx = null, N = 0, df = {}, vocab = [], tri = {};
  var active = -1, options = [], ask = false, timer = 0;
  var K1 = 1.2, B = 0.75;
  var ASK_WORDS = /^(how|what|why|when|where|which|who|can|does|do|is|are|should|will|comment|pourquoi|quand|ou|quel|quelle|quels|quelles|qui|est|peut|faut|dois|puis)\b/;

  function fold(s) {
    return s.toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g, "");
  }
  function stem(w) {
    var rules = idx.stem, min = idx.min;
    for (var i = 0; i < rules.length; i++) {
      var suf = rules[i][0], rep = rules[i][1];
      if (w.length > suf.length - 1 && w.slice(-suf.length) === suf && w.length - suf.length + rep.length >= min) {
        w = w.slice(0, w.length - suf.length) + rep;
        break;
      }
    }
    if (w.length > min + 1 && w.charAt(w.length - 1) === "e") w = w.slice(0, -1);
    return w;
  }
  var stopSet = {};
  function words(text) {
    var out = [], m = fold(text).match(/[a-z0-9]+/g) || [];
    for (var i = 0; i < m.length; i++) {
      var w = m[i];
      if (stopSet[w] || (w.length < 2 && !/^\d$/.test(w))) continue;
      out.push(stem(w));
    }
    return out;
  }
  function trigrams(w) {
    var s = " " + w + " ", out = [];
    for (var i = 0; i < s.length - 2; i++) out.push(s.substr(i, 3));
    return out;
  }

  function prepareIndex() {
    var i;
    for (i = 0; i < idx.stop.length; i++) stopSet[idx.stop[i]] = 1;
    N = idx.s.length;
    for (var t in idx.post) {
      df[t] = idx.post[t].length / 2;
      vocab.push(t);
      if (t.length > 3 && !/^\d+$/.test(t)) {
        var g = trigrams(t);
        for (i = 0; i < g.length; i++) (tri[g[i]] = tri[g[i]] || []).push(t);
      }
    }
  }
  function rarity(t) { return Math.log(1 + (N - df[t] + 0.5) / (df[t] + 0.5)); }

  /* Closest known term by Dice over letter trigrams, for a word the
   * index has never seen. */
  function repair(w) {
    if (w.length < 4) return null;
    var g = trigrams(w), seen = {}, best = null, bestScore = 0.5;
    for (var i = 0; i < g.length; i++) {
      var list = tri[g[i]] || [];
      for (var j = 0; j < list.length; j++) seen[list[j]] = (seen[list[j]] || 0) + 1;
    }
    for (var t in seen) {
      var d = (2 * seen[t]) / (g.length + trigrams(t).length);
      if (d > bestScore) { bestScore = d; best = t; }
    }
    return best;
  }

  function hasPrefix(t) {
    if (t.length < 3) return false;
    for (var v = 0; v < vocab.length; v++) if (vocab[v].lastIndexOf(t, 0) === 0) return true;
    return false;
  }

  /* Search as you type: a short word also finds six longer words it starts. */
  function longer(t) {
    if (t.length < 3) return [];
    return vocab.filter(function (v) { return v !== t && v.lastIndexOf(t, 0) === 0; }).slice(0, 6);
  }
  function known(t) { return idx.post[t] || idx.syn[t] || hasPrefix(t); }

  /* stem -> weight, and the stems the reader actually typed. */
  function expand(q) {
    var base = words(q), w = {}, typed = [];
    function add(t, x) { if (idx.post[t] && (w[t] || 0) < x) w[t] = x; }
    function addAll(list, x) { list.forEach(function (t) { add(t, x); }); }
    base.forEach(function (word) {
      var t = known(word) ? word : repair(word) || word;
      if (typed.indexOf(t) < 0) typed.push(t);
      add(t, 1);
      addAll(longer(t), 0.7);
      addAll(idx.syn[t] || [], 0.5);
      addAll(idx.near[t] || [], 0.25);
    });
    return { w: w, typed: typed };
  }

  /* How well each section fits, and how many of the typed words it holds. */
  function weigh(ex) {
    var score = {}, cover = {};
    Object.keys(ex.w).forEach(function (t) {
      var p = idx.post[t], f = rarity(t), typedTerm = ex.typed.indexOf(t) > -1;
      for (var i = 0; i < p.length; i += 2) {
        var s = p[i], tf = p[i + 1], len = idx.s[s].l;
        score[s] = (score[s] || 0) + ex.w[t] * f * (tf * (K1 + 1)) / (tf + K1 * (1 - B + B * len / idx.avg));
        if (typedTerm) cover[s] = (cover[s] || 0) + 1;
      }
    });
    return Object.keys(score).map(function (key) {
      var c = (cover[key] || 0) / ex.typed.length;
      return { s: +key, score: score[key] * (0.5 + 0.5 * c), cover: c };
    });
  }
  /* The best eight, and at most three of one page. */
  function rank(ex) {
    var perPage = {};
    return weigh(ex).sort(function (a, b) { return b.score - a.score; }).filter(function (one) {
      var pg = idx.s[one.s].p;
      perPage[pg] = (perPage[pg] || 0) + 1;
      return perPage[pg] <= 3;
    }).slice(0, 8);
  }

  function sentences(text) {
    return text.split(/\n|(?:[.!?](?=\s+[A-Z\u00c0-\u00dd`"\u00ab(]))/).map(function (s) {
      return s.trim();
    }).filter(function (s) { return s.length > 24; });
  }
  function sentenceScore(s, ex) {
    var seen = {}, sc = 0, ws = words(s);
    for (var i = 0; i < ws.length; i++) {
      var t = ws[i];
      if (ex.w[t] && !seen[t]) { seen[t] = 1; sc += ex.w[t] * rarity(t); }
    }
    return sc / (1 + Math.max(0, ws.length - 30) / 30);
  }

  /* The sentences of one section that may answer. The heading is context for every sentence under it. */
  function candidates(hit, h, ex) {
    var sec = idx.s[hit.s];
    return sentences(sec.x).map(function (text, i) {
      var sc = sentenceScore(text + " " + sec.t, ex) * (1 - h * 0.15) * (1 - Math.min(i, 5) * 0.03);
      return { text: text, score: sc, hit: h, pos: i };
    }).filter(function (c) { return c.score > 0 && sentenceScore(c.text, ex) > 0; });
  }
  function answer(hits, ex) {
    if (!hits.length || hits[0].cover < 0.5) return null;
    var cands = [];
    hits.slice(0, 3).forEach(function (hit, h) { cands = cands.concat(candidates(hit, h, ex)); });
    if (!cands.length) return null;
    cands.sort(function (a, b) { return b.score - a.score; });
    var least = cands[0].score * 0.45;
    var picked = cands.filter(function (c) { return c.score >= least; }).slice(0, 3);
    return picked.sort(function (a, b) { return a.hit - b.hit || a.pos - b.pos; });
  }

  /* ---- rendering: DOM nodes only, never markup from strings ---- */
  function makeElement(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  function highlight(node, text, ex) {
    var re = /[\p{L}\p{N}]+|[^\p{L}\p{N}]+/gu, m;
    while ((m = re.exec(text))) {
      var part = m[0], t = /[\p{L}\p{N}]/u.test(part) ? stem(fold(part)) : "";
      if (t && ex.w[t] >= 0.5 && !stopSet[fold(part)]) node.appendChild(makeElement("mark", null, part));
      else node.appendChild(document.createTextNode(part));
    }
  }
  function sectionUrl(sec) {
    return idx.pages[sec.p].u + (sec.a ? "#" + sec.a : "");
  }
  function snippet(sec, ex) {
    var list = sentences(sec.x), best = list[0] || sec.x, bestScore = -1;
    for (var i = 0; i < list.length; i++) {
      var sc = sentenceScore(list[i], ex);
      if (sc > bestScore) { bestScore = sc; best = list[i]; }
    }
    return best.length > 180 ? best.slice(0, 177).replace(/\s+\S*$/, "") + "\u2026" : best;
  }

  function link(cls, text, sec) {
    var a = makeElement("a", cls, text);
    a.href = sectionUrl(sec);
    return a;
  }
  function isQuestion(q) {
    return ask || /\?\s*$/.test(q) || ASK_WORDS.test(fold(q.trim())) || words(q).length >= 4;
  }

  /* The sentences of an answer, each with the number of its source. Returns the sources in that order. */
  function citeInto(body, picked, hits, ex) {
    var cited = [];
    picked.forEach(function (one) {
      var s = hits[one.hit].s;
      if (cited.indexOf(s) < 0) cited.push(s);
      var n = cited.indexOf(s) + 1;
      highlight(body, one.text.replace(/[.:]?$/, ". "), ex);
      var cite = link("find-cite", "[" + n + "]", idx.s[s]);
      cite.setAttribute("aria-label", L.sources + " " + n + ": " + idx.s[s].t);
      body.appendChild(cite);
      body.appendChild(document.createTextNode(" "));
    });
    return cited;
  }
  function sourceItem(s) {
    var sec = idx.s[s], li = makeElement("li");
    li.appendChild(link(null, idx.pages[sec.p].t + (sec.a ? " \u203a " + sec.t : ""), sec));
    return li;
  }
  function answerCard(hits, ex) {
    var picked = answer(hits, ex), card = makeElement("div", "find-answer");
    card.appendChild(makeElement("p", "find-answer-h", L.answer));
    if (!picked) {
      card.appendChild(makeElement("p", "find-answer-t", L.noAnswer));
      return card;
    }
    var body = makeElement("p", "find-answer-t"), src = makeElement("ol", "find-sources");
    citeInto(body, picked, hits, ex).forEach(function (s) { src.appendChild(sourceItem(s)); });
    card.appendChild(body);
    card.appendChild(src);
    card.appendChild(makeElement("p", "find-answer-note", L.answerNote));
    return card;
  }

  function option(sec, h, ex) {
    var page = idx.pages[sec.p], opt = link("find-opt launcher-row", null, sec);
    opt.id = "find-o-" + h;
    opt.setAttribute("role", "option");
    opt.setAttribute("aria-selected", "false");
    opt.tabIndex = -1;
    var line = makeElement("span", "find-line"), title = makeElement("span", "find-title"), snip = makeElement("span", "find-snip");
    highlight(title, sec.t, ex);
    highlight(snip, snippet(sec, ex), ex);
    line.appendChild(title);
    line.appendChild(makeElement("span", "find-where", page.g ? page.g + " \u203a " + page.t : page.t));
    opt.appendChild(line);
    opt.appendChild(snip);
    return opt;
  }
  function optionList(hits, ex) {
    var list = makeElement("ul", "find-list");
    list.id = "find-list";
    list.setAttribute("role", "listbox");
    list.setAttribute("aria-label", L.results);
    options = hits.map(function (hit, h) { return option(idx.s[hit.s], h, ex); });
    options.forEach(function (opt) {
      var item = makeElement("li");
      item.setAttribute("role", "presentation");
      item.appendChild(opt);
      list.appendChild(item);
    });
    return list;
  }

  function render(q) {
    panel.textContent = "";
    options = [];
    active = -1;
    input.removeAttribute("aria-activedescendant");
    show(!!q.trim());
    if (!q.trim()) return;
    var status = makeElement("p", "find-status");
    status.setAttribute("role", "status");
    if (!idx) { status.textContent = L.loading; panel.appendChild(status); return; }
    var ex = expand(q), hits = rank(ex);
    if (isQuestion(q)) panel.appendChild(answerCard(hits, ex));
    status.textContent = hits.length ? L.count.replace("{n}", hits.length) : L.none;
    panel.appendChild(status);
    if (!hits.length) return;
    panel.appendChild(optionList(hits, ex));
    input.setAttribute("aria-controls", "find-list");
    // Enter opens the best place at once, as in the launcher of Beonux.
    move(1);
    panel.scrollTop = 0;
  }

  function show(some) {
    panel.hidden = !some;
    input.setAttribute("aria-expanded", String(some));
  }
  function move(d) {
    if (!options.length) return;
    if (active > -1) options[active].setAttribute("aria-selected", "false");
    active = (active + d + options.length) % options.length;
    options[active].setAttribute("aria-selected", "true");
    input.setAttribute("aria-activedescendant", options[active].id);
    options[active].scrollIntoView({ block: "nearest" });
  }

  input.addEventListener("input", function () {
    clearTimeout(timer);
    timer = setTimeout(function () { render(input.value); }, 60);
  });
  input.addEventListener("keydown", function (e) {
    if (e.key === "ArrowDown") { move(1); e.preventDefault(); }
    else if (e.key === "ArrowUp") { move(-1); e.preventDefault(); }
    else if (e.key === "Enter") {
      var target = active > -1 ? options[active] : null;
      if (target) { e.preventDefault(); window.location.href = target.href; }
      else if (input.value.trim()) { e.preventDefault(); ask = true; render(input.value); }
    }
  });
  // The browser closes the launcher with Escape. A press beside it does the same.
  box.addEventListener("click", function (e) { if (e.target === box) box.close(); });
  box.addEventListener("close", function () { ask = false; });

  window.DocsFind = {
    ask: function (q) {
      ask = true;
      if (q) input.value = q;
      input.focus();
      render(input.value);
    }
  };

  fetch(L.index, { credentials: "same-origin" })
    .then(function (r) { return r.json(); })
    .then(function (d) { idx = d; prepareIndex(); if (input.value.trim()) render(input.value); })
    .catch(function () { idx = null; });
})();
