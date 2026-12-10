/* Vieira & Marques — HeroMotionController (experimental, homologação)
   - Entrada cinematográfica (~1,5 s) com GSAP + SplitText (linhas com máscara).
   - Parallax do mouse por camada (gsap.quickTo), retorno suave à posição inicial.
   - Transição de rolagem leve (sem scroll hijacking, sem plugin extra).
   - Desliga em toque e em prefers-reduced-motion. Conteúdo fica visível sem JS.
   - ?hero=original mostra a hero original guardada no <template data-hero-original>. */
(function () {
  "use strict";
  // Carregado com async: não atrasa o DOMContentLoaded nem a saída da tela de carregamento do site.
  var base = (document.currentScript && document.currentScript.src || "").replace(/[^/]*$/, "");
  function load(src) {
    return new Promise(function (ok, fail) { var s = document.createElement("script"); s.src = src; s.onload = ok; s.onerror = fail; document.head.appendChild(s); });
  }
  var heroEl = document.querySelector("[data-cine-hero]");
  var needsMotion = heroEl && !window.matchMedia("(prefers-reduced-motion: reduce)").matches && !/[?&]hero=original/.test(location.search);
  var ready = needsMotion ? load(base + "gsap.min.js?v=3.13.0").then(function () { return load(base + "SplitText.min.js?v=3.13.0"); }) : Promise.resolve();
  ready.then(main, main);

  function main() {
  var root = document.documentElement;
  var hero = document.querySelector("[data-cine-hero]");
  if (!hero) { root.classList.remove("cine-pre"); return; }

  /* ---------- Alternância atual × experimental (homologação) ---------- */
  try {
    var q = new URLSearchParams(location.search);
    if (q.get("hero") === "original") {
      var tpl = document.querySelector("template[data-hero-original]");
      if (tpl) { hero.replaceWith(tpl.content.cloneNode(true)); root.classList.remove("cine-pre"); return; }
    }
    if (q.get("comp")) hero.setAttribute("data-comp", q.get("comp"));
  } catch (e) { /* segue com a experimental */ }

  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var finePointer = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  var cfg = {};
  try { cfg = JSON.parse(hero.getAttribute("data-cine-config") || "{}"); } catch (e) { cfg = {}; }
  var P = Object.assign({ bg: 3, light: 5, arch: 6, sculpt: 12, type: 4, portrait: 18, fg: 26 }, cfg.parallax || {});
  var layers = {};
  ["bg", "light", "arch", "sculpt", "type", "portrait", "fg"].forEach(function (k) {
    layers[k] = hero.querySelector(".cine__" + k);
  });

  function reveal() { root.classList.remove("cine-pre"); }
  if (!window.gsap || reduce) { reveal(); return; }
  var gsap = window.gsap;

  /* ---------- Entrada ---------- */
  function intro() {
    var content = hero.querySelectorAll(".lp-hero__in > *");
    var title = hero.querySelector(".lp-hero__title");
    var split = null;
    if (window.SplitText && title && !cfg.simple) {
      gsap.registerPlugin(window.SplitText);
      split = new window.SplitText(title, { type: "lines", mask: "lines", linesClass: "cine-line", aria: "auto" });
    }
    var others = Array.prototype.filter.call(content, function (el) { return el !== title; });
    var badge = others.shift();
    var ease = "expo.out";
    var tl = gsap.timeline({ defaults: { ease: ease }, onComplete: function () { if (split) split.revert(); } });

    gsap.set([layers.light, layers.sculpt, layers.type], { opacity: 0 });
    reveal();

    tl.fromTo(layers.bg, { scale: 1.04 }, { scale: 1, duration: 1.4, ease: "power2.out" }, 0)                    // 1 fundo
      .to(layers.light, { opacity: 1, duration: 0.9, ease: "power2.out" }, 0.05)                                   // 2 luz
      .fromTo(layers.arch, { scale: 1.06, yPercent: 2 }, { scale: 1, yPercent: 0, duration: 1.3 }, 0.1)             // 3 arquitetura
      .fromTo(layers.sculpt, { opacity: 0, y: 40, filter: "blur(6px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 1.1 }, 0.2) // 4 escultura
      .fromTo(layers.type, { opacity: 0, letterSpacing: "0.12em" }, { opacity: 1, letterSpacing: "0.04em", duration: 1.2, ease: "power3.out" }, 0.3); // 5 tipografia
    var word = hero.querySelector(".cine__word");
    if (word) tl.fromTo(word, { clipPath: "inset(0 50% 0 50%)" }, { clipPath: "inset(0 0% 0 0%)", duration: 1.1, ease: "power3.inOut" }, 0.3);
    tl.fromTo(layers.portrait, { y: 26, scale: 1.025 }, { y: 0, scale: 1, duration: 1.1 }, 0.45);                // 6 advogado(a)
    if (badge) tl.fromTo(badge, { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.6 }, 0.35);
    if (split && split.lines.length) tl.from(split.lines, { yPercent: 105, duration: 0.9, stagger: 0.08 }, 0.42); // 7 texto
    else if (title) tl.fromTo(title, { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.8 }, 0.42);
    tl.fromTo(others, { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.7, stagger: 0.07 }, 0.75)           // 8 CTAs
      .fromTo(hero.querySelectorAll(".cine__id"), { opacity: 0, x: 10 }, { opacity: 1, x: 0, duration: 0.6 }, 0.95);
    return tl;
  }

  /* ---------- Parallax do mouse ---------- */
  function parallax() {
    if (!finePointer) return;
    var movers = [];
    Object.keys(P).forEach(function (k) {
      var el = layers[k];
      if (!el || !P[k]) return;
      movers.push({
        amt: P[k],
        x: gsap.quickTo(el, "x", { duration: 1.1, ease: "power3.out" }),
        y: gsap.quickTo(el, "y", { duration: 1.1, ease: "power3.out" })
      });
    });
    var rect = null, active = false;
    function measure() { rect = hero.getBoundingClientRect(); }
    hero.addEventListener("pointerenter", function () { measure(); active = true; });
    hero.addEventListener("pointermove", function (e) {
      if (!active || e.pointerType !== "mouse") return;
      if (!rect) measure();
      var nx = ((e.clientX - rect.left) / rect.width - 0.5) * 2;
      var ny = ((e.clientY - rect.top) / rect.height - 0.5) * 2;
      for (var i = 0; i < movers.length; i++) { movers[i].x(-nx * movers[i].amt); movers[i].y(-ny * movers[i].amt * 0.6); }
    }, { passive: true });
    hero.addEventListener("pointerleave", function () {
      active = false;
      for (var i = 0; i < movers.length; i++) { movers[i].x(0); movers[i].y(0); }
    });
    window.addEventListener("resize", function () { rect = null; }, { passive: true });
  }

  /* ---------- Saída na rolagem: profundidade diminui e sombras dissolvem ---------- */
  function scrollFx() {
    var stage = hero.querySelector(".cine__stage");
    if (!stage) return;
    var ticking = false;
    var setStage = gsap.quickSetter(stage, "css");
    function update() {
      ticking = false;
      var r = hero.getBoundingClientRect();
      var p = Math.min(1, Math.max(0, -r.top / Math.max(1, r.height)));
      if (p <= 0 && !stage._cineTouched) return;
      stage._cineTouched = true;
      if (layers.sculpt) gsap.set(layers.sculpt, { yPercent: p * 10 });
      if (layers.type) gsap.set(layers.type, { yPercent: p * 16 });
      if (layers.portrait) gsap.set(layers.portrait, { yPercent: p * 4 });
      setStage({ opacity: 1 - p * 0.55, scale: 1 - p * 0.03 });
    }
    window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
  }

  function start() {
    intro();
    parallax();
    scrollFx();
  }
  // Espera a tela de carregamento do site sair (html.is-ready), no máximo 1,2 s.
  var started = false;
  function go() { if (!started) { started = true; start(); } }
  if (root.classList.contains("is-ready") || root.classList.contains("no-intro")) go();
  else {
    var mo = new MutationObserver(function () { if (root.classList.contains("is-ready")) { mo.disconnect(); go(); } });
    mo.observe(root, { attributes: true, attributeFilter: ["class"] });
    setTimeout(function () { mo.disconnect(); go(); }, 1200);
  }
  // Segurança: nunca deixar o conteúdo escondido.
  setTimeout(reveal, 2500);
  }
})();
