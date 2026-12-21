/* Essay Maker how-to player. One slide = one real screenshot + one warm line,
   spoken by our own Fish voice, with subtitles in the app's 15 languages. */
(function () {
  "use strict";
  var DATA = window.GRAMMAR_UNIT || { langs: ["en"], ui: {}, slides: [] };
  var LANGS = DATA.langs || ["en"];
  var SLIDES = DATA.slides || [];
  var NAMES = {
    en: "English", ko: "한국어", "zh-Hans": "简体中文", ja: "日本語", es: "Español",
    hi: "हिन्दी", de: "Deutsch", vi: "Tiếng Việt", "pt-BR": "Português",
    id: "Bahasa Indonesia", fr: "Français", ar: "العربية", tr: "Türkçe",
    it: "Italiano", pl: "Polski"
  };

  var el = function (id) { return document.getElementById(id); };
  var stage = el("stage"), shot = el("shot"), ring = el("ring"), ring2 = el("ring2");
  var cTitle = el("cTitle"), cText = el("cText"), cHint = el("cHint"), caption = el("caption");
  var playBtn = el("play"), backBtn = el("back"), nextBtn = el("next");
  var bPlay = el("bPlay"), bBack = el("bBack"), bNext = el("bNext");
  var bigPlay = el("bigPlay"), bigPlayTxt = el("bigPlayTxt");
  var count = el("count"), dots = el("dots"), langSel = el("lang");
  var hTitle = el("hTitle"), hLang = el("hLang");

  var i = 0, lang = "en", audio = new Audio(), playing = false, started = false;

  function pickLang() {
    var cands = [];
    try { cands.push(localStorage.getItem("mrj.ui.lang")); } catch (e) {}
    try {
      var k = Object.keys(localStorage).filter(function (x) { return x.indexOf("mrj-grammar-v1:") === 0 || x.indexOf("mrj-grammar-unit20:") === 0; })[0];
      if (k) cands.push((JSON.parse(localStorage.getItem(k)) || {}).lang);
    } catch (e) {}
    try { cands.push((new URLSearchParams(location.search)).get("lang")); } catch (e) {}
    for (var n = 0; n < cands.length; n++) {
      var v = cands[n];
      if (v && LANGS.indexOf(v) >= 0) return v;
    }
    return "en";
  }

  function ui(key) {
    var pack = (DATA.ui && DATA.ui[lang]) || (DATA.ui && DATA.ui.en) || {};
    return pack[key] || key;
  }

  function fillLangs() {
    langSel.innerHTML = LANGS.map(function (code) {
      return '<option value="' + code + '"' + (code === lang ? " selected" : "") + '>' + (NAMES[code] || code) + "</option>";
    }).join("");
  }

  function paintLabels() {
    hTitle.textContent = ui("howtoTitle");
    hLang.textContent = ui("language");
    bPlay.textContent = playing ? ui("pause") : ui("play");
    bBack.textContent = ui("back");
    bNext.textContent = ui("next");
    bigPlayTxt.textContent = ui("play");
    document.querySelector("#close").setAttribute("aria-label", ui("close"));
    cHint.textContent = ui("hint");
  }

  /* The picture is letterboxed inside the stage, so rings are placed on the
     picture's own rectangle, in pixels, from the percentages made on the shot. */
  function paintRings(s) {
    ring.hidden = true; ring2.hidden = true;
    if (!s.ring || !shot.clientWidth) return;
    var put = function (node, r) {
      var ir = shot.getBoundingClientRect(), sr = stage.getBoundingClientRect();
      var iw = shot.clientWidth, ih = shot.clientHeight;
      var ox = ir.left - sr.left + (ir.width - iw) / 2;
      var oy = ir.top - sr.top + (ir.height - ih) / 2;
      node.style.left = (ox + r.x / 100 * iw) + "px";
      node.style.top = (oy + r.y / 100 * ih) + "px";
      node.style.width = (r.w / 100 * iw) + "px";
      node.style.height = (r.h / 100 * ih) + "px";
      node.hidden = false;
    };
    put(ring, s.ring);
    if (s.ring2) put(ring2, s.ring2);
  }

  function layout() {
    var bar = document.querySelector(".bar");
    var ctr = document.querySelector(".controls");
    var wrap = document.querySelector(".wrap");
    var avail = window.innerHeight - (bar.offsetHeight + caption.offsetHeight + ctr.offsetHeight + 60);
    var w = Math.min(wrap.clientWidth - 4, Math.max(280, avail) * (1470 / 754));
    stage.style.width = Math.round(w) + "px";
    stage.style.height = Math.round(w * 754 / 1470) + "px";
    caption.style.width = Math.round(w) + "px";
    var s = SLIDES[i];
    if (s) paintRings(s);
  }

  function paintDots() {
    dots.innerHTML = SLIDES.map(function (s, n) {
      return '<button class="dot' + (n === i ? " on" : n < i ? " seen" : "") + '" data-n="' + n + '" aria-label="' + (n + 1) + '"></button>';
    }).join("");
  }

  function paint(keepAudio) {
    var s = SLIDES[i];
    if (!s) return;
    shot.src = s.img;
    shot.alt = s.title[lang] || s.title.en || "";
    shot.classList.remove("slide-in");
    void shot.offsetWidth;
    shot.classList.add("slide-in");
    cTitle.textContent = s.title[lang] || s.title.en || "";
    cText.textContent = s.text[lang] || s.text.en || "";
    caption.dir = lang === "ar" ? "rtl" : "ltr";
    document.documentElement.lang = lang;
    document.documentElement.dir = caption.dir;
    count.textContent = (i + 1) + " / " + SLIDES.length;
    backBtn.disabled = i === 0;
    nextBtn.disabled = i === SLIDES.length - 1;
    paintRings(s);
    paintDots();
    paintLabels();
    bigPlay.hidden = started;
    if (!keepAudio) {
      audio.pause();
      audio.src = s.audio;
      audio.currentTime = 0;
    }
    if (playing) {
      var p = audio.play();
      if (p && p.catch) p.catch(function () { playing = false; paintLabels(); });
    }
  }

  function start() {
    started = true;
    playing = true;
    bigPlay.hidden = true;
    audio.src = SLIDES[i].audio;
    var p = audio.play();
    if (p && p.catch) p.catch(function () { playing = false; paintLabels(); bigPlay.hidden = false; });
    paintLabels();
  }

  function go(n, autoplay) {
    if (n < 0 || n >= SLIDES.length) return;
    i = n;
    started = true;
    audio.pause();
    playing = !!autoplay;
    paint(false);
  }

  audio.addEventListener("ended", function () {
    if (!playing) return;
    if (i < SLIDES.length - 1) {
      i += 1;
      paint(false);
      var p = audio.play();
      if (p && p.catch) p.catch(function () { playing = false; paintLabels(); });
    } else {
      playing = false;
      paintLabels();
    }
  });

  playBtn.onclick = function () {
    if (!started) return start();
    if (playing) {
      audio.pause();
      playing = false;
      paintLabels();
    } else {
      playing = true;
      var p = audio.play();
      if (p && p.catch) p.catch(function () { playing = false; paintLabels(); });
      paintLabels();
    }
  };
  bigPlay.onclick = start;
  backBtn.onclick = function () { go(i - 1, playing); };
  nextBtn.onclick = function () { go(i + 1, playing); };
  dots.onclick = function (ev) {
    var b = ev.target.closest ? ev.target.closest(".dot") : null;
    if (b) go(Number(b.getAttribute("data-n")), playing);
  };

  shot.addEventListener("load", layout);
  window.addEventListener("resize", layout);

  langSel.onchange = function () {
    lang = langSel.value;
    paint(true);
    paintLabels();
  };

  /* The program's one globe in the top-right row is the language control; the
     parent page tells the guide here so a change lands while it is open. */
  window.addEventListener("message", function (ev) {
    var d = ev && ev.data;
    if (!d || (d.type !== "grammar-slides-lang" && d.type !== "essay-howto-lang") || !d.lang) return;
    if (LANGS.indexOf(d.lang) < 0 || d.lang === lang) return;
    lang = d.lang;
    fillLangs();
    paint(true);
    paintLabels();
  });

  document.getElementById("close").onclick = function () {
    try {
      if (window.parent && window.parent !== window) window.parent.postMessage("grammar-slides-close", "*");
      else if (history.length > 1) history.back();
      else window.location.href = "../explanation.html";
    } catch (e) { window.location.href = "../explanation.html"; }
  };

  document.addEventListener("keydown", function (ev) {
    if (ev.key === "ArrowRight") { ev.preventDefault(); go(i + 1, playing); }
    else if (ev.key === "ArrowLeft") { ev.preventDefault(); go(i - 1, playing); }
    else if (ev.key === " ") { ev.preventDefault(); playBtn.click(); }
    else if (ev.key === "Escape") { document.getElementById("close").click(); }
  });

  if (window.parent && window.parent !== window) {
    var closeBtn = document.getElementById("close");
    if (closeBtn) closeBtn.style.display = "none";
  }

  lang = pickLang();
  fillLangs();
  if (!SLIDES.length) { cText.textContent = "Slides are missing."; return; }
  i = 0;
  paint(false);
  layout();
  setTimeout(layout, 120);
})();
