"""Batch-6 scenes (Dec 2026): bitaqah (the hadith of the card, Tirmidhi 2639).

Stick figures only. Allah is never depicted: no figure, face, hand or light-source stands for the speaker.
The recording angels are not shown either; only the scrolls, the card and the Balance.
"""
import math
import numpy as np
from PIL import Image, ImageDraw

from scenes import vgrad, to_img
from scenes_batch2 import Stage, ease, lerp
from scenes_explainer import POSES
from scenes_light import _mix
from scenes_batch5 import _T

_POSE_BOW = {"hip": (0, 146), "torso": 86, "head": -38, "ua": (258, 282), "fa": (264, 276), "th": (266, 274), "sh": (270, 270)}
CARD_L1 = "أَشْهَدُ أَنْ لاَ إِلَهَ إِلاَّ اللَّهُ"
CARD_L2 = "وَأَشْهَدُ أَنَّ مُحَمَّدًا عَبْدُهُ وَرَسُولُهُ"


class Bitaqah(Stage):
    """A vast night plain with all of creation as tiny silhouettes on the horizon. One man stands in a spotlight.
    99 scrolls unroll under him to the horizon while a counter runs 1..99; a heartbeat turns them red. A warm dawn
    rises, a small card appears and comes close (the shahada on it), then the Balance: scrolls on one pan, the card
    on the other; the scrolls fly up and the card goes down. Beats: hook, said, deny, good, card, scale, cta, follow."""
    text_y = 0.24
    text_zone = (0.165, 0.42)
    ambience = "night_room"

    def build(self):
        w, h, u, rng = self.w, self.h, self.u, self.rng
        self.base = vgrad(w, h, [(0, (14, 14, 34)), (0.55, (34, 30, 62)), (0.63, (52, 42, 70)), (1, (12, 10, 22))])
        self.hz = h * 0.60                      # horizon
        self.gy = h * 0.84                      # the man's ground
        self.crowd = [(rng.uniform(-0.05, 1.05) * w, rng.uniform(0, 1), rng.uniform(0.7, 1.3)) for _ in range(420)]
        self.stars = [(rng.uniform(0, w), rng.uniform(0, h * 0.55), rng.uniform(0.5, 1.7)) for _ in range(70)]
        self.f_cnt = self.font("Lora.ttf", 120)
        self.f_cap = self.font("Lora.ttf", 34)
        self.f_ar = self.font("Amiri-Regular.ttf", 54)
        self.f_ar_s = self.font("Amiri-Regular.ttf", 20)
        self.f_btn = self.font("Lora.ttf", 46)
        # scroll strip shades
        self.shade = [rng.uniform(0.82, 1.0) for _ in range(99)]
        self.order = sorted(range(99), key=lambda i: abs(i - 40.5))      # strip 40 sits under the man
        self.rank = {i: r for r, i in enumerate(self.order)}
        self.crowd = [(x, r, c * 1.7) for x, r, c in self.crowd]

    # ---------------------------------------------------------------- helpers
    def card(self, d, dg, cx, cy, s, a, glow=1.0, rot=0.0, text=True):
        """The card: parchment with a gold border and the two lines of the shahada (from the hadith)."""
        if a <= 0:
            return
        u = self.u
        cw, ch = 300 * u * s, 180 * u * s
        pts = [(-cw / 2, -ch / 2), (cw / 2, -ch / 2), (cw / 2, ch / 2), (-cw / 2, ch / 2)]
        c, sn = math.cos(rot), math.sin(rot)
        P = [(cx + x * c - y * sn, cy + x * sn + y * c) for x, y in pts]
        gk = 1.0 / max(1.0, s * 1.4) ** 1.6
        gr = min(1.0, 1.6 / max(s, 0.01))
        dg.ellipse([cx - cw * (0.5 + 0.6 * gr), cy - ch * (0.5 + 0.9 * gr), cx + cw * (0.5 + 0.6 * gr), cy + ch * (0.5 + 0.9 * gr)], fill=int(150 * a * glow * gk))
        d.polygon(P, fill=(252, 244, 222, int(255 * a)), outline=(214, 170, 80, int(255 * a)))
        inset = 10 * u * s
        Pi = [(cx + (x - math.copysign(inset, x)) * c - (y - math.copysign(inset, y)) * sn,
               cy + (x - math.copysign(inset, x)) * sn + (y - math.copysign(inset, y)) * c) for x, y in pts]
        d.line(Pi + [Pi[0]], fill=(214, 170, 80, int(255 * a)), width=max(2, int(3 * u * s)))
        if text and s > 0.6 and abs(rot) < 0.05:
            f = self.font("Amiri-Regular.ttf", 30 * s)
            d.text((cx, cy - ch * 0.17), CARD_L1, font=f, fill=(90, 60, 30, int(255 * a)), anchor="mm", direction="rtl", language="ar")
            f2 = self.font("Amiri-Regular.ttf", 25 * s)
            d.text((cx, cy + ch * 0.2), CARD_L2, font=f2, fill=(90, 60, 30, int(255 * a)), anchor="mm", direction="rtl", language="ar")
        elif s > 0.15:                            # too small to read: two gold lines
            for k, L in ((-0.15, 0.55), (0.18, 0.7)):
                y = cy + ch * k
                d.line([(cx - cw * L / 2, y), (cx + cw * L / 2, y)], fill=(170, 130, 70, int(230 * a)), width=max(2, int(4 * u * s)))

    def scroll_roll(self, d, x, y, r, L, a, col=(236, 222, 190)):
        """A rolled scroll lying sideways: a cylinder of length L, radius r, centred at (x, y)."""
        u = self.u
        d.rectangle([x - L / 2, y - r, x + L / 2, y + r], fill=col + (int(255 * a),))
        d.ellipse([x + L / 2 - r * 0.6, y - r, x + L / 2 + r * 0.6, y + r], fill=(210, 190, 150, int(255 * a)))
        d.ellipse([x + L / 2 - r * 0.25, y - r * 0.4, x + L / 2 + r * 0.25, y + r * 0.4], fill=(150, 120, 80, int(255 * a)))
        for k in (-0.5, 0.0, 0.5):
            d.line([(x - L * 0.4, y + r * k), (x + L * 0.3, y + r * k)], fill=(150, 110, 90, int(120 * a)), width=max(1, int(2 * u)))

    # ---------------------------------------------------------------- frame
    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "said", "deny", "good", "card", "scale", "cta", "follow"))
        im = to_img(self.base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        hz, gy = self.hz, self.gy

        dawn = ease((t - T["good"]) / 2.2) if t > T["good"] else 0.0          # warm light at the horizon
        red = 0.0
        if T["deny"] < t < T["good"] + 1.0:
            red = ease((t - T["deny"]) / 0.6) * (1 - ease((t - T["good"]) / 1.0))
        bal = ease((t - T["scale"] + 0.2) / 0.9) if t > T["scale"] - 0.2 else 0.0  # the Balance takes over
        plain = 1 - bal * 0.85

        # sky: stars, then the dawn band (a broad glow along the horizon, not an orb)
        for sx, sy, br in self.stars:
            tw = 0.6 + 0.4 * math.sin(t * 2 + sx)
            d.ellipse([sx - br, sy - br, sx + br, sy + br], fill=(255, 250, 230, int(140 * tw * br / 1.7 * (1 - dawn * 0.6))))
        if dawn > 0:
            for k in range(14):
                yk = hz - k * 22 * u
                d.rectangle([0, yk - 22 * u, w, yk], fill=(240, 170, 90, int(70 * dawn * (1 - k / 14) ** 1.6)))
            dg.ellipse([-w * 0.3, hz - 160 * u, w * 1.3, hz + 120 * u], fill=int(90 * dawn))
        if red > 0:
            pulse = 0.5 + 0.5 * abs(math.sin((t - T["deny"]) * math.pi * 1.2))
            d.rectangle([0, int(h * 0.44), w, h], fill=(120, 10, 20, int(55 * red * pulse)))

        # all of creation: tiny silhouettes along the horizon
        ca = ease((t - T["hook"] - 0.2) / 1.0) * plain
        for cx, cr, cs in self.crowd:
            y = hz - 4 * u - cr * 26 * u
            s = cs * (1.6 + cr * 1.2) * u
            col = (int(lerp(70, 120, dawn)), int(lerp(62, 92, dawn)), int(lerp(96, 90, dawn)), int(200 * ca))
            d.ellipse([cx - 2.2 * s, y - 9 * s, cx + 2.2 * s, y - 4.6 * s], fill=col)
            d.rectangle([cx - 1.6 * s, y - 4.8 * s, cx + 1.6 * s, y], fill=col)
        # the plain
        d.polygon([(0, hz), (w, hz), (w, h), (0, h)], fill=(int(lerp(24, 44, dawn)), int(lerp(22, 34, dawn)), int(lerp(40, 44, dawn)), 255))

        # 99 scrolls unrolled to the horizon (perspective strips from the bottom edge to the vanishing point)
        if t > T["said"] + 0.8 and bal < 1:
            k_on = (t - T["said"] - 0.8) / 3.6
            n = 99 if k_on >= 1 else int(99 * ease(k_on))
            vx = w * 0.5
            for i in range(99):
                r = self.rank[i]
                if r >= n:
                    continue
                f0, f1 = i / 99, (i + 1) / 99
                xb0, xb1 = lerp(-2.6 * w, 3.6 * w, f0), lerp(-2.6 * w, 3.6 * w, f1)
                xt0, xt1 = lerp(vx - w * 0.55, vx + w * 0.55, f0), lerp(vx - w * 0.55, vx + w * 0.55, f1)
                grow = 1.0 if k_on >= 1 else min(1.0, (ease(k_on) * 99 - r) / 8 + 0.2)
                ytop = lerp(h, hz + 2 * u, ease(grow))
                sh = self.shade[i]
                base = (int(196 * sh), int(176 * sh), int(140 * sh))
                col = (int(lerp(base[0], 150, red * 0.7)), int(lerp(base[1], 84, red * 0.7)), int(lerp(base[2], 74, red * 0.7)))
                ft = (ytop - hz) / (h - hz)
                xa, xb = lerp(xt0, xb0, ft), lerp(xt1, xb1, ft)
                d.polygon([(xb0, h), (xb1, h), (xb, ytop), (xa, ytop)], fill=col + (int(215 * plain),))
                d.line([(xb1, h), (xb, ytop)], fill=(60, 44, 36, int(170 * plain)), width=max(1, int(2 * u)))
                if ytop > hz + 4 * u:                                  # the still-rolled end, travelling to the horizon
                    d.line([(xa, ytop), (xb, ytop)], fill=(240, 226, 196, int(255 * plain)), width=max(2, int(10 * u * ft)))
            # writing lines across the strips (closer together toward the horizon)
            for j in range(1, 26):
                fy = (j / 26) ** 2.2
                y = lerp(hz + 2 * u, h, fy)
                d.line([(0, y), (w, y)], fill=(110, 80, 60, int(70 * plain * min(1, k_on))), width=max(1, int(2 * u * fy + 0.5)))
            # the counter
            if t < T["good"] + 0.6:
                ca2 = ease((t - T["said"] - 0.8) / 0.4) * (1 - ease((t - T["good"]) / 0.6))
                d.text((w * 0.5, h * 0.495), f"{max(1, n)}", font=self.f_cnt, fill=(255, 226, 160, int(255 * ca2)), anchor="mm")
                d.text((w * 0.5, h * 0.548), "SCROLLS", font=self.f_cap, fill=(255, 226, 160, int(210 * ca2)), anchor="mm")

        # the man in a spotlight
        if bal < 1:
            sp = ease((t - T["hook"]) / 0.8) * plain
            dg.polygon([(w * 0.5 - 40 * u, 0), (w * 0.5 + 40 * u, 0), (w * 0.5 + 190 * u, gy + 20 * u), (w * 0.5 - 190 * u, gy + 20 * u)], fill=int(36 * sp))
            dg.ellipse([w * 0.5 - 200 * u, gy - 30 * u, w * 0.5 + 200 * u, gy + 40 * u], fill=int(110 * sp))
            pose = POSES["stand"]
            if t > T["deny"]:
                pose = _mix(POSES["stand"], _POSE_BOW, ease((t - T["deny"]) / 0.8))
            if t > T["card"]:
                pose = _mix(_POSE_BOW, POSES["look_up"], ease((t - T["card"]) / 1.0))
            self.fig(im, w * 0.5, gy, pose, 1.25, col=(236, 226, 214), alpha=plain); d = ImageDraw.Draw(im, "RGBA")

        # the card: appears small above the man, then comes close
        if T["good"] + 0.6 < t < T["scale"] + 0.6:
            a = ease((t - T["good"] - 0.6) / 0.8) * (1 - ease(bal * 2.5))
            z = ease((t - T["card"] - 0.2) / 1.4) if t > T["card"] else 0.0
            cy = lerp(h * 0.55, h * 0.60, z) + 8 * u * math.sin(t * 2)
            self.card(d, dg, w * 0.5, cy, lerp(0.35, 2.4, z), a, glow=1.0)

        # the Balance
        if bal > 0:
            px, py = w * 0.5, h * 0.50
            arm = w * 0.34
            # tilt: scrolls side heavy at first, then the card side goes down (with a small overshoot)
            k_sw = ease((t - T["scale"] - 1.9) / 1.1) if t > T["scale"] + 1.9 else 0.0
            ang = lerp(-0.22, 0.26, k_sw)
            if k_sw > 0.95:
                ang = 0.26 - 0.03 * math.exp(-(t - T["scale"] - 3.0) * 2.5) * math.cos((t - T["scale"] - 3.0) * 9)
            colm = (214, 176, 96, int(255 * bal))
            d.polygon([(px - 12 * u, py), (px + 12 * u, py), (px + 50 * u, h * 0.93), (px - 50 * u, h * 0.93)], fill=colm)
            d.rectangle([px - 140 * u, h * 0.93, px + 140 * u, h * 0.95], fill=colm)
            lx, ly = px - arm * math.cos(ang), py - arm * math.sin(ang)
            rx, ry = px + arm * math.cos(ang), py + arm * math.sin(ang)
            d.line([(lx, ly), (rx, ry)], fill=colm, width=max(4, int(12 * u)))
            d.ellipse([px - 20 * u, py - 20 * u, px + 20 * u, py + 20 * u], fill=colm)
            dg.ellipse([px - 60 * u, py - 60 * u, px + 60 * u, py + 60 * u], fill=int(80 * bal))
            hang = 230 * u
            for (ax, ay), side in (((lx, ly), -1), ((rx, ry), 1)):
                by = ay + hang
                d.line([(ax, ay), (ax - 120 * u, by)], fill=colm, width=max(2, int(3 * u)))
                d.line([(ax, ay), (ax + 120 * u, by)], fill=colm, width=max(2, int(3 * u)))
                d.chord([ax - 150 * u, by - 40 * u, ax + 150 * u, by + 50 * u], 0, 180, fill=colm)
                if side < 0:                      # the heap of scrolls
                    fly = ease((t - T["scale"] - 2.0) / 1.0) if t > T["scale"] + 2.0 else 0.0
                    rows = [(5, 0), (4, 1), (3, 2), (2, 3), (1, 4)]
                    for nrow, rr in rows:
                        for q in range(nrow):
                            sx = ax + (q - (nrow - 1) / 2) * 52 * u
                            sy = by - 14 * u - rr * 30 * u - fly * (40 + 25 * rr) * u * (0.5 + 0.5 * math.sin(q + rr))
                            self.scroll_roll(d, sx, sy, 15 * u, 48 * u, bal, col=(236, 222, 190))
                else:                             # the small card
                    self.card(d, dg, ax, by - 26 * u, 0.42, bal, glow=0.8 + 1.2 * k_sw, text=False)
            if k_sw > 0.5:                        # "nothing is heavier than the Name of Allah": the card glows
                dg.ellipse([rx - 220 * u, ry + hang - 200 * u, rx + 220 * u, ry + hang + 140 * u], fill=int(150 * (k_sw - 0.5) * 2))

        # close: the card alone, glowing; then a follow button
        if t > T["cta"] - 0.2:
            a = ease((t - T["cta"] + 0.2) / 0.9)
            for k in range(12):                   # soft rays
                q = k / 12 * math.tau + t * 0.15
                dg.polygon([(w * 0.5, h * 0.66), (w * 0.5 + math.cos(q - 0.06) * w, h * 0.66 + math.sin(q - 0.06) * w),
                            (w * 0.5 + math.cos(q + 0.06) * w, h * 0.66 + math.sin(q + 0.06) * w)], fill=int(28 * a))
            for k in range(20):                   # dim the stage behind the card (soft top edge)
                y0 = h * 0.40 + k * h * 0.006
                d.rectangle([0, y0, w, y0 + h * 0.006], fill=(16, 14, 30, int(232 * a * (k + 1) / 20 / 20 * 3)))
            d.rectangle([0, h * 0.52, w, h], fill=(16, 14, 30, int(232 * a * 0.85)))
            self.card(d, dg, w * 0.5, h * 0.66, 2.4, a, glow=1.0)
        if t > T["follow"]:
            a = ease((t - T["follow"]) / 0.5)
            bx, by = w * 0.5, h * 0.86
            d.rounded_rectangle([bx - 190 * u, by - 50 * u, bx + 190 * u, by + 50 * u], radius=int(50 * u), fill=(214, 176, 96, int(255 * a)))
            d.text((bx, by), "+  FOLLOW", font=self.f_btn, fill=(30, 22, 18, int(255 * a)), anchor="mm")
        return self.finish(im, glow, col=(255, 214, 150), blur=24, t=t)


BATCH6 = {"bitaqah": Bitaqah}
