import sys, os, time, tempfile, subprocess, numpy as np
import imageio_ffmpeg
from film import *
import audio as A

FF = imageio_ffmpeg.get_ffmpeg_exe()
OUT = "/home/user/Test/promo"
os.makedirs(OUT, exist_ok=True)

# struck-steel accents land on the cuts; swells lift the hero and the mantra
ACCENTS = [(0.35, 1046.5, 2.6, 0.30), (3.15, 784.0, 2.2, 0.16),
           (5.95, 1318.5, 2.4, 0.22), (9.95, 1046.5, 1.8, 0.13),
           (13.15, 880.0, 1.8, 0.12), (16.75, 1046.5, 1.8, 0.12),
           (20.35, 659.3, 2.6, 0.18), (23.75, 523.3, 3.4, 0.26),
           (27.55, 1046.5, 4.0, 0.30)]
SWELLS = [(6.6, 0.16, 1.6), (24.6, 0.26, 2.4), (28.4, 0.10, 1.8)]

FORMATS = {
    "9x16":  (1080, 1920),
    "1x1":   (1080, 1080),
    "16x9":  (1920, 1080),
}

def render(tag):
    W, H = FORMATS[tag]
    f = Fmt(W, H)
    n = int(round(DUR * FPS))
    wav = os.path.join(tempfile.gettempdir(), f"pourpour_bed_{tag}.wav")
    A.write_wav(wav, A.make_bed(DUR, ACCENTS, SWELLS))
    dst = f"{OUT}/pourpour_perfect_flow_{tag}.mp4"
    cmd = [FF, "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav,
           "-c:v", "libx264", "-crf", "25", "-preset", "slow", "-profile:v", "high",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart",
           "-c:a", "aac", "-b:a", "192k", "-shortest", dst]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(n):
        im = render_frame(i / FPS, f, i)
        p.stdin.write(np.asarray(im, dtype=np.uint8).tobytes())
        if i % 60 == 0:
            print(f"  {tag} {i:4d}/{n}  {time.time()-t0:5.1f}s", flush=True)
    p.stdin.close(); p.wait()
    os.remove(wav)
    print(f"  -> {dst}  {os.path.getsize(dst)/1e6:.1f} MB  ({time.time()-t0:.0f}s)")
    return dst

if __name__ == "__main__":
    for tag in (sys.argv[1:] or ["9x16"]):
        render(tag)
