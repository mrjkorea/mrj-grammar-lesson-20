(function () {
  "use strict";
  var PROGRAM = "grammar-lesson-20";
  var LS_BASE = "mrj.grammar.lesson20.v1";
  var DATA = null;
  var pack = { v: 1, days: {} };
  var cloud = { who: "", ready: false, loading: null, saving: false, again: false, timer: null };
  var state = { day: 1, idx: 0, selected: null, checked: false, view: "question" };

  var DAY_LABEL = { 1: "Walk", 2: "Run", 3: "Jump", 4: "Fly", 5: "Write" };
  var DAY_NOTE = {
    1: "First watch all four parts on the lesson page: the video, the comic, the audio slideshow and the game show. Then do your first 20 questions.",
    2: "Day 2 · Run. Do 20 questions. Read the whole sentence before you choose.",
    3: "Day 3 · Jump. Do 20 questions. Look for the number of things.",
    4: "Day 4 · Fly. Do 20 questions. Check the end of the noun.",
    5: "Day 5 · Write. Do 20 questions. Write the full sentence."
  };

  function $(id) { return document.getElementById(id); }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function norm(s) {
    return String(s == null ? "" : s).toLowerCase().replace(/[’‘`]/g, "'").replace(/[.!?,;:]/g, "").replace(/\s+/g, " ").trim();
  }
  function idKeyFromStudent(s) {
    var v = String(s == null ? "" : s).trim().toLowerCase().replace(/\s+/g, " ");
    return v || "guest";
  }
  function studentName() {
    try {
      var a = window.MRJSignin || window.MRJ_AUTH;
      if (!a) return "";
      if (typeof a.student === "function") return a.student() || "";
      if (typeof a.getStudent === "function") return a.getStudent() || "";
      return a.studentName || a.studentId || "";
    } catch (e) { return ""; }
  }
  function signedIn() {
    try {
      var a = window.MRJSignin || window.MRJ_AUTH;
      if (a && typeof a.isSignedIn === "function") return a.isSignedIn() === true;
    } catch (e) {}
    return !!studentName();
  }
  function authApi() {
    return window.MRJ_AUTH && window.MRJ_AUTH.loadPack && window.MRJ_AUTH.savePack ? window.MRJ_AUTH : null;
  }
  function lsKey() { return LS_BASE + ":" + idKeyFromStudent(studentName()); }

  function emptyPack() { return { v: 1, days: {} }; }
  function readLocal() {
    try {
      var raw = localStorage.getItem(lsKey());
      if (!raw) return emptyPack();
      var p = JSON.parse(raw);
      return p && typeof p === "object" ? p : emptyPack();
    } catch (e) { return emptyPack(); }
  }
  function writeLocal() {
    try { localStorage.setItem(lsKey(), JSON.stringify(pack)); } catch (e) {}
  }
  function mergePack(remote) {
    if (!remote || typeof remote !== "object" || !remote.days) return false;
    var changed = false;
    Object.keys(remote.days).forEach(function (d) {
      var r = remote.days[d]; if (!r || typeof r !== "object") return;
      var l = pack.days[d];
      if (!l || (Number(r.updated) || 0) > (Number(l.updated) || 0)) {
        pack.days[d] = r; changed = true;
      }
    });
    return changed;
  }
  function cloudPush() {
    var a = authApi(); if (!a || !signedIn() || !cloud.ready || cloud.saving) return;
    cloud.saving = true; cloud.again = false;
    a.savePack(PROGRAM, JSON.stringify(pack)).then(function (r) {
      cloud.saving = false;
      if (cloud.again) cloudPush();
    }, function () { cloud.saving = false; });
  }
  function cloudSave() {
    if (!authApi() || !signedIn()) return;
    cloud.again = true;
    if (!cloud.ready) { cloudLoad(); return; }
    if (cloud.timer) clearTimeout(cloud.timer);
    cloud.timer = setTimeout(cloudPush, 700);
  }
  function cloudLoad() {
    var a = authApi(); if (!a || !signedIn()) return Promise.resolve(false);
    var who = studentName();
    if (cloud.who !== who) { cloud.who = who; cloud.ready = false; cloud.loading = null; cloud.saving = false; cloud.again = false; }
    if (cloud.loading) return cloud.loading;
    cloud.loading = a.loadPack(PROGRAM).then(function (r) {
      if (r && r.ok) {
        var remote = {};
        try { remote = JSON.parse(r.progress_json || "{}"); } catch (e) {}
        var merged = mergePack(remote);
        cloud.ready = true;
        if (merged) { writeLocal(); renderAll(); }
        var remoteStr = JSON.stringify(remote), localStr = JSON.stringify(pack);
        if (cloud.again || localStr !== remoteStr) cloudPush();
      }
      cloud.loading = null;
      return !!cloud.ready;
    }, function () { cloud.loading = null; return false; });
    return cloud.loading;
  }
  function markWho() {
    var w = $("who"); var n = studentName();
    w.textContent = n ? ("Signed in: " + n) : "Not signed in";
  }
  ["mrj-auth", "mrj-signin", "mrj-auth-ready", "mrj-teacher"].forEach(function (ev) { document.addEventListener(ev, markWho); });
  document.addEventListener("mrj-auth-ready", function () {
    if (DATA) { reloadPackForStudent(); cloudLoad().then(function(){ renderAll(); }); }
  });

  function reloadPackForStudent() {
    pack = readLocal();
    cloud.who = studentName();
    cloud.ready = false;
    cloud.loading = null;
    markWho();
  }

  function dayQs(d) { return DATA.days[String(d)] || []; }
  function dayState(d) {
    if (!pack.days[String(d)]) pack.days[String(d)] = { answers: {}, updated: 0 };
    if (!pack.days[String(d)].answers) pack.days[String(d)].answers = {};
    return pack.days[String(d)];
  }
  function correctCount(d) {
    var ds = dayState(d), n = 0;
    Object.keys(ds.answers).forEach(function (k) { if (ds.answers[k].ok) n += 1; });
    return n;
  }
  function answeredCount(d) { return Object.keys(dayState(d).answers).length; }
  function allDone(d) { return dayQs(d).every(function (q) { return !!dayState(d).answers[q.id]; }); }

  function updateHash(day) {
    var target = "#day" + day;
    if (location.hash !== target) history.replaceState(null, "", target);
  }
  function parseHash() {
    var m = /^#day([1-5])/.exec(location.hash || "");
    return m ? Number(m[1]) : 1;
  }

  function renderTabs() {
    var box = $("dayTabs"); box.innerHTML = "";
    [1,2,3,4,5].forEach(function (d) {
      var b = document.createElement("button");
      b.type = "button"; b.className = "qday" + (d === state.day ? " active" : "") + (allDone(d) ? " done" : "");
      b.innerHTML = "Day " + d + " <small>" + DAY_LABEL[d] + " · " + answeredCount(d) + "/20</small>";
      b.addEventListener("click", function () { setDay(d); });
      box.appendChild(b);
    });
  }
  function setDay(d, keepIndex) {
    state.day = d; state.view = "question";
    var qs = dayQs(d);
    if (!keepIndex) {
      var first = qs.findIndex(function (q) { return !dayState(d).answers[q.id]; });
      state.idx = first < 0 ? qs.length - 1 : first;
    }
    state.selected = null; state.checked = false;
    updateHash(d);
    renderAll();
  }
  function renderAll() {
    updateHash(state.day);
    markWho();
    $("dayTitle").textContent = "Day " + state.day + " · " + DAY_LABEL[state.day];
    $("dayNote").textContent = DAY_NOTE[state.day];
    $("dayProgress").textContent = answeredCount(state.day) + " / 20";
    $("dayCorrect").textContent = correctCount(state.day) + " correct on first try";
    renderTabs();
    if (state.view === "summary") renderSummary();
    else renderQuestion();
  }

  function renderQuestion() {
    $("qsummary").hidden = true; $("qcard").hidden = false;
    var qs = dayQs(state.day); var q = qs[state.idx]; if (!q) return;
    var prior = dayState(state.day).answers[q.id];
    state.checked = !!prior;
    if (!prior) state.selected = null;
    $("qnum").textContent = "Question " + (state.idx + 1) + " of " + qs.length;
    $("qtype").textContent = q.type === "mc" ? "Choose" : (q.type === "fill" ? "Fill in" : "Write");
    $("qprompt").innerHTML = esc(q.prompt).replace(/____/g, '<span style="color:#f26a1b">____</span>');
    var area = $("qanswerArea");
    area.innerHTML = "";
    if (q.type === "mc") {
      var wrap = document.createElement("div"); wrap.className = "qoptions";
      var letters = ["A","B","C","D"];
      q.options.forEach(function (opt, i) {
        var b = document.createElement("button");
        b.type = "button"; b.className = "qopt"; b.dataset.opt = opt;
        b.innerHTML = '<span class="letter">' + letters[i] + '</span><span>' + esc(opt) + '</span>';
        if (prior) {
          b.disabled = true;
          if (opt === q.answer) b.classList.add("correct");
          else if (opt === prior.a && !prior.ok) b.classList.add("wrong");
        } else {
          if (state.selected === opt) b.classList.add("selected");
          b.addEventListener("click", function () {
            if (state.checked) return;
            state.selected = opt;
            wrap.querySelectorAll(".qopt").forEach(function(x){x.classList.toggle("selected", x.dataset.opt === opt);});
            $("qcheck").disabled = false;
          });
        }
        wrap.appendChild(b);
      });
      area.appendChild(wrap);
    } else {
      var inp = document.createElement("input");
      inp.type = "text"; inp.className = "qinput"; inp.id = "qinput"; inp.autocomplete = "off";
      inp.placeholder = q.type === "fill" ? "Type the word" : "Type the sentence";
      inp.value = prior ? prior.a : (state.selected || "");
      if (prior) inp.disabled = true;
      var hint = document.createElement("p"); hint.className = "qhint";
      hint.textContent = q.type === "fill" ? "Type only the missing word." : "Use the words in the right order. Add a capital letter and a full stop if you can.";
      area.appendChild(inp); area.appendChild(hint);
      inp.addEventListener("input", function () { state.selected = inp.value; $("qcheck").disabled = !inp.value.trim(); });
      if (!prior && inp.value.trim()) $("qcheck").disabled = false;
    }
    var fb = $("qfeedback"); fb.hidden = !prior;
    if (prior) {
      fb.className = "qfeedback " + (prior.ok ? "ok" : "bad");
      fb.innerHTML = prior.ok ? ("<strong>Yes!</strong> " + esc(q.answer)) : ("<strong>Not quite.</strong> The answer is <strong>" + esc(q.answer) + "</strong>.");
    } else { fb.className = "qfeedback"; fb.textContent = ""; }
    $("qcheck").hidden = !!prior;
    $("qcheck").disabled = q.type === "mc" ? !state.selected : !(area.querySelector(".qinput") && area.querySelector(".qinput").value.trim());
    var next = $("qnext"); next.hidden = !prior;
    next.textContent = state.idx >= qs.length - 1 ? "See my day →" : "Next →";
  }

  function checkCurrent() {
    var q = dayQs(state.day)[state.idx];
    var val = q.type === "mc" ? state.selected : (($("qinput") && $("qinput").value) || "");
    if (!val || !String(val).trim()) return;
    var ok = norm(val) === norm(q.answer);
    if (q.type === "mc") ok = val === q.answer;
    var ds = dayState(state.day);
    if (!ds.answers[q.id]) {
      ds.answers[q.id] = { a: String(val).trim(), ok: ok, at: Date.now() };
      ds.updated = Date.now();
      writeLocal(); cloudSave();
      if (window.MRJ_SCORES && typeof window.MRJ_SCORES.post === "function" && signedIn()) {
        try {
          window.MRJ_SCORES.post({
            program: PROGRAM, appName: "MRJ Grammar Lesson 20", source: "mrj-web",
            itemType: "grammar_question", itemId: q.id, itemPrompt: q.prompt,
            submittedAnswer: String(val).trim(), correctAnswer: q.answer, correctness: ok,
            completed: true, unitId: "unit-20", courseName: "MRJ Grammar Program",
            lessonId: "20", scoreValue: ok ? 1 : 0, scoreMax: 1,
            metadata: { day: state.day, type: q.type, rule: q.rule }
          });
        } catch (e) {}
      }
    }
    state.checked = true;
    renderAll();
  }
  function nextQuestion() {
    var qs = dayQs(state.day);
    if (state.idx >= qs.length - 1) { state.view = "summary"; renderAll(); return; }
    state.idx += 1; state.selected = null; state.checked = false; renderQuestion();
  }
  function renderSummary() {
    $("qcard").hidden = true; $("qsummary").hidden = false;
    var d = state.day; var total = dayQs(d).length; var correct = correctCount(d);
    var nextDay = d < 5 ? d + 1 : null;
    var html = "<h2>Day " + d + " complete!</h2>";
    html += "<p>You answered <strong>" + correct + " of " + total + "</strong> correctly on the first try.</p>";
    html += '<div class="qactions" style="justify-content:center">';
    html += '<button class="qbtn" type="button" id="qreview">Review answers</button>';
    if (nextDay) html += '<button class="qbtn primary" type="button" id="qnextday">Go to Day ' + nextDay + ' →</button>';
    else html += '<a class="qbtn primary" href="index.html">Back to lesson</a>';
    html += "</div>";
    $("qsummary").innerHTML = html;
    var rv = $("qreview"); if (rv) rv.addEventListener("click", function () { state.view = "question"; state.idx = 0; renderAll(); });
    var nd = $("qnextday"); if (nd) nd.addEventListener("click", function () { setDay(nextDay); });
  }

  function init() {
    markWho();
    try { pack = readLocal(); } catch (e) { pack = emptyPack(); }
    state.day = parseHash();
    $("qcheck").addEventListener("click", checkCurrent);
    $("qnext").addEventListener("click", nextQuestion);
    document.addEventListener("keydown", function (e) {
      if (e.key === "Enter" && !$("qcard").hidden) {
        if (!$("qnext").hidden) { e.preventDefault(); nextQuestion(); }
        else if (!$("qcheck").hidden && !$("qcheck").disabled) { e.preventDefault(); checkCurrent(); }
      }
    });
    fetch("unit-20-questions.json?v=20261220a").then(function (r) { return r.json(); }).then(function (data) {
      DATA = data;
      if (!pack.days) pack = emptyPack();
      markWho();
      setDay(state.day);
      if (signedIn()) cloudLoad().then(function () { renderAll(); });
    }).catch(function () {
      $("qprompt").textContent = "The question file did not load. Please refresh the page.";
    });
  }
  window.addEventListener("hashchange", function () { var d = parseHash(); if (d !== state.day) setDay(d); });
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
