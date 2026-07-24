"""Pull high-resolution stills straight from the renderer (not from the compressed
video), for product pages, thumbnails and press."""
import os, sys
from film import Fmt, render_frame

OUT = "/home/user/Test/promo/stills"
STILLS = [
    ("hero_cream",   8.6, (1440, 2560)),
    ("hero_wide",    8.6, (2560, 1440)),
    ("lid_macro",   10.9, (1440, 2560)),
    ("spine_mark",  23.4, (1440, 2560)),
    ("end_card",    30.2, (1440, 2560)),
]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, t, (w, h) in STILLS:
        im = render_frame(t, Fmt(w, h), int(t * 30))
        p = f"{OUT}/pourpour_{name}.jpg"
        im.save(p, quality=92, subsampling=1, optimize=True)
        print(f"{p}  {w}x{h}  {os.path.getsize(p)/1e3:.0f} KB")
