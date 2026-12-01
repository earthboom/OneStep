"""Repair opaque details on native PNG cells and export a synchronized 1x comparison.

Requires Pillow. A patch uses existing sheet colors, frame-local coordinates
and one character per pixel. A dot leaves the source pixel untouched.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from sprite_review import prepare


def read_palette(symbols, image):
    if not isinstance(symbols, dict) or not symbols:
        raise ValueError('provide a palette mapping single symbols to #RRGGBB')
    opaque = {rgb[:3] for _, rgb in image.getcolors(image.width * image.height) if rgb[3] == 255}
    palette = {}
    for symbol, color in symbols.items():
        if len(symbol) != 1 or symbol == '.' or symbol.isspace():
            raise ValueError('palette symbols must be single non-space characters other than a dot')
        if not isinstance(color, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', color):
            raise ValueError(f'invalid RGB color for {symbol}')
        rgb = tuple(bytes.fromhex(color[1:]))
        if rgb not in opaque:
            raise ValueError(f'{color} is outside the opaque source palette')
        palette[symbol] = (*rgb, 255)
    return palette


def paint(image, frame, palette, other_frames):
    patch = frame.get('patch')
    if patch is None:
        return 0
    left, top, width, height = frame['rect']
    ox, oy = patch['at']
    rows = patch['rows']
    if type(ox) is not int or type(oy) is not int or min(ox, oy) < 0:
        raise ValueError('patch origin must contain two non-negative integers')
    if not isinstance(rows, list) or not rows or not all(isinstance(row, str) for row in rows):
        raise ValueError('patch rows must be a nonempty list of strings')
    span = len(rows[0])
    if not span or any(len(row) != span for row in rows):
        raise ValueError('patch rows must form a rectangle')
    if ox + span > width or oy + len(rows) > height:
        raise ValueError(f"patch exceeds frame {frame['label']}")
    changed = 0
    for dy, row in enumerate(rows):
        for dx, symbol in enumerate(row):
            if symbol == '.':
                continue
            point = (left + ox + dx, top + oy + dy)
            before = image.getpixel(point)
            if symbol not in palette:
                raise ValueError(f'unknown palette symbol {symbol!r} at {point}')
            if before[3] != 255:
                raise ValueError(f'patch would paint a non-opaque pixel at {point}')
            if any(x <= point[0] < x + w and y <= point[1] < y + h for x, y, w, h in other_frames):
                raise ValueError(f'edit would also affect another frame at {point}')
            after = palette[symbol]
            image.putpixel(point, after)
            changed += before != after
    return changed


def comparison_frames(source, edited, frames):
    """Columns are before/after. Rows are light/dark, all at native resolution."""
    from PIL import Image
    for frame in frames:
        x, y, w, h = frame['rect']
        bounds = (x, y, x + w, y + h)
        pair = Image.new('RGB', (2 * w, 2 * h))
        for row, background in enumerate(('#cad7d2', '#344955')):
            pair.paste(background, (0, row * h, 2 * w, (row + 1) * h))
            for col, sheet in enumerate((source, edited)):
                cel = sheet.crop(bounds)
                pair.paste(cel, (col * w, row * h), cel.getchannel('A'))
        yield pair


def repair(manifest, destination):
    from PIL import Image
    spec = json.loads(manifest.read_text(encoding='utf-8-sig'))
    clip, path = prepare(manifest, spec)
    if not clip['native_size']:
        raise ValueError('source cells must already match the native canvas')
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != spec['source_sha256'] or clip['sha256'] != spec['source_sha256']:
        raise ValueError('source PNG differs from the one used to author this patch')
    with Image.open(io.BytesIO(data)) as png:
        source = png.convert('RGBA')
    palette = read_palette(spec['palette'], source)
    edited = source.copy()
    frames = clip['frames']
    changed = []
    for index, frame in enumerate(frames):
        other_frames = [f['rect'] for i, f in enumerate(frames) if i != index]
        changed.append(paint(edited, frame, palette, other_frames))
    if not any(changed):
        raise ValueError('patch did not change any pixels')
    if destination.exists():
        raise FileExistsError(f'choose a new output directory: {destination}')
    durations = [f['ms'] for f in frames]
    if any(type(ms) is not int or ms > 65535 for ms in durations):
        raise ValueError('PNG comparison requires whole frame durations from 1 to 65535 ms')
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as staging:
        bundle = Path(staging) / 'bundle'
        bundle.mkdir()
        edited.save(bundle / 'sheet.png')
        with Image.open(bundle / 'sheet.png') as reopened:
            if reopened.convert('RGBA').tobytes() != edited.tobytes():
                raise ValueError('saved PNG differs from the edited pixels')
        boards = comparison_frames(source, edited, frames)
        first = next(boards)
        if len(frames) == 1:
            first.save(bundle / 'comparison.png')
        else:
            first.save(bundle / 'comparison.png', save_all=True, append_images=list(boards),
                       duration=durations, loop=0 if clip['loop'] else 1)
        bundle.rename(destination)
    return changed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--out-dir', required=True, type=Path)
    args = parser.parse_args()
    try:
        changed = repair(args.manifest, args.out_dir)
    except (OSError, ValueError, TypeError, KeyError, ImportError) as error:
        parser.exit(2, f'{error}\n')
    print(json.dumps({'output': str(args.out_dir), 'changed_pixels_per_frame': changed}))


if __name__ == '__main__':
    main()
