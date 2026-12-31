/* ── Theme toggle ───────────────────────────────────────────────────────── */

(function initTheme() {
    const saved = localStorage.getItem('portalTheme');
    if (saved === 'light') {
        document.documentElement.removeAttribute('data-theme');
    } else {
        document.documentElement.setAttribute('data-theme', 'dark');
    }
})();

function toggleTheme() {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    if (isDark) {
        document.documentElement.removeAttribute('data-theme');
        localStorage.setItem('portalTheme', 'light');
    } else {
        document.documentElement.setAttribute('data-theme', 'dark');
        localStorage.setItem('portalTheme', 'dark');
    }
}

/* ── Stored progress: one conversion after steps moved (December 2026) ──────
   This file is loaded in the head of every page, so the conversion is done before anything on the page reads a step.
   Steps are stored by their number from 0, the same number as in the address /lesson/<id>/step/<n>:
     portalProgress     { lessonId: [steps seen] }
     portalLastStep     { lessonId: step }
     portalLastVisited  { lessonId, step (a number or 'quiz'), title, ts }
     portalBookmarks    [ { lessonId, step, title, ts } ]
   STEP_MOVES says where an old step went: [lesson, step]. Steps that are not named kept their number. */
const STEPS_VERSION = '2';
const STEP_MOVES = {
    s1_01: { 7: ['s1_01', 2], 8: ['s1_01', 7], 9: ['s1_01', 8] },
    s4_01: { 5: ['s4_01', 4], 6: ['s4_01', 5], 7: ['s4_01', 6], 8: ['s4_01', 7], 9: ['s4_01', 8], 10: ['s4_01', 9] },
    s5_03: { 3: ['s5_02', 5], 4: ['s5_03', 3] },
};

function _readStore(key, fallback) {
    try { const v = JSON.parse(localStorage.getItem(key)); return v == null ? fallback : v; } catch (e) { return fallback; }
}
function _writeStore(key, value) { try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) {} }

/* The server names the lesson "lesson_id" and keeps the last step as text; the pages want the browser's own shape. */
function _placeShape(p) {
    if (!p || typeof p !== 'object') return p;
    const out = Object.assign({}, p, { lessonId: p.lessonId || p.lesson_id });
    if (typeof out.step === 'string' && /^\d+$/.test(out.step)) out.step = parseInt(out.step, 10);
    return out;
}

(function convertStoredSteps() {
    try {
        if (localStorage.getItem('portalStepsVersion') === STEPS_VERSION) return;
        const moved = (id, n) => (STEP_MOVES[id] && STEP_MOVES[id][n]) || [id, n];
        const titleOf = (id, old) => ((window.COURSE || []).find(l => l.id === id) || {}).title || old;
        const writes = {};

        const progress = _readStore('portalProgress', null);
        if (progress) {
            const out = {};
            Object.keys(progress).forEach(id => { if (!STEP_MOVES[id]) out[id] = progress[id]; });
            Object.keys(progress).filter(id => STEP_MOVES[id]).forEach(id => (progress[id] || []).forEach(n => {
                const [lesson, step] = moved(id, n);
                const list = out[lesson] = (out[lesson] || []).slice();
                if (!list.includes(step)) list.push(step);
            }));
            writes.portalProgress = out;
        }
        const lastBy = _readStore('portalLastStep', null);
        if (lastBy) {
            // A step that went to another lesson: stay in this one, at the step before it.
            Object.keys(lastBy).forEach(id => {
                const [lesson, step] = moved(id, lastBy[id]);
                lastBy[id] = lesson === id ? step : Math.max(0, lastBy[id] - 1);
            });
            writes.portalLastStep = lastBy;
        }
        const place = p => {
            p = _placeShape(p);
            const [lesson, step] = moved(p.lessonId, p.step);
            return lesson === p.lessonId ? Object.assign(p, { step }) : Object.assign(p, { lessonId: lesson, step, title: titleOf(lesson, p.title) });
        };
        const last = _readStore('portalLastVisited', null);
        if (last) writes.portalLastVisited = place(last);
        const marks = _readStore('portalBookmarks', null);
        if (Array.isArray(marks)) {
            writes.portalBookmarks = marks.map(place).filter((b, i, all) => all.findIndex(o => o.lessonId === b.lessonId && o.step === b.step) === i);
        }
        Object.keys(writes).forEach(k => localStorage.setItem(k, JSON.stringify(writes[k])));
        localStorage.setItem('portalStepsVersion', STEPS_VERSION);
    } catch (e) {}
})();

/* ── The course and what comes next ─────────────────────────────────────────
   window.COURSE is the list of lessons in the order of config.py. One rule for every "Continue" on the site:
   the step you are in the middle of, else the next step you have not seen, else the quiz, else the next lesson.
     portalParts     { lessonId: { step: { done: [parts], at: part, end: true once the last part was opened } } }
     portalQuizDone  { lessonId: { right, total, ts } }   stays when the quiz is taken again */
