"""Shared helpers: money, identifiers, fonts, label recording, scanning effects."""
import random, json, os, io, math, subprocess
from decimal import Decimal, ROUND_HALF_UP
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image, ImageFilter, ImageDraw, ImageEnhance
import numpy as np

FONT_DIR = os.path.join(os.path.dirname(__file__), 'fonts')
def register_fonts():
    for name, f in [('Hand', 'ReenieBeanie.ttf'), ('Hand2', 'HomemadeApple-Regular.ttf'), ('Type', 'CourierPrime-Regular.ttf')]:
        p = os.path.join(FONT_DIR, f)
        if os.path.exists(p):
            try: pdfmetrics.registerFont(TTFont(name, p))
            except Exception: pass
    for name, f in [('Carlito', '/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf'), ('CarlitoB', '/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf'),
                    ('Caladea', '/usr/share/fonts/truetype/crosextra/Caladea-Regular.ttf'), ('CaladeaB', '/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf'),
                    ('FreeSans', '/usr/share/fonts/truetype/freefont/FreeSans.ttf'), ('FreeSansB', '/usr/share/fonts/truetype/freefont/FreeSansBold.ttf'),
                    ('FreeSerif', '/usr/share/fonts/truetype/freefont/FreeSerif.ttf'), ('FreeSerifB', '/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf'),
                    ('FreeMono', '/usr/share/fonts/truetype/freefont/FreeMono.ttf'), ('SerifB', '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'),
                    ('Sans', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'), ('SansB', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),
                    ('Cond', '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf'), ('CondB', '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'),
                    ('Mono', '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'), ('Serif', '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf')]:
        try: pdfmetrics.registerFont(TTFont(name, f))
        except Exception: pass

D = Decimal
def m(x):
    return D(str(x)).quantize(D('0.01'), rounding=ROUND_HALF_UP)
def fmt(x, dollar=False, paren=False):
    v = m(x); s = f"{abs(v):,.2f}"
    if v < 0: s = f"({s})" if paren else f"-{s}"
    return ('$' if dollar else '') + s

# Identifiers in ranges the government never issues.
UNISSUED_EIN_PREFIX = ['07', '08', '09', '17', '18', '19', '28', '29', '49', '69', '70', '78', '79', '89', '96', '97']
def ein(rng):
    return f"{rng.choice(UNISSUED_EIN_PREFIX)}-{rng.randint(1000000, 9999999)}"
def ssn(rng):
    # Area 900-999 with group 40-49: never issued as an SSN or an ITIN.
    return f"9{rng.randint(10, 99)}-{rng.randint(40, 49)}-{rng.randint(1000, 9999)}"
def phone(rng, area):
    return f"({area}) 555-01{rng.randint(10, 99)}"

class Recorder:
    """Records where each labelled value is drawn, page by page, in points from the top-left."""
    def __init__(self, doc_id, page_h=792):
        self.doc_id, self.page_h, self.page, self.fields, self.pages = doc_id, page_h, 1, [], []
    def new_page(self, doc_type):
        if self.pages: self.page += 1
        self.pages.append({'page': self.page, 'doc_type': doc_type})
    def text(self, c, x, y, s, field=None, font='Sans', size=9, value=None):
        prev = (c._fontname, c._fontsize)
        c.setFont(font, size); c.drawString(x, y, s); c.setFont(*prev)
        if field:
            w = pdfmetrics.stringWidth(s, font, size)
            self.fields.append({'field': field, 'raw': s, 'value': value if value is not None else s, 'page': self.page,
                                'box': [round(x, 1), round(self.page_h - y - size, 1), round(x + w, 1), round(self.page_h - y + 2, 1)],
                                **({'handwritten': True} if font.startswith('Hand') else {})})   # a signature or hand entry is read as handwriting
    def rtext(self, c, x, y, s, field=None, font='Sans', size=9, value=None):
        w = pdfmetrics.stringWidth(s, font, size); self.text(c, x - w, y, s, field, font, size, value)
    def label(self, file, extra=None):
        d = {'document_id': self.doc_id, 'file': file, 'pages': self.pages, 'fields': self.fields}
        if extra: d.update(extra)
        return d

# ---------- scanning, faxing and phone-photo effects ----------
def raster(pdf_path, dpi=150):
    out = pdf_path + '.r'
    subprocess.run(['pdftoppm', '-r', str(dpi), '-png', pdf_path, out], check=True)
    d = os.path.dirname(pdf_path) or '.'; base = os.path.basename(out)
    files = sorted(f for f in os.listdir(d) if f.startswith(base) and f.endswith('.png'))
    imgs = [Image.open(os.path.join(d, f)).convert('L') for f in files]
    for f in files: os.remove(os.path.join(d, f))
    return imgs

GEOM = []   # geometry of each treated page, read by treat() so labelled boxes can follow the text

def scan_effect(img, rng, strength=1.0):
    ang = rng.uniform(-1.6, 1.6) * strength
    GEOM.append(('rotate', ang))
    img = img.rotate(ang, resample=Image.BICUBIC, expand=False, fillcolor=255)
    arr = np.asarray(img).astype(np.float32)
    arr += np.random.default_rng(rng.randint(0, 10**6)).normal(0, 9 * strength, arr.shape)
    arr = np.clip(arr * rng.uniform(0.93, 1.0) + rng.uniform(0, 12), 0, 255)
    img = Image.fromarray(arr.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.5 * strength))
    return img

