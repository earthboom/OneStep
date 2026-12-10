import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
module_spec = importlib.util.spec_from_file_location('sprite_review', ROOT / 'scripts/sprite_review.py')
review = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(review)


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        Image.new('RGBA', (128, 64), (20, 40, 80, 255)).save(self.folder / 'sprite.png')
        self.spec = dict(image='sprite.png', canvas=[64, 64], pivot=[32, 54], loop=False,
                         frames=[dict(rect=[0, 0, 64, 64], ms=180, label='anticipation'),
                                 dict(rect=[64, 0, 64, 64], ms=60, label='strike')])

    def manifest(self, spec=None):
        path = self.folder / 'clip.json'
        path.write_text(json.dumps(self.spec if spec is None else spec), encoding='utf-8')
        return path

    def test_offline_preview_embeds_original_and_preserves_files(self):
        manifest = self.manifest()
        originals = {p: p.read_bytes() for p in (manifest, self.folder / 'sprite.png')}
        result = review.build(manifest, self.folder / 'review.html')
        self.assertEqual(result['total_ms'], 240)
        self.assertTrue(result['native_size'])
        html = (self.folder / 'review.html').read_text(encoding='utf-8')
        self.assertIn('data:image/png;base64,', html)
        self.assertNotIn('fetch(', html)
        for p, data in originals.items():
            self.assertEqual(p.read_bytes(), data)

    def test_fractional_outside_and_mixed_canvases_rejected(self):
        for rect in ([63.5, 0, 64, 64], [65, 0, 64, 64], [64, 0, 32, 64]):
            with self.subTest(rect=rect):
                spec = copy.deepcopy(self.spec)
                spec['frames'][1]['rect'] = rect
                with self.assertRaises(ValueError):
                    review.prepare(self.manifest(spec))

    def test_invalid_durations_rejected(self):
        for ms in (0, -1, True, float('nan'), float('inf')):
            with self.subTest(ms=ms):
                spec = copy.deepcopy(self.spec)
                spec['frames'][0]['ms'] = ms
                with self.assertRaises(ValueError):
                    review.prepare(self.manifest(spec))

    def test_display_size_does_not_certify_source_size(self):
        self.spec['canvas'] = [32, 32]
        data, _ = review.prepare(self.manifest())
        self.assertFalse(data['native_size'])

    def test_source_overwrite_rejected(self):
        manifest = self.manifest()
        for path in (manifest, self.folder / 'sprite.png'):
            before = path.read_bytes()
            with self.assertRaises(ValueError):
                review.build(manifest, path)
            self.assertEqual(path.read_bytes(), before)

    def test_label_cannot_close_embedded_script(self):
        self.spec['frames'][0]['label'] = '</script><script>alert(1)</script>'
        review.build(self.manifest(), self.folder / 'review.html')
        html = (self.folder / 'review.html').read_text(encoding='utf-8')
        self.assertNotIn('</script><script>alert', html)
        self.assertIn('\\u003c/script>', html)


if __name__ == '__main__':
    unittest.main()