const Course = (function () {
    const list = () => window.COURSE || [];
    const find = id => list().find(l => l.id === id) || null;
    const seen = l => new Set((_readStore('portalProgress', {})[l.id] || []).filter(n => Number.isInteger(n) && n >= 0 && n < l.steps));

    function quizDone(l) {
        if (!l.quiz || _readStore('portalQuizDone', {})[l.id]) return true;
        // finished before the mark existed
        const answers = (_readStore('quizState_' + l.id, {}) || {}).answers || {};
        return Object.values(answers).filter(a => a && (a.picked != null || a.revealed)).length >= l.quiz;
    }
    function markQuiz(id, right, total) {
        const all = _readStore('portalQuizDone', {});
        all[id] = { right, total, ts: Date.now() };
        _writeStore('portalQuizDone', all);
    }

    const parts = (id, step) => (_readStore('portalParts', {})[id] || {})[step] || null;
    function note(id, step, change) {
        const all = _readStore('portalParts', {});
        const lesson = all[id] = all[id] || {}, rec = lesson[step] = lesson[step] || { done: [], at: 'explore' };
        change(rec);
        _writeStore('portalParts', all);
        return rec;
    }
    const partOpened = (id, step, part, isLast) => note(id, step, r => { r.at = part; if (isLast) r.end = true; });
    const partDone = (id, step, part) => note(id, step, r => { if (!r.done.includes(part)) r.done.push(part); });

    const goal = (kind, lesson, more) => Object.assign({ kind, lesson }, more);

    /* what is left in one lesson, or null */
    function inLesson(l) {
        const last = _readStore('portalLastVisited', null) || {}, here = last.lessonId === l.id;
        const at = here && Number.isInteger(last.step) ? last.step : _readStore('portalLastStep', {})[l.id];
        const s = seen(l);
        if (here && last.step === 'quiz' && !quizDone(l)) return goal('quiz', l);
        if (Number.isInteger(at) && at < l.steps && s.has(at)) {
            const rec = parts(l.id, at);
            if (rec && !rec.end) return goal('step', l, { step: at, part: rec.at, resume: true });
        }
        let n = -1;
        for (let i = Number.isInteger(at) ? at + 1 : 0; i < l.steps && n < 0; i++) if (!s.has(i)) n = i;
        for (let i = 0; i < l.steps && n < 0; i++) if (!s.has(i)) n = i;
        if (n >= 0) return s.size || n ? goal('step', l, { step: n }) : goal('lesson', l);
        return quizDone(l) ? null : goal('quiz', l);
    }
    /* the first lesson after this one with something left; at the end of the course it looks from the start */
    function after(l) {
        const all = list(), i = l ? all.indexOf(l) : -1;
        for (const other of all.slice(i + 1).concat(all.slice(0, i + 1))) { const g = inLesson(other); if (g) return g; }
        return goal('all', all[0]);
    }
    function next() {
        const last = _readStore('portalLastVisited', null), l = last && find(last.lessonId);
        if (!l) return after(null);
        return (last.step === 'quiz' && quizDone(l) ? null : inLesson(l)) || after(l);
    }
    /* the same for one stage; null when nothing is left in it */
    function inStage(id) {
        const g = next();
        if (g.kind !== 'all' && g.lesson.stage === id) return g;
        for (const l of list()) if (l.stage === id) { const left = inLesson(l); if (left) return left; }
        return null;
    }
    const PART = { read: 'Read', build: 'Build', compare: 'Compare', reflect: 'Reflect' };
    /* a goal in words, for the big button */
    function words(g) {
        const l = g.lesson, base = '/lesson/' + l.id;
        if (g.kind === 'step') return { href: base + '/step/' + g.step + (PART[g.part] ? '#' + g.part : ''), no: l.no, title: l.title,
            sub: 'Step ' + (g.step + 1) + ' of ' + l.steps + (PART[g.part] ? ', ' + PART[g.part] : ''), go: 'Continue' };
        if (g.kind === 'quiz') return { href: base + '/quiz', no: l.no, title: l.title, sub: 'The quiz, ' + l.quiz + ' questions', go: 'Take the quiz' };
        if (g.kind === 'lesson') return { href: base + '/', no: l.no, title: l.title, sub: 'Stage ' + l.stageNo + ': ' + l.stageTitle, go: 'Start' };
        return { href: base + '/', no: l.no, title: 'You have finished every lesson', sub: 'Go through the program again from lesson ' + l.no, go: 'Review' };
    }
    const started = () => !!_readStore('portalLastVisited', null) || list().some(l => seen(l).size > 0);

    return { list, find, seen, quizDone, markQuiz, parts, partOpened, partDone, inLesson, after, next, inStage, words, started };
})();

/* ── User identity & server-side progress ──────────────────────────────── */

function _userToken() { return localStorage.getItem('portalUserToken'); }
function _userName() { return localStorage.getItem('portalUserName'); }

function _authHeaders() {
    const t = _userToken();
    return t ? { 'Authorization': 'Bearer ' + t, 'Content-Type': 'application/json' } : {};
}

async function _apiPost(url, body) {
    if (!_userToken() || !await _serverStepsReady()) return null;
    return _apiSend(url, body);
}

async function _apiSend(url, body) {
    const t = _userToken();
    if (!t) return null;
    try {
        const res = await fetch(url, {
            method: 'POST', headers: _authHeaders(), body: JSON.stringify(body)
        });
        return res.ok ? await res.json() : null;
    } catch (e) { return null; }
}

async function _apiDelete(url, body) {
    const t = _userToken();
    if (!t || !await _serverStepsReady()) return null;
    try {
        const res = await fetch(url, {
            method: 'DELETE', headers: _authHeaders(), body: JSON.stringify(body)
        });
        return res.ok ? await res.json() : null;
    } catch (e) { return null; }
}

let _serverState = null;

async function _loadServerState() {
    const t = _userToken();
    if (!t) return null;
    if (!await _serverStepsReady()) return null;      // the server still has old step numbers: keep what the browser has
    try {
        const res = await fetch('/api/user/state', { headers: _authHeaders() });
        if (!res.ok) {
            if (res.status === 401) {
                localStorage.removeItem('portalUserToken');
                localStorage.removeItem('portalUserName');
                _showWelcome();
            }
            return null;
        }
        _serverState = await res.json();
        _syncServerToLocal(_serverState);
        return _serverState;
    } catch (e) { return null; }
}

