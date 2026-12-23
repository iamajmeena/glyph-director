# Glyph Director

by Ajay K Meena. Private repository, not for sharing. All rights reserved.

A skill for Claude Code that edits a talking-head video in one go: words behind the speaker, readable captions, pictures, camera and sounds, in 30 styles: reels (9:16), wide YouTube videos and documentaries (16:9). It works on the video file; no editing software is needed.

## Install (Windows)

1. Install Python 3.10 and FFmpeg.
2. In this folder: `powershell -ExecutionPolicy Bypass -File install.ps1`
   Optional: `-Sounds "D:\my sounds"` and `-Pictures "D:\my pictures"`.
3. In Claude Code: "edit this reel in Night Signal" and give the video.

Paid sound packs are **not** in this repository. Without a sound folder the video is made without effects.

## What is where

- `skill/SKILL.md`: what Claude reads. `install.ps1` puts it into `~/.claude/skills/glyph-director` with the right paths.
- `glyph_auto/`: the engine. Each style is one file (`night.py`) and its painter (`night_paint.py`).
- `assets/`: fonts (OFL / Apache, see `Font notices.txt`), cut-out and face models, pictures of things.
- `tests/`: `python -m unittest discover -s tests`

The engine is developed in the Glyph Motions Auto project; this folder is built with its `tools/reel_package.py`. Change things there, then build again.
