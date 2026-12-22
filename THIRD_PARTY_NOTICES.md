# Third-party inventory and distribution status

> **2026-10-23 update:** owner explicitly requested actual Glyph template reuse.
> Five proprietary owner-supplied installed templates now have isolated copies
> under assets/glyph-originals and in the NEW Auto DRFX namespace. Their source
> paths/hashes are recorded; originals were not edited. Initial “no old Glyph
> templates copied” statement below is historical. Flow currently depends on the
> installed Fuse.GlyphFlow; complete distribution/dependency audit is still pending.
> Latest full status: CONTINUE_STATUS_2026-10-23.md. Development resumed.
> The EXE now bundles a separate CPython 3.10.11 stdlib/runtime with LICENSE.txt
> and GMA_RUNTIME_MANIFEST.json; no helper site-packages were copied. Frozen speech
> dependencies are also collected by PyInstaller; full notices audit is pending.

2026-10-22. Development record, not a finished release license manifest.

- Application Python code and GMA graph generator were independently authored in this project.
- New seed DRB was generated in Resolve from an original blank Fusion composition.
- No old Glyph Motions templates, CaptionPro macros or GPL source were copied into the runtime.
- Reference repositories remain under gitignored `research/repos/`; never include them in releases.
- `faster-whisper==1.2.1` is an optional dependency (MIT). It was installed on the machine already;
  no inference was run in this session. CTranslate2 4.8.2 also pre-existed. Full transitive dependency
  licenses, binary build options, redistributed notices and supported CUDA matrix need release audit.
- Source references include AutoSubs (MIT), Nolam subtitles tool (MIT), OpenCaptions (MIT),
  TypeTrack (MIT), WhisperX (BSD-2-Clause at the cloned revision). Exact SHAs and metadata:
  `research/repository_inventory.json`. Architecture/API lessons were studied; apps were not bundled.
- StoryToolkitAI is GPL-3.0 research-only. CaptionPro is excluded from commercial derivation;
  GitHub API returned NOASSERTION, and the supplied brief identifies noncommercial/third-party restrictions.
- Model weights are not bundled. Existing local faster-whisper caches were discovered but not downloaded
  or redistributed. Their model-card licenses and all optional alignment/diarization model terms remain to be audited.
- Nirmala UI is referenced as an installed Windows font. No font binaries were copied or bundled.
- FFmpeg executable was detected, not redistributed. Codec/build license review is still required if packaging it.
- Blackmagic scripting API files and fusionscript.dll are resolved from the user's installation, not bundled.

Before shipping: pin the actual dependency graph, archive licenses/model cards at exact versions,
include required notices and test installation on a clean machine. Do not label this inventory a completed legal audit.

## Added 2026-12-22 (reel files without Resolve)
- MODNet portrait matting weights (`assets/cutout/modnet.onnx`), Apache 2.0, from Hugging Face `Xenova/modnet`; licence text beside the file.
- `lupa` 2.8 (MIT; contains LuaJIT/Lua, MIT) runs the caption engine outside Resolve.
- `skia-python` 144.1 (BSD-3-Clause; contains Skia, BSD-3-Clause) draws its shapes.