def fax_effect(img, rng):
    img = img.resize((img.width // 2, img.height // 2)).resize((img.width, img.height))
    img = scan_effect(img, rng, 0.8)
    return img.point(lambda p: 255 if p > 150 else 0).convert('L')

def phone_photo(img, rng):
    img = img.convert('RGB'); w, h = img.size
    pad = int(w * 0.08)
    canvas = Image.new('RGB', (w + 2 * pad, h + 2 * pad), (118, 104, 86))
    canvas.paste(img, (pad, pad)); W, H = canvas.size
    j = lambda: rng.uniform(0.0, 0.05)
    src = [(0, 0), (W, 0), (W, H), (0, H)]
    dst = [(W * j(), H * j()), (W * (1 - j()), H * j() * 0.5), (W * (1 - j() * 0.5), H * (1 - j())), (W * j() * 0.7, H)]
    A = []; B = []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    coeffs = np.linalg.solve(np.array(A), np.array(B))
    GEOM.append(('photo', pad, [float(x) for x in coeffs]))
    canvas = canvas.transform((W, H), Image.PERSPECTIVE, tuple(coeffs), Image.BICUBIC, fillcolor=(118, 104, 86))
    shade = Image.linear_gradient('L').resize((W, H)).rotate(rng.choice([0, 90, 180, 270])).point(lambda p: int(185 + p * 0.27))
    canvas = Image.composite(canvas, Image.new('RGB', (W, H), (0, 0, 0)), shade)
    canvas = ImageEnhance.Color(canvas).enhance(0.9).filter(ImageFilter.GaussianBlur(0.6))
    return canvas

def move_box(box, geom, page_w, page_h, dpi=150):
    """Moves a box drawn on the original page to where a scan, fax or photo put it.
    Boxes on scanned and faxed pages stay in points. Boxes on a photo become pixels of the image."""
    import math
    pts = [(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])]
    if geom[0] == 'rotate':
        t = math.radians(geom[1]); cx, cy = page_w / 2, page_h / 2
        m = [(cx + (x - cx) * math.cos(t) + (y - cy) * math.sin(t), cy - (x - cx) * math.sin(t) + (y - cy) * math.cos(t)) for x, y in pts]
    else:
        pad, co = geom[1], geom[2]; k = dpi / 72
        Hi = np.linalg.inv(np.array([[co[0], co[1], co[2]], [co[3], co[4], co[5]], [co[6], co[7], 1]]))
        m = []
        for x, y in pts:
            v = Hi @ np.array([x * k + pad, y * k + pad, 1]); m.append((v[0] / v[2], v[1] / v[2]))
    return [round(min(p[0] for p in m), 1), round(min(p[1] for p in m), 1), round(max(p[0] for p in m), 1), round(max(p[1] for p in m), 1)]

def images_to_pdf(imgs, path):
    imgs = [i.convert('RGB') for i in imgs]
    imgs[0].save(path, save_all=True, append_images=imgs[1:], resolution=150)

def ocr_ok(path, must_contain):
    """Confirm a rendered file is readable by OCR: every phrase in must_contain is found."""
    txt = ''
    if path.lower().endswith('.pdf'):
        for im in raster(path, 200):
            txt += subprocess.run(['tesseract', '-', '-', '--psm', '3'], input=_png(im), capture_output=True).stdout.decode(errors='ignore')
    else:
        txt = subprocess.run(['tesseract', path, '-', '--psm', '3'], capture_output=True).stdout.decode(errors='ignore')
    norm = ' '.join(txt.split()).lower()
    return {p: (p.lower() in norm) for p in must_contain}

def _png(im):
    b = io.BytesIO(); im.save(b, 'PNG'); return b.getvalue()

def dump(obj, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f: json.dump(obj, f, indent=2, default=str)
