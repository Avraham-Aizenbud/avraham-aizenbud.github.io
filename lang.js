// The site in English and in Hebrew. The address decides the language:
// the bare address is English, ?lang=he is Hebrew (?lang=en and #en are read
// as English too). The flags in the blue header switch in place and rewrite the address,
// and every link to another page of the site carries the language along.
(function () {
  "use strict";
  var DIR = { he: "rtl", en: "ltr" };
  var TAG = { he: "he", en: "en-US" };
  var DEFAULT = "en";
  var root = document.documentElement;
  // the site's pages: this site, and the home page at its old address
  var SITES = [location.origin + location.pathname.replace(/[^/]*$/, ""),
               "https://avraham-aizenbud.github.io/", "https://www.wisdom.weizmann.ac.il/~aizenr/"];
  // The English home page lives at the old address. Everything else, the
  // Hebrew home page included, lives on this site.
  var OLD_HOME = "https://www.wisdom.weizmann.ac.il/~aizenr/";
  var NEW_HOME = "https://avraham-aizenbud.github.io/";
  var atOldHome = location.hostname === "www.wisdom.weizmann.ac.il";
  var atNewHome = location.origin + "/" === NEW_HOME && /^\/(index\.html)?$/.test(location.pathname);
  function isOldHome(u) { var h = u.origin + u.pathname; return h === OLD_HOME || h === OLD_HOME + "index.html"; }
  var here = document.currentScript && document.currentScript.src;
  if (here) SITES.push(here.replace(/lang\.js(\?.*)?$/, ""));

  function fromAddress() {
    var q = new URLSearchParams(location.search).get("lang");
    if (DIR[q]) return q;
    if (location.hash === "#en") return "en";
    return DEFAULT;
  }

  // a link to a page of the site (not to a file such as a PDF)
  function sitePage(a) {
    var h = a.getAttribute("href");
    if (!h || h.charAt(0) === "#" || /^(mailto|javascript|tel):/i.test(h)) return null;
    var u;
    try { u = new URL(h, location.href); } catch (e) { return null; }
    if (!/(\/|\.html?)$/i.test(u.pathname)) return null;
    var href = u.origin + u.pathname;
    for (var i = 0; i < SITES.length; i++) if (href.indexOf(SITES[i]) === 0 || u.origin === location.origin) return u;
    return null;
  }

  function apply(lang) {
    root.lang = TAG[lang];
    root.dir = DIR[lang];
    var t = root.getAttribute("data-title-" + lang);
    if (t) document.title = t;
    document.querySelectorAll("[data-set-lang]").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-set-lang") === lang));
    });
    document.querySelectorAll("a[data-href-en]").forEach(function (a) {
      if (!a.hasAttribute("data-href-he")) a.setAttribute("data-href-he", a.getAttribute("href"));
      a.setAttribute("href", a.getAttribute("data-href-" + lang));
    });
    document.querySelectorAll("a[href]:not([data-href-en])").forEach(function (a) {
      if (a.closest(".lang-switch")) return;
      var u = sitePage(a);
      if (!u) return;
      if (isOldHome(u) || a.hasAttribute("data-home")) {
        a.setAttribute("data-home", "");
        a.setAttribute("href", lang === "he" ? NEW_HOME + "?lang=he" : OLD_HOME);
        return;
      }
      var had = u.searchParams.has("lang");
      u.searchParams.delete("lang");
      if (lang !== DEFAULT) u.searchParams.set("lang", lang);
      if (had || lang !== DEFAULT) a.setAttribute("href", u.href);
    });
    // a form of the site's search carries the language too
    document.querySelectorAll("form").forEach(function (f) {
      var i = f.querySelector('input[name="lang"]');
      if (!i) { i = document.createElement("input"); i.type = "hidden"; i.name = "lang"; f.appendChild(i); }
      i.value = lang;
      i.disabled = lang === DEFAULT;
    });
    document.dispatchEvent(new CustomEvent("langchange", { detail: lang }));
  }

  function choose(lang) {
    if (atOldHome && lang === "he") { location.href = NEW_HOME + "?lang=he"; return; }
    if (atNewHome && lang === "en") { location.href = OLD_HOME; return; }
    var url = new URL(location.href);
    url.searchParams.delete("lang");
    if (url.hash === "#en") url.hash = "";
    if (lang !== DEFAULT) url.searchParams.set("lang", lang);
    history.replaceState(null, "", url);
    apply(lang);
  }

  var IL = '<svg viewBox="0 0 33 24" aria-hidden="true"><rect width="33" height="24" fill="#fff"/><rect y="2.5" width="33" height="3" fill="#0038b8"/><rect y="18.5" width="33" height="3" fill="#0038b8"/><g fill="none" stroke="#0038b8" stroke-width="1.1"><path d="M16.5 7.6l3.4 5.9h-6.8z"/><path d="M16.5 16.4l-3.4-5.9h6.8z"/></g></svg>';
  function US() {
    var s = '<svg viewBox="0 0 60 30" aria-hidden="true"><rect width="60" height="30" fill="#b22234"/>';
    for (var r = 1; r < 13; r += 2) s += '<rect y="' + (r * 2.3077).toFixed(3) + '" width="60" height="2.308" fill="#fff"/>';
    s += '<rect width="24" height="16.154" fill="#3c3b6e"/><g fill="#fff">';
    for (var row = 0; row < 9; row++) {
      var y = (1.62 + row * 1.615).toFixed(2), even = row % 2 === 0;
      for (var c = 0; c < (even ? 6 : 5); c++) {
        s += '<circle cx="' + ((even ? 3.43 : 4.0) + c * (even ? 3.43 : 4.0)).toFixed(2) + '" cy="' + y + '" r="0.62"/>';
      }
    }
    return s + "</g></svg>";
  }
  var SWITCH = '<nav class="lang-switch" aria-label="שפה · Language">' +
    '<a href="?lang=he" data-set-lang="he" hreflang="he" lang="he" dir="rtl">' + IL + '<span>עברית</span></a>' +
    '<a href="?lang=en" data-set-lang="en" hreflang="en-US" lang="en-US" dir="ltr">' + US() + '<span>English</span></a></nav>';

  var lang = fromAddress();
  if (atOldHome && lang === "he") location.replace(NEW_HOME + "?lang=he");
  root.lang = TAG[lang];
  root.dir = DIR[lang];
  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".lang-slot").forEach(function (s) { s.innerHTML = SWITCH; });
    // the switch's own links point to this page in each language
    document.querySelectorAll(".lang-switch a").forEach(function (a) {
      var u = new URL(location.href);
      u.searchParams.delete("lang");
      if (u.hash === "#en") u.hash = "";
      if (a.getAttribute("data-set-lang") !== DEFAULT) u.searchParams.set("lang", a.getAttribute("data-set-lang"));
      if (atOldHome && a.getAttribute("data-set-lang") === "he") u = new URL(NEW_HOME + "?lang=he");
      if (atNewHome && a.getAttribute("data-set-lang") === "en") u = new URL(OLD_HOME);
      a.setAttribute("href", u.href);
    });
    apply(lang);
  });
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-set-lang]");
    if (!b || e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    lang = b.getAttribute("data-set-lang");
    choose(lang);
  });
})();
