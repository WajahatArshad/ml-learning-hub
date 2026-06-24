# ML Learning Hub

A scalable, playlist-based static learning platform for documenting AI, machine learning, deep learning, MLOps, and generative-AI lectures.

## Why this version is easy to scale

You do not manually edit navigation, counts, previous/next links, search entries, or generated HTML.

1. Add or edit Markdown in `content/`.
2. Run `python manage.py build`.
3. Deploy the generated `docs/` folder.

## Features

- Playlist-first homepage
- One generated HTML page per video
- Dedicated playlist pages
- Reference library
- Global search
- Light and dark themes
- Browser-based progress tracking
- Previous and next video navigation
- Responsive design
- Reading progress bar
- Markdown tables and code blocks
- Automated content and link validation
- GitHub Pages and Vercel support

## Structure

```text
ml-learning-hub/
├── content/
│   ├── playlists/
│   └── references/
├── templates/
├── static/
├── docs/                  # generated website
├── manage.py
├── site_config.json
├── CONTENT_GUIDE.md
├── requirements.txt
└── vercel.json
```

## Install

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
```

## Build and preview

```bash
python manage.py build
python manage.py serve
```

Open `http://127.0.0.1:8000`.

## Add content

Read [`CONTENT_GUIDE.md`](CONTENT_GUIDE.md).

## Important

Edit files in `content/`, `templates/`, or `static/`.

Do not manually edit `docs/`; it is replaced on every build.


## Browser command generator

After building the site, open:

```text
docs/tools/command-generator/index.html
```

Or while serving locally:

```text
http://127.0.0.1:8000/tools/command-generator/
```

The form generates PowerShell, Bash, or single-line commands for:

- New playlists
- New videos
- New references
- Building
- Validation
- Local preview