function _syncServerToLocal(state) {
    if (state.progress) _writeStore('portalProgress', state.progress);
    if (state.bookmarks) _writeStore('portalBookmarks', state.bookmarks.map(_placeShape));
    if (state.lastVisited) _writeStore('portalLastVisited', _placeShape(state.lastVisited));
    if (state.lastStep) _writeStore('portalLastStep', state.lastStep);
}

/* A learner with a name (PORTAL_ASK_NAME=1) has the same progress on the server. The browser's copy is converted
   above; this sends the lessons concerned to the server once. It only repeats what the browser holds, so a run that
   was cut off can simply run again. */
let _serverSteps = null;
function _serverStepsReady() {
    if (localStorage.getItem('portalStepsServer') === STEPS_VERSION) return Promise.resolve(true);
    return _serverSteps = _serverSteps || (async () => {
        const send = async (url, body) => { if (!await _apiSend(url, body)) throw new Error('not sent'); };
        try {
            const progress = _readStore('portalProgress', {}), lastBy = _readStore('portalLastStep', {});
            const marks = _readStore('portalBookmarks', []), last = _readStore('portalLastVisited', null);
            for (const id of ['s1_01', 's4_01', 's5_02', 's5_03']) {
                const title = (Course.find(id) || {}).title || '';
                await send('/api/user/reset', { scope: 'lesson', lessonId: id });
                const steps = (progress[id] || []).filter(Number.isInteger);
                if (steps.includes(lastBy[id])) steps.push(lastBy[id]);        // the last one sent is the last step
                for (const step of steps) await send('/api/user/progress', { lessonId: id, step, title });
                for (const b of marks) if (b.lessonId === id) await send('/api/user/bookmark', { lessonId: id, step: b.step, title: b.title });
            }
            if (last && last.lessonId) await send('/api/user/progress', { lessonId: last.lessonId, step: last.step, title: last.title || '' });
            localStorage.setItem('portalStepsServer', STEPS_VERSION);
            return true;
        } catch (e) { return false; }
    })();
}

function _showWelcome() {
    const overlay = document.getElementById('welcomeOverlay');
    const modal = document.getElementById('welcomeModal');
    if (overlay) overlay.classList.add('open');
    if (modal) modal.classList.add('open');
    const inp = document.getElementById('welcomeName');
    if (inp) setTimeout(() => inp.focus(), 100);
}

function skipWelcome() {
    _hideWelcome();
}

function _hideWelcome() {
    const overlay = document.getElementById('welcomeOverlay');
    const modal = document.getElementById('welcomeModal');
    if (overlay) overlay.classList.remove('open');
    if (modal) modal.classList.remove('open');
}

async function submitWelcome() {
    const inp = document.getElementById('welcomeName');
    const errEl = document.getElementById('welcomeError');
    const name = (inp ? inp.value : '').trim();
    if (!name) { errEl.textContent = 'Please enter a name.'; return; }
    errEl.textContent = '';
    try {
        const res = await fetch('/api/user/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name })
        });
        const data = await res.json();
        if (!res.ok) {
            errEl.textContent = data.error || 'Something went wrong.';
            return;
        }
        localStorage.setItem('portalUserToken', data.token);
        localStorage.setItem('portalUserName', data.name);
        localStorage.setItem('portalStepsServer', STEPS_VERSION);      // a new name starts with the new step numbers
        _hideWelcome();
        _updateUserPill();
        _loadServerState();
    } catch (e) {
        errEl.textContent = 'Network error — please try again.';
    }
}

function _updateUserPill() {
    const pill = document.getElementById('userPill');
    const name = _userName();
    if (pill && name) {
        pill.textContent = name;
        pill.style.display = '';
    }
}

function showUserMenu(e) {
    if (e) e.stopPropagation();
}

(async function initUser() {
    if (document.readyState === 'loading') await new Promise(go => document.addEventListener('DOMContentLoaded', go, { once: true }));
    const token = _userToken();
    if (!token) {
        _showWelcome();
    } else {
        _updateUserPill();
        await _loadServerState();
        if (typeof renderCommandMenu === 'function') renderCommandMenu();
        if (typeof applyVisitedSteps === 'function') applyVisitedSteps();
    }
})();

document.addEventListener('DOMContentLoaded', () => {
    const inp = document.getElementById('welcomeName');
    if (inp) inp.addEventListener('keydown', (e) => { if (e.key === 'Enter') submitWelcome(); });
});

/* ── Command menu (logo click) ──────────────────────────────────────────── */

function toggleCommandMenu(e) {
    if (e) e.preventDefault();
    const menu = document.getElementById('cmdMenu');
    const overlay = document.getElementById('cmdOverlay');
    if (!menu) return;
    const opening = !menu.classList.contains('open');
    if (opening) {
        renderCommandMenu();
        // Position near click target
        if (e && e.currentTarget) {
            const rect = e.currentTarget.getBoundingClientRect();
            const isNavBrand = e.currentTarget.classList.contains('nav-brand');
            if (isNavBrand) {
                menu.style.top = '58px';
                menu.style.left = '16px';
                menu.style.right = 'auto';
            } else {
                // Position below the clicked element, centered
                const menuWidth = menu.offsetWidth;
                let left = rect.left + rect.width / 2 - menuWidth / 2;
                left = Math.max(16, Math.min(left, window.innerWidth - menuWidth - 16));
                menu.style.top = (rect.bottom + 12) + 'px';
                menu.style.left = left + 'px';
                menu.style.right = 'auto';
            }
        }
        menu.classList.add('open');
        overlay.classList.add('open');
        const button = document.getElementById('navProgress');
        if (button) button.setAttribute('aria-expanded', 'true');
        keepOpener('cmdMenu');
    } else {
        closeCommandMenu();
    }
}

