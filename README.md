# Bookmark Manager

> Project #33 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

Save links, tag them, search them and star the ones you use most. A small Flask
app with SQLite storage.

## Features

- Add bookmarks with title, URL and comma-separated tags
- Search across titles, URLs and tags
- Filter by tag
- Star favourites
- Delete bookmarks
- URLs without a scheme get `https://` automatically
- Responsive single-page UI

## Install and run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000.

## API

| Method | Path | Purpose |
|--------|------|---------|
| `GET` | `/api/bookmarks?q=&tag=` | List and search |
| `POST` | `/api/bookmarks` | Create `{title, url, tags}` |
| `PATCH` | `/api/bookmarks/<id>` | Toggle `{favorite: true}` |
| `DELETE` | `/api/bookmarks/<id>` | Delete |

Tags are stored as a normalized comma-separated string, e.g. `python,flask`.

## Test

```bash
python -m unittest -v
```

## Layout

| File | Purpose |
|------|---------|
| `app.py` | Routes, validation and SQLite access |
| `templates/index.html` | UI |
| `static/style.css` | Styling |
| `test_app.py` | API tests |

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 2: Real Projects.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/bookmark-manager)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t bookmark-manager .
docker run -p 8000:8000 -e PORT=8000 bookmark-manager
```
