"""'Heavy' series (Jan 2027): an ornamental balance, drawn as a symbol, never as the real Mizan.

heavy_scale  episode 1: two light words slam the pan (Bukhari 7563), Alhamdulillah fills a pan with light
             (Muslim 223), a calm man offers his hand to the one who snapped at him, and GOOD CHARACTER drops
             hardest (Tirmidhi 2002).
Beats: hook, words, hamd, calm, character, meaning, cta. Impacts land at the start of hook and character,
where the engine plays its "hit" cue. All action sits between 45% and 72% of the frame height.
"""
import math
import numpy as np
from PIL import Image, ImageDraw

from scenes import vgrad, to_img
from scenes_batch2 import Stage, ease, lerp
from scenes_explainer import POSES
from scenes_light import _mix, _POSE_POINT
from scenes_batch5 import _T
from scenes_batch6 import _POSE_SHAKE

GOLD = (217, 164, 65)
GOLD_D = (150, 104, 36)
GOLD_L = (255, 213, 138)
TEAL = (47, 164, 160)


def _k(t, t0, dur):
    return ease((t - t0) / dur) if t > t0 else 0.0


def _spring(t, events, k=7.0, w=13.0):
    """Tilt angle from a list of (time, target) steps, each settling with a damped bounce."""
    th = 0.0
    for t0, target in events:
        if t < t0:
            break
        tau = t - t0
        th = target + (th - target) * math.exp(-k * tau) * math.cos(w * tau)
    return th


