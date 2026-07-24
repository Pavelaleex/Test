"""PourPour — "Perfect Flow". Shot list + frame renderer."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *

DUR = 31.0

# --------------------------------------------------------------- format
class Fmt:
    def __init__(self, w, h):
        self.W, self.H = w, h
        self.size = (w, h)
        self.aspect = w / h
        self.TS = (w + h) / 2 / 1080          # type scale
        self.tall = h >= w

    def px(self, fh):                          # fraction of height -> px (positions)
        return self.H * fh

    def tp(self, fh):
        """Type unit. Portrait and square measure off height; wide frames get a lift
        so labels don't shrink to nothing when the frame stretches out."""
        return self.H * fh * (1 + 0.55 * max(0.0, self.aspect - 1.0))

# --------------------------------------------------------------- helpers
def label(im, f, text, alpha, y=0.885, size=0.0175, track=0.30, colour=CREAM, shadow=True):
    """Small tracked sans caps, bottom third."""
    if alpha <= 0.01:
        return im
    fo = sans(f.tp(size), "Medium")
    m = type_layer(f.size, [text], fo, f.tp(size) * track, 0, f.W / 2, f.px(y))
    if shadow:
        sh = m.filter(ImageFilter.GaussianBlur(f.tp(0.006)))
        im = paste_mask(im, sh, (14, 13, 12), alpha * 0.55)
    return paste_mask(im, m, colour, alpha)

def rule(im, f, cx, cy, w, alpha, colour=INK, th=None):
    if alpha <= 0.01 or w <= 0:
        return im
    th = th or max(1, int(f.tp(0.0013)))
    m = Image.new("L", f.size, 0)
    ImageDraw.Draw(m).rectangle(
        [cx - w / 2, cy - th / 2, cx + w / 2, cy + th / 2], fill=255)
    return paste_mask(im, m, colour, alpha)

def cream_bg(f, colour=CREAM):
    return Image.new("RGB", f.size, colour)

