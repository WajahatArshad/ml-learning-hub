#!/usr/bin/env python3
"""Build and manage the ML Learning Hub static site."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from dataclasses import dataclass
from datetime import date
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import mistune
from jinja2 import Environment, FileSystemLoader, select_autoescape


ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "site_config.json"


class ContentError(RuntimeError):
    """Raised when content or configuration is invalid."""


@dataclass
class ParsedMarkdown:
    metadata: dict[str, Any]
    body: str


def slugify(value: str) -> str:
    value = re.sub(r"[^a-z0-9]+", "-", value.lower().strip())
    return value.strip("-")


class HeadingRenderer(mistune.HTMLRenderer):
    def __init__(self) -> None:
        super().__init__(escape=False)
        self.headings: list[tuple[int, str, str]] = []
        self.used_ids: set[str] = set()

    def unique_slug(self, text: str) -> str:
        base = slugify(re.sub(r"<[^>]+>", "", text)) or "section"
        result = base
        counter = 2
        while result in self.used_ids:
            result = f"{base}-{counter}"
            counter += 1
        self.used_ids.add(result)
        return result

    def heading(self, text: str, level: int, **attrs: Any) -> str:
        plain = re.sub(r"<[^>]+>", "", text).strip()
        heading_id = self.unique_slug(plain)
        if level in (2, 3):
            self.headings.append((level, heading_id, plain))
        return f'<h{level} id="{heading_id}">{text}</h{level}>\n'


def load_json(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ContentError(f"Missing required file: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ContentError(f"Invalid JSON in {path}: {exc}") from exc


def parse_scalar(value: str) -> Any:
    value = value.strip()
    if not value:
        return ""
    if value.lower() in {"true", "false"}:
        return value.lower() == "true"
    if re.fullmatch(r"-?\d+", value):
        return int(value)
    if "," in value:
        return [part.strip() for part in value.split(",") if part.strip()]
    return value


def parse_markdown_file(path: Path) -> ParsedMarkdown:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ContentError(f"{path} must start with a front matter block.")

    parts = text.split("---\n", 2)
    if len(parts) != 3:
        raise ContentError(f"{path} has invalid front matter.")

    metadata: dict[str, Any] = {}
    for line_number, line in enumerate(parts[1].splitlines(), start=2):
        if not line.strip():
            continue
        if ":" not in line:
            raise ContentError(f"{path}:{line_number} must use 'key: value'.")
        key, value = line.split(":", 1)
        metadata[key.strip()] = parse_scalar(value)

    return ParsedMarkdown(metadata=metadata, body=parts[2].strip())


def require_fields(metadata: dict[str, Any], fields: list[str], path: Path) -> None:
    missing = [field for field in fields if metadata.get(field) in (None, "")]
    if missing:
        raise ContentError(f"{path} is missing: {', '.join(missing)}")


def markdown_to_html(body: str) -> tuple[str, str]:
    renderer = HeadingRenderer()
    converter = mistune.create_markdown(
        renderer=renderer,
        plugins=["table", "strikethrough"],
    )
    rendered = converter(body)

    if not renderer.headings:
        return rendered, "<p>No sections.</p>"

    toc = ["<ul>"]
    current_level = 2
    for level, heading_id, title in renderer.headings:
        while level > current_level:
            toc.append("<ul>")
            current_level += 1
        while level < current_level:
            toc.append("</ul>")
            current_level -= 1
        toc.append(f'<li><a href="#{heading_id}">{title}</a></li>')
    while current_level > 2:
        toc.append("</ul>")
        current_level -= 1
    toc.append("</ul>")
    return rendered, "\n".join(toc)


def relative_url(current_output: Path, target_relative: str, output_root: Path) -> str:
    target = output_root / target_relative
    return Path(os.path.relpath(target, current_output.parent)).as_posix()


def load_content(config: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    content_root = ROOT / config.get("content_directory", "content")
    playlists: list[dict[str, Any]] = []

    playlists_root = content_root / "playlists"
    if playlists_root.exists():
        for playlist_dir in sorted(path for path in playlists_root.iterdir() if path.is_dir()):
            metadata_path = playlist_dir / "playlist.json"
            playlist = load_json(metadata_path)
            require_fields(
                playlist,
                ["slug", "title", "description", "order", "icon", "status"],
                metadata_path,
            )

            if playlist["slug"] != playlist_dir.name:
                raise ContentError(
                    f"{metadata_path}: slug must match folder '{playlist_dir.name}'."
                )

            playlist["order"] = int(playlist["order"])
            playlist["tags"] = playlist.get("tags", [])
            playlist["output_path"] = f"playlists/{playlist['slug']}/index.html"
            playlist["videos"] = []

            for video_path in sorted((playlist_dir / "videos").glob("*.md")):
                parsed = parse_markdown_file(video_path)
                require_fields(
                    parsed.metadata,
                    ["title", "description", "video_number", "status"],
                    video_path,
                )

                match = re.match(r"^(\d+)-(.+)\.md$", video_path.name)
                if not match:
                    raise ContentError(f"{video_path.name} must follow NUMBER-video-name.md.")

                filename_number = int(match.group(1))
                video_number = int(parsed.metadata["video_number"])
                if filename_number != video_number:
                    raise ContentError(
                        f"{video_path}: filename number {filename_number} "
                        f"does not match video_number {video_number}."
                    )

                rendered, toc = markdown_to_html(parsed.body)
                video = dict(parsed.metadata)
                video.update({
                    "video_number": video_number,
                    "slug": match.group(2),
                    "tags": video.get("tags", []),
                    "html": rendered,
                    "toc": toc,
                    "output_path": (
                        f"playlists/{playlist['slug']}/"
                        f"{video_number:03d}-{match.group(2)}/index.html"
                    ),
                    "progress_key": (
                        f"playlist:{playlist['slug']}:video:{video_number:03d}"
                    ),
                })
                playlist["videos"].append(video)

            playlist["videos"].sort(key=lambda item: item["video_number"])
            playlist["progress_keys"] = [
                video["progress_key"] for video in playlist["videos"]
            ]
            playlists.append(playlist)

    playlists.sort(key=lambda item: item["order"])

    references: list[dict[str, Any]] = []
    references_root = content_root / "references"
    if references_root.exists():
        for reference_path in sorted(references_root.glob("*.md")):
            parsed = parse_markdown_file(reference_path)
            require_fields(
                parsed.metadata,
                ["title", "description", "category", "order"],
                reference_path,
            )
            rendered, toc = markdown_to_html(parsed.body)
            reference = dict(parsed.metadata)
            reference.update({
                "order": int(reference["order"]),
                "slug": reference_path.stem,
                "tags": reference.get("tags", []),
                "html": rendered,
                "toc": toc,
                "output_path": f"references/{reference_path.stem}/index.html",
            })
            references.append(reference)

    references.sort(key=lambda item: item["order"])
    return playlists, references


def validate_source() -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    config = load_json(CONFIG_PATH)
    playlists, references = load_content(config)

    slugs = [item["slug"] for item in playlists]
    if len(slugs) != len(set(slugs)):
        raise ContentError("Playlist slugs must be unique.")

    orders = [item["order"] for item in playlists]
    if len(orders) != len(set(orders)):
        raise ContentError("Playlist order values must be unique.")

    for playlist in playlists:
        numbers = [video["video_number"] for video in playlist["videos"]]
        if len(numbers) != len(set(numbers)):
            raise ContentError(f"{playlist['title']} has duplicate video numbers.")

    ref_orders = [item["order"] for item in references]
    if len(ref_orders) != len(set(ref_orders)):
        raise ContentError("Reference order values must be unique.")

    print(
        f"Source validation passed: {len(playlists)} playlists, "
        f"{sum(len(p['videos']) for p in playlists)} videos, "
        f"{len(references)} references."
    )
    return config, playlists, references


def build_search_items(
    playlists: list[dict[str, Any]],
    references: list[dict[str, Any]],
    current_output: Path,
    output_root: Path,
) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []

    for playlist in playlists:
        items.append({
            "type": "Playlist",
            "title": playlist["title"],
            "description": playlist["description"],
            "tags": playlist["tags"],
            "url": relative_url(current_output, playlist["output_path"], output_root),
        })
        for video in playlist["videos"]:
            items.append({
                "type": f"Video · {playlist['title']}",
                "title": video["title"],
                "description": video["description"],
                "tags": video["tags"],
                "url": relative_url(current_output, video["output_path"], output_root),
            })

    for reference in references:
        items.append({
            "type": reference["category"],
            "title": reference["title"],
            "description": reference["description"],
            "tags": reference["tags"],
            "url": relative_url(current_output, reference["output_path"], output_root),
        })
    return items


def render_page(
    environment: Environment,
    template_name: str,
    output_file: Path,
    output_root: Path,
    common_context: dict[str, Any],
    **context: Any,
) -> None:
    output_file.parent.mkdir(parents=True, exist_ok=True)

    def url_for(target_relative: str) -> str:
        return relative_url(output_file, target_relative, output_root)

    page_context = dict(common_context)
    page_context.update(context)
    page_context["url_for"] = url_for
    output_file.write_text(
        environment.get_template(template_name).render(**page_context),
        encoding="utf-8",
    )


LINK_PATTERN = re.compile(r"(?:href|src)=[\"']([^\"']+)[\"']", re.IGNORECASE)


def validate_generated_site(output_root: Path) -> None:
    broken: list[str] = []
    for html_file in output_root.rglob("*.html"):
        text = html_file.read_text(encoding="utf-8")
        for value in LINK_PATTERN.findall(text):
            if value.startswith(
                ("#", "http://", "https://", "mailto:", "tel:", "data:", "javascript:")
            ):
                continue
            clean = value.split("#", 1)[0].split("?", 1)[0]
            if clean and not (html_file.parent / clean).resolve().exists():
                broken.append(f"{html_file.relative_to(output_root)} -> {value}")

    if broken:
        raise ContentError("Broken generated links:\n" + "\n".join(broken))
    print("Generated-link validation passed.")


def build_site() -> None:
    config, playlists, references = validate_source()
    output_root = ROOT / config.get("output_directory", "docs")

    cname = None
    if (output_root / "CNAME").exists():
        cname = (output_root / "CNAME").read_text(encoding="utf-8")

    if output_root.exists():
        shutil.rmtree(output_root)
    output_root.mkdir(parents=True)

    if cname:
        (output_root / "CNAME").write_text(cname, encoding="utf-8")

    shutil.copytree(ROOT / "static", output_root / "assets")

    environment = Environment(
        loader=FileSystemLoader(ROOT / "templates"),
        autoescape=select_autoescape(["html", "xml"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )

    all_progress_keys = [
        video["progress_key"]
        for playlist in playlists
        for video in playlist["videos"]
    ]
    common = {
        "site": config,
        "playlists": playlists,
        "references": references,
        "all_progress_keys": all_progress_keys,
        "total_videos": len(all_progress_keys),
    }

    render_page(
        environment, "home.html", output_root / "index.html", output_root, common,
        page_title="Home", meta_description=config["description"], active_nav="home"
    )
    render_page(
        environment, "playlists_index.html", output_root / "playlists/index.html",
        output_root, common, page_title="Playlists",
        meta_description="Browse all machine-learning playlists and lecture notes.",
        active_nav="playlists",
    )

    for playlist in playlists:
        render_page(
            environment, "playlist.html", output_root / playlist["output_path"],
            output_root, common, page_title=playlist["title"],
            meta_description=playlist["description"], active_nav="playlists",
            playlist=playlist,
        )
        for index, video in enumerate(playlist["videos"]):
            previous_video = playlist["videos"][index - 1] if index > 0 else None
            next_video = (
                playlist["videos"][index + 1]
                if index + 1 < len(playlist["videos"])
                else None
            )
            render_page(
                environment, "video.html", output_root / video["output_path"],
                output_root, common, page_title=video["title"],
                meta_description=video["description"], active_nav="playlists",
                playlist=playlist, video=video,
                previous_video=previous_video, next_video=next_video,
            )

    render_page(
        environment, "references_index.html", output_root / "references/index.html",
        output_root, common, page_title="References",
        meta_description="Roadmaps, glossaries, formulas, and reusable revision notes.",
        active_nav="references",
    )
    for reference in references:
        render_page(
            environment, "reference.html", output_root / reference["output_path"],
            output_root, common, page_title=reference["title"],
            meta_description=reference["description"], active_nav="references",
            reference=reference,
        )

    search_output = output_root / "search/index.html"
    render_page(
        environment, "search.html", search_output, output_root, common,
        page_title="Search",
        meta_description="Search playlists, lecture notes, concepts, and references.",
        active_nav="search",
        search_items=build_search_items(playlists, references, search_output, output_root),
    )
    render_page(
        environment,
        "command_generator.html",
        output_root / "tools/command-generator/index.html",
        output_root,
        common,
        page_title="Command Generator",
        meta_description="Generate ready-to-run commands for playlists, video notes, references, builds, validation, and local previews.",
        active_nav="tools",
    )

    render_page(
        environment, "404.html", output_root / "404.html", output_root, common,
        page_title="Page not found",
        meta_description="The requested page could not be found.",
        active_nav="",
    )

    validate_generated_site(output_root)
    print(
        f"Built {len(playlists)} playlists, {len(all_progress_keys)} videos, "
        f"and {len(references)} references into {output_root}."
    )


def create_playlist(args: argparse.Namespace) -> None:
    config = load_json(CONFIG_PATH)
    slug = args.slug or slugify(args.title)
    target = ROOT / config.get("content_directory", "content") / "playlists" / slug
    if target.exists():
        raise ContentError(f"Playlist already exists: {target}")

    (target / "videos").mkdir(parents=True)
    metadata = {
        "slug": slug,
        "title": args.title,
        "description": args.description,
        "order": args.order,
        "icon": args.icon or args.title[:2].upper(),
        "status": "active",
        "source_name": args.source_name or "",
        "source_url": args.source_url or "",
        "tags": args.tags or [],
    }
    (target / "playlist.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    print(f"Created playlist: {target}")


def create_video(args: argparse.Namespace) -> None:
    config = load_json(CONFIG_PATH)
    playlist_dir = (
        ROOT / config.get("content_directory", "content")
        / "playlists" / args.playlist
    )
    if not playlist_dir.exists():
        raise ContentError(f"Unknown playlist: {args.playlist}")

    slug = args.slug or slugify(args.title)
    output = playlist_dir / "videos" / f"{args.number:03d}-{slug}.md"
    if output.exists():
        raise ContentError(f"Video already exists: {output}")

    tags = ", ".join(args.tags or [])
    output.write_text(
        f"""---
