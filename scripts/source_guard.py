"""Bind a reviewed inventory and a working copy to one local source image."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import warnings


def identify(image):
    from PIL import Image
    raw = Path(image).read_bytes()
    with warnings.catch_warnings():
        warnings.simplefilter('error', Image.DecompressionBombWarning)
        with Image.open(io.BytesIO(raw)) as im:
            if getattr(im, 'n_frames', 1) != 1 or im.getexif().get(274, 1) != 1:
                raise ValueError('normalize orientation and select one frame before annotation')
            im.load()
            size = list(im.size)
    return {'pixels': size, 'source_sha256': hashlib.sha256(raw).hexdigest()}


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON field: ' + key)
        result[key] = value
    return result


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'), object_pairs_hook=unique)


def index(doc, field, mode):
    records = doc[field]
    if not isinstance(records, list):
        raise ValueError('expected array: ' + field)
    out = {}
    for item in records:
        key = item['id']
        if not isinstance(key, str) or not key.strip() or key in out:
            raise ValueError(f'invalid or duplicate {field} ID: {key}')
        if item.get('reviewed') is not True or item.get('reviewed_on') != doc['source_sha256']:
            raise ValueError(f'review required for this image: {key}')
        if field == 'paths':
            if not all(type(item.get(k)) is bool for k in ('arrowhead', 'dash')):
                raise ValueError(f'explicit arrowhead and dash required: {key}')
            for k in ('from_id', 'to_id'):
                if not isinstance(item.get(k), str) or not item[k].strip():
                    raise ValueError(f'missing endpoint {k}: {key}')
        elif mode == 'reaction' and not item.get('parts'):
            raise ValueError(f'missing text runs: {key}')
        out[key] = item
    return out


def checked(image, reference, working, compiler, mode):
    if mode not in ('regions', 'reaction'):
        raise ValueError('unknown inventory type')
    if Path(reference).samefile(working):
        raise ValueError('a separate reviewed inventory is required')
    source = identify(image)
    ref, data = load(reference), load(working)
    for doc in (ref, data):
        if doc.get('source_sha256') != source['source_sha256']:
            raise ValueError('source changed or unbound: start a new inventory')
        if doc.get('pixels') != source['pixels']:
            raise ValueError('source dimensions do not match')
        if doc.get('pending') or doc.get('unresolved'):
            raise ValueError('unresolved review items')
        if mode == 'regions' and doc.get('paths'):
            raise ValueError('use reactions.py for paths')
    for field in ('slide_pt', 'inset_pt'):
        if ref.get(field, 0) != data.get(field, 0):
            raise ValueError('canvas changed: ' + field)
    for field in (('items', 'paths') if mode == 'reaction' else ('items',)):
        before, after = (index(doc, field, mode) for doc in (ref, data))
        if before.keys() != after.keys():
            raise ValueError(f'{field} missing={sorted(before.keys()-after.keys())} added={sorted(after.keys()-before.keys())}')
        for key, record in before.items():
            other = after[key]
            changed = sorted(k for k in record.keys() | other.keys()
                             if k not in record or k not in other or record[k] != other[k])
            if changed:
                raise ValueError(f'{field} {key} changed: {changed}')
    plan = compiler(data)
    if plan.get('pending'):
        raise ValueError('pending review')
    return {**plan, **source, 'check_scope': 'source-and-annotations-only'}


def run(compiler, mode):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('annotations', type=Path)
    cli.add_argument('--image', type=Path, required=True)
    cli.add_argument('--reference', type=Path, required=True)
    args = cli.parse_args()
    try:
        result = checked(args.image, args.reference, args.annotations, compiler, mode)
        print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    except (ValueError, KeyError, OSError, TypeError, ImportError) as exc:
        cli.error(str(exc))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description='Read the fingerprint before measuring the source.')
    cli.add_argument('image', type=Path)
    print(json.dumps(identify(cli.parse_args().image)))
