"""Stack the three passes of one drawing: background, wings, white ink, cocoon head."""
import sys
import numpy as np
from PIL import Image


def comp(base, bg=(14, 14, 18)):
    w = Image.open(base + "_wings.png").convert("RGBA")
    bgimg = Image.new("RGBA", w.size, (*bg, 255))
    bgimg.alpha_composite(w)
    ink = np.asarray(Image.open(base + "_ink.png").convert("RGBA")).astype(np.float32)
    a = np.clip(ink[..., 3:4] / 255 * 1.15, 0, 1)
    rgb = np.asarray(bgimg.convert("RGB")).astype(np.float32)
    rgb = rgb * (1 - a) + np.array([244, 244, 238], np.float32) * a
    out = Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).convert("RGBA")
    out.alpha_composite(Image.open(base + "_head.png").convert("RGBA"))
    return out.convert("RGB")


if __name__ == "__main__":
    comp(sys.argv[1]).save(sys.argv[2], quality=92)
