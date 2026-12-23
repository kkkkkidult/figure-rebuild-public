import unittest
from coordinates import place


def sample():
    return {'pixels': [120, 80], 'slide_pt': [340, 180], 'inset_pt': 10,
            'items': [{'id': 'a', 'edges_px': [0, 0, 120, 80]},
                      {'id': 'b', 'edges_px': [15, 10, 30, 42], 'text': 'unchanged'}]}


class Layout(unittest.TestCase):
    def test_wide(self):
        a, b = place(sample())['items']
        self.assertEqual(a['rect_pt'], [50, 10, 240, 160])
        self.assertEqual(b['rect_pt'], [80, 30, 30, 64])
        self.assertEqual(b['text'], 'unchanged')

    def test_tall(self):
        d = sample(); d.update(slide_pt=[120, 200], inset_pt=0)
        self.assertEqual(place(d)['items'][0]['rect_pt'], [0, 60, 120, 80])

    def test_fractional(self):
        d = sample(); d['slide_pt'] = [233, 116.7]
        self.assertLess(place(d)['max_roundtrip_px'], 0.00002)

    def test_invalid(self):
        for bad in ([-1,0,1,1], [1,0,1,1], [0,0,121,80], [0,0,1,float('nan')]):
            d = sample(); d['items'][0]['edges_px'] = bad
            with self.assertRaises(ValueError): place(d)

    def test_duplicate(self):
        d = sample(); d['items'][0]['id'] = 'b'
        with self.assertRaises(ValueError): place(d)

    def test_inset(self):
        d = sample(); d['inset_pt'] = 90
        with self.assertRaises(ValueError): place(d)


if __name__ == '__main__':
    unittest.main()
