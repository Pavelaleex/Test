"""
PourPour — "Perfect Flow" promo film.
Still-motion renderer: Ken Burns + etched-type reveals + specular sweeps, from the
four source product photographs. No stock, no external assets.
"""
import os, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

SRC = "/root/.claude/uploads/ae9833b0-f613-5d49-9909-0d3032faa670"
IMGS = {
    "hero":  f"{SRC}/6586bddb-IMG_0863.jpeg",   # studio, cream backdrop, 6000x8000
    "front": f"{SRC}/e4dd19d4-IMG_0864.jpeg",   # gloved hand, front face
    "back":  f"{SRC}/869dc72b-IMG_0865.jpeg",   # gloved hand, reverse face
    "spine": f"{SRC}/f173705f-IMG_0866.jpeg",   # spine, PourPour script logo
}
FDIR_SERIF = "/usr/local/lib/python3.11/dist-packages/font_source_serif_pro/files"
FDIR_SANS  = "/usr/local/lib/python3.11/dist-packages/font_manrope/files"

CREAM = (246, 240, 231)
INK   = (38, 35, 32)
LASER = (198, 176, 142)
FPS   = 30

_raw = {}
def raw(key):
    if key not in _raw:
        _raw[key] = Image.open(IMGS[key]).convert("RGB")
    return _raw[key]

# ---------------------------------------------------------------- easing
def ease(t):                       # smooth in/out
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)
def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3
def ease_in(t):
    t = max(0.0, min(1.0, t))
    return t ** 2.4

# ---------------------------------------------------------------- fonts
_fc = {}
def serif(size, style="Light"):
    return _font(f"{FDIR_SERIF}/SourceSerifPro-{style}.otf", size)
def sans(size, style="Light"):
    return _font(f"{FDIR_SANS}/Manrope-{style}.ttf", size)
def _font(path, size):
    k = (path, int(size))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, int(size))
    return _fc[k]

# ---------------------------------------------------------------- type
def text_width(text, font, tracking=0.0):
    if not text:
        return 0.0
    return sum(font.getlength(c) for c in text) + tracking * (len(text) - 1)

def draw_tracked(dr, x, y, text, font, fill, tracking=0.0, anchor="mm"):
    """Draw text with manual letterspacing. anchor: 'mm' centre, 'lm' left."""
    w = text_width(text, font, tracking)
    asc, desc = font.getmetrics()
    if anchor[0] == "m":
        x -= w / 2
    elif anchor[0] == "r":
        x -= w
    if anchor[1] == "m":
        y -= (asc + desc) / 2
    cx = x
    for c in text:
        dr.text((cx, y), c, font=font, fill=fill)
        cx += font.getlength(c) + tracking
    return w

def type_layer(size, lines, font, tracking, leading, cx, cy, align="center"):
    """Render lines to an L-mode mask. Returns (mask, bbox)."""
    m = Image.new("L", size, 0)
    dr = ImageDraw.Draw(m)
    n = len(lines)
    total = leading * (n - 1)
    y0 = cy - total / 2
    x0, x1 = size[0], 0
    for i, ln in enumerate(lines):
        w = text_width(ln, font, tracking)
        if align == "center":
            sx = cx - w / 2
        else:
            sx = cx
        draw_tracked(dr, sx, y0 + i * leading, ln, font, 255, tracking, anchor="lm")
        x0 = min(x0, sx); x1 = max(x1, sx + w)
    return m

def paste_mask(base, mask, colour, alpha=1.0):
    if alpha <= 0:
        return base
    if alpha < 1.0:
        mask = mask.point(lambda v: int(v * alpha))
    layer = Image.new("RGB", base.size, colour)
    return Image.composite(layer, base, mask)

def etch(base, mask, p, ink=INK, glow=LASER, band=0.10, soft=0.05, direction="x"):
    """Reveal `mask` as if it were being laser-etched left→right."""
    if p <= 0:
        return base
    if p >= 1.0:
        return paste_mask(base, mask, ink)
    W, H = base.size
    n = W if direction == "x" else H
    xs = np.arange(n, dtype=np.float32) / max(1, n - 1)
    edge = p * (1 + soft * 2) - soft
    g = np.clip((edge - xs) / max(soft, 1e-4), 0, 1)
    hot = np.clip(1 - np.abs(xs - edge) / max(band * 0.5, 1e-4), 0, 1) ** 2
    if direction == "x":
        gm = np.tile(g, (H, 1)); hm = np.tile(hot, (H, 1))
    else:
        gm = np.tile(g[:, None], (1, W)); hm = np.tile(hot[:, None], (1, W))
    ma = np.asarray(mask, dtype=np.float32) / 255.0
    base = paste_mask(base, Image.fromarray((ma * gm * 255).astype(np.uint8)), ink)
    base = paste_mask(base, Image.fromarray((ma * hm * gm * 255).astype(np.uint8)), glow)
    return base

