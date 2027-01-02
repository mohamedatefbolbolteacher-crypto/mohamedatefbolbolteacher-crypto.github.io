/* صور المعاينة: ما تتحمّلش غير لما تقرب من الشاشة */
(function () {
  function load(img) {
    var s = img.getAttribute('data-src');
    if (!s) return;
    img.removeAttribute('data-src');
    img.src = s;
  }
  function all(root) {
    return (root.querySelectorAll ? root.querySelectorAll('img[data-src]') : []);
  }
  if (!window.IntersectionObserver) {
    Array.prototype.forEach.call(all(document), load);
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { load(e.target); io.unobserve(e.target); }
    });
  }, { rootMargin: '300px 700px' });

  function scan(root) {
    Array.prototype.forEach.call(all(root), function (img) { io.observe(img); });
  }
  scan(document);
  if (window.MutationObserver) {
    new MutationObserver(function (ms) {
      ms.forEach(function (m) {
        Array.prototype.forEach.call(m.addedNodes, function (n) {
          if (n.nodeType !== 1) return;
          if (n.tagName === 'IMG' && n.hasAttribute('data-src')) io.observe(n);
          scan(n);
        });
      });
    }).observe(document.documentElement, { childList: true, subtree: true });
  }
})();
