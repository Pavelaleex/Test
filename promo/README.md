# PourPour — *Perfect Flow*

A 31-second promo film for the engraved stainless cigarette case, cut entirely from
the four supplied product photographs. No stock footage, no licensed music.

| File | Format | Use |
|---|---|---|
| `pourpour_perfect_flow_9x16.mp4` | 1080×1920 | Reels, TikTok, Stories — **primary cut** |
| `pourpour_perfect_flow_1x1.mp4` | 1080×1080 | Feed post, marketplace listings |
| `pourpour_perfect_flow_16x9.mp4` | 1920×1080 | Site hero, YouTube, wholesale deck |

All three are 31 s, 30 fps, H.264 + AAC, 8–9 MB, `+faststart` for web playback.

`stills/` holds five frames pulled at 1440×2560 (and one at 2560×1440) straight from
the renderer rather than the compressed video — use them for the product page, video
thumbnails and press.

---

## The idea

The case already says the thing. *I relax, I let go, my life is in perfect flow.*

So the film doesn't sell steel — it sells the pause. It opens on the engraving before
you know what you're looking at, pulls back to reveal the object, goes hunting through
the doodles like you would with the real thing in your hand, and ends by simply reading
the affirmation back to you. Quiet, unhurried, tactile. The kawaii artwork carries all
the warmth on its own, so the type and the grade stay restrained and let it.

**Tone:** quiet luxury with a soft heart. Cream, brushed steel, thin serif, a lot of air.

---

## Shot list

| # | In | Out | Shot | On screen |
|---|---|---|---|---|
| 1 | 0.0 | 3.4 | Macro on the engraved affirmation, pulling back. Fade up from black. | — |
| 2 | 3.1 | 6.2 | Cream card. Type laser-etches on with a travelling hot edge. | *A case for slowing down.* / POURPOUR |
| 3 | 5.9 | 10.2 | Full product, slow push in, specular sweep across the brushed face. | ENGRAVED STEEL CASE |
| 4 | 9.9 | 13.4 | Macro pan along the lid — snail with a flower, into the rainbow. | ENGRAVED, NOT PRINTED |
| 5 | 13.1 | 17.0 | In gloved hand, front face, light raking across the finish. | CHECKED BY HAND, ONE AT A TIME |
| 6 | 16.7 | 20.6 | Reverse face — dragonfly, chick, duckling on the water. | EVERY SIDE HAS SOMETHING TO FIND |
| 7 | 20.3 | 24.0 | Push in on the spine until the *PourPour* script fills frame. | — |
| 8 | 23.7 | 27.8 | Brushed steel goes soft and dark. The affirmation builds line by line. | *I relax. / I let go. / My life is in / perfect flow.* |
| 9 | 27.5 | 31.0 | Cream end card. | **PourPour** — THE PERFECT FLOW CASE — Brushed steel · Hinged lid · Engraved, one by one |

Cuts are 0.3 s dissolves throughout. Nothing hard-cuts; the film never raises its voice.

## Sound

An original synthesised bed — an F major 9 pad, room air, a low sub, and struck-steel
partials that land on each cut. Written for this film, so there is nothing to license
and nothing to clear. It sits low; the film reads fine muted, which is how most of the
feed will see it.

## Craft notes

- Every frame is a Ken Burns move on a real photograph. The 6000×8000 studio frame
  carries the macro work; the workbench frames are graded cooler and tighter so the
  glove reads as final QC rather than a phone snap.
- Type is Source Serif Pro (display) and Manrope (labels), both open-licensed.
- The etched-type reveal mimics the product itself — a hot laser edge travelling
  left to right, leaving ink behind it.
- Film grain and a soft vignette on every frame hold the mixed sources together.

---

## Copy, ready to post

**Reels / TikTok**

> Some things you carry. Some things carry you.
>
> Brushed steel, hinged lid, and a whole small world etched into it — a snail with a
> flower, a rainbow, a duckling mid-paddle. And a line waiting on the front, every time
> you open it: *I relax, I let go, my life is in perfect flow.*
>
> The Perfect Flow Case. PourPour.

**Short caption**

> Engraved, not printed. 🐌🌈

**Product page**

> **The Perfect Flow Case** — Brushed stainless with a hinged lid, engraved front, back
> and spine. Line work you'll keep finding: a snail, a rainbow, an ant, a butterfly,
> a caterpillar, a daisy, a duckling. And an affirmation you didn't know you needed to
> read today. Checked by hand, one at a time.

**Email subject line**

> A case for slowing down

**Alt text**

> A brushed stainless steel case engraved with cute line drawings — a snail, a rainbow,
> a bee, a daisy, a caterpillar and a duckling — around the words "I relax, I let go,
> my life is in perfect flow."

---

## One practical note

Most ad platforms restrict paid promotion of smoking accessories, and several
age-gate the category. The film shows no tobacco and no smoking, which keeps it usable
organically and on the site; if it's ever put behind paid spend, expect to age-gate it
and check the destination market's rules first.

---

## Re-rendering

Source is in `src/`. Point `engine.py: IMGS` at new photographs and run:

```bash
pip install pillow numpy imageio-ffmpeg font-source-serif-pro font-manrope
python3 src/render.py 9x16 1x1 16x9
```

Roughly nine minutes per format on four cores. Shot timings live in `film.py: SHOTS`;
each shot is a single function of normalised time, so a beat can be re-cut without
touching the rest.