function closeCommandMenu() {
    const menu = document.getElementById('cmdMenu');
    const overlay = document.getElementById('cmdOverlay');
    const wasOpen = menu && menu.classList.contains('open');
    if (menu) menu.classList.remove('open');
    if (overlay) overlay.classList.remove('open');
    const button = document.getElementById('navProgress');
    if (button) button.setAttribute('aria-expanded', 'false');
    if (wasOpen) returnToOpener('cmdMenu');
    const confirm = document.getElementById('cmdConfirm');
    if (confirm) confirm.style.display = 'none';
}

/* Sidebar variant (lesson pages) */
function toggleSidebarMenu() {
    const panel = document.getElementById('cmdSidebarPanel');
    const chevron = document.getElementById('cmdChevron');
    if (!panel) return;
    const opening = !panel.classList.contains('open');
    if (opening) {
        renderCommandMenu();
        panel.classList.add('open');
        if (chevron) chevron.style.transform = 'rotate(180deg)';
    } else {
        panel.classList.remove('open');
        if (chevron) chevron.style.transform = '';
        const confirm = document.getElementById('cmdConfirm');
        if (confirm) confirm.style.display = 'none';
    }
}

function renderCommandMenu() {
    const contEl = document.getElementById('cmdContinue'), statsEl = document.getElementById('cmdStats');
    if (!contEl || !statsEl) return;
    const bookmarks = _readStore('portalBookmarks', []);
    const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

    // ── Continue: the same rule as on the home page
    if (Course.started()) {
        const w = Course.words(Course.next());
        contEl.innerHTML = `
            <a class="cmd-item cmd-continue" href="${w.href}">
                <span class="nv-no">${esc(w.no)}</span>
                <span class="cmd-item-info"><strong>${esc(w.title)}</strong><span class="cmd-sub">${esc(w.sub)}</span></span>
                <i class="nv-ico is-page" aria-hidden="true"></i>
            </a>`;
    } else {
        contEl.innerHTML = `<div class="cmd-empty cmd-empty-quiet">Open any lesson to start tracking progress.</div>`;
    }

    // ── One line of figures
    const seenBy = Course.list().map(l => Course.seen(l).size);
    const stepsSeen = seenBy.reduce((a, b) => a + b, 0), started = seenBy.filter(Boolean).length;
    statsEl.innerHTML = !stepsSeen ? '' : `
        <div class="cmd-meta">
            <span class="cmd-meta-item"><strong>${started}</strong> of ${seenBy.length} lessons started</span>
            <span class="cmd-meta-item"><strong>${stepsSeen}</strong> ${stepsSeen === 1 ? 'step' : 'steps'} seen</span>
        </div>`;

    // ── Bookmarks: only render the section when there's at least one saved.
    //    No header, no empty-state line — fully hidden when the list is empty.
    const bmEl = document.getElementById('cmdBookmarks');
    if (bookmarks.length > 0) {
        const items = bookmarks.map((bm, i) => `
            <div class="cmd-item cmd-bookmark-item">
                <a href="/lesson/${bm.lessonId}/step/${bm.step}" class="cmd-bookmark-link">
                    <i class="nv-ico is-mark" aria-hidden="true"></i>
                    <span class="cmd-item-info">
                        <strong>${esc(bm.title)}</strong>
                        <span class="cmd-sub">${Number.isInteger(bm.step) ? 'Step ' + (bm.step + 1) : 'Quiz'}</span>
                    </span>
                </a>
                <button class="cmd-remove" onclick="removeBookmark(${i})" title="Remove this bookmark" aria-label="Remove this bookmark"><i class="nv-ico is-close" aria-hidden="true"></i></button>
            </div>`).join('');
        bmEl.innerHTML = `<div class="cmd-label">Bookmarks</div>${items}`;
        bmEl.style.display = '';
    } else {
        bmEl.innerHTML = '';
        bmEl.style.display = 'none';
    }

    // ── Show "Bookmark this step" button only on lesson step pages
    const addBmBtn = document.getElementById('cmdAddBookmark');
    if (addBmBtn) {
        const onStepPage = /\/lesson\/([^/]+)\/step\/(\d+)/.exec(window.location.pathname);
        if (onStepPage) {
            addBmBtn.style.display = '';
            // Check if already bookmarked
            const lid = onStepPage[1], sn = parseInt(onStepPage[2]);
            const exists = bookmarks.some(b => b.lessonId === lid && b.step === sn);
            if (exists) {
                addBmBtn.innerHTML = '<i class="nv-ico is-mark" aria-hidden="true"></i> Bookmarked';
                addBmBtn.disabled = true;
                addBmBtn.classList.add('cmd-btn-done');
            } else {
                addBmBtn.innerHTML = '<i class="nv-ico is-mark" aria-hidden="true"></i> Bookmark this step';
                addBmBtn.disabled = false;
                addBmBtn.classList.remove('cmd-btn-done');
            }
        } else {
            addBmBtn.style.display = 'none';
        }
    }
}

