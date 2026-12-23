// Click a column heading of a table marked data-sortable to sort by that
// column; click it again to reverse the order.
(function () {
  function key(cell) {
    var t = (cell ? cell.textContent : '').replace(/\s+/g, ' ').trim();
    var m = t.match(/^\d+(\.\d+)?/);
    return { n: m ? parseFloat(m[0]) : null, t: t.toLowerCase() };
  }
  function cmp(a, b) {
    if (a.n !== null && b.n !== null && a.n !== b.n) return a.n - b.n;
    if (a.n !== null && b.n === null) return -1;
    if (b.n !== null && a.n === null) return 1;
    return a.t.localeCompare(b.t, undefined, { numeric: true });
  }
  function setup(table) {
    var head = table.tHead ? table.tHead.rows[0] : table.rows[0];
    if (!head) return;
    var body = table.tBodies[0] || table;
    var cells = Array.prototype.slice.call(head.cells);
    cells.forEach(function (th, col) {
      th.style.cursor = 'pointer';
      th.title = 'Sort';
      th.style.position = 'relative';
      th.style.paddingTop = (parseFloat(getComputedStyle(th).paddingTop) + 14) + 'px';
      var mark = document.createElement('span');
      mark.className = 'sort-mark';
      mark.style.cssText = 'position:absolute;top:2px;left:3px;font-size:12px;line-height:1;font-weight:normal';
      mark.textContent = '\u21C5';
      th.appendChild(mark);
      th.addEventListener('click', function () {
        var dir = th.getAttribute('data-dir') === 'asc' ? 'desc' : 'asc';
        cells.forEach(function (c) {
          c.removeAttribute('data-dir');
          c.querySelector('.sort-mark').textContent = '\u21C5';
        });
        th.setAttribute('data-dir', dir);
        mark.textContent = dir === 'asc' ? '\u25B2' : '\u25BC';
        var rows = Array.prototype.slice.call(body.rows).filter(function (r) {
          return r !== head;
        });
        var full = rows.filter(function (r) { return r.cells.length === cells.length; });
        var rest = rows.filter(function (r) { return r.cells.length !== cells.length; });
        full.sort(function (a, b) {
          var c = cmp(key(a.cells[col]), key(b.cells[col]));
          return dir === 'asc' ? c : -c;
        });
        full.concat(rest).forEach(function (r) { r.parentNode.appendChild(r); });
      });
    });
  }
  function init() {
    Array.prototype.forEach.call(document.querySelectorAll('table[data-sortable]'), setup);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
