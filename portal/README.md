# AI Ninja Program — Training Portal

Interactive training portal for the AI Ninja Program. All 24 lessons across 6 stages are fully built with step-through content pages, lectures and labs, questions to reflect on, quizzes, and progress tracking.

## Quick start

```bash
cd portal
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000 (this is the direct `python app.py` port; via `docker-compose up` from the repo root the portal is published on **http://localhost:5545**).

## What's included

- **24 interactive lessons** across 6 stages (Classic ML, Intermediate ML, Neural Networks, Generative AI, AI Factories, CP AI Security)
- **133 steps**, each with something to change yourself: a demo, a chart that reacts, or a comparison
- **Up to five parts per step**: Explore, Read (lecture), Build (lab guide), Compare (solution) and Reflect. Texts and solutions come from `curriculum/`
- **Reflect questions** with expandable answers on every step, plus a per-lesson multiple-choice **quiz**
- **Progress tracking** stored server-side in SQLite, keyed by a per-browser token (visited steps, bookmarks, and last-visited state survive cache clears)
- **Settings page** at `/settings` — dark or light, home layout (stages or neuron map), clear progress; kept in the browser, no sign-in
- **Dark/light theme** toggle
- **Brand identity** — the masked ninja face (favicon + top bar), and a colour and a numbered seal for each of the 6 stages

## Structure

```
portal/
  app.py              Main Flask app (auto-discovers lesson Blueprints, settings page, content + run APIs)
  config.py           Curriculum structure (stages, lessons, metadata); the order of its list is the order of the course
  runner.py            Script executor (subprocess + matplotlib capture)
  users.py             Server-side progress store (SQLite, per-browser token)
  site_settings.py     Home layout: the allowed layouts and the default (PORTAL_HOME_VIEW)
  requirements.txt
  static/
    style.css          Older portal styles, kept as the base layer
    refresh.css        The current look ("Night dojo"), loaded after style.css; dark and light
    nav.css            Navigation in a lesson: tab row, step list, bottom bar
    kit.css, kit.js    Building blocks of the lesson pages (figures, controls, dialogs, charts)
    reading.css, .js   Look of the Read, Build and Compare tabs
    app.js             Theme toggle, grid rendering, progress tracking
    favicon.svg        Favicon (the masked ninja face), with PNG copies beside it
    lecture_assets/    Pre-rendered matplotlib figures for lecture panels
  templates/
    portal_base.html   Shared layout (top bar, theme toggle)
    _topbar.html       Top bar: brand, stage tiles, progress ring, settings
    _stage_band.html   One stage with its lessons, shared by home and stage page
    home.html          Homepage with roadmap and stage cards
    stage.html         Individual stage view
    lesson_base.html   Step page layout (sidebar, tab row, bottom bar)
    quiz.html          Per-lesson multiple-choice quiz
    settings.html      Settings page (look, home layout, progress)
    choose_logo.html   Logo picker
    icons.html         SVG icon library (brand logo, stage and lesson icons)
  lessons/
    s1_01_what_is_ml/  ... through s6_03_protecting_ai_factory/
    (24 lesson Blueprints, each with __init__.py + templates/)
    The ids keep their first numbers: s6_* is shown as stage 5 and s5_* as stage 6
```

## Adding a new interactive lesson

1. Create `portal/lessons/<folder>/` with `__init__.py`
2. Define a Flask `Blueprint` named `bp`
3. Add step templates under `templates/<lesson_id>/`
4. Add the lesson to `config.py` with `has_app: True`, at its place in the course
5. The portal auto-registers it on startup