function addBookmark() {
    const match = /\/lesson\/([^/]+)\/step\/(\d+)/.exec(window.location.pathname);
    if (!match) return;
    const lessonId = match[1], step = parseInt(match[2]);
    const title = (Course.find(lessonId) || {}).title || lessonId;
    const bookmarks = JSON.parse(localStorage.getItem('portalBookmarks') || '[]');
    if (bookmarks.some(b => b.lessonId === lessonId && b.step === step)) return;
    bookmarks.push({ lessonId, step, title, ts: Date.now() });
    localStorage.setItem('portalBookmarks', JSON.stringify(bookmarks));
    _apiPost('/api/user/bookmark', { lessonId, step, title });
    renderCommandMenu();
}

function removeBookmark(index) {
    const bookmarks = JSON.parse(localStorage.getItem('portalBookmarks') || '[]');
    const removed = bookmarks[index];
    bookmarks.splice(index, 1);
    localStorage.setItem('portalBookmarks', JSON.stringify(bookmarks));
    if (removed) _apiDelete('/api/user/bookmark', { lessonId: removed.lessonId, step: removed.step });
    renderCommandMenu();
}

function confirmResetAll() {
    document.getElementById('cmdConfirm').style.display = '';
}

function cancelReset() {
    document.getElementById('cmdConfirm').style.display = 'none';
}

/* The last step, the parts of the steps and the quiz, for the given lessons or for all.
   The version of the step numbers (portalStepsVersion) stays: without it the conversion would run again. */
function clearLessonExtras(ids) {
    try {
        const lastBy = JSON.parse(localStorage.getItem('portalLastStep') || '{}');
        ids.forEach(id => { delete lastBy[id]; localStorage.removeItem('quizState_' + id); });
        localStorage.setItem('portalLastStep', JSON.stringify(lastBy));
        ['portalParts', 'portalQuizDone'].forEach(key => {
            const all = _readStore(key, {});
            ids.forEach(id => delete all[id]);
            _writeStore(key, all);
        });
    } catch (e) {}
}

function clearAllExtras() {
    try {
        ['portalLastStep', 'portalParts', 'portalQuizDone'].forEach(k => localStorage.removeItem(k));
        Object.keys(localStorage).filter(k => k.startsWith('quizState_')).forEach(k => localStorage.removeItem(k));
    } catch (e) {}
}

function resetAllProgress() {
    localStorage.removeItem('portalProgress');
    localStorage.removeItem('portalLastVisited');
    localStorage.removeItem('portalBookmarks');
    clearAllExtras();
    _apiPost('/api/user/reset', { scope: 'all' });
    closeCommandMenu();
    window.location.reload();
}

/* ── Reusable confirm modal ─────────────────────────────────────────────────
   Promise-based replacement for native browser confirm(). Resolves true if
   the user clicks the primary button, false on Cancel / Esc / overlay click.
   Markup lives in _confirm_modal.html so every page can call this. */

let _confirmResolver = null;

function showConfirm(opts = {}) {
    const {
        title = 'Are you sure?',
        body = '',
        confirmLabel = 'Confirm',
        cancelLabel = 'Cancel',
        danger = false,
    } = opts;
    return new Promise((resolve) => {
        // If something else is already showing, dismiss it as Cancel first.
        if (_confirmResolver) {
            try { _confirmResolver(false); } catch (e) {}
        }
        _confirmResolver = resolve;

        document.getElementById('confirmModalTitle').textContent = title;
        document.getElementById('confirmModalBody').textContent = body;

        const okBtn = document.getElementById('confirmModalOk');
        const cancelBtn = document.getElementById('confirmModalCancel');
        okBtn.textContent = confirmLabel;
        cancelBtn.textContent = cancelLabel;
        okBtn.classList.toggle('danger', !!danger);

        keepOpener('confirmModal');
        document.getElementById('confirmModalOverlay').classList.add('open');
        document.getElementById('confirmModal').classList.add('open');

        // Focus Cancel by default on destructive prompts (safer if the user
        // hits Enter), focus the primary button otherwise.
        setTimeout(() => {
            (danger ? cancelBtn : okBtn).focus();
        }, 60);
    });
}

function hideConfirmModal(result) {
    document.getElementById('confirmModalOverlay').classList.remove('open');
    document.getElementById('confirmModal').classList.remove('open');
    returnToOpener('confirmModal');
    if (_confirmResolver) {
        const r = _confirmResolver;
        _confirmResolver = null;
        r(!!result);
    }
}

/* ── Open layers: Escape, the arrow keys and the focus ──────────────────────
   Everything that can lie over a page, the top one first. Escape closes the top one and nothing else.
   While one is open, the arrow keys do not turn the page below it. */
const LAYERS = [
    ['confirmModal', 'open', () => hideConfirmModal(false)],
    ['answerDialog', 'is-open', () => closeAnswerDialog()],
    ['hintModal', 'open', () => closeHintModal()],
    ['runModal', 'open', () => closeRunModal()],
    ['codeModal', 'open', () => closeCodeModal()],
    ['contentDrawer', 'open', () => closeDrawer()],
    ['cmdMenu', 'open', () => closeCommandMenu()],
    ['lessonSide', 'open', () => toggleSidebar()],
];
function topLayer() {
    return LAYERS.find(([id, cls]) => {
        const el = document.getElementById(id);
        return el && el.classList.contains(cls) && !el.classList.contains('is-minimized');
    }) || null;
}
/* the browser closes these itself: <dialog>, and the panel of a key term */
const _nativeLayer = () => document.querySelector('dialog[open], [popover]:popover-open');

document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape' || e.defaultPrevented || _nativeLayer()) return;
    const layer = topLayer();
    if (layer) { e.preventDefault(); layer[2](); }
});

