import sys, OpenEXR, numpy as np
from PIL import Image
def leggi(f):
    c = OpenEXR.File(f).channels(); k = 'RGB' if 'RGB' in c else 'RGBA'; return np.asarray(c[k].pixels, np.float32)[..., :3]
def tono(x):  # curva filmica morbida → sRGB
    x = np.maximum(x, 0); y = (x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14); y = np.clip(y, 0, 1)
    return np.where(y <= .0031308, y * 12.92, 1.055 * y ** (1 / 2.4) - .055)
if __name__ == '__main__':
    d, inq, out = sys.argv[1:4]; tot = 0
    for a in sys.argv[4:]:
        k, w = a.split('='); tot = tot + float(w) * leggi(f'{d}/{inq}-{k}.exr')
    Image.fromarray((tono(tot) * 255).astype(np.uint8)).save(out)
