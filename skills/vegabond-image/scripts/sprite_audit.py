"""Read-only PNG sprite inspection. Requires Pillow; never repairs artwork.

The default delivery contract is native 64px square cells, <=16 visible RGB
colors and binary alpha. Override these for the actual brief, not to pass a
failed asset. Animation quality, pose, pivots and event timing need review.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys


def inspect(path, *, columns=1, rows=1, cell=64, max_colors=16, alpha='binary'):
    from PIL import Image
    if min(columns, rows, cell, max_colors) < 1:
        raise ValueError('columns, rows, cell and max-colors must be positive')
    if columns * rows > 4096:
        raise ValueError('at most 4096 cells per inspection')
    path = Path(path)
    with Image.open(path) as source:
        if getattr(source, 'n_frames', 1) != 1:
            raise ValueError('supply a static sprite-sheet PNG, not an animated container')
        fmt = source.format
        image = source.convert('RGBA')
    width, height = image.size
    pixels = image.get_flattened_data() if hasattr(image, 'get_flattened_data') else image.getdata()
    colors, alpha_counts = Counter(), Counter()
    for r, g, b, a in pixels:
        alpha_counts[a] += 1
        if a:
            colors[(r, g, b)] += 1
    partial = sum(count for value, count in alpha_counts.items() if 0 < value < 255)
    integral = width % columns == 0 and height % rows == 0
    checks = {
        'png_format': fmt == 'PNG',
        'integral_cells': integral,
        'native_size': (width, height) == (columns * cell, rows * cell),
        'transparent_background': alpha_counts[0] > 0,
        'visible_content': alpha_counts[0] < width * height,
        'alpha_policy': partial == 0 if alpha == 'binary' else True,
        'palette_budget': len(colors) <= max_colors,
    }
    frames, identical, hashes = [], [], {}
    if integral:
        fw, fh = width // columns, height // rows
        for index in range(columns * rows):
            x, y = (index % columns) * fw, (index // columns) * fh
            # Crops exist only in memory for inspection; no output pixels change.
            frame = image.crop((x, y, x + fw, y + fh))
            channel = frame.getchannel('A')
            bbox = channel.getbbox()
            solid = channel.point(lambda value: 255 if value >= 128 else 0).getbbox()
            digest = hashlib.sha256(frame.tobytes()).hexdigest()
            if digest in hashes:
                identical.append([hashes[digest], index])
            else:
                hashes[digest] = index
            frames.append(dict(index=index, rect=[x, y, fw, fh], alpha_bbox=bbox,
                               alpha_ge_128_bbox=solid,
                               touches_cell_edge=bool(bbox and (
                                   bbox[0] == 0 or bbox[1] == 0 or bbox[2] == fw or bbox[3] == fh))))
    failed = [name for name, passed in checks.items() if not passed]
    return dict(ok=not failed, image=str(path.resolve()), sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                size=[width, height], expected_size=[columns * cell, rows * cell],
                contract=dict(columns=columns, rows=rows, cell=cell, max_colors=max_colors, alpha=alpha),
                checks=checks, failed_checks=failed, visible_rgb_colors=len(colors),
                transparent_pixels=alpha_counts[0], opaque_pixels=alpha_counts[255],
                partial_alpha_pixels=partial, frames=frames, identical_frame_pairs=identical,
                limitations='Mechanical checks only; visual identity, cluster quality, intended holds, pose, '
                            'contact, pivot alignment, timing and engine import remain unverified. '
                            'Empty/edge-touching frames and exact duplicates require context, not automatic rejection.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image', type=Path)
    parser.add_argument('--columns', type=int, default=1)
    parser.add_argument('--rows', type=int, default=1)
    parser.add_argument('--cell', type=int, default=64)
    parser.add_argument('--max-colors', type=int, default=16)
    parser.add_argument('--alpha', choices=['binary', 'any'], default='binary')
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    try:
        if args.report and args.report.resolve() == args.image.resolve():
            raise ValueError('report path must not overwrite the input image')
        result = inspect(args.image, columns=args.columns, rows=args.rows, cell=args.cell,
                         max_colors=args.max_colors, alpha=args.alpha)
        output = json.dumps(result, ensure_ascii=False, indent=2)
        if args.report:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            args.report.write_text(output + '\n', encoding='utf-8')
        print(output)
        return 0 if result['ok'] else 1
    except (OSError, ValueError, ImportError) as exc:
        print(json.dumps(dict(ok=False, error=str(exc)), ensure_ascii=False))
        return 2


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
