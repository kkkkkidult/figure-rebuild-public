"""Place measured pixel rectangles on a slide without changing their aspect ratio."""
import math


def numbers(seq, size):
    if not isinstance(seq, (list, tuple)) or len(seq) != size or not all(
        type(v) in (int, float) and math.isfinite(v) for v in seq
    ):
        raise ValueError(f'expected {size} finite numbers')
    return tuple(seq)


def place(data):
    w, h = numbers(data['pixels'], 2)
    sw, sh = numbers(data['slide_pt'], 2)
    pad, = numbers([data.get('inset_pt', 0)], 1)
    if min(w, h) <= 0 or pad < 0 or 2 * pad >= min(sw, sh):
        raise ValueError('invalid canvas or inset')
    scale = min((sw - 2 * pad) / w, (sh - 2 * pad) / h)
    ox, oy = (sw - w * scale) / 2, (sh - h * scale) / 2
    placed = []
    seen = set()
    worst = 0.0
    for item in data['items']:
        key = item['id']
        if not isinstance(key, str) or not key.strip() or key in seen:
            raise ValueError(f'invalid or duplicate id: {key}')
        seen.add(key)
        l, t, r, b = numbers(item['edges_px'], 4)
        if not (0 <= l < r <= w and 0 <= t < b <= h):
            raise ValueError(f'empty or outside image: {key}')
        pt = [round(k, 5) for k in (ox + scale*l, oy + scale*t, scale*(r-l), scale*(b-t))]
        x, y, dx, dy = pt
        if dx <= 0 or dy <= 0:
            raise ValueError(f'sub-precision rectangle: {key}')
        back = [(x-ox)/scale, (y-oy)/scale, (x+dx-ox)/scale, (y+dy-oy)/scale]
        worst = max(worst, *(abs(v-u) for v, u in zip(back, item['edges_px'])))
        placed.append({**item, 'rect_pt': pt})
    if not placed:
        raise ValueError('no regions')
    return {'pixels': [w,h], 'slide_pt': [sw,sh], 'scale': scale, 'origin_pt': [ox,oy],
            'max_roundtrip_px': worst, 'items': placed}


if __name__ == '__main__':
    from source_guard import run
    run(place, 'regions')
