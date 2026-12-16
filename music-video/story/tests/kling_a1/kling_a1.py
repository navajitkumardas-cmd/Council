"""ACT 1 as a 480p Kling 4.5 Preview draft (paid, user-approved test, round 16).

Two calls, 20 s total = Act 1 on the 96 BPM temp grid (8 bars x 2.5 s):
  A  text-to-video, 5 s:   S00 cold open (half charm at dawn) + S01 aerial city
  B  image-to-video, 15 s: S02-S06 from the user's keyframe K02 (his approved design)
The API key is read from a private file OUTSIDE the repo (KLING_KEY_FILE); never commit it.
Usage: KLING_KEY_FILE=/path/.kling_key python3 kling_a1.py [submit|poll|join]
"""
import base64, io, json, os, subprocess, sys, time, urllib.request, urllib.error
from PIL import Image
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
API = "https://api-singapore.klingai.com"
MAX_SECONDS = 20                      # hard spend cap for this test (~$0.98 at $0.049/s, 480p draft)

STYLE = ("Retro 1990s Japanese cel anime, hand-painted backgrounds with a subtle ukiyo-e woodblock wave texture, "
         "clean ink lines, cinematic film grain and soft halation. No on-screen text, no logos, no brand names.")

PROMPT_A = STYLE + """
Shot 1 (0 to 2.5 seconds), extreme close-up, locked camera, near silence: a small cheap enamel key charm, a gold half-sun rising over three wavy lines on cream enamel, hangs from a plain black motorcycle key on a steel split ring and swings gently. The lower half of the charm is broken away and scorched; only the top of the gold sun remains, faded. Low pale-gold dawn sunlight catches its edge, very shallow focus, an empty freeway blurred behind. Then a hard cut to black.
Shot 2 (2.5 to 5 seconds): night. Extreme wide high aerial shot with a very slow push in over the dark sea toward a neon beach city in cyan and magenta; the skyline's lit windows pulse like music equalizer bars. A single motorcycle headlight streaks along the curving ocean road at the water's edge."""

PROMPT_B = STYLE + """
Continue in the exact style and character design of the first image: the rider wears a black full-face helmet, a black leather jacket with a gold embroidered tiger, black gloves and boots; the bike is a red, white and black fully faired 1990s sport bike. Night, neon beach city, cyan and magenta light, wild and free energy. One rider only.
Shot 1 (0 to 2.5 seconds): front stick-camera mounted low over the red fuel tank, slight fish-eye: he sits up and flings one arm out toward the city skyline; lane lines scroll past like a waveform; sodium street lamps sweep overhead.
Shot 2 (2.5 to 5 seconds): close-up from behind over his shoulder, three-quarter rear: his dark visor fills the right of frame and reflects the neon city in cyan and magenta; the road and a glowing digital dash run ahead.
Shot 3 (5 to 7.5 seconds): point of view over his handlebars and glowing dash, a fast whip pan as he dives between red car tail-lights down a neon boulevard; the tail-lights strobe in rhythm.
Shot 4 (7.5 to 11 seconds): extreme wide floating drift above the night skyline: he and the bike stretch into one comet streak of cyan light that writes a flowing melody line across the city, like a pen drawing on music staff lines.
Shot 5 (11 to 15 seconds): medium-wide pure side profile, camera locked to the bike: he rides hunched forward, the skyline and the ocean sliding behind him, his red-orange tail-light glowing like an ember, street lamps sweeping across him."""


def key():
    return open(os.environ["KLING_KEY_FILE"]).read().strip()


def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": "Bearer " + key(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:              # Kling explains refusals (balance, access, rate) in the body
        body = e.read().decode("utf-8", "replace")
        print(f"HTTP {e.code} from {path}: {body[:800]}")
        try:
            return json.loads(body)
        except Exception:
            return {"code": e.code, "message": body[:200]}


def first_frame():
    """K02 (the user's own keyframe) as a JPEG data string, with the generator's corner sparkle painted out."""
    im = np.asarray(Image.open(os.path.join(HERE, "..", "..", "keyframes", "K02_arm_out.webp")).convert("RGB")).copy()
    h, w = im.shape[:2]
    m = np.zeros((h, w), np.uint8)
    cv2.circle(m, (int(w * 0.906), int(h * 0.838)), int(h * 0.045), 255, -1)
    im = cv2.inpaint(im[..., ::-1], m, 9, cv2.INPAINT_TELEA)[..., ::-1]
    buf = io.BytesIO()
    Image.fromarray(im).save(buf, "JPEG", quality=92)
    Image.fromarray(im).save(os.path.join(OUT, "K02_clean.jpg"), quality=92)
    return base64.b64encode(buf.getvalue()).decode()


def submit():
    os.makedirs(OUT, exist_ok=True)
    jobs = [("A", "/text-to-video/kling-4.5-preview",
             {"prompt": PROMPT_A, "settings": {"duration": 5, "resolution": "480p", "aspect_ratio": "16:9"},
              "options": {"watermark_info": {"enabled": False}}}),
            ("B", "/image-to-video/kling-4.5-preview",
             {"contents": [{"type": "prompt", "text": PROMPT_B}, {"type": "first_frame", "url": first_frame()}],
              "settings": {"duration": 15, "resolution": "480p"}, "options": {"watermark_info": {"enabled": False}}})]
    total = sum(b["settings"]["duration"] for _, _, b in jobs)
    assert total <= MAX_SECONDS, total
    print(f"submitting {total}s at 480p draft (est. ${total * 0.049:.2f})")
    state = {}
    for name, path, body in jobs:
        r = call("POST", path, body)
        print(name, r.get("code"), r.get("message"), (r.get("data") or {}).get("id"))
        state[name] = {"path": path, "resp": r}
        if not (r.get("data") or {}).get("id"):
            print("stopping: the first job was refused, so the second is not sent")
            break
    json.dump(state, open(os.path.join(OUT, "tasks.json"), "w"), indent=1)


def poll():
    state = json.load(open(os.path.join(OUT, "tasks.json")))
    for name, s in state.items():
        tid = (s["resp"].get("data") or {}).get("id")
        if not tid:
            print(name, "no task id"); continue
        r = call("GET", f"{s['path']}/{tid}")
        d = r.get("data") or {}
        print(name, d.get("status"), json.dumps(d)[:600])
        s["last"] = r
        urls = []
        def walk(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if isinstance(v, str) and v.startswith("http") and (".mp4" in v or "video" in k): urls.append(v)
                    else: walk(v)
            elif isinstance(o, list):
                for v in o: walk(v)
        walk(d)
        if d.get("status") == "succeeded" and urls:
            dst = os.path.join(OUT, f"act1_{name}.mp4")
            if not os.path.exists(dst):
                urllib.request.urlretrieve(urls[0], dst)
                print("saved", dst)
    json.dump(state, open(os.path.join(OUT, "tasks.json"), "w"), indent=1)


def join():
    a, b = os.path.join(OUT, "act1_A.mp4"), os.path.join(OUT, "act1_B.mp4")
    lst = os.path.join(OUT, "list.txt")
    open(lst, "w").write(f"file '{a}'\nfile '{b}'\n")
    dst = os.path.join(OUT, "ACT1_kling_480p.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-vf", "scale=854:480:force_original_aspect_ratio=decrease,pad=854:480:(ow-iw)/2:(oh-ih)/2,fps=24",
                    "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags", "+faststart", dst], check=True)
    print(dst)


if __name__ == "__main__":
    {"submit": submit, "poll": poll, "join": join}[sys.argv[1] if len(sys.argv) > 1 else "submit"]()