class HeavyScale(Stage):
    text_y = 0.24
    text_zone = (0.165, 0.43)
    ambience = "wind_night"

    def build(self):
        w, h, u, rng = self.w, self.h, self.u, self.rng
        self.base = vgrad(w, h, [(0, (11, 16, 32)), (0.55, (22, 27, 48)), (0.70, (30, 32, 52)), (0.701, (20, 20, 30)), (1, (11, 12, 20))])
        self.cx, self.py = w * 0.5, h * 0.495
        self.L, self.chain, self.bw, self.bd = 330 * u, 190 * u, 128 * u, 44 * u
        self.tmax = math.radians(24)
        self.gy = self.py + self.chain + self.bd + self.L * math.sin(self.tmax) + 4 * u
        self.f_ar = self.font("Amiri-Regular.ttf", 46)
        self.f_ar_big = self.font("Amiri-Regular.ttf", 58)
        self.f_blk = self.font("Lora.ttf", 34)
        self.dust = [(rng.uniform(-1, 1), rng.uniform(0.3, 1.0), rng.uniform(3, 8)) for _ in range(46)]
        self.stars = [(rng.uniform(0, w), rng.uniform(0, h * 0.62), rng.uniform(1, 2.6)) for _ in range(120)]

    # -------------------------------------------------------------------------------------------- geometry
    def ends(self, th, dx=0.0):
        c, s = math.cos(th), math.sin(th)
        return ((self.cx + dx - self.L * c, self.py - self.L * s), (self.cx + dx + self.L * c, self.py + self.L * s))

    def bowl(self, d, ex, ey, fill=0.0, a=255):
        u, bw, bd = self.u, self.bw, self.bd
        ry = ey + self.chain
        for ox in (-bw * 0.92, 0, bw * 0.92):
            d.line([(ex, ey), (ex + ox, ry)], fill=GOLD_D + (a,), width=max(1, int(3 * u)))
        d.chord([ex - bw, ry - bd, ex + bw, ry + bd], 0, 180, fill=(120, 84, 30, a))
        if fill > 0:
            top = ry + bd * (1 - fill)
            d.chord([ex - bw * 0.96, min(top - bd * 0.2 * fill, ry + bd * 0.9), ex + bw * 0.96, ry + bd * 0.96], 0, 180, fill=GOLD_L + (int(a * 0.95),))
            d.ellipse([ex - bw * 0.9, top - 7 * u, ex + bw * 0.9, top + 7 * u], fill=(255, 240, 200, int(a * fill)))
        d.ellipse([ex - bw, ry - 9 * u, ex + bw, ry + 9 * u], outline=GOLD + (a,), width=max(2, int(5 * u)))
        return ry

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "words", "hamd", "calm", "character", "meaning", "cta"))
        im = to_img(self.base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        for sx, sy, sr in self.stars:
            tw = 0.55 + 0.45 * math.sin(t * 1.7 + sx)
            d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(200, 210, 240, int(150 * tw)))
        land1 = T["hook"] + 0.15                       # the two words land (engine "hit" at line start)
        land2 = T["character"] + 0.15                  # good character lands
        reset = T["hamd"] + 0.05                   # words leave and the beam levels before Alhamdulillah: no comparison
        tmax = self.tmax
        events = [(land1, tmax), (reset, 0.0), (land2, tmax)]
        th = _spring(t, events, k=6.0, w=12.0)
        if t > land2:
            th = _spring(t, events, k=3.6, w=9.0)      # a heavier, longer bounce for the last drop
            th = min(th, tmax + math.radians(2))
        shake = 0.0
        if land2 < t < land2 + 1.2:
            shake = 12 * u * math.sin((t - land2) * 55) * math.exp(-(t - land2) * 3.5)
        if land1 < t < land1 + 0.6:
            shake = 5 * u * math.sin((t - land1) * 55) * math.exp(-(t - land1) * 6)
        dim = _k(t, T["calm"], 0.5) * (1 - _k(t, T["character"] - 0.2, 0.4))
        scale_a = 1 - 0.75 * dim
        # floor + base + post
        gy = self.gy
        d.line([(0, gy + 6 * u), (w, gy + 6 * u)], fill=(60, 58, 80, 255), width=max(1, int(3 * u)))
        a = int(255 * scale_a)
        cx, py = self.cx + shake, self.py
        d.polygon([(cx - 120 * u, gy + 6 * u), (cx + 120 * u, gy + 6 * u), (cx + 60 * u, gy - 24 * u), (cx - 60 * u, gy - 24 * u)], fill=GOLD_D + (a,))
        d.rectangle([cx - 14 * u, py, cx + 14 * u, gy - 24 * u], fill=GOLD_D + (a,))
        d.polygon([(cx, py - 70 * u), (cx - 22 * u, py - 30 * u), (cx + 22 * u, py - 30 * u)], fill=GOLD + (a,))
        (lx, ly), (rx, ry) = self.ends(th, shake)
        d.line([(lx, ly), (rx, ry)], fill=GOLD + (a,), width=max(3, int(16 * u)))
        d.ellipse([cx - 26 * u, py - 26 * u, cx + 26 * u, py + 26 * u], fill=GOLD + (a,), outline=GOLD_D + (a,), width=max(1, int(4 * u)))
        for ex, ey in ((lx, ly), (rx, ry)):
            d.ellipse([ex - 12 * u, ey - 12 * u, ex + 12 * u, ey + 12 * u], fill=GOLD + (a,))
        # left pan: Alhamdulillah fills it with light
        hamd_in = _k(t, T["hamd"] + 0.45, 0.7)
        hamd_fill = _k(t, T["hamd"] + 1.0, 1.4)
        drain = _k(t, T["calm"], 0.6) * (1 - _k(t, T["character"] + 0.8, 1.0))
        fill = hamd_fill * (1 - drain)
        lry = self.bowl(d, lx, ly, fill=fill, a=a)
        if fill > 0:
            dg.ellipse([lx - 210 * u, lry - 190 * u, lx + 210 * u, lry + 90 * u], fill=int(200 * fill * scale_a))
        if hamd_in > 0 and drain < 1:
            yy = lerp(h * 0.44, lry - 44 * u, hamd_in)
            al = int(255 * (1 - drain) * scale_a)
            d.text((lx, yy), "الحمد لله", font=self.f_ar_big, fill=GOLD_L + (al,), anchor="mm")
            dg.ellipse([lx - 130 * u, yy - 50 * u, lx + 130 * u, yy + 50 * u], fill=int(120 * (1 - drain)))
        # right pan: the two words, later good character
        rry = self.bowl(d, rx, ry, a=a)
        wfall = _k(t, T["hook"] - 0.5, 0.65)
        wgone = _k(t, T["hamd"] - 0.15, 0.45)
        if wfall > 0 and wgone < 1:
            al = int(255 * (1 - wgone) * scale_a)
            if t < land1:
                for k in (-1, 1):                       # two tiny glowing motes drifting down like feathers
                    mx = rx + k * 40 * u + 18 * u * math.sin(t * 7 + k)
                    my = lerp(h * 0.42, rry - 10 * u, wfall)
                    d.ellipse([mx - 9 * u, my - 9 * u, mx + 9 * u, my + 9 * u], fill=GOLD_L + (al,))
                    dg.ellipse([mx - 40 * u, my - 40 * u, mx + 40 * u, my + 40 * u], fill=220)
            else:
                show = _k(t, T["words"] + 0.2, 0.6)
                for k in (-1, 1):
                    mx = rx + k * 40 * u
                    d.ellipse([mx - 9 * u, rry - 19 * u, mx + 9 * u, rry - 1 * u], fill=GOLD_L + (al,))
                if show > 0:
                    sa = int(al * show)
                    d.text((rx - 20 * u, rry - 118 * u), "سُبْحَانَ اللَّهِ وَبِحَمْدِهِ", font=self.f_ar, fill=GOLD_L + (sa,), anchor="mm")
                    d.text((rx - 20 * u, rry - 58 * u), "سُبْحَانَ اللَّهِ الْعَظِيمِ", font=self.f_ar, fill=GOLD_L + (sa,), anchor="mm")
                    dg.ellipse([rx - 200 * u, rry - 170 * u, rx + 160 * u, rry - 20 * u], fill=int(110 * show * (1 - wgone)))
        # good character block
        if t > T["character"] - 0.45:
            bf = _k(t, T["character"] - 0.45, 0.6)
            by1 = lerp(h * 0.40, rry - 8 * u, min(1.0, bf))
            bx = rx if t > land2 else lerp(rx, rx, 1)
            d.rounded_rectangle([bx - 118 * u, by1 - 96 * u, bx + 118 * u, by1], radius=int(14 * u), fill=GOLD + (255,), outline=GOLD_L + (255,), width=max(2, int(4 * u)))
            d.text((bx, by1 - 62 * u), "GOOD", font=self.f_blk, fill=(40, 28, 10, 255), anchor="mm")
            d.text((bx, by1 - 30 * u), "CHARACTER", font=self.f_blk, fill=(40, 28, 10, 255), anchor="mm")
            dg.rounded_rectangle([bx - 150 * u, by1 - 130 * u, bx + 150 * u, by1 + 30 * u], radius=int(30 * u), fill=int(55 * _k(t, land2, 0.4)))
        # dust on each landing, floor crack on the last
        for tl, big in ((land1, 0.7), (land2, 1.25)):
            if tl < t < tl + 1.0:
                q = (t - tl) / 1.0
                for dx_, up, r in self.dust:
                    px = rx + dx_ * (60 + 230 * q) * u * big
                    pyy = gy - up * 90 * u * math.sin(q * math.pi) * big
                    d.ellipse([px - r * u, pyy - r * u, px + r * u, pyy + r * u], fill=(190, 170, 140, int(200 * (1 - q))))
        if t > land2:
            ca = int(200 * _k(t, land2, 0.2))
            for k, ang in enumerate((-160, -120, -60, -20)):
                x0 = rx + shake
                pts = [(x0, gy + 6 * u)]
                for j in range(1, 4):
                    pts.append((x0 + math.cos(math.radians(ang)) * 70 * j * u * (1 if k % 2 else 0.8), gy + 6 * u + (j % 2) * 8 * u))
                d.line(pts, fill=(120, 110, 100, ca), width=max(1, int(3 * u)))
        # the calm scene: one snaps, the other stays calm and offers his hand
        if dim > 0:
            fa = dim
            ax, bxx = w * 0.30, w * 0.70
            snap = _k(t, T["calm"] + 0.3, 0.3)
            calm = _k(t, T["calm"] + _bd(self, "calm") * 0.45, 0.5)
            apose = _mix(POSES["stand"], _POSE_POINT, snap * (1 - 0.6 * calm))
            acol = (int(lerp(232, 230, calm)), int(lerp(110, 222, calm)), int(lerp(100, 210, calm)))
            self.fig(im, ax, gy, apose, 1.55, col=acol, alpha=fa)
            bpose = _mix(POSES["stand"], _POSE_SHAKE, calm)
            self.fig(im, bxx - 40 * u * calm, gy, bpose, 1.55, col=(236, 230, 218), alpha=fa, flip=True)
            d = ImageDraw.Draw(im, "RGBA")
            if snap > 0 and calm < 1:
                ba = int(255 * fa * snap * (1 - calm))
                hx, hy = ax + 40 * u, gy - 470 * u
                d.ellipse([hx - 38 * u, hy - 38 * u, hx + 38 * u, hy + 38 * u], fill=(200, 60, 50, ba))
                d.text((hx, hy), "!", font=self.f_ar_big, fill=(255, 255, 255, ba), anchor="mm")
            if calm > 0:
                dg.ellipse([bxx - 230 * u, gy - 520 * u, bxx + 190 * u, gy + 40 * u], fill=int(140 * calm * fa))
        # meaning + cta: everything glows softly
        mg = _k(t, T["meaning"], 0.8)
        if mg > 0:
            dg.ellipse([rx - 220 * u, rry - 260 * u, rx + 220 * u, rry + 80 * u], fill=int(70 * mg))
        return self.finish(im, glow, col=(255, 214, 140), blur=26, t=t)


def _bd(sc, k, default=5.0):
    return getattr(sc, "beats", {}).get(k, (0, default))[1]


BATCH8 = {"heavy_scale": HeavyScale}
