/* Reading view: contents, progress and place in a lecture, a lab guide or a solution, callouts, pictures, typeface and size, listening.
   Listens to two events of lesson_base.html: 'lesson:tab' (a tab was opened) and 'lesson:content' (its text
   is in the page). The side panel for linked documents gets the same text rules, without the contents. */
(function () {
    'use strict';
    var main = document.querySelector('.content-main');
    if (!main) return;

    var WORDS_PER_MINUTE = 230;
    var LABELS = {
        'security angle': 'security', 'takeaway': 'takeaway', 'key takeaway': 'takeaway',
        'warning': 'warning', 'note': 'info', 'tip': 'tip'
    };
    var sides = {};                 // per tab: what buildSide() returned
    var places = {};                // per tab: how far the learner had scrolled
    var current = 'explore';

    function make(tag, cls, text) {
        var e = document.createElement(tag);
        if (cls) e.className = cls;
        if (text != null) e.textContent = text;
        if (tag === 'button') e.type = 'button';
        return e;
    }

    /* ── The scroller: .content-main on a desktop, the window on a phone ── */
    function windowScrolls() { return getComputedStyle(main).overflowY === 'visible'; }
    function getPlace() { return windowScrolls() ? window.scrollY : main.scrollTop; }
    function setPlace(y, smooth) {
        var calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        (windowScrolls() ? window : main).scrollTo({ top: y, behavior: smooth && !calm ? 'smooth' : 'instant' });
    }
    function viewTop() {            // the first line that is not covered by a bar
        var side = sides[current], narrow = window.innerWidth < 1400;
        var top = windowScrolls() ? parseFloat(getComputedStyle(document.body).paddingTop) || 0 : main.getBoundingClientRect().top;
        return top + (narrow && side ? side.box.offsetHeight : 0);
    }
    function viewHeight() { return windowScrolls() ? window.innerHeight : main.clientHeight; }

    /* ── Text: callouts, code blocks, pictures ── */
    function labelOf(p) {           // 'security', 'takeaway', … when the paragraph opens with such a label
        var b = p && p.tagName === 'P' ? p.firstElementChild : null;
        if (!b || b.tagName !== 'STRONG') return null;
        for (var n = p.firstChild; n !== b; n = n.nextSibling) if (n.textContent.trim()) return null;
        return LABELS[b.textContent.trim().replace(/\s*:$/, '').toLowerCase()] || null;
    }

    function splitCallouts(root) {  // Markdown joins two quotes that follow each other: give each label its own box
        root.querySelectorAll('blockquote').forEach(function (q) {
            Array.prototype.slice.call(q.children, 1).forEach(function (p) {
                if (!labelOf(p)) return;
                var host = p.parentNode, next = document.createElement('blockquote');
                host.parentNode.insertBefore(next, host.nextSibling);
                while (p.nextSibling) next.appendChild(p.nextSibling);
                next.insertBefore(p, next.firstChild);
            });
        });
    }

    function markCallouts(root) {
        splitCallouts(root);
        root.querySelectorAll('blockquote').forEach(function (q) {
            var p = q.firstElementChild, b = p && p.tagName === 'P' ? p.firstElementChild : null;
            if (!b || b.tagName !== 'STRONG' || q.classList.contains('rd-note')) return;
            for (var n = p.firstChild; n !== b; n = n.nextSibling) if (n.textContent.trim()) return;
            var words = b.textContent.trim(), kind = LABELS[words.replace(/\s*:$/, '').toLowerCase()];
            if (!kind) return;
            words = words.replace(/\s*:$/, '');
            b.textContent = words;
            b.className = 'rd-note-label';
            b.appendChild(make('span', 'rd-colon', ': '));     // for print and copy only
            var rest = b.nextSibling;
            if (rest && rest.nodeType === 3) rest.textContent = rest.textContent.replace(/^\s*:?\s*/, '');
            if (rest && rest.nodeName === 'BR') rest.remove();
            q.classList.add('rd-note', 'rd-' + kind);
            if (kind === 'security') { var weave = make('i'); weave.setAttribute('aria-hidden', 'true'); q.appendChild(weave); }
        });
    }

    function frameCode(root) {      // the copy button must not scroll away with a long line
        root.querySelectorAll('pre').forEach(function (pre) {
            if (pre.parentElement.classList.contains('rd-code')) return;
            var box = make('div', 'rd-code');
            pre.replaceWith(box);
            box.appendChild(pre);
            var btn = pre.querySelector('.code-block-copy');
            if (btn) box.appendChild(btn);
            pre.tabIndex = 0;       // so that the arrow keys can scroll it
        });
    }

    function markPicture(img) {     // drawn on white or on black? only for a picture without a twin
        function look() {
            if (!img.naturalWidth) return;
            try {
                var w = img.naturalWidth, h = img.naturalHeight, c = document.createElement('canvas');
                c.width = 4; c.height = 1;
                var x = c.getContext('2d');
                [[2, 2], [w - 4, 2], [2, h - 4], [w - 4, h - 4]].forEach(function (p, i) { x.drawImage(img, p[0], p[1], 2, 2, i, 0, 1, 1); });
                var d = x.getImageData(0, 0, 4, 1).data, light = 0, dark = 0;
                for (var i = 0; i < 16; i += 4) {
                    var v = (d[i] + d[i + 1] + d[i + 2]) / 3;
                    if (d[i + 3] < 128 || v > 215) light++; else if (v < 60) dark++;
                }
                if (light >= 3) img.classList.add('rd-paper');
                if (dark >= 3) img.classList.add('rd-ink');
            } catch (e) { /* a picture of another site cannot be read: leave it as it is */ }
        }
        if (img.complete) look(); else img.addEventListener('load', look, { once: true });
    }

    function dress(root, inDrawer) {
        markCallouts(root);
        frameCode(root);
        root.querySelectorAll('.lecture-visual img:not([data-look])').forEach(markPicture);
        if (inDrawer) {             // an old "!important" rule shows every picture in the panel, so hide the one around it
            root.querySelectorAll('img[data-look]').forEach(function (img) {
                if (img.parentElement.hasAttribute('data-look')) return;
                var s = make('span'); s.dataset.look = img.dataset.look;
                img.replaceWith(s); s.appendChild(img);
            });
        }
        var first = Array.prototype.find.call(root.children, function (e) { return !/^(H1|HR)$/.test(e.tagName); });
        if (first) first.classList.add('rd-first');
    }

    function goTo(target, y) {
        setPlace(getPlace() + y - viewTop() - 10, true);
        if (target) { target.tabIndex = -1; target.focus({ preventScroll: true }); }
    }

    /* ── What the contents list shows ── */
    function headings(panel) {
        return Array.prototype.map.call(panel.querySelectorAll('.md-content h2[id]'), function (h) {
            return { title: h.textContent.trim(), el: h, y: function () { return h.getBoundingClientRect().top; } };
        });
    }

    function codeSections(panel) {  // the "TASK 1 — …" lines of a solution, else its other section marks
        var pre = panel.querySelector('pre'), code = pre && pre.querySelector('code');
        if (!code) return [];
        var lines = (panel.dataset.raw || '').replace(/\n$/, '').split('\n'), tasks = [], marks = [], seen = {};
        lines.forEach(function (line, i) {
            var m = line.match(/^(?:#[\s─=-]*|\s*print\(\s*f?["'](?:\\n)*[\s=-]*)TASK\s+(\d+\w?)\s*(\(bonus\))?\s*[—–:-]+\s*(.+?)[\s─=-]*(?:["']\s*\))?$/i);
            if (m) {
                if (!seen[m[1]]) tasks.push({ title: 'Task ' + m[1] + ': ' + m[3] + (m[2] ? ' (bonus)' : ''), line: i });
                seen[m[1]] = true;
                return;
            }
            m = line.match(/^#\s*[─=-]{2,}\s*([^─=\s-].*?)[\s─=-]*$/) || line.match(/##SECTION:(.+?)##/);
            if (m) marks.push({ title: m[1].replace(/\s*\([^)]*\)$/, ''), line: i });
        });
        return (tasks.length ? tasks : marks).map(function (s) {
            s.el = null;
            s.y = function () { var r = code.getBoundingClientRect(); return r.top + r.height * s.line / lines.length; };
            return s;
        });
    }

    function readingTime(panel) {
        var copy = panel.querySelector('.md-content').cloneNode(true);
        copy.querySelectorAll('pre, .code-block-copy, h1').forEach(function (e) { e.remove(); });
        var words = copy.textContent.split(/\s+/).filter(Boolean).length;
        return Math.max(1, Math.round(words / WORDS_PER_MINUTE)) + ' min read';
    }

    /* ── The contents, the menu and the way back to the top ── */
    function popup(button, box, onToggle) {     // opens at its button; a click elsewhere or Escape closes it
        function set(open) { button.setAttribute('aria-expanded', open); onToggle(open); }
        set(false);
        button.addEventListener('click', function () { set(button.getAttribute('aria-expanded') !== 'true'); });
        document.addEventListener('click', function (e) { if (button.getAttribute('aria-expanded') === 'true' && !button.contains(e.target) && !box.contains(e.target)) set(false); });
        window.addEventListener('keydown', function (e) {
            if (e.key !== 'Escape' || button.getAttribute('aria-expanded') !== 'true' || !button.offsetParent) return;
            e.stopImmediatePropagation(); e.preventDefault();       // else the page would go back to Explore
            set(false); button.focus();
        }, true);
        return function () { set(false); };
    }

    function buildMenu(panel) {
        var wrap = make('div', 'rd-menu'), btn = make('button', 'rd-menu-btn'), pop = make('div', 'rd-pop'), label = make('span', '', 'Save');
        label.appendChild(make('span', 'rd-more', ' or print'));
        btn.append(label, make('span', 'rd-chev'));
        var close = popup(btn, pop, function (open) { pop.hidden = !open; });
        // an edition of the site without these actions gets no menu
        var actions = [['Download as Markdown', 'downloadTabMd'], ['Save as PDF', 'downloadTabPdf'], ['Print', 'printTabMd']].filter(function (a) { return typeof window[a[1]] === 'function'; });
        if (!actions.length) return null;
        actions.forEach(function (a) {
            var b = make('button', '', a[0]);
            b.addEventListener('click', function () {
                if (a[1] !== 'downloadTabPdf') close();
                window[a[1]](panel.id);
            });
            pop.appendChild(b);
            if (a[1] !== 'downloadTabPdf') return;
            // lesson_base.html reports the progress of the PDF on the old button, which is hidden: say it here
            var old = panel.querySelector('.tab-md-pdf');
            if (old) new MutationObserver(function () {
                b.disabled = old.disabled;
                b.textContent = !old.disabled ? a[0] : /Saved/.test(old.textContent) ? 'PDF saved' : 'Preparing the PDF';
            }).observe(old, { attributes: true, childList: true });
        });
        wrap.appendChild(btn); wrap.appendChild(pop);
        return wrap;
    }

    function buildSide(key, panel, isCode) {
        var items = isCode ? codeSections(panel) : headings(panel);
        if (items.length < 2) items = [];
        var name = isCode ? 'In this script' : key === 'build' ? 'In this lab' : 'In this lecture';
        var box = make('aside', 'rd-side' + (items.length ? '' : ' is-bare'));
        box.setAttribute('aria-label', name);
        var head = make('div', 'rd-head'), body = make('nav', 'rd-body'), list = make('ol', 'rd-list'), foot = make('div', 'rd-foot');
        head.appendChild(make('span', 'rd-title', name));
        var count = (panel.dataset.raw || '').replace(/\n$/, '').split('\n').length;
        var time = isCode ? count + ' lines' : readingTime(panel);
        head.appendChild(make('span', 'rd-time', time));
        body.dataset.time = time;

        var toggle = make('button', 'rd-toggle'), nr = make('small'), now = make('span');
        toggle.append(nr, now, make('i', 'rd-chev'));
        body.setAttribute('aria-label', name);
        var closeList = popup(toggle, body, function (open) { box.classList.toggle('is-open', open); });
        items.forEach(function (it) {
            var li = make('li'), a = make('a', '', it.title);
            a.href = '#' + (it.el ? it.el.id : key);
            a.addEventListener('click', function (e) {
                e.preventDefault(); closeList(); goTo(it.el, it.y());
                if (listen && it.el) listen.jump(it.el);
            });
            it.link = a; li.appendChild(a); list.appendChild(li);
        });
        if (items.length) body.appendChild(list);

        var top = make('button', 'rd-top', 'Back to top');
        top.hidden = true;
        top.addEventListener('click', function () { setPlace(windowScrolls() ? startOfTab() : 0, true); });
        var listen = isCode ? null : buildListen(key, panel, box, name), menu = isCode ? null : buildMenu(panel);
        if (listen) foot.appendChild(listen.wrap);
        if (!isCode) foot.appendChild(buildText());
        if (menu) foot.appendChild(menu);
        foot.appendChild(top);
        box.append(head, toggle, body, foot, make('span', 'rd-bar-line'));
        panel.insertBefore(box, panel.firstChild);
        panel.classList.add('rd');
        return { box: box, panel: panel, items: items, list: list, body: body, nr: nr, now: now, top: top, at: -1 };
    }

    function update() {
        var s = sides[current];
        if (!s || !s.box.offsetParent) return;
        var from = viewTop(), h = viewHeight(), panel = s.panel.getBoundingClientRect();
        var bottom = windowScrolls() ? window.innerHeight : main.getBoundingClientRect().bottom;
        var end = panel.bottom <= bottom + 4;
        var way = panel.height - (bottom - from), part = end ? 1 : Math.min(1, Math.max(0, (from - panel.top) / Math.max(1, way)));
        s.box.style.setProperty('--rd-part', part.toFixed(4));
        s.box.classList.toggle('is-stuck', panel.top < from - s.box.offsetHeight - 1);
        s.top.hidden = from - panel.top < 2 * h;
        if (!s.items.length) return;

        var line = from + Math.min(120, h * 0.25), ys = s.items.map(function (it) { return it.y(); }), at = 0;
        ys.forEach(function (y, i) { if (y <= line) at = i; });
        if (end && way > 0) at = ys.length - 1;
        var next = at + 1 < ys.length ? ys[at + 1] : panel.bottom;
        var within = end ? 1 : Math.min(1, Math.max(0, (line - ys[at]) / Math.max(1, next - ys[at])));
        var li = s.items[at].link.parentElement, stop = at + 1 < ys.length ? li.nextElementSibling.offsetTop + 16 : s.list.offsetHeight;
        s.list.style.setProperty('--rd-fill', Math.round(end && at === ys.length - 1 ? s.list.offsetHeight : li.offsetTop + 16 + within * (stop - li.offsetTop - 16)) + 'px');
        if (at === s.at) return;
        if (s.at >= 0) s.items[s.at].link.removeAttribute('aria-current');
        s.at = at;
        s.items[at].link.setAttribute('aria-current', 'location');
        s.nr.textContent = (at + 1) + ' of ' + ys.length;
        s.now.textContent = s.items[at].title;
        // keep the mark in sight when the list itself is longer than the window
        if (s.body.scrollHeight > s.body.clientHeight) s.body.scrollTop = li.offsetTop - s.body.clientHeight / 2;
    }

    /* ── Text: a typeface and a size for reading ──
       The choice holds for every lecture and lab guide of the site and is kept in this browser. The typefaces are
       the site's own or ones a computer already has, so nothing is loaded for them. */
    var FACES = [       // key, name, font stack ('' is the site's own), and how large it looks next to the site's own
        ['sans', 'Sans', '', 1],
        ['serif', 'Serif', "Charter, 'Iowan Old Style', Georgia, 'Noto Serif', serif", 1.02],
        ['wide', 'Wide', "'Atkinson Hyperlegible', Verdana, 'DejaVu Sans', Tahoma, sans-serif", 0.93],
        ['mono', 'Mono', "'JetBrains Mono', ui-monospace, 'Cascadia Mono', Consolas, monospace", 0.9]
    ];
    var SIZES = [0.9, 1, 1.12, 1.25, 1.4];
    var textPrefs = stored('portalText'), textViews = [];

    function stored(name) {
        try { return JSON.parse(window.localStorage.getItem(name)) || {}; } catch (e) { return {}; }
    }
    function keep(name, value) {
        try { window.localStorage.setItem(name, JSON.stringify(value)); } catch (e) { }
    }
    function faceNow() { return FACES.filter(function (f) { return f[0] === textPrefs.face; })[0] || FACES[0]; }
    function sizeNow() { var i = SIZES.indexOf(textPrefs.size); return i < 0 ? 1 : i; }
    function applyText() {
        var root = document.documentElement, f = faceNow();
        if (f[2]) { root.style.setProperty('--rd-font', f[2]); root.setAttribute('data-rd-font', f[0]); }
        else { root.style.removeProperty('--rd-font'); root.removeAttribute('data-rd-font'); }
        root.style.setProperty('--rd-scale', (SIZES[sizeNow()] * f[3]).toFixed(3));
        textViews.forEach(function (draw) { draw(); });
    }
    function setText(change) {      // the line the learner was reading stays where it is
        var s = sides[current], text = s && s.panel.querySelector('.md-content'), top = viewTop(), mark = null, was = 0;
        if (text) for (var el = text.firstElementChild; el && !mark; el = el.nextElementSibling) {
            if (el.getBoundingClientRect().bottom > top + 4) { mark = el; was = el.getBoundingClientRect().top; }
        }
        change(textPrefs);
        keep('portalText', textPrefs);
        applyText();
        if (mark && getPlace() > 4) setPlace(getPlace() + mark.getBoundingClientRect().top - was, false);
        update();
    }
    function buildText() {
        var wrap = make('div', 'rd-menu rd-type'), btn = make('button', 'rd-menu-btn rd-type-btn'), pop = make('div', 'rd-pop rd-type-pop');
        var glyph = make('span', 'rd-type-glyph', 'A');
        glyph.appendChild(make('small', '', 'a'));
        btn.append(glyph, make('span', 'rd-chev'));
        btn.setAttribute('aria-label', 'Typeface and text size');
        btn.title = 'Typeface and text size';
        popup(btn, pop, function (open) { pop.hidden = !open; });

        var faces = make('div', 'rd-faces');
        faces.setAttribute('role', 'radiogroup');
        faces.setAttribute('aria-label', 'Typeface');
        FACES.forEach(function (f) {
            var b = make('button', 'rd-face'), sample = make('b', '', 'Ag');
            if (f[2]) sample.style.fontFamily = f[2];
            b.append(sample, make('span', '', f[1]));
            b.setAttribute('role', 'radio');
            b.dataset.face = f[0];
            b.addEventListener('click', function () { setText(function (p) { p.face = f[0]; }); });
            faces.appendChild(b);
        });
        var sizes = make('div', 'rd-sizes'), less = make('button', 'rd-size', 'A'), more = make('button', 'rd-size is-more', 'A'), steps = make('div', 'rd-size-steps'), say = make('span', 'rd-size-now');
        less.setAttribute('aria-label', 'Smaller text'); less.title = 'Smaller text';
        more.setAttribute('aria-label', 'Larger text'); more.title = 'Larger text';
        SIZES.forEach(function () { steps.appendChild(make('i')); });
        steps.setAttribute('aria-hidden', 'true');
        say.setAttribute('aria-live', 'polite');
        less.addEventListener('click', function () { setText(function (p) { p.size = SIZES[Math.max(0, sizeNow() - 1)]; }); });
        more.addEventListener('click', function () { setText(function (p) { p.size = SIZES[Math.min(SIZES.length - 1, sizeNow() + 1)]; }); });
        sizes.append(less, steps, more, say);
        pop.append(make('p', 'rd-type-label', 'Typeface'), faces, make('p', 'rd-type-label', 'Text size'), sizes);

        function draw() {
            var at = sizeNow(), face = faceNow()[0];
            faces.querySelectorAll('button').forEach(function (b) { b.setAttribute('aria-checked', b.dataset.face === face); });
            steps.querySelectorAll('i').forEach(function (dot, i) { dot.className = i <= at ? 'on' : ''; });
            less.disabled = at === 0;
            more.disabled = at === SIZES.length - 1;
            say.textContent = Math.round(SIZES[at] * 100) + '%';
        }
        textViews.push(draw);
        draw();
        wrap.append(btn, pop);
        return wrap;
    }
    applyText();

    /* ── Listening: the browser reads a lecture or a lab guide aloud ──
       The voices are the browser's own (speechSynthesis), so no sound file is needed. The text is read one block at a
       time (a heading, a paragraph, a list entry), a sentence or two per utterance. The page marks the block, the
       sentence and, where the voice reports it, the word, and follows the voice with a slow scroll until the learner
       scrolls away. Code and tables are not read: a short sentence says that they are on the page. */
    var RATES = [0.8, 1, 1.2, 1.5, 1.8];
    var SAY_AT_ONCE = 160;          // characters: some browsers end a long utterance after about 15 seconds
    var NOT_SAID = 'ul, ol, pre, table, button, .rd-code, .code-block-copy';
    var ICONS = {
        sound: '<path d="M4 9.5v5h3.2l4.8 4v-13l-4.8 4z"/><path class="rd-stroke" d="M15.5 9a4.2 4.2 0 0 1 0 6M18 6.5a7.6 7.6 0 0 1 0 11"/>',
        play: '<path d="M8 5.5v13l10.5-6.5z"/>',
        pause: '<path d="M7.5 5.5h3.2v13H7.5zM13.3 5.5h3.2v13h-3.2z"/>',
        back: '<path d="M6 6h2.4v12H6zM18.5 6v12l-9-6z"/>',
        next: '<path d="M15.6 6H18v12h-2.4zM5.5 6v12l9-6z"/>',
        stop: '<path class="rd-stroke" d="M7 7l10 10M17 7L7 17"/>'
    };
    var canMark = !!(window.CSS && CSS.highlights && typeof window.Highlight === 'function');   // marks without changing the text
    var talker = null;              // the one text that is being read
    var ownScroll = 0;              // when this script last moved the page
    var glide = 0;

    function glideTo(y) {           // a slow move of the page; the learner's own scrolling ends it
        var from = getPlace(), way = y - from, t0 = performance.now(), ms = Math.min(1200, Math.max(560, Math.abs(way) * 1.7));
        cancelAnimationFrame(glide);
        ownScroll = Date.now();
        if (Math.abs(way) < 2) return;
        if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) { setPlace(y, false); return; }
        (function step(now) {
            var p = Math.min(1, Math.max(0, (now - t0) / ms)), eased = p < 0.5 ? 4 * p * p * p : 1 - Math.pow(2 - 2 * p, 3) / 2;
            ownScroll = Date.now();
            setPlace(from + way * eased, false);
            if (p < 1) glide = requestAnimationFrame(step);
        })(t0);
    }
    ['wheel', 'touchstart', 'keydown', 'mousedown'].forEach(function (name) {
        window.addEventListener(name, function () { cancelAnimationFrame(glide); }, { passive: true, capture: true });
    });

    function icon(name) {
        var s = make('span', 'rd-ico');
        s.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true">' + ICONS[name] + '</svg>';
        return s;
    }
    function paint(name, range) {
        if (!canMark) return;
        if (!range) { CSS.highlights.delete(name); return; }
        var h = new window.Highlight(range);
        h.priority = name === 'rd-word' ? 1 : 0;        // the word lies on its sentence
        CSS.highlights.set(name, h);
    }
    var tintStyle = null, tintOf = '';
    function tint(el) {             // not every browser lets ::highlight() read a colour variable of the page, so it is written out
        if (!canMark) return;
        var c = getComputedStyle(el).getPropertyValue('--stage-accent').trim() || '#7c6cf0';
        if (c === tintOf) return;
        tintOf = c;
        if (!tintStyle) { tintStyle = document.createElement('style'); document.head.appendChild(tintStyle); }
        tintStyle.textContent = '::highlight(rd-sentence) { background-color: color-mix(in srgb, ' + c + ' 22%, transparent); } ' +
            '::highlight(rd-word) { background-color: color-mix(in srgb, ' + c + ' 52%, transparent); }';
    }
    function voiceRank(v) {
        return (/natural|neural|premium|enhanced/i.test(v.name) ? 4 : 0) + (/^en[-_](US|GB)/i.test(v.lang) ? 2 : 0) + (v.default ? 1 : 0);
    }
    function englishVoices() {
        return window.speechSynthesis.getVoices().filter(function (v) { return /^en([-_]|$)/i.test(v.lang); })
            .sort(function (a, b) { return voiceRank(b) - voiceRank(a) || a.name.localeCompare(b.name); });
    }
    function voiceName(v) {         // "Microsoft Aria Online (Natural) - English (United States)" becomes "Aria, United States"
        return v.name.replace(/^(Microsoft|Google)\s+/i, '').replace(/\s+Online\s*\(Natural\)/i, '')
            .replace(/\s*-\s*English\s*\(([^)]+)\)/i, ', $1').replace(/\s*\(([^)]*)\)\s*$/, ', $1');
    }
    function wordsOf(el) {          // the words of a block as they are said, and for every character its place in the page
        var chars = [], nodes = [], offs = [], space = true;
        function put(s, node, off) { for (var k = 0; k < s.length; k++) { chars.push(s[k]); nodes.push(node); offs.push(off); } }
        var walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, null), n;
        while ((n = walk.nextNode())) {
            var skip = n.parentElement.closest(NOT_SAID);
            if (skip && skip !== el && el.contains(skip)) continue;
            for (var i = 0, d = n.data; i < d.length; i++) {
                var c = d[i], arrow = c === '\u2192' || c === '\u21D2' || ((c === '-' || c === '=') && d[i + 1] === '>' && /\s/.test(d[i - 1] || ' '));
                if (c === '\u00B6') continue;
                if (/\s/.test(c)) { if (!space) { put(' ', n, i); space = true; } continue; }
                if (arrow) {            // "prompt → model" is said as "prompt, then model"
                    if (chars[chars.length - 1] === ' ') { chars.pop(); nodes.pop(); offs.pop(); }
                    put(chars.length ? ', then ' : '', n, i); space = true;
                    if (c === '-' || c === '=') i++;
                    continue;
                }
                put(c, n, i); space = false;
            }
        }
        while (chars[chars.length - 1] === ' ') { chars.pop(); nodes.pop(); offs.pop(); }
        return { text: chars.join(''), nodes: nodes, offs: offs };
    }
    function sayable(words) {       // one utterance for each sentence, short ones together; with their places in the words
        var parts = words.split(/([.!?:]["'\u201D\u2019)\]]*\s+)/), lens = [], out = [], from = 0, at = 0;
        for (var i = 0; i < parts.length; i += 2) {
            var len = parts[i].length + (parts[i + 1] || '').length;
            if (len <= SAY_AT_ONCE) { lens.push(len); continue; }
            parts[i].split(/([,;]\s+)/).forEach(function (c, k, all) {      // a very long sentence, by its clauses
                if (k % 2 === 0) lens.push(c.length + (all[k + 1] || '').length);
            });
            lens[lens.length - 1] += (parts[i + 1] || '').length;
        }
        lens.forEach(function (len) {
            if (at > from && at + len - from > SAY_AT_ONCE) { out.push([from, at]); from = at; }
            at += len;
        });
        if (at > from) out.push([from, at]);
        return out.map(function (p) {
            var text = words.slice(p[0], p[1]), cut = text.length - text.replace(/^\s+/, '').length;
            return { text: text.trim(), from: p[0] + cut, to: p[0] + cut + text.trim().length };
        }).filter(function (s) { return s.text; });
    }
    function blocksOf(text) {
        var out = [];
        text.querySelectorAll('h1, h2, h3, h4, p, li, figcaption, pre, table').forEach(function (el) {
            if (!el.getClientRects().length || el.parentElement.closest('pre, table, .code-block-copy')) return;
            if (el.tagName === 'PRE' || el.tagName === 'TABLE') {
                var last = out[out.length - 1], isCode = el.tagName === 'PRE';
                if (last && last.cue === el.tagName) return;       // several in a row: say it once
                out.push({ el: el.closest('.rd-code') || el, say: [{ text: isCode ? 'A code example is on the page.' : 'A table is on the page.' }], cue: el.tagName });
                return;
            }
            if (el.tagName === 'LI' && el.querySelector('p')) return;   // its paragraphs come by themselves
            var w = wordsOf(el);
            if (!/[A-Za-z0-9]/.test(w.text)) return;
            var say = sayable(w.text), end = say[say.length - 1];
            if (!/[.!?:]["'\u201D\u2019)\]]*$/.test(end.text)) end.text += '.';     // the voice lowers at the end of a heading or an entry
            out.push({ el: el, say: say, nodes: w.nodes, offs: w.offs, title: /^H[1-4]$/.test(el.tagName) ? w.text : null });
        });
        return out;
    }
    function rangeOf(b, from, to) {     // the part of a block between two characters of its words
        if (!b.nodes || from == null || to <= from || to > b.nodes.length) return null;
        var r = document.createRange();
        r.setStart(b.nodes[from], b.offs[from]);
        r.setEnd(b.nodes[to - 1], Math.min(b.offs[to - 1] + 1, b.nodes[to - 1].data.length));
        return r;
    }

    function buildListen(key, panel, box, name) {
        if (!('speechSynthesis' in window) || typeof window.SpeechSynthesisUtterance !== 'function') return null;
        var text = panel.querySelector('.md-content');
        if (!text) return null;
        var synth = window.speechSynthesis, prefs = stored('portalListen');
        var what = name.replace(/^In this /, '');
        var blocks = [], at = 0, part = 0, run = 0, playing = false, on = false, following = true, voice = null, voices = [], keep = null, watch = 0, triedLocal = false;
        var rate = RATES.indexOf(prefs.rate) >= 0 ? prefs.rate : 1;

        var wrap = make('div', 'rd-listen'), start = make('button', 'rd-listen-start'), player = make('div', 'rd-player'), note = make('p', 'rd-listen-note');
        start.append(icon('sound'), make('span', '', 'Listen'));
        start.title = 'The browser reads this ' + what + ' aloud';
        var keys = make('div', 'rd-keys'), back = make('button', 'rd-key'), main2 = make('button', 'rd-key is-main'), next = make('button', 'rd-key'), stop = make('button', 'rd-key rd-stop');
        back.appendChild(icon('back')); next.appendChild(icon('next')); stop.appendChild(icon('stop'));
        back.setAttribute('aria-label', 'One paragraph back'); back.title = 'One paragraph back';
        next.setAttribute('aria-label', 'One paragraph on'); next.title = 'One paragraph on';
        stop.setAttribute('aria-label', 'Stop listening'); stop.title = 'Stop listening';
        var now = make('div', 'rd-now'), nr = make('small'), title = make('span');
        now.append(nr, title);
        var opts = make('div', 'rd-opts'), speed = make('button', 'rd-opt rd-speed'), vwrap = make('div', 'rd-voice'), vbtn = make('button', 'rd-opt rd-voice-btn'), vname = make('span'), vpop = make('div', 'rd-pop');
        speed.title = 'Speed';
        vbtn.append(vname, make('i', 'rd-chev'));
        vbtn.title = 'Voice';
        vpop.setAttribute('role', 'menu');
        vwrap.append(vbtn, vpop);
        var closeVoices = popup(vbtn, vpop, function (open) { vpop.hidden = !open; });
        var where = make('button', 'rd-where');     // shown after the learner scrolled away from the voice
        where.append(icon('sound'), make('span', '', 'Back to the voice'));
        where.hidden = true;
        keys.append(back, main2, next);
        opts.append(speed, vwrap);
        player.append(keys, now, opts, stop);
        player.hidden = true; note.hidden = true;
        player.setAttribute('role', 'group');
        player.setAttribute('aria-label', 'Listen to this ' + what);
        wrap.append(start, player, note);
        var stale = document.querySelector('.rd-where[data-for="' + key + '"]');
        if (stale) stale.remove();
        where.setAttribute('data-for', key);
        document.body.appendChild(where);       // fixed to the window, whatever its panel does
        if (canMark) text.classList.add('rd-fine');

        function tell(words) { note.textContent = words || ''; note.hidden = !words; }
        function show() {
            main2.textContent = '';
            main2.appendChild(icon(playing ? 'pause' : 'play'));
            main2.setAttribute('aria-label', playing ? 'Pause' : 'Play');
            main2.title = playing ? 'Pause' : 'Play';
            speed.textContent = String(rate).replace(/^(\d)$/, '$1.0') + '\u00D7';
            speed.setAttribute('aria-label', 'Speed ' + rate + ', change');
            back.disabled = at <= 0;
            next.disabled = at >= blocks.length - 1;
            player.classList.toggle('is-playing', playing);
            where.hidden = !on || following || current !== key;
            if (!where.hidden) {        // over the middle of the text
                var tr = text.getBoundingClientRect();
                where.style.setProperty('--rd-where-x', Math.round(tr.left + Math.min(tr.width, 760) / 2) + 'px');
            }
        }
        function unmark() {
            var old = text.querySelector('.rd-saying');
            if (old) old.classList.remove('rd-saying');
            paint('rd-sentence', null); paint('rd-word', null);
        }
        function place() {              // where the voice is: the sentence, else its block
            var b = blocks[at], s = b && b.say[part], r = b && s && rangeOf(b, s.from, s.to);
            return r ? r.getBoundingClientRect() : b ? b.el.getBoundingClientRect() : null;
        }
        function field() {              // the part of the window in which the text can be read
            var top = viewTop(), bottom = windowScrolls() ? window.innerHeight - 96 : main.getBoundingClientRect().bottom;
            return { top: top, bottom: bottom, height: Math.max(120, bottom - top) };
        }
        function follow(force) {        // keep the sentence in the upper part of the window, with few and slow moves
            var r = place(), f = field();
            if (!r) return;
            if (!following && !force) {
                if (r.top < f.top + 8 || r.bottom > f.bottom - 8) return;      // the learner looks at something else
                following = true;
            }
            following = true;
            if (r.top < f.top + 16 || r.bottom > f.top + f.height * 0.6) {
                glideTo(getPlace() + r.top - f.top - f.height * 0.24);
            }
        }
        function mark(move) {
            var b = blocks[at];
            unmark();
            if (!b) return;
            b.el.classList.add('rd-saying');
            tint(text);
            var s = b.say[part];
            if (s) paint('rd-sentence', rangeOf(b, s.from, s.to));
            for (var i = at, head = ''; i >= 0 && !head; i--) head = blocks[i].title || '';
            nr.textContent = (at + 1) + ' of ' + blocks.length;
            title.textContent = head;
            if (move) follow(move === 'now');
        }
        function pickVoice() {
            voices = englishVoices();
            voice = voices.filter(function (v) { return v.voiceURI === prefs.voice; })[0] || voices[0] || null;
            vwrap.hidden = voices.length < 2;       // nothing to choose from
            vname.textContent = voice ? voiceName(voice).split(',')[0] : 'Voice';
            vpop.textContent = '';
            voices.forEach(function (v) {
                var b = make('button', '', voiceName(v));
                b.setAttribute('role', 'menuitemradio');
                b.setAttribute('aria-checked', v === voice);
                b.addEventListener('click', function () {
                    prefs.voice = v.voiceURI; keep('portalListen', prefs);
                    triedLocal = false;
                    closeVoices(); pickVoice(); tell('');
                    if (playing) speak();
                });
                vpop.appendChild(b);
            });
        }
        function fail(code) {
            var local = voices.filter(function (v) { return v.localService; })[0];
            if (voice && !voice.localService && local && !triedLocal && code !== 'not-allowed') {
                triedLocal = true; voice = local;       // an online voice needs the network; one of this computer does not
                vname.textContent = voiceName(voice).split(',')[0];
                tell('The chosen voice did not answer, so a voice of this computer reads.');
                speak();
                return;
            }
            pause();
            tell(code === 'not-allowed' ? 'This browser does not allow reading aloud here.'
                : code === 'no-start' ? 'No voice answered. Choose another voice, or try another browser.'
                : 'The browser could not read this aloud.');
        }
        function speak() {
            clearTimeout(watch);
            var b = blocks[at], token = ++run;
            if (!b) { finish(); return; }
            mark(true); show();
            var s = b.say[part] || { text: '' };
            var u = new window.SpeechSynthesisUtterance(s.text);
            u.lang = voice ? voice.lang : 'en-US';
            if (voice) u.voice = voice;
            u.rate = rate;
            u.onstart = function () { if (token === run) clearTimeout(watch); };
            u.onboundary = function (e) {       // not every voice reports its words
                if (token !== run || (e.name && e.name !== 'word') || s.from == null) return;
                var len = e.charLength || (/^[^\s]+/.exec(s.text.slice(e.charIndex)) || [''])[0].length;
                paint('rd-word', rangeOf(b, s.from + e.charIndex, Math.min(s.to, s.from + e.charIndex + len)));
            };
            u.onend = function () {
                if (token !== run) return;
                clearTimeout(watch);
                if (++part >= b.say.length) { part = 0; at++; }
                speak();
            };
            u.onerror = function (e) {
                if (token !== run || e.error === 'interrupted' || e.error === 'canceled') return;
                clearTimeout(watch);
                fail(e.error);
            };
            keep = u;                 // an utterance nobody holds can be dropped before it ends
            watch = setTimeout(function () { if (token === run && !synth.speaking) fail('no-start'); }, 8000);
            if (synth.speaking || synth.pending) {
                synth.cancel();       // right after cancel() some browsers swallow the next sentence
                setTimeout(function () { if (token === run) { synth.resume(); synth.speak(u); } }, 90);
            } else { synth.resume(); synth.speak(u); }
        }
        function play() {
            if (talker && talker !== api) talker.pause();
            talker = api;
            playing = true; tell('');
            if (at >= blocks.length) { at = 0; part = 0; }
            speak();
        }
        function pause() {
            playing = false; run++;
            clearTimeout(watch);
            synth.cancel();
            paint('rd-word', null);
            show();
        }
        function finish() {
            playing = false; run++;
            unmark();
            at = 0; part = 0;
            nr.textContent = 'End';
            title.textContent = 'You heard the whole ' + what + '.';
            following = true;
            show();
        }
        function open() {
            blocks = blocksOf(text);
            if (!blocks.length) return;
            var top = viewTop();
            at = 0; part = 0;
            for (var i = 0; i < blocks.length; i++) if (blocks[i].el.getBoundingClientRect().bottom > top + 4) { at = i; break; }
            on = true; following = true;
            start.hidden = true; player.hidden = false;
            box.classList.add('is-listening');
            pickVoice();
            play();
            update();
        }
        function close() {
            pause(); unmark(); tell('');
            on = false;
            player.hidden = true; start.hidden = false; where.hidden = true;
            box.classList.remove('is-listening');
            if (talker === api) talker = null;
            start.focus();
            update();
        }
        function move(d) {
            at = Math.max(0, Math.min(blocks.length - 1, at + d)); part = 0;
            following = true;
            if (playing) speak(); else { mark('now'); show(); }
        }

        start.addEventListener('click', open);
        stop.addEventListener('click', close);
        main2.addEventListener('click', function () { if (playing) pause(); else play(); });
        back.addEventListener('click', function () { move(part > 0 ? 0 : -1); });
        next.addEventListener('click', function () { move(1); });
        where.addEventListener('click', function () { follow(true); show(); });
        speed.addEventListener('click', function () {
            rate = RATES[(RATES.indexOf(rate) + 1) % RATES.length];
            prefs.rate = rate; keep('portalListen', prefs);
            if (playing) speak(); else show();
        });
        if (synth.addEventListener) synth.addEventListener('voiceschanged', function () { if (on) pickVoice(); });

        var api = {
            key: key, wrap: wrap, pause: pause, show: show,
            scrolled: function () {     // the learner moved the page: stop following once the voice is out of sight
                if (!on || !following || at >= blocks.length) return;
                var r = place(), f = field();
                if (r && (r.bottom < f.top + 4 || r.top > f.bottom - 4)) { following = false; show(); }
            },
            jump: function (el) {       // from the contents: go on reading at that heading
                if (!on) return;
                for (var i = 0; i < blocks.length; i++) {
                    if (blocks[i].el === el || (el.compareDocumentPosition(blocks[i].el) & 4)) { at = i; part = 0; break; }
                }
                following = true;
                if (playing) speak(); else { mark(false); show(); }
            }
        };
        return api;
    }
    if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();        // nothing of an earlier page goes on talking
        window.addEventListener('pagehide', function () { window.speechSynthesis.cancel(); });
    }

    /* ── A picture at its full size, when the screen shows it smaller ── */
    var zoom = null;
    function openZoom(img) {
        if (!zoom) {
            zoom = make('dialog', 'rd-zoom');
            var bar = make('div', 'rd-zoom-bar'), close = make('button', 'btn btn-sm', 'Close');
            bar.appendChild(make('span', null, 'Full size. Drag or scroll to move around.'));
            bar.appendChild(close);
            zoom.appendChild(bar);
            zoom.appendChild(make('div', 'rd-zoom-pane'));
            zoom.setAttribute('aria-label', 'Picture at full size');
            document.body.appendChild(zoom);
            zoom.addEventListener('click', function (e) { if (e.target === zoom || e.target === close) zoom.close(); });
        }
        var pane = zoom.lastChild, copy = new Image();
        copy.src = img.currentSrc || img.src;
        copy.alt = img.alt;
        copy.className = img.className;
        copy.width = img.naturalWidth; copy.height = img.naturalHeight;
        pane.textContent = '';
        pane.appendChild(copy);
        zoom.showModal();
        pane.scrollTo(0, 0);
    }
    function small(img) { return img.naturalWidth && img.clientWidth < img.naturalWidth * 0.85; }
    document.addEventListener('click', function (e) {
        var img = e.target.closest && e.target.closest('.md-content .lecture-visual img');
        if (img && small(img)) openZoom(img);
    });
    document.addEventListener('keydown', function (e) {     // the arrow keys move the picture, not the lesson below
        if (zoom && zoom.open && /^Arrow/.test(e.key)) e.stopImmediatePropagation();
    }, true);

    /* ── Events ── */
    var waiting = false;
    function onScroll() {
        places[current] = getPlace();
        if (talker && Date.now() - ownScroll > 160) talker.scrolled();
        if (waiting) return;
        waiting = true;
        requestAnimationFrame(function () { waiting = false; update(); });
    }
    main.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);

    function startOfTab() {         // on a phone: the row of tabs just under the top bar
        var row = document.querySelector('.learning-path');
        if (!row) return 0;
        var y = window.scrollY + row.getBoundingClientRect().top - (parseFloat(getComputedStyle(document.body).paddingTop) || 0) - 8;
        return Math.max(0, y);
    }

    document.addEventListener('lesson:tab', function (e) {
        var key = e.detail.key, known = places[key];
        current = key;
        if (talker) { if (talker.key !== key) talker.pause(); else talker.show(); }      // the text that was being read is no longer in view
        document.body.classList.toggle('reading', key === 'read' || key === 'build' || key === 'compare');
        if (windowScrolls()) setPlace(known != null ? known : Math.min(window.scrollY, startOfTab()));
        else setPlace(known || 0);
        update();
    });

    document.addEventListener('lesson:content', function (e) {
        var d = e.detail;
        if (!d.isCode) {
            var text = d.panel.querySelector('.md-content');
            if (!text) return;
            dress(text, false);
            text.addEventListener('click', function (ev) {      // a link to a heading of the same text
                var a = ev.target.closest('a[href^="#"]');
                if (!a) return;
                ev.preventDefault();
                var t = text.querySelector('#' + CSS.escape(decodeURIComponent(a.getAttribute('href').slice(1))));
                if (t) goTo(t, t.getBoundingClientRect().top);
            });
        }
        sides[d.key] = buildSide(d.key, d.panel, d.isCode);
        update();
        // pictures and web fonts change the height of the text
        if (window.ResizeObserver) new ResizeObserver(function () { if (current === d.key) update(); }).observe(d.panel);
    });

    /* ── Side panel ── */
    var drawer = document.getElementById('drawerBody');
    if (drawer) {
        var watch = new MutationObserver(function () {
            if (drawer.querySelector('.drawer-loading')) return;
            dress(drawer, true);
            watch.takeRecords();
        });
        watch.observe(drawer, { childList: true });
        drawer.addEventListener('click', function (ev) {
            var a = ev.target.closest('a[href^="#"]');
            var t = a && drawer.querySelector('#' + CSS.escape(decodeURIComponent(a.getAttribute('href').slice(1))));
            if (t) drawer.scrollTo({ top: drawer.scrollTop + t.getBoundingClientRect().top - drawer.getBoundingClientRect().top - 16 });
        });
    }

    document.addEventListener('DOMContentLoaded', function () {
        /* Print takes the HTML of the text as it stands: leave out the copy buttons and the pictures of the dark look. */
        ['printTabMd', 'printDrawerContent'].forEach(function (name) {
            var print = window[name];
            if (typeof print !== 'function') return;
            window[name] = function (id) {
                var root = id ? document.getElementById(id) : drawer, out = [];
                if (root) root.querySelectorAll('.md-content [data-look="dark"], [data-look="dark"], .code-block-copy').forEach(function (n) {
                    var mark = document.createComment(''); n.replaceWith(mark); out.push([mark, n]);
                });
                try { return print.apply(this, arguments); }
                finally { out.forEach(function (p) { p[0].replaceWith(p[1]); }); }
            };
        });
    });

    /* Buttons of the code views without symbols in front of their words ("Run", "Copy", "Download"). */
    var SYMBOL = /^\s*(?:[\u2190-\u21FF\u2300-\u23FF\u2500-\u27BF\u2B00-\u2BFF]|\uD83D[\uDC00-\uDFFF])\uFE0F?\s*/;
    function plain(root) {
        root.querySelectorAll('button').forEach(function (b) {
            var t = b.firstChild;
            if (t && t.nodeType === 3 && SYMBOL.test(t.data)) t.data = t.data.replace(SYMBOL, '');
        });
    }
    ['.code-modal-header', '.run-modal-header', '#tabCompare'].forEach(function (sel) {
        var root = document.querySelector(sel);
        if (!root) return;
        plain(root);
        new MutationObserver(function () { plain(root); }).observe(root, { childList: true, subtree: true });
    });
}());