/* May the left and right arrow turn the page? Not when a layer is open or the focused control needs them. */
function arrowsAreFree(e) {
    if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return false;
    if (_nativeLayer() || topLayer()) return false;
    const t = e.target;
    if (!t || !t.closest) return true;
    if (t.closest('select, textarea, video, audio, [contenteditable=""], [contenteditable="true"], [role="slider"], [role="spinbutton"], [role="listbox"], [role="radiogroup"], [role="menu"], [role="grid"], [role="tree"]')) return false;
    if (t.closest('[role="tab"]') && !t.closest('.learning-path')) return false;
    if (t.tagName === 'INPUT' && !/^(checkbox|button|submit|reset|image|file)$/.test(t.type)) return false;
    // a focused box that scrolls sideways (code, a wide table) keeps its arrows
    if (t !== document.body && t.scrollWidth > t.clientWidth + 1 && /auto|scroll/.test(getComputedStyle(t).overflowX) && !t.matches('.content-main')) return false;
    return true;
}

/* When a layer closes, the focus goes back to the button that opened it. */
const _openers = {};
function keepOpener(name) {
    const el = document.activeElement;
    _openers[name] = el && el !== document.body ? el : null;
}
function returnToOpener(name) {
    const el = _openers[name];
    delete _openers[name];
    if (el && el.isConnected && el.getClientRects().length) el.focus({ preventScroll: true });
    else if (document.activeElement) document.activeElement.blur();
}

/* Reset progress for a single lesson — wired to the welcome-reset button
   on each lesson index page. Drops that lesson's step progress, removes
   any of its bookmarks, clears the global "last visited" pointer if it
   was pointing here, and reloads so the welcome page reflects the new
   empty state. Other lessons are left untouched. */
async function resetLessonProgress(lessonId, event) {
    if (event) event.preventDefault();
    if (!lessonId) return;

    const ok = await showConfirm({
        title: 'Reset progress for this lesson?',
        body: 'This clears the steps you have seen, your quiz answers and any bookmarks for this lesson. Other lessons are not affected.',
        confirmLabel: 'Reset lesson',
        cancelLabel: 'Cancel',
        danger: true,
    });
    if (!ok) return;

    try {
        const progress = JSON.parse(localStorage.getItem('portalProgress') || '{}');
        if (lessonId in progress) {
            delete progress[lessonId];
            localStorage.setItem('portalProgress', JSON.stringify(progress));
        }
    } catch (e) {}

    try {
        const bookmarks = JSON.parse(localStorage.getItem('portalBookmarks') || '[]');
        const filtered = bookmarks.filter(bm => bm.lessonId !== lessonId);
        if (filtered.length !== bookmarks.length) {
            localStorage.setItem('portalBookmarks', JSON.stringify(filtered));
        }
    } catch (e) {}

    try {
        const last = JSON.parse(localStorage.getItem('portalLastVisited') || 'null');
        if (last && last.lessonId === lessonId) {
            localStorage.removeItem('portalLastVisited');
        }
    } catch (e) {}

    clearLessonExtras([lessonId]);
    _apiPost('/api/user/reset', { scope: 'lesson', lessonId });

    window.location.reload();
}

/* Reset progress for every lesson in a single stage — wired to the
   .stage-reset-btn on each stage card on the home page. Drops step
   progress for the listed lesson ids, removes any of their bookmarks,
   clears the global "last visited" pointer if it pointed at one of them,
   and reloads. Other stages are left untouched. */
async function resetStageProgress(stageTitle, lessonIdsCsv, event) {
    if (event) { event.preventDefault(); event.stopPropagation(); }
    const lessonIds = (lessonIdsCsv || '').split(',').filter(Boolean);
    if (!lessonIds.length) return;

    const ok = await showConfirm({
        title: 'Reset progress for ' + stageTitle + '?',
        body: 'This clears the steps, quiz answers and bookmarks of every lesson in this stage. Other stages are not affected.',
        confirmLabel: 'Reset stage',
        cancelLabel: 'Cancel',
        danger: true,
    });
    if (!ok) return;

    try {
        const progress = JSON.parse(localStorage.getItem('portalProgress') || '{}');
        let changed = false;
        lessonIds.forEach(id => {
            if (id in progress) { delete progress[id]; changed = true; }
        });
        if (changed) localStorage.setItem('portalProgress', JSON.stringify(progress));
    } catch (e) {}

    try {
        const bookmarks = JSON.parse(localStorage.getItem('portalBookmarks') || '[]');
        const filtered = bookmarks.filter(bm => !lessonIds.includes(bm.lessonId));
        if (filtered.length !== bookmarks.length) {
            localStorage.setItem('portalBookmarks', JSON.stringify(filtered));
        }
    } catch (e) {}

    try {
        const last = JSON.parse(localStorage.getItem('portalLastVisited') || 'null');
        if (last && lessonIds.includes(last.lessonId)) {
            localStorage.removeItem('portalLastVisited');
        }
    } catch (e) {}

    clearLessonExtras(lessonIds);
    _apiPost('/api/user/reset', { scope: 'stage', lessonIds });

    window.location.reload();
}

/* Reset every lesson across every stage — wired to the .hero-reset-btn
   on the home page. Same destructive scope as the command-menu reset,
   but with a confirm modal and no command-menu coupling so it can run
   from any page that includes app.js. */