title: {args.title}
description: {args.description}
video_number: {args.number}
status: in-progress
duration:
youtube_url: {args.youtube_url or ""}
tags: {tags}
last_updated: {date.today().isoformat()}
---

Write a short overview of the lecture here.

> **Main idea:** Write the most important concept from this video.

## Concept one

Explain the first concept in beginner-friendly language.

## Concept two

Explain the second concept and include an example.

## Common mistakes

- Add a common misunderstanding.
- Explain how to avoid it.

## Key takeaways

- First takeaway.
- Second takeaway.
- Third takeaway.

## Quick revision

### Revision question one?

Write the answer.

### Revision question two?

Write the answer.
""",
        encoding="utf-8",
    )
    print(f"Created video note: {output}")


def create_reference(args: argparse.Namespace) -> None:
    config = load_json(CONFIG_PATH)
    references_dir = (
        ROOT / config.get("content_directory", "content") / "references"
    )
    references_dir.mkdir(parents=True, exist_ok=True)
    output = references_dir / f"{args.slug or slugify(args.title)}.md"
    if output.exists():
        raise ContentError(f"Reference already exists: {output}")

    tags = ", ".join(args.tags or [])
    output.write_text(
        f"""---
title: {args.title}
description: {args.description}
category: {args.category}
order: {args.order}
tags: {tags}
last_updated: {date.today().isoformat()}
---

