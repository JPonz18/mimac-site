/* mimac.ai, the home page: the panes follow the scrolling, the film has chapters, and iPhone Duo
   folds and unfolds. The page reads the same without this file, and holds still for anyone who
   asks for less motion. */
(function () {
  "use strict";
  var root = document.documentElement, body = document.body;
  var still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };
  var clamp = function (v, a, b) { return v < a ? a : v > b ? b : v; };
  var mix = function (a, b, t) { return a + (b - a) * t; };
  var ease = function (t) { t = clamp(t, 0, 1); return t * t * t * (t * (6 * t - 15) + 10); };

  /* ---------- the film ---------- */
  var film = $("[data-film]");
  if (film) {
    var v = $("video", film), say = $(".film-say", film), play = $(".film-play", film), steps = $$(".film-steps button", film);
    var at = steps.map(function (b) { return +b.dataset.at; }), now = -1, wanted = !still, seen = true;
    var run = function () { if (wanted && seen) { var p = v.play(); if (p) p.catch(function () { film.classList.add("paused"); }); } else v.pause(); };
    var draw = function () {
      var t = v.currentTime, len = v.duration || 35.55, i = 0;
      while (i + 1 < at.length && t >= at[i + 1] - 0.05) i++;
      steps.forEach(function (b, n) { b.firstElementChild.style.setProperty("--p", n < i ? 1 : n > i ? 0 : clamp((t - at[i]) / ((at[i + 1] || len) - at[i]), 0, 1).toFixed(3)); });
      if (i !== now) { now = i; say.textContent = steps[i].dataset.say; steps.forEach(function (b, n) { if (n === i) b.setAttribute("aria-current", "step"); else b.removeAttribute("aria-current"); }); }
      if (!v.paused) requestAnimationFrame(draw);
    };
    v.addEventListener("play", function () { film.classList.remove("paused"); play.setAttribute("aria-label", "Pause the film"); draw(); });
    v.addEventListener("pause", function () { if (!wanted) { film.classList.add("paused"); play.setAttribute("aria-label", "Play the film"); } });
    v.addEventListener("seeked", draw);
    play.addEventListener("click", function () { wanted = v.paused; run(); });
    steps.forEach(function (b) { b.addEventListener("click", function () { v.currentTime = +b.dataset.at + 0.02; wanted = true; run(); }); });
    new IntersectionObserver(function (e) { seen = e[0].isIntersecting; run(); }, { threshold: 0.15 }).observe(v);
    if (still) { film.classList.add("paused"); play.setAttribute("aria-label", "Play the film"); draw(); }
  }

  /* Parts of the same film further down, each in a loop while it is on screen. */
  $$("video[data-clip]").forEach(function (c) {
    var r = c.dataset.clip.split(","), a = +r[0], b = +r[1], on = false, hold = 0;
    if (still) return;
    c.addEventListener("loadedmetadata", function () { c.currentTime = a; c.playbackRate = +(c.dataset.rate || 1); if (on) c.play().catch(function () {}); });
    c.addEventListener("timeupdate", function () {
      if (c.currentTime < b || hold) return;
      c.pause(); hold = setTimeout(function () { hold = 0; c.currentTime = a; if (on) c.play().catch(function () {}); }, 900);
    });
    new IntersectionObserver(function (e) {
      on = e[0].isIntersecting;
      if (!on) return c.pause();
      if (c.preload === "none") { c.preload = "auto"; c.load(); } else if (!hold) c.play().catch(function () {});
    }, { rootMargin: "10% 0px" }).observe(c);
  });

  if (still) return;

  /* ---------- scrolling ---------- */
  var parts = $$("[data-scene]").map(function (el) { return { el: el, frame: $(".media, .exact-stage, .seam, .pair-grid, .meet-mark, .priced", el) || el, duet: $(".duet", el), near: el.id === "pricing" ? 0.42 : 0.1 }; });
  $$(".facts").forEach(function (el) { parts.push({ el: el, frame: el, duet: null }); });
  parts.forEach(function (p) { p.el.classList.add("wait", "away"); });
  var near = new IntersectionObserver(function (es) {
    es.forEach(function (e) { var p = parts.filter(function (q) { return q.el === e.target; })[0]; p.on = e.isIntersecting; p.el.classList.toggle("away", !p.on); });
    ask();
  }, { rootMargin: "15% 0px" });
  parts.forEach(function (p) { near.observe(p.el); });
  [$(".hero2"), $(".duo")].forEach(function (el) { new IntersectionObserver(function (e) { el.classList.toggle("away", !e[0].isIntersecting); }, { rootMargin: "10% 0px" }).observe(el); });
  var arrive = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.closest(".wait") && e.target.closest(".wait").classList.remove("wait"); arrive.unobserve(e.target); } });
  }, { rootMargin: "0px 0px -18% 0px" });
  parts.forEach(function (p) { arrive.observe(p.el.classList.contains("exact") || p.el.classList.contains("two") ? $(".thirds", p.el) : $(".copy", p.el) || p.el); });

  var hero = $(".hero2"), heroDuet = $(".duet-hero"), heroCopy = $(".hero2-copy"), title = $(".duo h2");
  var asked = false;
  function ask() { if (!asked) { asked = true; requestAnimationFrame(frame); } }
  function frame() {
    asked = false;
    var h = innerHeight, y = scrollY;
    body.classList.toggle("scrolled", y > 24);
    /* The hero's words fade before the panes leave them. */
    if (y < hero.offsetHeight + 60) {
      var gone = clamp((h * 0.72 - hero.getBoundingClientRect().bottom) / (h * 0.6), 0, 1);
      heroDuet.style.setProperty("--s", (gone * 6).toFixed(3));
      heroCopy.style.opacity = innerWidth > 999 ? clamp(1.25 - gone * 3.2, 0, 1) : "";
    }
    if (title) { var tb = title.getBoundingClientRect(); title.style.setProperty("--u", ease((h * 0.98 - tb.top) / (h * 0.55)).toFixed(3)); }
    parts.forEach(function (p) {
      if (!p.on) return;
      var r = p.frame.getBoundingClientRect(), c = (r.top + r.height / 2 - h / 2) / (h / 2 + r.height / 2);   /* -1 above, 0 in the middle, 1 below */
      var off = clamp((Math.abs(c) - 0.12) / 0.8, 0, 1), come = clamp((c - (p.near || 0.1)) / 0.8, 0, 1);
      if (p.duet) p.duet.style.setProperty("--s", (p.duet.classList.contains("duet-exact") ? ease(come * 1.15) : p.duet.classList.contains("duet-price") ? ease(come) * 1.6 : off * 2.1).toFixed(3));
      if (p.frame.classList.contains("exact-stage")) p.frame.style.setProperty("--s", ease(come * 1.15).toFixed(3));
      p.el.style.setProperty("--v", (p.frame.classList.contains("media") ? clamp(c, -1, 1) : ease(come)).toFixed(4));
      p.el.style.setProperty("--w", ease(come * 1.2).toFixed(3));
    });
    duo(h);
  }
  addEventListener("scroll", ask, { passive: true });
  addEventListener("resize", ask);

  /* ---------- the hero's iPad leans towards the pointer ---------- */
  if (matchMedia("(hover: hover)").matches && film) {
    hero.addEventListener("pointermove", function (e) {
      film.style.setProperty("--mx", (e.clientX / innerWidth * 2 - 1).toFixed(3));
      film.style.setProperty("--my", (e.clientY / innerHeight * 2 - 1).toFixed(3));
    });
  }

  /* ---------- iPhone Duo ----------
     bend: how far each half has turned towards the other, in degrees; 90 is shut.
     look: the whole phone turned about its fold, so that shut it shows its outer screen.
     lean: tipped back. roll: 90 is upright, like a laptop. port: the screen drawn upright. */
  var section = $(".duo"), stage = $(".duo-stage"), rig = $(".rig"), halfL = $(".half-l"), halfR = $(".half-r"), pair = $(".duet-duo"), shade = $(".duo-shadow"), list = $$(".duo-steps li");
  var flat = { bend: 0, look: 0, lean: 0, roll: 0, port: 0, size: 1, y: 0, part: 1.5 };
  var shut = { bend: 90, look: 90, lean: 5, roll: -5, port: 0, size: 1.06, y: 0, part: 0.05 };
  var desk = { bend: 23, look: 0, lean: 31, roll: 90, port: 1, size: 0.86, y: 0.02, part: 0.7 };
  var shot = { bend: 0, look: 0, lean: 0, roll: 0, port: 0, size: 0.84, y: -0.03, part: 1.35 };
  var poses = [shut, flat, desk, desk, flat, shot, flat], last = -1;
  body.classList.add("live");
  var load = new IntersectionObserver(function (e) {
    if (!e[0].isIntersecting) return;
    load.disconnect();
    $$("[data-src]", stage).forEach(function (i) { i.src = i.dataset.src; });
    $$("[data-href]", stage).forEach(function (i) { i.setAttribute("href", i.dataset.href); });
  }, { rootMargin: "120% 0px" });
  load.observe(section);

  function duo(h) {
    var box = section.getBoundingClientRect();
    if (box.bottom < -h || box.top > h * 2) return;
    /* Which step the middle of the reading column is on, and how far to the next. */
    var line = innerWidth > 999 ? h * 0.5 : h * 0.72, u = 0;
    for (var i = 0; i < list.length; i++) {
      var r = list[i].getBoundingClientRect(), c = r.top + (innerWidth > 999 ? r.height / 2 : r.height * 0.3);
      if (c <= line) { var n = list[i + 1] && list[i + 1].getBoundingClientRect(); u = i + (n ? clamp((line - c) / (n.top - r.top), 0, 1) : 0); }
    }
    var a = Math.min(Math.floor(u), poses.length - 1), b = Math.min(a + 1, poses.length - 1), f = u - a, t = ease((f - 0.2) / 0.6), p = {};
    for (var k in flat) p[k] = mix(poses[a][k], poses[b][k], t);
    /* Opening, both halves rise before the phone has turned to face you; turning, it changes hands half way. */
    if (poses[a] === shut) p.look = 90 * Math.pow(1 - t, 1.55);
    if (poses[a].port !== poses[b].port) { p.port = ease((mix(poses[a].port, poses[b].port, t) - 0.36) / 0.28); p.lean += Math.sin(t * Math.PI) * 10; p.size -= Math.sin(t * Math.PI) * 0.2; }
    var w = stage.clientWidth, H = stage.clientHeight - 60, turned = Math.abs(p.roll) / 90;
    var fit = Math.min(w * (innerWidth > 999 ? 1 : 0.94) / mix(985, 760, turned), H * 0.8 / mix(700, 830, turned)) * p.size;
    var closed = clamp((p.look + p.bend) / 180, 0, 1);
    rig.style.transform = "translate3d(0," + (p.y * H).toFixed(1) + "px,0) scale(" + fit.toFixed(4) + ") rotateX(" + p.lean.toFixed(2) + "deg) rotateZ(" + p.roll.toFixed(2) + "deg) translateX(" + (-244 * closed).toFixed(1) + "px) rotateY(" + p.look.toFixed(2) + "deg)";
    halfL.style.transform = "rotateY(" + p.bend.toFixed(2) + "deg)";
    halfR.style.transform = "rotateY(" + (-p.bend).toFixed(2) + "deg)";
    stage.style.setProperty("--port", p.port.toFixed(3));
    stage.style.setProperty("--bend", clamp(p.bend / 45, 0, 1).toFixed(3));
    /* Shut, the two halves share the outer screen's small corners at the hinge. */
    rig.style.setProperty("--hinge", (18 * clamp((p.bend - 50) / 40, 0, 1)).toFixed(1) + "px");
    /* The panes behind it part as it opens, and turn with it. */
    pair.style.setProperty("--s", p.part.toFixed(3));
    pair.style.rotate = (p.roll * 1).toFixed(2) + "deg";
    shade.style.opacity = (0.9 - turned * 0.35).toFixed(2);
    var step = f < 0.5 ? a : b, landed = poses[a] === poses[b] || t < 0.02 || t > 0.98;
    var shown = landed ? step : -1;
    if (shown !== last) { last = shown; stage.dataset.step = shown; typing(shown === 2); }
    list.forEach(function (li, i) { li.classList.toggle("on", i === step); });
  }

  /* The last line of the note, typed on the phone's own keyboard. */
  var words = "\u2022 A lighthouse for Nana", out = $(".typed s"), key = $(".key"), timer = 0;
  var rows = { q: [0, 0], w: [1, 0], e: [2, 0], r: [3, 0], t: [4, 0], y: [5, 0], u: [6, 0], i: [7, 0], o: [8, 0], p: [9, 0], a: [0.5, 1], s: [1.5, 1], d: [2.5, 1], f: [3.5, 1], g: [4.5, 1], h: [5.5, 1], j: [6.5, 1], k: [7.5, 1], l: [8.5, 1], z: [1.5, 2], x: [2.5, 2], c: [3.5, 2], v: [4.5, 2], b: [5.5, 2], n: [6.5, 2], m: [7.5, 2] };
  function typing(on) {
    clearTimeout(timer); key.style.opacity = 0;
    if (!on) { out.textContent = words; return; }
    var n = 2; out.textContent = words.slice(0, n);
    (function next() {
      if (n >= words.length) { key.style.opacity = 0; timer = setTimeout(function () { typing(true); }, 3200); return; }
      var ch = words[n++], q = rows[ch.toLowerCase()];
      out.textContent = words.slice(0, n);
      if (q) { key.style.width = "56px"; key.style.left = (17.5 + q[0] * 64.2).toFixed(1) + "px"; key.style.top = (568 + q[1] * 81).toFixed(1) + "px"; }
      else { key.style.width = "333px"; key.style.left = "168px"; key.style.top = "811px"; }
      key.style.opacity = 1; setTimeout(function () { key.style.opacity = 0; }, 85);
      timer = setTimeout(next, 130 + Math.random() * 110);
    })();
  }
  ask();
})();
