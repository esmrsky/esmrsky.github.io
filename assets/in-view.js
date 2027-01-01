/* Loops that run only while someone can see them.

   An element marked data-inview gets the class "in-view" once half of it is on screen
   (or once it fills half the window), and loses it when it has left completely. The
   page's own CSS hangs its motion on that class, in one of two ways:

     .thing.in-view .part { animation: … infinite }              starts again at the first
                                                                 frame on each visit
     .thing:not(.in-view) .part { animation-play-state: paused }  waits where it was

   data-inview="once" keeps the class after the first time. This file ships no styles. */
(function () {
  function init() {
    var els = document.querySelectorAll('[data-inview]');
    if (!els.length) return;
    if (!('IntersectionObserver' in window)) {
      els.forEach(function (el) { el.classList.add('in-view'); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        var win = e.rootBounds ? e.rootBounds.height : window.innerHeight;
        if (e.isIntersecting && (e.intersectionRatio >= .5 || e.intersectionRect.height >= win * .5)) {
          e.target.classList.add('in-view');
          if (e.target.getAttribute('data-inview') === 'once') io.unobserve(e.target);
        } else if (!e.isIntersecting) {
          e.target.classList.remove('in-view');
        }
      });
    }, { threshold: [0, .25, .5, .75] });
    els.forEach(function (el) { io.observe(el); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
