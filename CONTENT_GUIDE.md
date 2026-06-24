## Use the visual command generator

Run the website locally:

```bash
python manage.py build
python manage.py serve
```

Open:

```text
http://127.0.0.1:8000/tools/command-generator/
```

Fill in the form, select PowerShell, Bash, or single-line output, and copy the generated command.

# Content Management Guide

The source content is Markdown. The build script generates all HTML pages and links.

## Add a new video

```bash
python manage.py new-video `
  --playlist 'machine-learning-concepts' `
  --number 3 `
  --title 'Train, Validation, and Test Split' `
  --description 'Learn how datasets are divided for training and evaluation.' `
  --tags 'Training' 'Validation' 'Testing'
```

This creates:

```text
content/playlists/machine-learning-concepts/videos/003-train-validation-and-test-split.md
```

Edit the Markdown, then run:

```bash
python manage.py build
python manage.py validate
```

The generator automatically:

- Creates the HTML page
- Adds the video to the playlist
- Updates counts and progress totals
- Creates previous and next links
- Adds the page to search
- Validates internal links

## Add a new playlist

```bash
python manage.py new-playlist   --title "NumPy"   --description "Arrays, indexing, broadcasting, and numerical computing."   --order 2   --icon NP   --tags Arrays Numerical-Python Foundations
```

Then add its first video:

```bash
python manage.py new-video   --playlist numpy   --number 1   --title "Introduction to NumPy"   --description "Understand NumPy arrays and why they are used in machine learning."   --tags NumPy Arrays Performance
```

Build again:

```bash
python manage.py build
```

The homepage card, playlist page, navigation, counts, progress, and search are generated automatically.

## Add a reference page

Use reference pages for roadmaps, glossaries, formulas, checklists, project notes, and reusable summaries.

```bash
python manage.py new-reference   --title "Classification Metrics"   --description "Accuracy, precision, recall, F1 score, and confusion matrix."   --category "Cheat Sheet"   --order 3   --tags Classification Metrics Revision
```

Edit the generated file and rebuild.

## Source structure

```text
content/
├── playlists/
│   └── machine-learning-concepts/
│       ├── playlist.json
│       └── videos/
│           ├── 001-bias-variance.md
│           └── 002-curse-of-dimensionality.md
└── references/
    ├── ai-ml-roadmap.md
    └── glossary.md
```

## Video metadata

```text
---
title: Bias–Variance Trade-off
description: Understand underfitting, overfitting, and generalization.
video_number: 1
status: completed
duration:
youtube_url:
tags: Bias, Variance, Overfitting
last_updated: 2026-06-25
---
```

Required fields:

- `title`
- `description`
- `video_number`
- `status`

The filename number must match `video_number`.

## Playlist metadata

```json
{
  "slug": "numpy",
  "title": "NumPy",
  "description": "Arrays, indexing, broadcasting, and numerical computing.",
  "order": 2,
  "icon": "NP",
  "status": "active",
  "source_name": "CampusX",
  "source_url": "",
  "tags": ["Arrays", "Numerical Python"]
}
```

The folder name and `slug` must match.

## Recommended lecture format

```markdown
A short overview.

> **Main idea:** The most important idea.

## Definition

Explain the concept.

## How it works

Explain the process.

## Example

Add a practical example.

## Common mistakes

List misunderstandings.

## Key takeaways

- Takeaway one
- Takeaway two

## Quick revision

### Question?

Answer.
```

## Validation

```bash
python manage.py validate
```

It checks:

- Required metadata
- Playlist slug and folder matching
- Filename and video-number matching
- Duplicate video numbers
- Duplicate playlist/reference order values
- Broken generated links

## Preview

```bash
python manage.py serve
```

## GitHub Pages

1. Run `python manage.py build`.
2. Commit the repository, including `docs/`.
3. Push to GitHub.
4. Open **Settings → Pages**.
5. Select **Deploy from a branch**.
6. Select the main branch and `/docs`.

## Vercel

The included `vercel.json` uses:

- Build command: `python -m pip install -r requirements.txt && python manage.py build`
- Output directory: `docs`

Push to GitHub, import into Vercel, and deploy.

## Recommended workflow after each lecture

1. Watch the video.
2. Write rough notes.
3. Correct and expand the notes.
4. Run `new-video`.
5. Replace the generated Markdown body.
6. Run `build`.
7. Run `validate`.
8. Preview.
9. Commit and push.

## Reusable AI-agent prompt

```text
I maintain a Markdown-driven static learning website.

Playlist slug:
[PLAYLIST SLUG]

Video number:
[NUMBER]

Video title:
[TITLE]

My rough notes:
[PASTE NOTES]

Tasks:
1. Correct factual, spelling, and terminology mistakes.
2. Explain the concepts in beginner-friendly language.
3. Add a practical example.
4. Add common mistakes.
5. Add key takeaways.
6. Add three revision questions with answers.
7. Run the appropriate manage.py new-video command.
8. Replace the generated Markdown body with the improved notes.
9. Run python manage.py build.
10. Run python manage.py validate.
11. Do not manually edit generated files inside docs/.
12. Report the source files changed.
```
