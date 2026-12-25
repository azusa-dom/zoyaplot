"""Check the interactive model against the renderer used for the paper."""

import json
from pathlib import Path
import shutil
import subprocess
import unittest

import numpy as np

from examples.gallery import wave
from examples.gallery.common import THEME

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("node"), "Requires a JavaScript runtime")
class ShellTests(unittest.TestCase):
    def evaluate(self, script):
        return subprocess.check_output(
            ["node", "-e", 'const m=require("./docs/shell-model.js");\n' + script],
            cwd=ROOT,
        )

    def test_dynamic_samples_and_exported_phases(self):
        phases = [*wave.PHASES, 0.133, 0.768, 0.999, 1.0]
        binary = self.evaluate(
            f"for(const t of {json.dumps(phases)})"
            + """{
              for(const w of [15,30,60]){
                const s = m.snapshot(t,w);
                const a = Float64Array.from([s.rms,...s.field,...s.mean,...s.error]);
                process.stdout.write(Buffer.from(a.buffer));
              }
            }"""
        )
        data = np.frombuffer(binary, dtype="=f8").reshape(len(phases), 3, -1)
        for i, t in enumerate(phases):
            heights = wave.HEIGHT[:, None]
            raw = wave.field(wave.ANGLE, heights, t)
            for j, w in enumerate(wave.WINDOWS):
                diff = wave.field(wave.ANGLE, heights, t, w) - raw
                stats = data[i, j]
                self.assertAlmostEqual(stats[0], np.sqrt((diff**2).mean()), places=12)
                self.assertLessEqual(abs(diff).max(), 2)
                angles = np.arange(-180, 181)
                np.testing.assert_allclose(stats[1:362], wave.field(angles, 0.5, t), atol=1e-12)
                np.testing.assert_allclose(
                    stats[362:723], wave.field(angles, 0.5, t, w), atol=1e-12
                )
                np.testing.assert_allclose(stats[723:].reshape(101, 360), diff[::-1], atol=1e-7)
        np.testing.assert_allclose(data[0], data[-1], atol=1e-12)

    def test_mesh_vertices_and_colours(self):
        values = self.evaluate(
            """for(const p of [0,.2,.4,.6,.854]){
          process.stdout.write(Buffer.from(m.surface(p).buffer));
        }"""
        )
        meshes = np.frombuffer(values, dtype="=f4").reshape(5, 37, 73, 4)
        theta, h = np.meshgrid(np.linspace(-180, 180, 73), np.linspace(0, 1, 37))
        for t, mesh in zip([*wave.PHASES, 0.854], meshes):
            u = wave.field(theta, h, t)
            radius = 29 * np.sqrt(1 - (0.96 * (1 - h)) ** 2) + u
            expected = np.stack(
                [
                    radius * np.sin(np.radians(theta)),
                    -radius * np.cos(np.radians(theta)),
                    62 * (h - 0.54),
                    u,
                ],
                axis=2,
            )
            np.testing.assert_allclose(mesh, expected, atol=2e-6)
        rgb = json.loads(self.evaluate("console.log(JSON.stringify(m.palette))"))
        self.assertEqual(
            ["#%02X%02X%02X" % tuple(colour) for colour in rgb], THEME.cmap("div").colors
        )

    def test_static_and_live_entry_points(self):
        for name in ("README.md", "README.en.md"):
            text = (ROOT / name).read_text()
            for part in (
                "#wave-live",
                "#wave-paper",
                "assets/gallery/wave-demo.gif",
                "assets/gallery/wave.png",
                "assets/gallery/wave.pdf",
            ):
                self.assertIn(part, text)
        self.assertTrue(
            (ROOT / "docs/assets/gallery/wave-demo.gif").read_bytes().startswith(b"GIF89a")
        )