# ---------------------------------------------------------------- geometry
def rect(key, cx, cy, w, aspect):
    """Crop box in source pixels: normalised centre + normalised width, forced to `aspect` (w/h)."""
    im = raw(key); W, H = im.size
    cw = w * W
    ch = cw / aspect
    x0 = cx * W - cw / 2; y0 = cy * H - ch / 2
    return [x0, y0, x0 + cw, y0 + ch]

def fit_rect(key, cx, cy, w, min_h, aspect):
    """Like rect(), but widened until the crop is at least `min_h` (normalised) tall.
    Keeps a subject framed across 9:16, 1:1 and 16:9 without hand-tuning each."""
    im = raw(key); W, H = im.size
    need = min_h * aspect * H / W
    return rect(key, cx, cy, max(w, need), aspect)

def lerp_rect(a, b, t):
    return [a[i] + (b[i] - a[i]) * t for i in range(4)]

_prep = {}
def prepped(key, box_union, out):
    """Downscale the source once per shot so per-frame crops are cheap."""
    k = (key, tuple(round(v) for v in box_union), out)
    if k in _prep:
        return _prep[k]
    im = raw(key)
    x0, y0, x1, y1 = [int(round(v)) for v in box_union]
    x0 = max(0, x0); y0 = max(0, y0); x1 = min(im.size[0], x1); y1 = min(im.size[1], y1)
    sub = im.crop((x0, y0, x1, y1))
    scale = min(1.0, (out[0] * 1.45) / sub.size[0])
    if scale < 1.0:
        sub = sub.resize((max(2, int(sub.size[0] * scale)), max(2, int(sub.size[1] * scale))),
                         Image.LANCZOS)
    _prep.clear()
    _prep[k] = (sub, (x0, y0), scale)
    return _prep[k]

def kenburns(key, r0, r1, t, out, blur=0.0):
    ux0 = min(r0[0], r1[0]); uy0 = min(r0[1], r1[1])
    ux1 = max(r0[2], r1[2]); uy1 = max(r0[3], r1[3])
    sub, (ox, oy), sc = prepped(key, (ux0, uy0, ux1, uy1), out)
    r = lerp_rect(r0, r1, t)
    box = ((r[0] - ox) * sc, (r[1] - oy) * sc, (r[2] - ox) * sc, (r[3] - oy) * sc)
    box = (max(0, box[0]), max(0, box[1]),
           min(sub.size[0], box[2]), min(sub.size[1], box[3]))
    im = sub.resize(out, Image.LANCZOS, box=box)
    if blur > 0:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    return im

# ---------------------------------------------------------------- grade
def grade(im, warmth=1.0, lift=0.0, contrast=1.0, sat=1.0, tint=None, tint_amt=0.0):
    a = np.asarray(im, dtype=np.float32) / 255.0
    if sat != 1.0:
        lum = (a * np.array([0.299, 0.587, 0.114], np.float32)).sum(2, keepdims=True)
        a = lum + (a - lum) * sat
    if contrast != 1.0:
        a = np.clip((a - 0.5) * contrast + 0.5, 0, 1)
    if lift:
        a = a * (1 - lift) + lift
    if warmth != 1.0:
        a[..., 0] *= warmth
        a[..., 2] *= (2.0 - warmth)
    if tint is not None and tint_amt:
        t = np.array(tint, np.float32) / 255.0
        a = a * (1 - tint_amt) + t * tint_amt
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

def sweep(im, p, strength=0.35, width=0.42, angle=0.30):
    """Travelling specular highlight — only lands where the metal is already bright."""
    W, H = im.size
    a = np.asarray(im, dtype=np.float32) / 255.0
    xs = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    ys = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    d = xs + (ys - 0.5) * angle
    pos = -0.4 + p * 1.8
    band = np.exp(-((d - pos) ** 2) / (2 * (width * 0.35) ** 2))
    lum = (a * np.array([0.299, 0.587, 0.114], np.float32)).sum(2)
    metal = np.clip((lum - 0.34) / 0.5, 0, 1) ** 1.4
    add = (band * metal * strength)[..., None]
    a = 1 - (1 - a) * (1 - add)          # screen
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

# ---------------------------------------------------------------- finish
_vig, _grain = {}, {}
def vignette(im, amt=0.30):
    W, H = im.size
    k = (W, H, round(amt, 3))
    if k not in _vig:
        xs = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
        ys = np.linspace(-1, 1, H, dtype=np.float32)[:, None]
        r = np.sqrt(xs ** 2 + ys ** 2) / 1.414
        _vig[k] = (1 - amt * np.clip((r - 0.42) / 0.58, 0, 1) ** 1.7)[..., None]
    a = np.asarray(im, dtype=np.float32) / 255.0 * _vig[k]
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

def grain(im, i, amt=4.0):
    W, H = im.size
    if (W, H) not in _grain:
        rng = np.random.default_rng(7)
        _grain[(W, H)] = [rng.normal(0, 1, (H, W, 1)).astype(np.float32) for _ in range(10)]
    a = np.asarray(im, dtype=np.float32) + _grain[(W, H)][i % 10] * amt
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def mix(a, b, t):
    if t <= 0: return a
    if t >= 1: return b
    return Image.blend(a, b, t)
