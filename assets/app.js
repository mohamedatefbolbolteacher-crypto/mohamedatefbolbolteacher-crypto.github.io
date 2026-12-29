document.documentElement.classList.add('js');
(function(){
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches || /(^|[?&])static(=|&|$)/.test(location.search);
  function ar(n){ return String(n).replace(/\d/g, function(d){ return '٠١٢٣٤٥٦٧٨٩'[d]; }); }
  function countUp(el){
    if (el.dataset.done) return;
    el.dataset.done = '1';
    var target = parseInt(el.dataset.count, 10) || 0, t0 = performance.now(), dur = 620;
    if (reduce){ el.textContent = ar(target); return; }
    function step(t){
      var p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3);
      el.textContent = ar(Math.round(target * e));
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  var reveals = document.querySelectorAll('.reveal');
  for (var i = 0; i < reveals.length; i++){
    var sib = reveals[i].parentElement ? Array.prototype.indexOf.call(reveals[i].parentElement.children, reveals[i]) : 0;
    reveals[i].style.setProperty('--i', Math.min(sib < 0 ? 0 : sib, 6));
  }
  // safety net: never leave content hidden (screenshots, slow devices, deep links)
  setTimeout(function(){
    var all = document.querySelectorAll('.reveal:not(.in)');
    for (var z = 0; z < all.length; z++) all[z].classList.add('in');
  }, 1800);
  if (reduce || !('IntersectionObserver' in window)){
    for (var j = 0; j < reveals.length; j++) reveals[j].classList.add('in');
    var all = document.querySelectorAll('[data-count]');
    for (var k = 0; k < all.length; k++) all[k].textContent = ar(parseInt(all[k].dataset.count, 10) || 0);
  } else {
    var io = new IntersectionObserver(function(entries){
      entries.forEach(function(en){
        if (!en.isIntersecting) return;
        en.target.classList.add('in');
        io.unobserve(en.target);
        var cs = en.target.querySelectorAll('[data-count]');
        for (var c = 0; c < cs.length; c++) countUp(cs[c]);
        if (en.target.hasAttribute('data-count')) countUp(en.target);
      });
    }, {threshold: .12, rootMargin: '0px 0px -6% 0px'});
    for (var r = 0; r < reveals.length; r++) io.observe(reveals[r]);
    var io2 = new IntersectionObserver(function(entries){
      entries.forEach(function(en){
        if (!en.isIntersecting) return;
        countUp(en.target); io2.unobserve(en.target);
      });
    }, {threshold: .5});
    var nums = document.querySelectorAll('[data-count]');
    for (var n = 0; n < nums.length; n++){ if (!nums[n].closest('.reveal')) io2.observe(nums[n]); }
  }
})();

// lightbox for preview sample pages
document.addEventListener('click', function(e){
  var img = e.target.closest('.prev-imgs img');
  if(!img) return;
  var ov = document.createElement('div');
  ov.style.cssText='position:fixed;inset:0;background:rgba(8,26,48,.94);z-index:200;display:grid;place-items:center;padding:20px;cursor:zoom-out';
  var im = document.createElement('img');
  im.src = img.src; im.style.cssText='max-width:100%;max-height:92vh;border-radius:8px;box-shadow:0 20px 60px rgba(0,0,0,.5)';
  ov.appendChild(im); document.body.appendChild(ov);
  ov.addEventListener('click', function(){ ov.remove(); });
});

// for local checks: ?scroll=NNN renders the page shifted to that offset
(function(){
  var m = /[?&]scroll=(\d+|max)/.exec(location.search);
  if (!m) return;
  var y = (m[1] === 'max') ? Math.max(0, document.body.scrollHeight - window.innerHeight) : parseInt(m[1], 10);
  function go(){ document.body.style.transform = 'translateY(-' + y + 'px)'; }
  if (document.readyState === 'complete') go();
  else window.addEventListener('load', function(){ go(); setTimeout(go, 80); });
})();

// back to top
(function(){
  var b = document.getElementById('totop');
  if (!b) return;
  function upd(){ b.classList.toggle('show', window.scrollY > 700); }
  window.addEventListener('scroll', upd, {passive:true});
  upd();
  b.addEventListener('click', function(e){
    e.preventDefault();
    window.scrollTo({top:0, behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
  });
})();

// accordions: one guaranteed toggle per click (also for synthetic clicks)
document.addEventListener('click', function (e) {
  var t = e.target;
  var s = t && t.closest ? t.closest('.t1acc > summary') : null;
  if (!s) return;
  e.preventDefault();
  var d = s.parentNode;
  d.open = !d.open;
});
