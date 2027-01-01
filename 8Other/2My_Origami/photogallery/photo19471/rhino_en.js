// English for the rhinoceros pages that come from the public origami site, which is in Hebrew:
// every Hebrew text whose English is in rhino_en.json is replaced by it, and put back when the
// language returns to Hebrew. A text without English stays as it is.
(function () {
  var base = document.currentScript.src.replace(/[^/]*$/, ''), dict = null;
  window.rhinoEnglish = function () {
    if (!dict) dict = fetch(base + 'rhino_en.json').then(function (r) { return r.json(); });
    return dict;
  };
  function norm(t) { return t.replace(/\s+/g, ' ').trim(); }
  function english(D, t) {
    var k = norm(t), m;
    if (!/[\u0590-\u05FF]/.test(k)) return null;
    if (D[k]) return D[k];
    if ((m = /^(\S+)\. (.*)$/.exec(k)) && D[m[2]]) return m[1] + '. ' + D[m[2]];       // "7. text"
    if ((m = /^ציור של שלב (\S+)$/.exec(k))) return 'Drawing of step ' + (D[m[1]] || m[1]);
    return null;
  }
  // Replace the texts and labels under root; remember the Hebrew in was, a Map.
  window.rhinoTranslate = function (root, D, was) {
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), n, e;
    while ((n = w.nextNode())) { e = english(D, n.nodeValue); if (e) { was.set(n, n.nodeValue); n.nodeValue = n.nodeValue.replace(/\S[\s\S]*\S|\S/, e); } }
    var all = root.querySelectorAll ? root.querySelectorAll('[aria-label],[title],option') : [];
    [].forEach.call(all, function (el) {
      ['aria-label', 'title'].forEach(function (a) {
        var v = el.getAttribute(a); if (v && (e = english(D, v))) { was.set(el, (was.get(el) || {})); was.get(el)[a] = v; el.setAttribute(a, e); }
      });
    });
  };
  window.rhinoRestore = function (was) {
    was.forEach(function (v, n) {
      if (n.nodeType === 3) n.nodeValue = v; else for (var a in v) n.setAttribute(a, v[a]);
    });
    was.clear();
  };
})();