async function resetAllProgressFromHome(event) {
    if (event) event.preventDefault();

    const ok = await showConfirm({
        title: 'Reset all progress?',
        body: 'This clears every step, every quiz and every bookmark in all stages. This cannot be undone.',
        confirmLabel: 'Reset everything',
        cancelLabel: 'Cancel',
        danger: true,
    });
    if (!ok) return;

    localStorage.removeItem('portalProgress');
    localStorage.removeItem('portalLastVisited');
    localStorage.removeItem('portalBookmarks');
    clearAllExtras();
    _apiPost('/api/user/reset', { scope: 'all' });
    window.location.reload();
}

/* ── Answer dialog ─────────────────────────────────────────────
   The result of a guess, shown over the page, so that nothing on the page moves or scrolls.
   A step that wants one holds the two elements #answerOverlay and #answerDialog. */
function openAnswerDialog(ok) {
    const dlg = document.getElementById('answerDialog'), ov = document.getElementById('answerOverlay');
    if (!dlg || !ov) return;
    // Out of the scrolling panel, so the dialog is placed against the window.
    if (dlg.parentNode !== document.body) { document.body.appendChild(ov); document.body.appendChild(dlg); }
    if (!dlg.classList.contains('is-open')) keepOpener('answerDialog');
    dlg.classList.toggle('is-ok', !!ok);
    dlg.classList.toggle('is-no', !ok);
    ov.classList.add('is-open');
    dlg.classList.add('is-open');
    const go = dlg.querySelector('[data-answer-primary]');
    if (go) go.focus({ preventScroll: true });
}

function closeAnswerDialog() {
    const dlg = document.getElementById('answerDialog'), ov = document.getElementById('answerOverlay');
    if (!dlg || !dlg.classList.contains('is-open')) return;
    dlg.classList.remove('is-open');
    if (ov) ov.classList.remove('is-open');
    returnToOpener('answerDialog');
}

/* ── Color maps ──────────────────────────────────────────────────────────── */

/* Default teal theme: dark → bright teal (matches dark UI) */
function tealColor(value, max = 16) {
    const t = Math.max(0, Math.min(1, value / max));
    return `rgba(6, 182, 212, ${(t * 0.95 + 0.05 * (t > 0 ? 1 : 0)).toFixed(2)})`;
}
function tealText(value, max = 16) {
    return (value / max) > 0.45 ? '#0b0d17' : '#7b82a8';
}

/* Classic grayscale (available as option) */
function grayR(value, max = 16) {
    const t = Math.max(0, Math.min(1, value / max));
    const v = Math.round(255 * (1 - t));
    return `rgb(${v},${v},${v})`;
}
function grayRText(value, max = 16) {
    return (value / max) > 0.45 ? '#fff' : '#222';
}

/* Cool heat map: dark navy → indigo → violet → cyan → light cyan
   Replaces the previous black-red-yellow-white scheme — fits the brand
   palette and stays readable on a dark background. */
function hotColor(value, max = 16) {
    const t = Math.max(0, Math.min(1, value / max));
    // Stops: navy(0) -> indigo(0.33) -> violet(0.66) -> cyan(1)
    const stops = [
        [10,  12,  32],   // #0a0c20  near-black navy
        [55,  48,  140],  // #37308c  indigo
        [139, 92,  246],  // #8b5cf6  violet
        [92,  242, 251],  // #5cf2fb  bright cyan
    ];
    const seg = t * (stops.length - 1);
    const i = Math.min(stops.length - 2, Math.floor(seg));
    const f = seg - i;
    const r = Math.round(stops[i][0] + (stops[i + 1][0] - stops[i][0]) * f);
    const g = Math.round(stops[i][1] + (stops[i + 1][1] - stops[i][1]) * f);
    const b = Math.round(stops[i][2] + (stops[i + 1][2] - stops[i][2]) * f);
    return `rgb(${r},${g},${b})`;
}
function hotText(value, max = 16) {
    // Dark text on the bright cyan end, light text on the dark navy/violet end.
    return (value / max) > 0.7 ? '#04141a' : '#e6edff';
}

/* Green / red mask */
function maskColor(value) {
    return value > 0.5 ? 'var(--green)' : 'rgba(244, 63, 94, 0.2)';
}

/* Blue → Purple → Red correlation scale (readable on light & dark) */
function corrColor(value) {
    const t = Math.min(1, value / 0.7);
    let r, g, b;
    if (t < 0.5) {
        // Blue → Purple
        const s = t / 0.5;
        r = Math.round(60 + 130 * s);
        g = Math.round(130 * (1 - s));
        b = Math.round(220 - 40 * s);
    } else {
        // Purple → Red
        const s = (t - 0.5) / 0.5;
        r = Math.round(190 + 55 * s);
        g = Math.round(20 * (1 - s));
        b = Math.round(180 * (1 - s));
    }
    return `rgb(${r},${g},${b})`;
}

/* ── Grid rendering ──────────────────────────────────────────────────────── */

function renderGrid(containerId, data, options = {}) {
    const el = document.getElementById(containerId);
    if (!el) return;
    const colorFn  = options.colorFn  || tealColor;
    const textFn   = options.textFn   || null;
    const maxVal   = options.maxVal   || 16;
    const showVals = options.showVals || false;
    const animate  = options.animate  !== undefined ? options.animate : false;

    el.innerHTML = '';
    for (let i = 0; i < 8; i++) {
        for (let j = 0; j < 8; j++) {
            const v = data[i][j];
            const cell = document.createElement('div');
            cell.className = 'cell' + (showVals ? ' show-val' : '');
            cell.style.backgroundColor = colorFn(v, maxVal);
            if (showVals) {
                cell.textContent = typeof v === 'number' ? (Number.isInteger(v) ? v : v.toFixed(1)) : v;
                cell.style.color = textFn ? textFn(v, maxVal) : tealText(v, maxVal);
            }
            cell.title = `[${i},${j}] = ${typeof v === 'number' ? Math.round(v * 100) / 100 : v}`;
            if (animate) {
                cell.style.opacity = '0';
                cell.style.transition = `opacity 0.3s ease ${(i * 8 + j) * 8}ms`;
                requestAnimationFrame(() => { cell.style.opacity = '1'; });
            }
            el.appendChild(cell);
        }
    }
}

