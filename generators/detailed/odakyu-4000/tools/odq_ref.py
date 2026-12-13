"""Masks for the Odakyu 4000 reference drawing (rail.kychung.com style, blue background)."""
import numpy as np
from PIL import Image, ImageFilter
import os
DRAW = os.environ.get('ODQ_DRAWING', '/mnt/user-data/uploads/c1a639be-image.png')   # the K.Y.Chung drawing
def load(): return np.array(Image.open(DRAW).convert('RGB')).astype(int)
def bgmask(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (g - r <= 46) & (b - r >= 30) & (b - r <= 80) & (b > g)
def fgmask(a):
    m = ~bgmask(a)
    return np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))) > 127
