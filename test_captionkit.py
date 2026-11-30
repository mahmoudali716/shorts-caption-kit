import unittest
from captionkit import draft_cues, lint, render, stamp, validate, wrap_text

class CaptionTests(unittest.TestCase):
    def test_arabic_is_preserved(self):
        text = 'افتح الباب بهدوء'
        self.assertIn(text, render([dict(start=0, end=2, text=text)]))
    def test_wrap(self):
        self.assertEqual(wrap_text('one two three', 7), 'one two\nthree')
    def test_hours(self):
        self.assertEqual(stamp(3601002), '01:00:01,002')
    def test_vtt(self):
        result = render([dict(start=0.125, end=2, text='<hello> & bye')], 'vtt')
        self.assertTrue(result.startswith('WEBVTT\n\n'))
        self.assertIn('00:00:00.125 --> 00:00:02.000', result)
        self.assertIn('&lt;hello&gt; &amp; bye', result)
    def test_overlap(self):
        with self.assertRaises(ValueError):
            validate([dict(start=0, end=2, text='a'), dict(start=1, end=3, text='b')])
    def test_invalid_times(self):
        for start, end in [(-1, 2), (2, 2), (3, 2), (float('nan'), 2), (0, float('inf')), (False, 2), (0, 0.0001)]:
            with self.subTest(start=start, end=end), self.assertRaises(ValueError):
                validate([dict(start=start, end=end, text='a')])
    def test_invalid_input(self):
        for cues in [[], {}, [1], [dict(start=0, end=1)], [dict(start=0, end=1, text=' ')]]:
            with self.assertRaises(ValueError):
                validate(cues)
    def test_draft_boundaries(self):
        cues = draft_cues('first\n\nsecond\nthird', 10)
        self.assertEqual(cues[0]['start'], 0)
        self.assertEqual(cues[-1]['end'], 10)
        self.assertEqual(cues[1]['start'], cues[0]['end'])
        validate(cues)
    def test_empty_draft(self):
        with self.assertRaises(ValueError): draft_cues(' ', 3)
        with self.assertRaises(ValueError): draft_cues('a\nb', 0.001)
    def test_lint(self):
        self.assertTrue(lint([dict(start=0, end=0.1, text='too fast to read')]))
        self.assertEqual(lint([dict(start=0, end=4, text='hello')]), [])
    def test_long_word_warning(self):
        self.assertTrue(any('word' in w for w in lint([dict(start=0, end=10, text='abcdefgh')], width=3)))
    def test_bad_format(self):
        with self.assertRaises(ValueError): render([dict(start=0, end=1, text='a')], 'xml')

if __name__ == '__main__': unittest.main()
