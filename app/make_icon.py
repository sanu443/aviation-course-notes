"""Draws the application icon (web/icon.png, build/icon.ico). Needs Pillow; run by build.ps1."""
import os
import sys
from PIL import Image, ImageDraw

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'web', 'icon.png')
S = 1024
im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.rounded_rectangle((32, 32, S - 32, S - 32), 220, fill='#0b5c7a')
# Attitude-indicator look: ground, horizon, and the fixed aircraft symbol.
mask = Image.new('L', (S, S), 0)
ImageDraw.Draw(mask).ellipse((172, 172, S - 172, S - 172), fill=255)
dial = Image.new('RGBA', (S, S), '#7cc4e0')
dd = ImageDraw.Draw(dial)
dd.polygon([(0, 640), (S, 440), (S, S), (0, S)], fill='#8a5a33')
dd.line([(0, 640), (S, 440)], fill='white', width=16)
im.paste(dial, (0, 0), mask)
d.ellipse((172, 172, S - 172, S - 172), outline='white', width=22)
d.line([(290, 540), (430, 540), (512, 610), (594, 540), (734, 540)], fill='#ffc53d', width=40, joint='curve')
d.ellipse((488, 508, 536, 556), fill='#ffc53d')
im.resize((256, 256), Image.LANCZOS).save(out)
if len(sys.argv) > 1:
    im.resize((256, 256), Image.LANCZOS).save(sys.argv[1], sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (256, 256)])
