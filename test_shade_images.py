# -*- coding: utf-8 -*-
"""🖼️ 29/12/2026: "אותה תמונה ראשית לכל הגוונים" (42 מוצרים של הודה ואי.אל.אף הוצגו כך באתר).
בודק על הדף הבנוי: בתוך קבוצת גוונים, שני ברקודים לא מציגים כתמונה ראשית קובץ זהה, ולכל תמונה ראשית יש קובץ.
חריגים מוכרים (מידות של פיג'מה, אותו מוצר בשני נפחים) רשומים ב-KNOWN עם סיבה.
לא תופס: תמונה שונה של הגוון הלא נכון. את זה רואים רק בעין מול אתר המותג.
שימוש:  python3 catalog/test_shade_images.py [index.html]
"""
import collections, hashlib, json, os, re, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith('.html') else os.path.join(HERE, 'index.html')

KNOWN = {
    frozenset(['3600000428597QBJM', '3600000428597QBJS']): 'מידות של אותה פיג\'מה',
    frozenset(['36000428570SPAS.R', '3600428570SPAXS.R']): 'מידות של אותה פיג\'מה',
    frozenset(['3600000428597SPAL', '3600000428597SPAS']): 'מידות של אותה פיג\'מה',
    frozenset(['3600000420076SPCL', '3600000420076SPCM', '3600000420076SPCS', '360000420076SPCXS']): 'מידות של אותה פיג\'מה',
    frozenset(['5056446619677', '5056446658928']): 'אותו ספריי 34 מ"ל, שני ברקודים',
    frozenset(['689304180986', '689304180993']): 'אותה קופסת ערכה, הגוון בעיפרון שבפנים',
    frozenset(['3614272725010', '3614272725034', '3614272725041']): 'פתוח: מלאי 0, עוד לא נמצאה תמונה לכל גוון',
}

def imgs(v):
    return v.get('imgs') or v.get('images') or []

def scan(page):
    html = open(page, encoding='utf-8').read()
    groups = json.loads(re.search(r'const GROUPS = (\[.*?\]);\n', html, re.S).group(1))
    dup, missing, checked = [], [], 0
    for g in groups:
        by = collections.defaultdict(list)
        for v in g['variants']:
            if not imgs(v):
                continue
            p = os.path.join(HERE, imgs(v)[0])
            if not os.path.exists(p):
                missing.append((v['barcode'], imgs(v)[0])); continue
            checked += 1
            if len(g['variants']) > 1:
                by[hashlib.md5(open(p, 'rb').read()).hexdigest()].append(v['barcode'])
        dup += [(g['name_he'], sorted(b)) for b in by.values() if len(b) > 1 and frozenset(b) not in KNOWN]
    return dup, missing, checked


class ShadeImages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dup, cls.missing, cls.checked = scan(PAGE)

    def test_checked_enough(self):
        self.assertGreater(self.checked, 800)

    def test_main_image_exists(self):
        self.assertEqual(self.missing, [])

    def test_no_two_shades_share_main_image(self):
        self.assertEqual(self.dup, [], '\n' + '\n'.join(f'{n}: {" ".join(b)}' for n, b in self.dup))


if __name__ == '__main__':
    unittest.main(argv=[sys.argv[0]])
