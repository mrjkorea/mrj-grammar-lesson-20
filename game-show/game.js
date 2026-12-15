(function () {
  "use strict";

  var CAT = function () { return '<svg viewBox="0 0 140 140" aria-hidden="true"><path d="M30 52 L38 18 L62 40 Q70 37 78 40 L102 18 L110 52 Q118 74 112 94 Q100 122 70 122 Q40 122 28 94 Q22 74 30 52Z" fill="#f6a23c" stroke="#3a2a18" stroke-width="5" stroke-linejoin="round"/><path d="M42 28 L48 44 L58 37Z" fill="#ffd9b0"/><path d="M98 28 L92 44 L82 37Z" fill="#ffd9b0"/><circle cx="52" cy="75" r="6" fill="#2a2118"/><circle cx="88" cy="75" r="6" fill="#2a2118"/><path d="M64 88 Q70 96 76 88" fill="none" stroke="#3a2a18" stroke-width="5" stroke-linecap="round"/><path d="M70 80 l-6 -5 M70 80 l6 -5" stroke="#3a2a18" stroke-width="4" stroke-linecap="round"/><path d="M26 80 L44 82 M24 92 L43 91 M114 80 L96 82 M116 92 L97 91" stroke="#d97b13" stroke-width="4" stroke-linecap="round"/></svg>'; };
  var DOG = function () { return '<svg viewBox="0 0 140 140" aria-hidden="true"><path d="M35 48 Q18 28 34 22 Q50 20 52 44" fill="#b8753a" stroke="#3a2a18" stroke-width="5"/><path d="M105 48 Q122 28 106 22 Q90 20 88 44" fill="#b8753a" stroke="#3a2a18" stroke-width="5"/><ellipse cx="70" cy="75" rx="46" ry="46" fill="#d99a57" stroke="#3a2a18" stroke-width="5"/><circle cx="54" cy="68" r="5.5" fill="#2a2118"/><circle cx="86" cy="68" r="5.5" fill="#2a2118"/><ellipse cx="70" cy="88" rx="12" ry="9" fill="#3a2a18"/><path d="M70 97 Q62 108 54 100 M70 97 Q78 108 86 100" fill="none" stroke="#3a2a18" stroke-width="4" stroke-linecap="round"/></svg>'; };
  var BOOK = function () { return '<svg viewBox="0 0 140 140" aria-hidden="true"><path d="M20 32 Q45 24 70 36 Q95 24 120 32 L120 110 Q95 102 70 114 Q45 102 20 110Z" fill="#62a8d8" stroke="#23425c" stroke-width="5" stroke-linejoin="round"/><path d="M70 36 L70 114" stroke="#23425c" stroke-width="5"/><path d="M32 48 Q48 42 60 50 M32 64 Q48 58 60 66 M80 50 Q92 42 108 48 M80 66 Q92 58 108 64" stroke="#e8f6ff" stroke-width="5" fill="none" stroke-linecap="round"/></svg>'; };
  var APPLE = function () { return '<svg viewBox="0 0 140 140" aria-hidden="true"><path d="M70 38 Q44 20 26 46 Q10 76 38 108 Q56 128 70 116 Q84 128 102 108 Q130 76 114 46 Q96 20 70 38Z" fill="#e8514b" stroke="#5e1d1b" stroke-width="5"/><path d="M70 38 Q72 18 86 14" fill="none" stroke="#5b3b20" stroke-width="6" stroke-linecap="round"/><path d="M72 26 Q92 12 108 22 Q96 42 72 30Z" fill="#51a85b" stroke="#24512a" stroke-width="4"/></svg>'; };
  var PEN = function () { return '<svg viewBox="0 0 140 140" aria-hidden="true"><path d="M24 112 L38 76 L92 22 L118 48 L64 102Z" fill="#f5c84b" stroke="#4a3810" stroke-width="5" stroke-linejoin="round"/><path d="M38 76 L64 102" stroke="#4a3810" stroke-width="5"/><path d="M92 22 L118 48 L105 61 L79 35Z" fill="#e85a4f" stroke="#4a3810" stroke-width="5"/><path d="M24 112 L33 89 L47 102Z" fill="#333"/></svg>'; };
  var ICONS = { cat: CAT, dog: DOG, book: BOOK, apple: APPLE, pen: PEN };

  var QUESTIONS = [
    { icons: ["cat"], answer: "one cat", choices: ["two cat", "one cat", "one cats", "cats"] },
    { icons: ["cat", "cat"], answer: "two cats", choices: ["two cats", "two cat", "two catses", "one cats"] },
    { icons: ["dog", "dog"], answer: "two dogs", choices: ["two dog", "two dogs", "two doges", "one dog"] },
    { icons: ["book", "book", "book"], answer: "three books", choices: ["three book", "three books", "three bookes", "book"] },
    { icons: ["apple", "apple", "apple", "apple"], answer: "four apples", choices: ["four apple", "four apples", "four appleses", "one apple"] },
    { icons: ["pen", "pen", "pen"], answer: "three pens", choices: ["three pen", "three pens", "three penes", "a pen"] },
    { icons: ["dog"], answer: "one dog", choices: ["one dogs", "one dog", "dog", "two dog"] },
    { icons: ["cat", "cat", "cat"], answer: "three cats", choices: ["three cat", "three cats", "three catses", "one cat"] }
  ];

  var $ = function (id) { return document.getElementById(id); };
  var roundLabel = $("roundLabel"), pips = $("pips"), picture = $("boardPicture");
  var questionEl = $("boardQuestion"), choicesEl = $("boardChoices"), feedback = $("boardFeedback");
  var startBtn = $("showStart"), nextBtn = $("showNext"), restartBtn = $("showRestart");
  var scoreEl = $("score"), totalEl = $("total");
  var hostVideo = $("hostVideo"), girlVideo = $("girlVideo"), guyVideo = $("guyVideo");
  var hostSpeech = $("hostSpeech");

  var round = 0, score = 0, answered = false, results = [], countdownTimer = null;
  var audioSeq = 0, audio = new Audio();

  if (totalEl) totalEl.textContent = String(QUESTIONS.length);

  function setHost(name, loop) {
    var next = "game-show/media/" + name + ".mp4";
    if (hostVideo.dataset.clip !== name) {
      hostVideo.dataset.clip = name;
      hostVideo.src = next;
      hostVideo.poster = "game-show/media/" + name + ".jpg";
      hostVideo.load();
    }
    hostVideo.loop = !!loop;
    var p = hostVideo.play();
    if (p && p.catch) p.catch(function () {});
  }

  function say(name, onEnd, fallbackMs) {
    var my = ++audioSeq;
    audio.pause();
    audio.src = "game-show/audio/" + name + ".mp3";
    var done = false;
    function finish() {
      if (done || my !== audioSeq) return;
      done = true;
      if (onEnd) onEnd();
    }
    audio.onended = finish;
    var p = audio.play();
    if (p && p.catch) p.catch(function () {
      if (fallbackMs) setTimeout(finish, fallbackMs);
    });
  }

  function tone(freq, duration, type, when) {
    try {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (!window.__mrjAudioCtx) window.__mrjAudioCtx = new AC();
      var ctx = window.__mrjAudioCtx;
      var osc = ctx.createOscillator();
      var gain = ctx.createGain();
      osc.type = type || "sine";
      osc.frequency.value = freq;
      gain.gain.value = 0.06;
      osc.connect(gain); gain.connect(ctx.destination);
      var t = ctx.currentTime + (when || 0);
      osc.start(t); osc.stop(t + duration);
    } catch (e) {}
  }
  function ding() { tone(880, 0.12, "sine", 0); tone(1320, 0.22, "sine", 0.11); }
  function buzz() { tone(170, 0.32, "sawtooth", 0); }

  function paintPips(current) {
    pips.innerHTML = QUESTIONS.map(function (_, i) {
      var st = results[i];
      var cls = "pip" + (st ? " " + st : "") + (i === current && !st ? " on" : "");
      return '<span class="' + cls + '"></span>';
    }).join("");
  }

  function renderPicture(q) {
    picture.className = "board-picture count-" + q.icons.length;
    picture.innerHTML = q.icons.map(function (k) { return ICONS[k](); }).join("");
  }

  function showRound(i) {
    if (i < 0 || i >= QUESTIONS.length) return;
    round = i;
    answered = false;
    if (countdownTimer) { clearInterval(countdownTimer); countdownTimer = null; }
    var q = QUESTIONS[i];
    roundLabel.textContent = "Question " + (i + 1) + " / " + QUESTIONS.length;
    renderPicture(q);
    questionEl.textContent = "What's the piece?";
    choicesEl.innerHTML = "";
    feedback.className = "board-feedback neutral";
    feedback.textContent = "Listen to the host...";
    nextBtn.hidden = true;
    restartBtn.hidden = true;
    startBtn.hidden = true;
    paintPips(i);
    setHost("host_ask", true);
    hostSpeech.textContent = "Look at the picture. What's the piece?";
    say("ask", function () { startShoutPause(i); }, 1800);
  }

  function startShoutPause(i) {
    if (round !== i || answered) return;
    setHost("host_hush", true);
    hostSpeech.textContent = "Shhh... two seconds. Shout it!";
    feedback.className = "board-feedback neutral";
    feedback.textContent = "Home players shout first!";
    choicesEl.innerHTML = '<div class="shout-box"><span class="shout-word">SHOUT IT!</span><span class="shout-count" id="shoutCount">2</span></div>';
    var n = 2;
    countdownTimer = setInterval(function () {
      if (round !== i || answered) { clearInterval(countdownTimer); countdownTimer = null; return; }
      n -= 1;
      var c = document.getElementById("shoutCount");
      if (n > 0) { if (c) c.textContent = String(n); }
      else { clearInterval(countdownTimer); countdownTimer = null; showChoices(i); }
    }, 1000);
  }

  function showChoices(i) {
    if (round !== i || answered) return;
    setHost("host_ask", true);
    hostSpeech.textContent = "Pick the piece!";
    feedback.className = "board-feedback neutral";
    feedback.textContent = "Tap the right chunk.";
    var q = QUESTIONS[i];
    choicesEl.innerHTML = "";
    q.choices.forEach(function (c) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "choice";
      b.textContent = c;
      b.addEventListener("click", function () { choose(c, b); });
      choicesEl.appendChild(b);
    });
  }

  function reactContestant(ok, i) {
    var useGirl = i % 2 === 0;
    var v = useGirl ? girlVideo : guyVideo;
    var name = useGirl ? (ok ? "girl_yes" : "girl_no") : (ok ? "guy_yes" : "guy_no");
    v.dataset.clip = name;
    v.src = "game-show/media/" + name + ".mp4";
    v.poster = "game-show/media/" + name + ".jpg";
    v.loop = false;
    v.currentTime = 0;
    var p = v.play();
    if (p && p.catch) p.catch(function () {});
  }

  function choose(choice, btn) {
    if (answered) return;
    answered = true;
    if (countdownTimer) { clearInterval(countdownTimer); countdownTimer = null; }
    var q = QUESTIONS[round];
    var ok = choice === q.answer;
    results[round] = ok ? "good" : "bad";
    var buttons = choicesEl.querySelectorAll(".choice");
    for (var k = 0; k < buttons.length; k++) {
      var b = buttons[k];
      b.disabled = true;
      if (b.textContent === q.answer) b.classList.add("correct");
      else if (b === btn) b.classList.add("wrong");
      else b.classList.add("dim");
    }
    if (ok) {
      score += 1;
      scoreEl.textContent = String(score);
      paintPips(round);
      ding();
      setHost("host_yes", false);
      hostSpeech.textContent = "Yes! That's the piece!";
      say("correct", null, 0);
      feedback.className = "board-feedback";
      feedback.textContent = "Yes! The piece is \u201c" + q.answer + "\u201d.";
    } else {
      paintPips(round);
      buzz();
      setHost("host_no", false);
      hostSpeech.textContent = "Oh, not quite. Look at the ending.";
      say("wrong", null, 0);
      feedback.className = "board-feedback bad";
      feedback.textContent = "Not quite. The piece is \u201c" + q.answer + "\u201d.";
    }
    reactContestant(ok, round);
    if (round < QUESTIONS.length - 1) {
      nextBtn.hidden = false;
    } else {
      finishShow();
    }
  }

  function finishShow() {
    nextBtn.hidden = true;
    setTimeout(function () {
      setHost("host_yes", false);
      hostSpeech.textContent = "What a show! You found the plural s. Great job!";
      say("final", null, 0);
      questionEl.textContent = score === QUESTIONS.length ? "Perfect show!" : "Great show!";
      feedback.className = "board-feedback";
      feedback.textContent = "You got " + score + " of " + QUESTIONS.length + ". Add -s for more than one.";
      restartBtn.hidden = false;
    }, 1100);
  }

  function startShow() {
    score = 0; scoreEl.textContent = "0";
    results = []; round = 0; answered = false;
    paintPips(-1);
    startBtn.hidden = true; nextBtn.hidden = true; restartBtn.hidden = true;
    roundLabel.textContent = "Get ready";
    questionEl.textContent = "Catchphrase: Shout the piece!";
    choicesEl.innerHTML = "";
    feedback.className = "board-feedback neutral";
    feedback.textContent = "8 questions. Listen for the end of the noun.";
    renderPicture(QUESTIONS[0]);
    setHost("host_ask", true);
    hostSpeech.textContent = "Welcome to Catchphrase! Shout the piece.";
    say("intro", function () { showRound(0); }, 2600);
  }

  startBtn.addEventListener("click", startShow);
  nextBtn.addEventListener("click", function () {
    if (round < QUESTIONS.length - 1) showRound(round + 1);
  });
  restartBtn.addEventListener("click", startShow);

  // ready state before the first click
  paintPips(-1);
  picture.className = "board-picture count-2";
  picture.innerHTML = CAT() + CAT();
  hostSpeech.textContent = "Press Start. Shout the piece!";
})();
