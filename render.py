#!/usr/bin/env python3
"""Headless renderer for Pose Studio.

Usage:
  python render.py --scene-preset 雙人餵粥 out.png
  python render.py scene.json out.png --size 1400x1960
  python render.py scene.json out.png --preset ebook --zoom-fit
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV_PY = ROOT / ".venv" / "bin" / "python"
if VENV_PY.exists() and Path(sys.executable).resolve() != VENV_PY.resolve():
    os.execv(str(VENV_PY), [str(VENV_PY), *sys.argv])


def parse_size(s: str) -> tuple[int, int]:
    w, h = s.lower().replace("×", "x").split("x")
    return int(w), int(h)


def main() -> int:
    p = argparse.ArgumentParser(description="Headless Pose Studio renderer")
    p.add_argument("scene", nargs="?", help="Scene JSON path, or - for stdin")
    p.add_argument("output", nargs="?", help="Output PNG path")
    p.add_argument("--size", help="WxH, e.g. 1400x1960")
    p.add_argument("--preset", help="Export preset: ebook, hires, banner, original")
    p.add_argument("--scene-preset", help="Built-in scene: 雙人餵粥 / 站立起點 (or feed / stand)")
    p.add_argument("--zoom-fit", action="store_true", help="Zoom so figures fit inside the frame")
    p.add_argument("--html", default=str(ROOT / "pose-studio.html"))
    p.add_argument("--width", type=int, default=1600, help="Browser viewport width")
    p.add_argument("--height", type=int, default=1000, help="Browser viewport height")
    args = p.parse_args()

    # Allow: render.py --scene-preset feed out.png
    if args.output is None and args.scene and args.scene.lower().endswith(".png"):
        args.output = args.scene
        args.scene = None
    if not args.output:
        p.error("output PNG path is required")

    scene_data = None
    if args.scene == "-":
        scene_data = json.loads(sys.stdin.read())
    elif args.scene:
        scene_data = json.loads(Path(args.scene).read_text(encoding="utf-8"))

    html = Path(args.html).resolve()
    if not html.exists():
        sys.exit(f"HTML not found: {html}")
    url = html.as_uri() + "?headless=1"

    size = None
    if args.size:
        size = parse_size(args.size)

    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            headless=True,
            args=[
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--ignore-gpu-blocklist",
                "--enable-webgl",
                "--allow-file-access-from-files",
                "--disable-gpu-sandbox",
            ],
        )
        page = browser.new_page(viewport={"width": args.width, "height": args.height})
        page.goto(url, wait_until="load", timeout=60_000)
        page.wait_for_function("() => window.poseStudioReady === true", timeout=30_000)
        # Let a few frames render (shadows, layout)
        page.wait_for_timeout(400)

        data_url = page.evaluate(
            """async (opts) => {
                const api = window.poseAPI;
                if (opts.preset) api.setExport(opts.preset);
                if (opts.size) api.setExport(opts.size[0], opts.size[1]);
                if (opts.scene) api.loadScene(opts.scene);
                if (opts.scenePreset) api.loadPreset(opts.scenePreset);
                if (opts.zoomFit) api.zoomToFit(0.10);
                await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
                return await api.exportPNG();
            }""",
            {
                "preset": args.preset,
                "size": list(size) if size else None,
                "scene": scene_data,
                "scenePreset": args.scene_preset,
                "zoomFit": args.zoom_fit,
            },
        )
        browser.close()

    if not data_url or not data_url.startswith("data:image/png"):
        sys.exit("exportPNG did not return a PNG data URL")
    b64 = data_url.split(",", 1)[1]
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(base64.b64decode(b64))
    print(f"wrote {out} ({out.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
