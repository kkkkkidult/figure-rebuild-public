"""Compile reviewed annotations into editable line and UTF-16 text instructions."""
import math
from coordinates import numbers, place


def runs(parts):
    offsets, words, pos = [], [], 0
    for value, role in parts:
        if role not in ('base', 'sub', 'sup') or not isinstance(value, str) or not value.strip():
            raise ValueError('invalid label part')
        end = pos + len(value.encode('utf-16-le')) // 2
        offsets.append([pos, end, role])
        words.append(value)
        pos = end
    if not words:
        raise ValueError('empty label')
    return {'text': ''.join(words), 'ranges': offsets}


def outline(p, q, width):
    x, y = p
    dx, dy = q[0]-x, q[1]-y
    length = math.hypot(dx, dy)
    if length < width*3:
        raise ValueError('arrow too short for outline')
    u, v = dx/length, dy/length
    def point(a, b):
        return [x+u*a-v*b, y+v*a+u*b]
    stem = length - width*1.25
    return [point(0,-width/2), point(stem,-width/2), point(stem,-width), q,
            point(stem,width), point(stem,width/2), point(0,width/2), point(0,-width/2)]


def compile_plan(data):
    layout = place(data)
    scale = layout['scale']
    ox, oy = layout['origin_pt']
    w, h = layout['pixels']
    def project(p):
        x, y = numbers(p, 2)
        if not (0 <= x <= w and 0 <= y <= h):
            raise ValueError('path outside source')
        return [round(ox+x*scale, 5), round(oy+y*scale, 5)]
    pending, labels, paths = [], [], []
    ids = {r['id'] for r in layout['items']}
    for item in layout['items']:
        if item.get('reviewed') is not True:
            pending.append(item['id'])
            continue
        labels.append({**item, **runs(item['parts'])})
    for arrow in data['paths']:
        key = arrow['id']
        if not isinstance(key, str) or not key.strip() or key in ids:
            raise ValueError('invalid or duplicate path id')
        ids.add(key)
        if arrow.get('reviewed') is not True:
            pending.append(key)
            continue
        pts = [numbers(p, 2) for p in arrow['points_px']]
        if len(pts)<2 or pts[0]==pts[-1]:
            raise ValueError('missing path direction')
        width, = numbers([arrow.get('outline_px', 0)], 1)
        if width < 0 or (width and len(pts)!=2):
            raise ValueError('invalid outline')
        head = arrow.get('arrowhead', not width)
        dash = arrow.get('dash', False)
        if type(head) is not bool or type(dash) is not bool or (width and (head or dash)):
            raise ValueError(f'invalid line style: {key}')
        shape = outline(*pts, width) if width else pts
        coords = [project(p) for p in shape]
        if any(math.dist(a,b)<0.01 for a,b in zip(coords,coords[1:])):
            raise ValueError('zero-length segment')
        paths.append({'id':key, 'points_pt':coords,
                      'tip_pt':project(pts[-1]) if head or width else None,
                      'arrowhead':head, 'dash':dash, 'weight_pt':1.1 if not width else 0.95})
    return {'labels':labels, 'paths':paths, 'pending':pending, 'scale':scale,
            'origin_pt':[ox,oy], 'slide_pt':layout['slide_pt']}


if __name__=='__main__':
    from source_guard import run
    run(compile_plan, 'reaction')