/* ── Difference & similarity ─────────────────────────────────────────────── */

function diffGrid(a, b) {
    const result = [];
    for (let i = 0; i < 8; i++) {
        result.push([]);
        for (let j = 0; j < 8; j++) {
            result[i].push(Math.abs(a[i][j] - b[i][j]));
        }
    }
    return result;
}

function similarity(a, b) {
    let total = 0;
    for (let i = 0; i < 8; i++)
        for (let j = 0; j < 8; j++)
            total += Math.abs(a[i][j] - b[i][j]);
    return 1 - total / (64 * 16);
}

/* ── Animated value counter ──────────────────────────────────────────────── */

function animateValue(el, start, end, duration = 600, suffix = '') {
    const range = end - start;
    const startTime = performance.now();
    function step(now) {
        const elapsed = now - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic
        const current = Math.round(start + range * eased);
        el.textContent = current + suffix;
        if (progress < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
}

/* ── Learning path step activation ──────────────────────────────────────── */

function activateLpStep(el) {
    document.querySelectorAll('.lp-step').forEach(s => s.classList.remove('lp-active'));
    el.classList.add('lp-active');
}

/* ── Hint modal (challenge + security) ───────────────────────────────────── */

function openHintModal() {
    var m = document.getElementById('hintModal');
    var o = document.getElementById('hintOverlay');
    if (m) m.classList.add('open');
    if (o) o.classList.add('open');
}

function closeHintModal() {
    var m = document.getElementById('hintModal');
    var o = document.getElementById('hintOverlay');
    if (m) m.classList.remove('open');
    if (o) o.classList.remove('open');
    // Intentionally do NOT reactivate Explore — keep the last visited phase
    // active so the lesson Next button advances along the flow on close.
    // Use the Explore pill itself if you want to return to the start.
}

function showAnswer() {
    const answer = document.querySelector('.challenge-box .answer'), open = answer.classList.toggle('open');
    const button = document.getElementById('reflectAnswerBtn');
    if (button) { button.textContent = open ? 'Hide answer' : 'Show answer'; button.setAttribute('aria-expanded', String(open)); }
}

/* ── Step completion tracking (localStorage) ─────────────────────────────── */

function getVisitedSteps() {
    try {
        const progress = JSON.parse(localStorage.getItem('portalProgress') || '{}');
        return (typeof lessonId !== 'undefined' && progress[lessonId]) || [];
    } catch(e) { return []; }
}

function applyVisitedSteps() {
    if (typeof drawLessonSide === 'function') { drawLessonSide(); return; }      // lesson_base.html draws its own side
    const visited = getVisitedSteps();
    const items = document.querySelectorAll('.sidebar li');
    items.forEach((li) => {
        const link = li.querySelector('a');
        if (!link) return;
        const href = link.getAttribute('href');
        const match = href.match(/\/step\/(\d+)/);
        if (match && visited.includes(parseInt(match[1]))) {
            li.classList.add('visited');
        }
    });
}

/* ── Mobile sidebar toggle ───────────────────────────────────────────────── */

function toggleSidebar() {
    const side = document.querySelector('.sidebar');
    if (!side.classList.contains('open')) keepOpener('lessonSide');
    const open = side.classList.toggle('open');
    const overlay = document.querySelector('.sidebar-overlay');
    if (overlay) overlay.classList.toggle('show', open);
    const button = document.querySelector('.mobile-toggle');
    if (button) button.setAttribute('aria-expanded', String(open));
    if (open) { const link = side.querySelector('a'); if (link) link.focus({ preventScroll: true }); }
    else returnToOpener('lessonSide');
}

/* ── Keyboard navigation ─────────────────────────────────────────────────── */

function setupKeyboardNav(currentStep) {
    document.addEventListener('keydown', (e) => {
        // Don't intercept when typing in inputs
        if (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT' || e.target.tagName === 'TEXTAREA') return;

        if (e.key === 'ArrowLeft' && currentStep > 0) {
            window.location.href = `/step/${currentStep - 1}`;
        } else if (e.key === 'ArrowRight' && currentStep < 9) {
            window.location.href = `/step/${currentStep + 1}`;
        }
    });
}

/* ── Utility ─────────────────────────────────────────────────────────────── */

async function fetchJSON(url) {
    const res = await fetch(url);
    return res.json();
}

/* ── Similarity meter helper ─────────────────────────────────────────────── */

function updateSimMeter(containerId, sim) {
    const el = document.getElementById(containerId);
    if (!el) return;
    const pct = (sim * 100).toFixed(0);
    const color = sim > 0.85 ? 'var(--red)' : sim > 0.7 ? 'var(--orange)' : 'var(--green)';
    el.innerHTML = `
        <span style="font-size:13px; color:var(--text-dim); min-width:70px;">Similarity</span>
        <div class="meter-track">
            <div class="meter-fill" style="width:${pct}%; background:${color};"></div>
        </div>
        <span class="meter-label" style="color:${color}">${pct}%</span>
    `;
}
