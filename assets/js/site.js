/* The Evening Reel: QR codes, video player, library search. No outside services. */
(function () {
  "use strict";

  /* ---- QR codes (drawn locally with qrcode.js) ---- */
  function drawQRs() {
    if (typeof qrcode !== "function") return;
    document.querySelectorAll("[data-qr]").forEach(function (el) {
      var qr = qrcode(0, "M");
      qr.addData(el.getAttribute("data-qr"));
      qr.make();
      el.innerHTML = qr.createSvgTag({ cellSize: 4, margin: 0, scalable: true });
      el.setAttribute("title", el.getAttribute("data-qr"));
    });
  }

  /* ---- Video player (YouTube) ---- */
  function embedUrl(src, id) {
    id = encodeURIComponent(id);
    return "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1&rel=0&playsinline=1";
  }
  function setupPlayer() {
    var screen = document.querySelector("[data-screen]");
    if (!screen) return;
    var tabs = Array.prototype.slice.call(document.querySelectorAll(".vbtn[data-src]"));
    var start = screen.querySelector("[data-start]");
    var label = screen.querySelector("[data-src-name]");
    var playing = false;
    if (!tabs.length) { if (start) start.disabled = true; if (label) label.textContent = "soon"; return; }

    function active() { return tabs.filter(function (t) { return t.getAttribute("aria-pressed") === "true"; })[0] || tabs[0]; }
    function names(t) { return "on YouTube"; }
    function load() {
      var t = active();
      var f = document.createElement("iframe");
      f.src = embedUrl(t.getAttribute("data-src"), t.getAttribute("data-id"));
      f.title = screen.getAttribute("data-title") + " (" + t.textContent.trim() + " player)";
      f.setAttribute("allow", "autoplay; encrypted-media; picture-in-picture; fullscreen; web-share");
      f.setAttribute("allowfullscreen", "");
      f.setAttribute("referrerpolicy", "strict-origin-when-cross-origin");
      screen.querySelectorAll("iframe").forEach(function (old) { old.remove(); });
      if (start) start.hidden = true;
      screen.appendChild(f);
      playing = true;
    }
    if (start) start.addEventListener("click", load);
    tabs.forEach(function (t) {
      t.addEventListener("click", function () {
        tabs.forEach(function (o) { o.setAttribute("aria-pressed", o === t ? "true" : "false"); });
        if (label) label.textContent = names(t);
        if (playing) load();
      });
    });
  }

  /* ---- Did You Know? Shorts: load the vertical player only when tapped ---- */
  function setupShorts() {
    document.querySelectorAll("[data-short-id]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var f = document.createElement("iframe");
        f.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(btn.getAttribute("data-short-id")) + "?autoplay=1&rel=0&playsinline=1";
        f.title = btn.getAttribute("data-short-title") + " (YouTube Short)";
        f.setAttribute("allow", "autoplay; encrypted-media; picture-in-picture; fullscreen; web-share");
        f.setAttribute("allowfullscreen", "");
        f.setAttribute("referrerpolicy", "strict-origin-when-cross-origin");
        btn.parentNode.appendChild(f);
        btn.hidden = true;
      });
    });
  }

  /* ---- Watch on TV: reveal the instructions and QR code ---- */
  function setupTV() {
    var btn = document.querySelector("[data-tv-toggle]");
    var panel = document.getElementById("tv-panel");
    if (!btn || !panel) return;
    btn.addEventListener("click", function () {
      var open = btn.getAttribute("aria-expanded") !== "true";
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      panel.hidden = !open;
      if (open) panel.scrollIntoView({ behavior: "smooth", block: "nearest" });
    });
  }

  /* ---- Share button (phones): native share sheet, or copy the link ---- */
  function setupShare() {
    var btn = document.querySelector("[data-share]");
    if (!btn) return;
    var msg = document.querySelector("[data-share-msg]");
    var url = btn.getAttribute("data-url");
    function say(t) { if (msg) msg.textContent = t; }
    function copy() {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(function () { say("Link copied: " + url); }, function () { say(url); });
      } else { say(url); }
    }
    btn.addEventListener("click", function () {
      if (navigator.share) {
        navigator.share({ title: btn.getAttribute("data-title"), text: btn.getAttribute("data-text"), url: url })
          .catch(function (e) { if (!e || e.name !== "AbortError") copy(); });
      } else { copy(); }
    });
  }

  /* ---- Library search and genre filter ---- */
  function setupLibrary() {
    var grid = document.querySelector("[data-lib-grid]");
    if (!grid) return;
    var input = document.querySelector("[data-lib-search]");
    var chips = Array.prototype.slice.call(document.querySelectorAll(".chip"));
    var count = document.querySelector("[data-lib-count]");
    var empty = document.querySelector("[data-lib-empty]");
    var cards = Array.prototype.slice.call(grid.querySelectorAll(".card"));

    function genre() { return (location.hash || "").replace("#", ""); }
    function apply() {
      var g = genre();
      var words = (input.value || "").toLowerCase().split(/\s+/).filter(Boolean);
      var shown = 0;
      cards.forEach(function (c) {
        var hay = c.getAttribute("data-search") || "";
        var gs = " " + (c.getAttribute("data-genres") || "") + " ";
        var ok = (!g || gs.indexOf(" " + g + " ") > -1) && words.every(function (w) { return hay.indexOf(w) > -1; });
        c.hidden = !ok;
        if (ok) shown++;
      });
      chips.forEach(function (ch) { ch.setAttribute("aria-pressed", ch.getAttribute("data-genre") === g ? "true" : "false"); });
      if (count) count.textContent = shown + (shown === 1 ? " film" : " films");
      if (empty) empty.hidden = shown > 0;
    }
    chips.forEach(function (ch) {
      ch.addEventListener("click", function () {
        var g = ch.getAttribute("data-genre");
        if (g) { location.hash = g; }
        else { history.replaceState(null, "", location.pathname + location.search); apply(); }
      });
    });
    input.addEventListener("input", apply);
    window.addEventListener("hashchange", apply);

    var q = "";
    try { q = new URLSearchParams(location.search).get("q") || ""; } catch (e) {}
    if (!q) { try { q = sessionStorage.getItem("er-q") || ""; sessionStorage.removeItem("er-q"); } catch (e) {} }
    if (q) input.value = q;
    apply();
  }

  /* ---- Header search: filters in place on the library, otherwise opens it ---- */
  function setupHeaderSearch() {
    var form = document.querySelector("[data-site-search]");
    if (!form) return;
    form.addEventListener("submit", function (e) {
      var v = form.q.value.trim();
      var lib = document.querySelector("[data-lib-search]");
      if (lib) { e.preventDefault(); lib.value = v; lib.dispatchEvent(new Event("input")); lib.focus(); return; }
      try { sessionStorage.setItem("er-q", v); } catch (err) {}
    });
  }

  function init() { drawQRs(); setupPlayer(); setupShorts(); setupTV(); setupShare(); setupLibrary(); setupHeaderSearch(); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
