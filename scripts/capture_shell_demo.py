"""Record actual pointer drags for the README. Optional tools: Playwright, Chrome, FFmpeg."""

import argparse
from math import cos, pi, sin
from pathlib import Path
from shutil import copyfile
from subprocess import run
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def capture(frames):
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 970})
        page.goto((ROOT / "docs/index.html").as_uri() + "#wave-live")
        page.locator("#shell-expand").click()
        # The recording frame excludes the surrounding page. A ring marks the mouse contact.
        page.add_style_tag(
            content="""
          #shell-dialog {width:850px}
          #shell-dialog #shell-player {padding:10px 12px}
          #shell-expand, #shell-tips {display:none}
          #shell-dialog .recording-pointer {position:fixed;width:16px;height:16px;
            border:2px solid #fff;box-shadow:0 0 0 1.5px #174f80;border-radius:50%;
            transform:translate(-50%,-50%);background:#165c9c55;pointer-events:none}
        """
        )
        page.evaluate(
            """() => {
          const point = document.createElement('i');
          point.className='recording-pointer'; point.hidden=true;
          document.querySelector('#shell-dialog').append(point);
          window.addEventListener('pointermove', e=>{
            point.style.left=e.clientX+'px';point.style.top=e.clientY+'px';
          });
          window.addEventListener('pointerdown',()=>{point.hidden=false});
          window.addEventListener('pointerup',()=>{point.hidden=true});
        }"""
        )
        page.wait_for_function("document.querySelector('#shell-rms').textContent.includes('0.649')")
        box = page.locator("#shell-player").bounding_box()
        sequence = 0

        def record(times=1):
            nonlocal sequence
            page.evaluate(
                "() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))"
            )
            file = frames / f"{sequence:03d}.png"
            page.screenshot(path=file, clip=box)
            sequence += 1
            for _ in range(1, times):
                copyfile(file, frames / f"{sequence:03d}.png")
                sequence += 1

        record(6)
        rect = page.locator("#shell-mesh").bounding_box()
        x = rect["x"] + rect["width"] * 0.36
        y = rect["y"] + rect["height"] * 0.5
        page.mouse.move(x, y)
        page.mouse.down()
        for i in range(1, 29):
            a = 2 * pi * i / 28
            page.mouse.move(x + 52 * (1 - cos(a)), y + 25 * sin(a))
            record()
        page.mouse.up()
        record(3)
        slider = page.locator("#shell-time").bounding_box()
        x = slider["x"] + 6.5
        y = slider["y"] + slider["height"] / 2
        page.mouse.move(x, y)
        page.mouse.down()
        for i in range(1, 33):
            a = 2 * pi * i / 32
            page.mouse.move(x + 0.205 * (1 - cos(a)) * (slider["width"] - 13), y)
            record()
        page.mouse.up()
        record(4)
        browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New GIF path")
    path = parser.parse_args().output
    if path.exists():
        raise FileExistsError(path)
    with TemporaryDirectory() as directory:
        frames = Path(directory)
        capture(frames)
        run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-n",
                "-framerate",
                "12",
                "-i",
                str(frames / "%03d.png"),
                "-filter_complex",
                "split[x][y];[x]palettegen[p];[y][p]paletteuse=dither=none:diff_mode=rectangle",
                "-loop",
                "0",
                str(path),
            ],
            check=True,
        )


if __name__ == "__main__":
    main()
