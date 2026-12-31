/* kit.js: small helpers for the building blocks. Load it after app.js and before the scripts block. */
(function () {
    var root = document.documentElement, charts = [];
    var LK = window.LK = {
        /* the current value of a colour token as something a canvas accepts: LK.c('--c1'), LK.c('--good', 0.2) */
        c: function (token, alpha) {
            var s = document.createElement('span');
            s.style.color = 'var(' + token + ')'; s.style.display = 'none';
            document.body.appendChild(s);
            var v = getComputedStyle(s).color; s.remove();
            if (alpha == null) return v;
            var n = v.match(/[\d.]+/g); return 'rgba(' + n[0] + ',' + n[1] + ',' + n[2] + ',' + alpha + ')';
        },
        /* draws a Chart.js chart, and draws it again when the look changes. build() returns the config.
           Keep the data outside build(). To show new data call the returned function. */
        chart: function (canvas, build) {
            var chart = null;
            function draw() {
                if (chart) chart.destroy();
                Chart.defaults.color = LK.c('--text-dim');
                Chart.defaults.borderColor = LK.c('--c-grid');
                Chart.defaults.maintainAspectRatio = false;
                Chart.defaults.plugins.legend.display = false;   /* use .lk-legend */
                chart = new Chart(canvas, build());
            }
            charts.push(draw); draw(); return draw;
        },
        onTheme: function (fn) { charts.push(fn); },             /* for canvases drawn by hand */
        open: function (id) { var d = document.getElementById(id); if (d && !d.open) d.showModal(); return d; }
    };
    new MutationObserver(function () { charts.forEach(function (f) { f(); }); })
        .observe(root, { attributes: true, attributeFilter: ['data-theme'] });

    /* the filled part of a slider follows its value */
    function fill(r) { r.style.setProperty('--p', ((r.value - r.min) / ((r.max || 100) - r.min) * 100) + '%'); }
    LK.fill = fill;                                              /* call it after a script sets .value */
    document.querySelectorAll('.lk-ctl input[type=range]').forEach(fill);
    document.addEventListener('input', function (e) { if (e.target.matches('.lk-ctl input[type=range]')) fill(e.target); });

    /* dialogs: a click on the backdrop closes; the arrow keys must not turn the lesson page below */
    document.addEventListener('click', function (e) {
        var d = e.target.closest('dialog.lk-dialog');
        if (!d) return;
        var b = d.getBoundingClientRect(), out = e.clientX < b.left || e.clientX > b.right || e.clientY < b.top || e.clientY > b.bottom;
        if (e.target.closest('[data-close]') || (e.target === d && e.detail && out)) d.close();
    });
    document.addEventListener('keydown', function (e) {
        if (document.querySelector('dialog.lk-dialog[open]') && /^(Arrow(Left|Right)|Escape)$/.test(e.key)) e.stopImmediatePropagation();
    }, true);

    /* key terms: one small panel for the whole page, in the top layer, so no card can clip it */
    var pop = document.createElement('div'), cur = null;
    pop.className = 'lk-pop'; pop.id = 'lkPop'; pop.setAttribute('popover', 'auto'); document.body.appendChild(pop);
    pop.addEventListener('toggle', function (e) { if (e.newState === 'closed' && cur) { cur.setAttribute('aria-expanded', 'false'); cur = null; } });
    document.addEventListener('click', function (e) {
        var t = e.target.closest('.lk-term'); if (!t) return;
        if (pop.matches(':popover-open')) pop.hidePopover();
        cur = t; pop.textContent = '';
        var b = document.createElement('b'); b.textContent = t.dataset.term || t.textContent;
        pop.append(b, t.dataset.def); pop.showPopover();
        t.setAttribute('aria-expanded', 'true'); t.setAttribute('aria-describedby', 'lkPop');
        var r = t.getBoundingClientRect(), w = pop.offsetWidth, h = pop.offsetHeight;
        pop.style.left = Math.max(12, Math.min(r.left, innerWidth - w - 12)) + 'px';
        pop.style.top = (r.bottom + 8 + h > innerHeight ? r.top - h - 8 : r.bottom + 8) + 'px';
    });
})();