_bgc = {}
def backdrop(key):
    """The exact backdrop colour of a studio frame, so pasted plates leave no seam."""
    if key not in _bgc:
        im = raw(key)
        w, h = im.size
        patch = np.asarray(im.crop((0, 0, w // 8, h // 12)), np.float32)
        _bgc[key] = tuple(int(v) for v in np.median(patch.reshape(-1, 3), axis=0))
    return _bgc[key]

def plate(f, key, scale, cx, cy):
    """Product photographed on cream, laid onto a canvas of the same cream."""
    im = raw(key)
    base = cream_bg(f, backdrop(key))
    tw = int(f.H * scale * (im.size[0] / im.size[1]))
    th = int(f.H * scale)
    ph = im.resize((tw, th), Image.LANCZOS)
    x, y = int(f.W * cx - tw / 2), int(f.H * cy - th / 2)
    layer = base.copy()
    layer.paste(ph, (x, y))
    m = Image.new("L", f.size, 0)
    fe = max(2, int(f.px(0.004)))
    ImageDraw.Draw(m).rectangle([x + fe, y + fe, x + tw - fe, y + th - fe], fill=255)
    return Image.composite(layer, base, m.filter(ImageFilter.GaussianBlur(fe * 0.8)))

def sharpen(im, amt=0.45):
    return Image.blend(im, im.filter(ImageFilter.UnsharpMask(2.2, 130, 3)), amt)

def fade_seg(p, a, b):
    """1.0 inside [a,b] with soft shoulders."""
    return min(ease(p / a) if a > 0 else 1.0, ease((1 - p) / (1 - b)) if b < 1 else 1.0)

# --------------------------------------------------------------- shots
def s1_open(p, f):
    """Macro on the affirmation, pulling back. The film starts on the words."""
    r0 = rect("hero", 0.478, 0.527, 0.225, f.aspect)
    r1 = rect("hero", 0.485, 0.520, 0.44, f.aspect)
    im = kenburns("hero", r0, r1, ease_out(p), f.size)
    im = grade(im, contrast=1.05, sat=0.92)
    im = sweep(im, ease(p) * 0.8 + 0.05, 0.30)
    im = vignette(im, 0.22)
    if p < 0.14:                                    # fade up from black
        im = mix(Image.new("RGB", f.size, (8, 8, 8)), im, ease(p / 0.14))
    return im

def s2_card(p, f):
    im = cream_bg(f)
    fo = serif(f.tp(0.062), "Light")
    lead = f.tp(0.078)
    m = type_layer(f.size, ["A case for", "slowing down."], fo,
                   f.tp(0.0015), lead, f.W / 2, f.px(0.47))
    im = etch(im, m, ease_out(min(1, p / 0.55)))
    a = fade_seg(p, 0.35, 0.72)
    im = rule(im, f, f.W / 2, f.px(0.575), f.tp(0.055), a * 0.5)
    fo2 = sans(f.tp(0.0155), "Medium")
    m2 = type_layer(f.size, ["POURPOUR"], fo2, f.tp(0.0155) * 0.42, 0, f.W / 2, f.px(0.625))
    im = paste_mask(im, m2, (120, 112, 100), a)
    return grain(im, int(p * 60), 2.4)

def s3_hero(p, f):
    e = ease(p)
    im = plate(f, "hero", 0.90 + 0.055 * e, 0.5, 0.478 + 0.004 * e)
    im = grade(im, contrast=1.02, sat=0.94)
    im = sweep(im, 0.05 + e * 0.95, 0.30)
    im = vignette(im, 0.16)
    a = fade_seg(p, 0.20, 0.80)
    im = label(im, f, "ENGRAVED STEEL CASE", a, y=0.905, colour=(70, 65, 58), shadow=False)
    return im

def s4_lid(p, f):
    """Macro pan across the etched doodles on the lid."""
    # held between the lid's top edge and the hinge seam — nothing else in frame
    r0 = rect("hero", 0.285, 0.230, 0.165, f.aspect)
    r1 = rect("hero", 0.715, 0.236, 0.190, f.aspect)
    im = kenburns("hero", r0, r1, ease(p), f.size)
    im = grade(im, contrast=1.07, sat=0.90)
    im = sweep(im, 0.1 + ease(p), 0.26)
    im = vignette(im, 0.24)
    im = label(im, f, "ENGRAVED,  NOT PRINTED", fade_seg(p, 0.22, 0.80))
    return im

def s5_front(p, f):
    e = ease(p)
    r0 = rect("front", 0.527, 0.550, 0.68, f.aspect)
    r1 = rect("front", 0.540, 0.548, 0.56, f.aspect)
    im = kenburns("front", r0, r1, e, f.size)
    im = grade(im, warmth=0.98, contrast=1.06, sat=0.78, lift=0.015,
               tint=(226, 226, 230), tint_amt=0.05)
    im = sharpen(im, 0.35)
    im = sweep(im, 0.15 + e * 0.9, 0.22)
    im = vignette(im, 0.30)
    im = label(im, f, "CHECKED BY HAND,  ONE AT A TIME", fade_seg(p, 0.22, 0.80))
    return im

def s6_back(p, f):
    e = ease(p)
    r0 = rect("back", 0.440, 0.520, 0.70, f.aspect)
    r1 = rect("back", 0.495, 0.575, 0.56, f.aspect)
    im = kenburns("back", r0, r1, e, f.size)
    im = grade(im, warmth=0.98, contrast=1.06, sat=0.78, lift=0.015,
               tint=(226, 226, 230), tint_amt=0.05)
    im = sharpen(im, 0.35)
    im = sweep(im, 0.1 + e * 0.95, 0.22)
    im = vignette(im, 0.30)
    im = label(im, f, "EVERY SIDE HAS SOMETHING TO FIND", fade_seg(p, 0.22, 0.80))
    return im

def s7_spine(p, f):
    """Push in on the script wordmark, engraved into the spine."""
    e = ease_out(p)
    # widened as needed so the wordmark stays whole in square and landscape too
    r0 = fit_rect("spine", 0.450, 0.390, 0.52, 0.30, f.aspect)
    r1 = fit_rect("spine", 0.447, 0.550, 0.30, 0.22, f.aspect)
    im = kenburns("spine", r0, r1, e, f.size)
    im = grade(im, warmth=0.99, contrast=1.08, sat=0.72, lift=0.02,
               tint=(228, 228, 232), tint_amt=0.06)
    im = sharpen(im, 0.55)
    im = sweep(im, 0.2 + e * 0.85, 0.26, width=0.5)
    im = vignette(im, 0.34)
    return im

def s8_mantra(p, f):
    """The affirmation, spoken by the film itself, over a field of brushed steel."""
    r0 = rect("hero", 0.46, 0.50, 0.36, f.aspect)
    r1 = rect("hero", 0.52, 0.54, 0.30, f.aspect)
    im = kenburns("hero", r0, r1, ease(p), f.size, blur=f.px(0.011))
    im = grade(im, contrast=0.94, sat=0.55, tint=(26, 25, 24), tint_amt=0.42)
    im = sweep(im, 0.1 + ease(p) * 1.1, 0.30, width=0.6)
    im = vignette(im, 0.42)
    lines = ["I relax.", "I let go.", "My life is in", "perfect flow."]
    fo = serif(f.tp(0.058), "Light")
    lead = f.tp(0.075)
    for i, ln in enumerate(lines):
        t0 = 0.10 + i * 0.135
        a = ease(min(1, max(0, (p - t0) / 0.20)))
        if p > 0.90:
            a *= ease((1 - p) / 0.10)
        if a <= 0.01:
            continue
        y0 = f.px(0.50) - (len(lines) - 1) * lead / 2          # block stays centred
        m = type_layer(f.size, [ln], fo, f.tp(0.001), 0, f.W / 2, y0 + i * lead)
        dy = (1 - ease(min(1, max(0, (p - t0) / 0.28)))) * f.tp(0.012)
        if dy > 1:
            m = ImageChops.offset(m, 0, int(dy))
        im = paste_mask(im, m, (247, 243, 236), a)
    return im

def s9_end(p, f):
    im = cream_bg(f)
    a = ease(min(1, p / 0.18))
    fo = serif(f.tp(0.088), "LightIt")
    m = type_layer(f.size, ["PourPour"], fo, f.tp(0.002), 0, f.W / 2, f.px(0.435))
    im = paste_mask(im, m, INK, a)
    w = f.tp(0.075) * ease(min(1, max(0, (p - 0.14) / 0.30)))
    im = rule(im, f, f.W / 2, f.px(0.512), w, a * 0.45)
    a2 = ease(min(1, max(0, (p - 0.22) / 0.24)))
    fo2 = sans(f.tp(0.0185), "Medium")
    m2 = type_layer(f.size, ["THE PERFECT FLOW CASE"], fo2,
                    f.tp(0.0185) * 0.36, 0, f.W / 2, f.px(0.565))
    im = paste_mask(im, m2, (78, 72, 64), a2)
    a3 = ease(min(1, max(0, (p - 0.38) / 0.26)))
    fo3 = sans(f.tp(0.0135), "Light")
    m3 = type_layer(f.size, ["Brushed steel  ·  Hinged lid  ·  Engraved, one by one"], fo3,
                    f.tp(0.0135) * 0.16, 0, f.W / 2, f.px(0.615))
    im = paste_mask(im, m3, (132, 124, 112), a3)
    return grain(im, int(p * 90), 2.2)

# --------------------------------------------------------------- timeline
SHOTS = [
    ("open",   0.00,  3.40, s1_open),
    ("card",   3.10,  6.20, s2_card),
    ("hero",   5.90, 10.20, s3_hero),
    ("lid",    9.90, 13.40, s4_lid),
    ("front", 13.10, 17.00, s5_front),
    ("back",  16.70, 20.60, s6_back),
    ("spine", 20.30, 24.00, s7_spine),
    ("mantra",23.70, 27.80, s8_mantra),
    ("end",   27.50, 31.00, s9_end),
]

def render_frame(t, f, i):
    active = []
    for name, s, e, fn in SHOTS:
        if s <= t < e:
            active.append((name, s, e, fn))
    if not active:
        active = [SHOTS[-1]]
    imgs = []
    for name, s, e, fn in active:
        p = (t - s) / (e - s)
        imgs.append((name, s, e, fn(max(0.0, min(1.0, p)), f)))
    if len(imgs) == 1:
        out = imgs[0][3]
    else:
        (n0, s0, e0, i0), (n1, s1_, e1, i1) = imgs[0], imgs[1]
        w = ease((t - s1_) / max(1e-6, (e0 - s1_)))
        out = mix(i0, i1, w)
    return grain(out, i, 3.2)