Write the reference material here.

## Section one

Add reusable notes, definitions, formulas, or checklists.

## Section two

Add another reference section.
""",
        encoding="utf-8",
    )
    print(f"Created reference: {output}")


def serve_site(args: argparse.Namespace) -> None:
    config = load_json(CONFIG_PATH)
    output_root = ROOT / config.get("output_directory", "docs")
    if not (output_root / "index.html").exists():
        build_site()

    os.chdir(output_root)
    server = ThreadingHTTPServer((args.host, args.port), SimpleHTTPRequestHandler)
    print(f"Serving at http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage the ML Learning Hub.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("build")
    commands.add_parser("validate")

    serve = commands.add_parser("serve")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8000)

    playlist = commands.add_parser("new-playlist")
    playlist.add_argument("--title", required=True)
    playlist.add_argument("--description", required=True)
    playlist.add_argument("--order", type=int, required=True)
    playlist.add_argument("--slug")
    playlist.add_argument("--icon")
    playlist.add_argument("--source-name")
    playlist.add_argument("--source-url")
    playlist.add_argument("--tags", nargs="*")

    video = commands.add_parser("new-video")
    video.add_argument("--playlist", required=True)
    video.add_argument("--number", type=int, required=True)
    video.add_argument("--title", required=True)
    video.add_argument("--description", required=True)
    video.add_argument("--slug")
    video.add_argument("--youtube-url")
    video.add_argument("--tags", nargs="*")

    reference = commands.add_parser("new-reference")
    reference.add_argument("--title", required=True)
    reference.add_argument("--description", required=True)
    reference.add_argument("--category", required=True)
    reference.add_argument("--order", type=int, required=True)
    reference.add_argument("--slug")
    reference.add_argument("--tags", nargs="*")
    return parser


def main() -> int:
    args = make_parser().parse_args()
    try:
        if args.command == "build":
            build_site()
        elif args.command == "validate":
            config, _, _ = validate_source()
            output_root = ROOT / config.get("output_directory", "docs")
            if output_root.exists():
                validate_generated_site(output_root)
        elif args.command == "serve":
            serve_site(args)
        elif args.command == "new-playlist":
            create_playlist(args)
        elif args.command == "new-video":
            create_video(args)
        elif args.command == "new-reference":
            create_reference(args)
    except ContentError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
