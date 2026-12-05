/* ============================================================================
   Winepress — page behaviour

   Four things, each doing one job:

     1. reveals          IntersectionObserver, one stagger, no bounce
     2. plates           photography that moves inside its crop as you scroll
     3. sequences        a pinned stage where captioned frames hand over
     4. search shortcut  "/" focuses the topbar field

   Only the scroll-linked work is frame-batched. Everything is skipped under
   prefers-reduced-motion, and re-bound after an htmx swap.
   ========================================================================== */
(function () {
    'use strict';

    var reduced = window.matchMedia &&
        window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    /* ------------------------------------------------------------ 1. reveals */
    var revealObserver = null;

    function bindReveals(scope) {
        var nodes = (scope || document).querySelectorAll('.tf-reveal:not(.is-visible)');
        if (!nodes.length) return;

        if (reduced || !('IntersectionObserver' in window)) {
            for (var i = 0; i < nodes.length; i++) nodes[i].classList.add('is-visible');
            return;
        }

        if (!revealObserver) {
            revealObserver = new IntersectionObserver(function (entries) {
                entries.forEach(function (entry, index) {
                    if (!entry.isIntersecting) return;
                    var el = entry.target;
                    el.style.transitionDelay = Math.min(index * 40, 160) + 'ms';
                    el.classList.add('is-visible');
                    revealObserver.unobserve(el);
                });
            }, { threshold: 0.06, rootMargin: '0px 0px -3% 0px' });
        }

        for (var j = 0; j < nodes.length; j++) revealObserver.observe(nodes[j]);
    }

    /* ------------------------------------------------------------- 2. plates */
    /* A tall crop that slides a few percent against the page. The image is
       120% of the frame, so there is 20% of travel to give away — enough to
       read as depth, never enough to look like a broken layout. */
    var plates = [];

    function collectPlates() {
        plates = Array.prototype.slice.call(document.querySelectorAll('.tf-plate'));
    }

    function paintPlates(vh) {
        for (var i = 0; i < plates.length; i++) {
            var el = plates[i];
            var rect = el.getBoundingClientRect();

            // off screen: skip the layout read entirely
            if (rect.bottom < -120 || rect.top > vh + 120) continue;

            // -1 when the frame is entering from below, +1 when leaving above
            var centre = rect.top + rect.height / 2;
            var p = (centre - vh / 2) / (vh / 2 + rect.height / 2);
            if (p > 1) p = 1;
            if (p < -1) p = -1;

            el.style.setProperty('--plate-y', (p * rect.height * 0.09).toFixed(1));
        }
    }

    /* ---------------------------------------------------------- 3. sequences */
    /* Each .tf-seq is a tall runway with a sticky stage. The stage height is
       one viewport, so the extra height decides how long each frame holds. */
    var sequences = [];

    function collectSequences() {
        sequences = Array.prototype.slice.call(document.querySelectorAll('.tf-seq')).map(function (root) {
            return {
                root: root,
                frames: Array.prototype.slice.call(root.querySelectorAll('.tf-seq-frame')),
                ticks: Array.prototype.slice.call(root.querySelectorAll('.tf-seq-tick')),
                current: -1
            };
        });
    }

    function paintSequences(vh) {
        for (var i = 0; i < sequences.length; i++) {
            var seq = sequences[i];
            if (!seq.frames.length) continue;

            var rect = seq.root.getBoundingClientRect();
            if (rect.bottom < 0 || rect.top > vh) continue;

            var runway = rect.height - vh;
            if (runway <= 0) runway = 1;

            var progress = (-rect.top) / runway;
            if (progress < 0) progress = 0;
            if (progress > 0.9999) progress = 0.9999;

            var index = Math.floor(progress * seq.frames.length);
            if (index === seq.current) continue;
            seq.current = index;

            for (var f = 0; f < seq.frames.length; f++) {
                seq.frames[f].classList.toggle('is-on', f === index);
            }
            for (var t = 0; t < seq.ticks.length; t++) {
                seq.ticks[t].classList.toggle('is-on', t <= index);
            }
        }
    }

    /* -------------------------------------------------------- frame batching */
    var ticking = false;

    function onFrame() {
        ticking = false;
        var vh = window.innerHeight || 1;
        paintPlates(vh);
        paintSequences(vh);
    }

    function requestFrame() {
        if (ticking) return;
        ticking = true;
        requestAnimationFrame(onFrame);
    }

    /* ------------------------------------------------------- 4. search slash */
    function bindShortcut() {
        document.addEventListener('keydown', function (event) {
            if (event.key !== '/' || event.metaKey || event.ctrlKey || event.altKey) return;

            var el = event.target;
            var tag = ((el && el.tagName) || '').toLowerCase();
            if (tag === 'input' || tag === 'textarea' || tag === 'select') return;
            if (el && el.isContentEditable) return;

            var input = document.querySelector('header form input[name="q"]');
            if (!input) return;

            event.preventDefault();
            input.focus();
            if (input.select) input.select();
        });
    }

    /* ------------------------------------------------------------- lifecycle */
    function boot(scope) {
        bindReveals(scope);
        if (reduced) return;

        collectPlates();
        collectSequences();
        requestFrame();
    }

    bindShortcut();

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', function () { boot(document); });
    } else {
        boot(document);
    }

    /* The app scrolls inside <main>, not the document, so window's scroll
       never fires. Bind the scroll container explicitly, and keep a capturing
       document listener for any page that lets the document itself scroll. */
    function bindScroll() {
        var main = document.querySelector('main');
        if (main && !main.dataset.tfScrollBound) {
            main.dataset.tfScrollBound = '1';
            main.addEventListener('scroll', requestFrame, { passive: true });
        }
    }

    bindScroll();
    document.addEventListener('scroll', requestFrame, { passive: true, capture: true });
    window.addEventListener('resize', function () {
        collectPlates();
        collectSequences();
        requestFrame();
    });

    document.body.addEventListener('htmx:afterSwap', function (event) {
        boot(event.target || document);
        bindScroll();
    });
})();
