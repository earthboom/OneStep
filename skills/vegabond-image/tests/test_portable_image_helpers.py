"""Verify the real portable payload, without replacing existing distribution files."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]


class PortableImageTests(unittest.TestCase):
    def test_packaged_review_runs_without_checkout_templates(self):
        spec = importlib.util.spec_from_file_location('portable_build', ROOT / 'portable/build.py')
        builder = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(builder)
        payload = builder.runtime_helpers()
        prefix = 'onestep-strategy/skills/vegabond-image/scripts/'
        self.assertTrue(all(prefix + name in payload for name in
                            ('sprite_audit.py', 'sprite_review.py', 'sprite_review.js', 'sprite_review.html')))
        self.assertIn('onestep-strategy/skills/vegabond-knowledge/scripts/search.py', payload)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name, content in payload.items():
                if name.startswith(prefix):
                    path = root / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(content, encoding='utf-8')
            Image.new('RGBA', (64, 64), (1, 2, 3, 255)).save(root / 'sprite.png')
            manifest = dict(image='sprite.png', canvas=[64, 64], pivot=[32, 54], loop=False,
                            frames=[dict(rect=[0, 0, 64, 64], ms=100, label='hold')])
            (root / 'clip.json').write_text(json.dumps(manifest), encoding='utf-8')
            result = subprocess.run([sys.executable, '-B', str(root / prefix / 'sprite_review.py'),
                                     str(root / 'clip.json'), '--output', str(root / 'review.html')],
                                    capture_output=True, encoding='utf-8', cwd=root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn('data:image/png;base64,', (root / 'review.html').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
