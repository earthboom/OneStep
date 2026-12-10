"""Consumer checks for declared pixel-sprite delivery requirements."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/sprite_audit.py'


class SpriteAuditTests(unittest.TestCase):
    def run_audit(self, image, *args):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'fixture.png'
            image.save(path)
            result = subprocess.run([sys.executable, '-B', str(SCRIPT), str(path), *args],
                                    capture_output=True, encoding='utf-8')
            self.assertTrue(result.stdout, result.stderr)
            return result.returncode, json.loads(result.stdout)

    def test_native_hard_edge_sprite_passes(self):
        image = Image.new('RGBA', (64, 64))
        image.paste((30, 60, 100, 255), (20, 10, 40, 54))
        code, data = self.run_audit(image)
        self.assertEqual(code, 0)
        self.assertTrue(data['ok'])
        self.assertEqual(data['visible_rgb_colors'], 1)

    def test_rgba_without_clear_pixels_is_not_transparent(self):
        code, data = self.run_audit(Image.new('RGBA', (64, 64), (0, 0, 0, 255)))
        self.assertEqual(code, 1)
        self.assertIn('transparent_background', data['failed_checks'])

    def test_generated_style_cannot_pass_native_grid_and_palette(self):
        image = Image.new('RGBA', (130, 64))
        for x in range(50):
            image.putpixel((x + 2, 10), (x, 20, 60, 128))
        code, data = self.run_audit(image, '--columns', '2')
        self.assertEqual(code, 1)
        self.assertTrue({'native_size', 'palette_budget', 'alpha_policy'} <= set(data['failed_checks']))

    def test_fractional_cells_rejected_without_invented_slices(self):
        image = Image.new('RGBA', (129, 64))
        image.putpixel((4, 4), (1, 2, 3, 255))
        code, data = self.run_audit(image, '--columns', '2')
        self.assertEqual(code, 1)
        self.assertIn('integral_cells', data['failed_checks'])
        self.assertEqual(data['frames'], [])

    def test_identical_hold_is_a_warning_not_a_motion_verdict(self):
        image = Image.new('RGBA', (128, 64))
        image.putpixel((10, 10), (1, 2, 3, 255))
        image.putpixel((74, 10), (1, 2, 3, 255))
        code, data = self.run_audit(image, '--columns', '2')
        self.assertEqual(code, 0)
        self.assertEqual(data['identical_frame_pairs'], [[0, 1]])
        self.assertIn('visual', data['limitations'])


if __name__ == '__main__':
    unittest.main()
