"""Build a self-contained, read-only HTML preview from explicit sprite rectangles.

Requires Pillow for input inspection. Does not resample or export image files.
Exit 0: preview built, NOT artwork approved. Exit 2: invalid input/execution.
"""
import argparse
import base64
import hashlib
import json
import math
from pathlib import Path
import sys


def number(value, label, positive=False, integer=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(label + ' must be a finite number')
    if positive and value <= 0:
        raise ValueError(label + ' must be positive')
    if integer and not isinstance(value, int):
        raise ValueError(label + ' must be an integer')
    return value


def prepare(manifest, spec=None):
    from PIL import Image
    manifest = Path(manifest).resolve()
    if spec is None:
        spec = json.loads(manifest.read_text(encoding='utf-8-sig'))
    if not isinstance(spec, dict):
        raise ValueError('manifest must be an object')
    source = (manifest.parent / spec['image']).resolve()
    data = source.read_bytes()
    with Image.open(source) as im:
        if im.format != 'PNG' or getattr(im, 'n_frames', 1) != 1:
            raise ValueError('image must be a static PNG')
        width, height = im.size
    canvas = spec['canvas']
    if not isinstance(canvas, list) or len(canvas) != 2:
        raise ValueError('canvas must be [width, height]')
    for n in canvas:
        number(n, 'canvas', positive=True, integer=True)
        if n > 1024:
            raise ValueError('review canvas must be at most 1024 per dimension')
    pivot = spec['pivot']
    if not isinstance(pivot, list) or len(pivot) != 2:
        raise ValueError('pivot must be [x, y] in review-canvas coordinates')
    for n in pivot:
        number(n, 'pivot')
    if not isinstance(spec['loop'], bool):
        raise ValueError('loop must be boolean')
    frames = spec['frames']
    if not isinstance(frames, list) or not 1 <= len(frames) <= 256:
        raise ValueError('supply 1–256 frames')
    cell_size = None
    total = 0
    for f in frames:
        rect = f['rect']
        if not isinstance(rect, list) or len(rect) != 4:
            raise ValueError('rect must be [x, y, width, height]')
        for n in rect:
            number(n, 'rect', integer=True)
        x, y, w, h = rect
        if min(x, y) < 0 or min(w, h) <= 0 or x + w > width or y + h > height:
            raise ValueError('frame rectangle is outside the source PNG')
        if cell_size and cell_size != [w, h]:
            raise ValueError('review requires equal source canvases; reconstruct trim offsets first')
        cell_size = [w, h]
        total += number(f['ms'], 'frame ms', positive=True)
        if not isinstance(f.get('label'), str):
            raise ValueError('each frame needs a descriptive label')
    if not math.isfinite(total) or total > 3600000:
        raise ValueError('clip duration exceeds one hour')
    # Embed original bytes unchanged: the viewer works offline, with no fetch/server.
    return dict(title=str(spec.get('title', manifest.stem)), canvas=canvas, pivot=pivot,
                loop=spec['loop'], frames=frames, total_ms=total,
                image='data:image/png;base64,' + base64.b64encode(data).decode('ascii'),
                source_name=source.name, source_size=[width, height], cell_size=cell_size,
                native_size=cell_size == canvas, sha256=hashlib.sha256(data).hexdigest()), source


def build(manifest, output):
    payload, source = prepare(manifest)
    output = Path(output).resolve()
    if output in (Path(manifest).resolve(), source):
        raise ValueError('output must not overwrite source PNG or manifest')
    if output.suffix.lower() != '.html':
        raise ValueError('output must be an .html file')
    script_root = Path(__file__).resolve().parent
    template = (script_root / 'sprite_review.html').read_text(encoding='utf-8')
    runtime = (script_root / 'sprite_review.js').read_text(encoding='utf-8')
    encoded = json.dumps(payload, ensure_ascii=False, allow_nan=False).replace('<', '\\u003c')
    html = template.replace('/* REVIEW_RUNTIME */', runtime).replace('/* REVIEW_DATA */', encoded)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html, encoding='utf-8')
    return {k: payload[k] for k in ('source_name', 'source_size', 'cell_size', 'native_size', 'total_ms', 'sha256')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        result = build(args.manifest, args.output)
        print(json.dumps(dict(preview=str(args.output.resolve()), **result)))
        return 0
    except (OSError, ValueError, KeyError, TypeError, ImportError) as exc:
        print(json.dumps(dict(error=str(exc))))
        return 2


if __name__ == '__main__':
    sys.exit(main())
