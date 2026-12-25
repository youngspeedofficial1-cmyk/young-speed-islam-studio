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


# ====================================================================== the bridge (as-Sirat), Bukhari 7439
from scenes_light import draw_flame, LightStage   # noqa: E402

_RUN_A = {"hip": (0, 140), "torso": 76, "head": 8, "ua": (300, 228), "fa": (20, 250), "th": (318, 236), "sh": (272, 198)}
_RUN_B = {"hip": (0, 140), "torso": 76, "head": 8, "ua": (228, 300), "fa": (250, 20), "th": (236, 318), "sh": (198, 272)}
_DRAG = {"hip": (0, 24), "torso": 6, "head": 12, "ua": (352, 338), "fa": (6, 352), "th": (186, 182), "sh": (181, 178)}
_FALL = {"hip": (0, 146), "torso": 40, "head": -24, "ua": (118, 62), "fa": (100, 80), "th": (232, 300), "sh": (244, 312)}
_STUMBLE = {"hip": (0, 118), "torso": 58, "head": -20, "ua": (320, 250), "fa": (300, 260), "th": (300, 228), "sh": (262, 210)}


def run_pose(t, rate=9.0):
    return _mix(_RUN_A, _RUN_B, 0.5 + 0.5 * math.sin(t * rate))


class Sirat(Stage):
    """A thin bridge laid across Hell: fire and embers below, thorny spikes on it and hooks hanging from it.
    Travellers cross at the hadith's speeds (wink, lightning, wind, horses, camels); then one crosses safely, one is
    scratched by a hook, one falls; the last one is dragged; finally a calm crossing toward the light.
    Beats: hook, said, speeds, outcomes, last, cta. Only ordinary people (stick figures) are shown."""
    text_y = 0.24
    text_zone = (0.165, 0.42)
    ambience = "night_room"

    def build(self):
        w, h, u, rng = self.w, self.h, self.u, self.rng
        self.base = vgrad(w, h, [(0, (12, 10, 26)), (0.45, (30, 18, 34)), (0.62, (60, 20, 22)), (0.85, (130, 36, 16)), (1, (190, 70, 20))])
        self.by = h * 0.645
        self.embers = [(rng.uniform(0, w), rng.uniform(0, 1), rng.uniform(0.6, 1.6), rng.uniform(0, 6)) for _ in range(70)]
        self.flames = [(rng.uniform(-0.02, 1.02) * w, rng.uniform(150, 300), rng.uniform(50, 90), rng.uniform(0, 9)) for _ in range(18)]
        self.f_lab = self.font("Lora.ttf", 34)

    def bd(self, name, default=6.0):
        return getattr(self, "beats", {}).get(name, (0, default))[1]

    def bridge_y(self, x):
        w = self.w
        return self.by + 26 * self.u * (1 - ((x - w / 2) / (w / 2)) ** 2)

    def walker(self, im, x, pose, s=0.85, col=(236, 226, 214), alpha=1.0, dy=0.0):
        self.fig(im, x, self.bridge_y(x) - 6 * self.u + dy, pose, s, col=col, alpha=alpha)

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "said", "speeds", "outcomes", "last", "cta"))
        D = {k: self.bd(k) if hasattr(self, "bd") else 6.0 for k in T}
        im = to_img(self.base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        calm = ease((t - T["cta"]) / 1.5) if t > T["cta"] else 0.0
        heat = 1.0 - 0.35 * calm
        burst = 0.0

        # fire below
        dg.rectangle([0, h * 0.78, w, h], fill=int(80 * heat))
        for fx, fh, fw, sd in self.flames:
            draw_flame(d, fx, h + 10 * u, fh * u * heat * (0.85 + 0.15 * math.sin(t * 2 + sd)), fw * u, t, sd, heat=heat, alpha=0.9)
        for ex, ey, es, sd in self.embers:
            y = h - ((ey * h * 0.5 + t * 60 * u * es) % (h * 0.5))
            x = ex + 14 * u * math.sin(t * 1.5 + sd)
            r = 2.2 * u * es
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 170, 70, int(200 * (y - h * 0.5) / (h * 0.5))))

        # cliffs and the light beyond the far end
        dg.ellipse([w * 0.80, self.by - 700 * u, w * 1.70, self.by + 120 * u], fill=int(45 + 100 * calm))

        cl = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dc = ImageDraw.Draw(cl)
        dc.polygon([(0, self.by - 14 * u), (w * 0.06, self.by - 6 * u), (w * 0.09, h * 0.75), (w * 0.05, h), (0, h)], fill=(16, 10, 18, 255))
        dc.polygon([(w, self.by - 14 * u), (w * 0.94, self.by - 6 * u), (w * 0.91, h * 0.75), (w * 0.95, h), (w, h)], fill=(16, 10, 18, 255))
        im.paste(cl, (0, 0), cl); d = ImageDraw.Draw(im, "RGBA")
        # the bridge, drawn out from the left
        reach = ease((t - T["hook"] - 0.1) / 1.4)
        xr = lerp(0, w, reach)
        pts = [(x, self.bridge_y(x)) for x in np.linspace(0, xr, 60)]
        if len(pts) > 1:
            d.line([(x, y + 5 * u) for x, y in pts], fill=(70, 50, 50, 255), width=max(2, int(8 * u)))
            d.line(pts, fill=(214, 196, 176, 255), width=max(2, int(7 * u)))
            dg.line(pts, fill=150, width=int(14 * u))
        hk = ease((t - T["said"] - 0.4) / 1.2) if t > T["said"] else 0.0
        snap = []                                   # hooks that snap up during "outcomes"
        if hk > 0:
            for i, x in enumerate(np.arange(w * 0.1, w * 0.9, 58 * u)):
                if x > xr:
                    break
                y = self.bridge_y(x)
                d.polygon([(x - 8 * u, y - 2 * u), (x + 8 * u, y - 2 * u), (x, y - 22 * u * hk)], fill=(160, 128, 116, 255))   # spikes on it
                sw = math.sin(t * 2.2 + i) * 0.35 * (0.4 + hk)
                L = (50 + 26 * (i % 3)) * u * hk
                hx, hy = x + math.sin(sw) * L, y + math.cos(sw) * L
                d.line([(x, y + 3 * u), (hx, hy)], fill=(120, 100, 100, 255), width=max(2, int(3 * u)))
                d.arc([hx - 20 * u, hy - 22 * u, hx + 20 * u, hy + 16 * u], 330, 200, fill=(180, 150, 138, 255), width=max(3, int(6 * u)))
                snap.append((x, y))

        # ---- speeds: wink, lightning, wind, horses, camels
        if T["speeds"] < t < T["outcomes"] + 0.5:
            Ls = D["speeds"]
            plan = [("wink", 0.16, 0.18), ("lightning", 0.46, 0.35), ("wind", 0.60, 0.9), ("horse", 0.72, 1.5), ("camel", 0.84, 2.2)]
            for kind, f0, dur in plan:
                t0 = T["speeds"] + f0 * Ls
                if not (t0 < t < t0 + dur + 0.6):
                    continue
                p = min(1.0, (t - t0) / dur)
                x = lerp(w * 0.04, w * 0.96, p)
                fade = 1 - ease((t - t0 - dur) / 0.6) if t > t0 + dur else 1.0
                if kind == "wink":
                    d.line([(w * 0.04, self.bridge_y(w * 0.04) - 40 * u), (x, self.bridge_y(x) - 40 * u)], fill=(255, 250, 230, int(220 * fade)), width=max(2, int(5 * u)))
                    dg.ellipse([x - 70 * u, self.bridge_y(x) - 110 * u, x + 70 * u, self.bridge_y(x) + 30 * u], fill=int(220 * fade))
                elif kind == "lightning":
                    zz, xs = [], np.linspace(w * 0.04, x, 14)
                    for j, xx in enumerate(xs):
                        zz.append((xx, self.bridge_y(xx) - 50 * u + (18 * u if j % 2 else -18 * u)))
                    if len(zz) > 1:
                        d.line(zz, fill=(220, 230, 255, int(255 * fade)), width=max(2, int(4 * u)))
                        dg.line(zz, fill=int(230 * fade), width=int(24 * u))
                    self.walker(im, x, run_pose(t, 30), alpha=fade); d = ImageDraw.Draw(im, "RGBA")
                else:
                    rate = {"wind": 22, "horse": 16, "camel": 12}[kind]
                    if kind == "wind":
                        for j in range(6):
                            yy = self.bridge_y(x) - (30 + 22 * j) * u
                            d.line([(x - (140 + 30 * j) * u, yy), (x - 30 * u, yy)], fill=(220, 230, 240, int(120 * fade)), width=max(1, int(3 * u)))
                    self.walker(im, x, run_pose(t, rate), alpha=fade); d = ImageDraw.Draw(im, "RGBA")
                    if kind in ("horse", "camel"):          # dust kicked up
                        for j in range(4):
                            r = (8 + 6 * j) * u
                            d.ellipse([x - (40 + 22 * j) * u - r, self.bridge_y(x) - r * 1.5, x - (40 + 22 * j) * u + r, self.bridge_y(x)], fill=(200, 170, 140, int(60 * fade)))
                if p >= 1:
                    dg.ellipse([w * 0.86, self.by - 120 * u, w * 1.06, self.by + 20 * u], fill=int(160 * fade))

        # ---- outcomes: safe, scratched, falls
        if T["outcomes"] < t < T["last"] + 0.4:
            Lo = D["outcomes"]
            # safe
            t0 = T["outcomes"] + 0.05 * Lo
            if t0 < t < t0 + 2.6:
                p = ease((t - t0) / 2.0)
                x = lerp(w * 0.05, w * 0.95, p)
                self.walker(im, x, run_pose(t, 14), alpha=1 - ease((t - t0 - 2.0) / 0.6)); d = ImageDraw.Draw(im, "RGBA")
                if p > 0.95:
                    dg.ellipse([w * 0.82, self.by - 160 * u, w * 1.08, self.by + 40 * u], fill=210)
            # scratched
            t1 = T["outcomes"] + 0.36 * Lo
            if t1 < t < t1 + 3.4:
                lt = t - t1
                x = lerp(w * 0.05, w * 0.95, min(1, lt / 3.0) ** 0.9)
                hit = 1 - abs(lt - 1.3) / 0.5 if 0.8 < lt < 1.8 else 0.0
                pose = _mix(run_pose(t, 12), _STUMBLE, max(0, hit))
                self.walker(im, x, pose, alpha=1 - ease((lt - 3.0) / 0.4)); d = ImageDraw.Draw(im, "RGBA")
                if 1.1 < lt < 2.2:                        # a hook snaps up, red scratches
                    k = 1 - abs(lt - 1.4) / 0.8
                    y = self.bridge_y(x)
                    d.arc([x - 40 * u, y - 70 * u, x + 10 * u, y + 10 * u], 200, 340, fill=(200, 180, 170, int(255 * k)), width=max(2, int(5 * u)))
                    for j in range(3):
                        d.line([(x - 10 * u + j * 10 * u, y - 120 * u), (x + 6 * u + j * 10 * u, y - 90 * u)], fill=(230, 40, 40, int(255 * k)), width=max(2, int(4 * u)))
            # falls
            t2 = T["outcomes"] + 0.72 * Lo
            if t2 < t < t2 + 3.2:
                lt = t - t2
                if lt < 0.9:
                    x = lerp(w * 0.05, w * 0.42, lt / 0.9)
                    self.walker(im, x, run_pose(t, 12)); d = ImageDraw.Draw(im, "RGBA")
                else:
                    ft = lt - 0.9
                    x = w * 0.42 + 60 * u * ft
                    dy = 0.5 * 2200 * u * ft * ft
                    a = 1 - ease((ft - 0.9) / 0.4)
                    self.walker(im, x, _mix(_STUMBLE, _FALL, ease(ft / 0.3)), dy=dy, alpha=a); d = ImageDraw.Draw(im, "RGBA")
                    if ft > 0.9:
                        burst = max(burst, 1 - (ft - 0.9) / 1.0)
        if burst > 0:
            dg.ellipse([w * 0.2, h * 0.78, w * 0.8, h * 1.1], fill=int(230 * burst))
            d.rectangle([0, 0, w, h], fill=(255, 90, 30, int(40 * burst)))

        # ---- the last one: dragged
        if T["last"] - 0.2 < t < T["cta"] + 0.6:
            lt = t - T["last"] + 0.2
            a = ease(lt / 0.5) * (1 - ease((t - T["cta"]) / 0.6)) if t > T["cta"] else ease(lt / 0.5)
            x = w * 0.30 + 22 * u * lt + 6 * u * math.sin(lt * 3)
            pose = _mix(_DRAG, dict(_DRAG, ua=(10, 350), fa=(20, 0)), 0.5 + 0.5 * math.sin(lt * 3))
            self.walker(im, x, pose, alpha=a, dy=4 * u); d = ImageDraw.Draw(im, "RGBA")
            pulse = 0.5 + 0.5 * abs(math.sin(lt * math.pi * 1.2))
            d.rectangle([0, 0, w, h], fill=(110, 10, 20, int(34 * pulse * a)))

        # ---- close: a calm, steady crossing toward the light
        if t > T["cta"] + 0.3:
            lt = t - T["cta"] - 0.3
            x = lerp(w * 0.05, w * 0.90, min(1, lt / 3.2))
            self.walker(im, x, run_pose(t, 8) if lt < 3.2 else POSES["look_up"], col=(250, 236, 200)); d = ImageDraw.Draw(im, "RGBA")
            dg.ellipse([x - 70 * u, self.bridge_y(x) - 170 * u, x + 70 * u, self.bridge_y(x) + 10 * u], fill=90)
        return self.finish(im, glow, col=(255, 170, 90), blur=26, t=t)


# ====================================================================== end screen (any video): follow + subscribe
class _EndScreenBase:
    """Channel avatar, @YOUNGSPEEDISLAM, a red SUBSCRIBE button with a bell, a gold FOLLOW button. A tap ripple
    presses SUBSCRIBE (it turns to SUBSCRIBED with a tick, the bell rings), then FOLLOW (FOLLOWING).
    Use it as the last line: {"scene": "end_screen", "beat": "end", "text": "Follow & Subscribe for a daily reminder 🤍"}."""
    text_y = 0.26
    text_zone = (0.165, 0.40)
    ambience = "night_room"

    def build(self):
        self.f_name = self.font("Lora.ttf", 52)
        self.f_sub = self.font("Lora.ttf", 32)
        self.f_btn = self.font("Lora.ttf", 46)
        self.f_ys = self.font("Lora.ttf", 64)
        self.dots = [(self.rng.uniform(0, self.w), self.rng.uniform(0, self.h), self.rng.uniform(2, 6), self.rng.uniform(0, 6)) for _ in range(26)]

    def tick(self, d, x, y, s, col):
        u = self.u
        d.line([(x - 14 * u * s, y), (x - 4 * u * s, y + 11 * u * s), (x + 16 * u * s, y - 13 * u * s)], fill=col, width=max(3, int(6 * u * s)), joint="curve")

    def bell(self, d, x, y, s, rot, col):
        u = self.u
        c, sn = math.cos(rot), math.sin(rot)
        P = lambda px, py: (x + (px * c - py * sn) * u * s, y + (px * sn + py * c) * u * s)
        body = [P(-22, 14), P(-18, -6), P(-12, -18), P(0, -24), P(12, -18), P(18, -6), P(22, 14)]
        d.polygon(body + [P(26, 20), P(-26, 20)], fill=col)
        cx, cy = P(0, 26)
        d.ellipse([cx - 6 * u * s, cy - 6 * u * s, cx + 6 * u * s, cy + 6 * u * s], fill=col)

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("end",))
        lt = t - T["end"]
        light = getattr(self, "theme", "dark") == "light"
        im = to_img(self.base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        ink = (40, 34, 30) if light else (245, 238, 225)
        sub_col = (110, 96, 84) if light else (200, 190, 175)
        for k in range(10):                                           # slow rays behind the avatar
            q = k / 10 * math.tau + t * 0.12
            dg.polygon([(w / 2, h * 0.53), (w / 2 + math.cos(q - 0.07) * w, h * 0.53 + math.sin(q - 0.07) * w),
                        (w / 2 + math.cos(q + 0.07) * w, h * 0.53 + math.sin(q + 0.07) * w)], fill=14 if light else 18)
        for x, y, r, sd in self.dots:
            yy = (y - t * 20 * u) % h
            d.ellipse([x - r * u, yy - r * u, x + r * u, yy + r * u], fill=(214, 176, 96, int(70 + 50 * math.sin(t + sd))))

        # avatar: gold ring, crescent and star, "YS"
        pop = ease(lt / 0.3)
        sc = pop * (1 + 0.12 * math.sin(min(1, lt / 0.6) * math.pi))
        cx, cy, R = w / 2, h * 0.52, 118 * u * sc
        if R > 1:
            dg.ellipse([cx - R * 1.5, cy - R * 1.5, cx + R * 1.5, cy + R * 1.5], fill=int(120 * pop))
            d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(214, 176, 96, 255))
            r2 = R * 0.9
            d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=(22, 26, 52, 255))
            d.text((cx, cy + R * 0.2), "YS", font=self.font("Lora.ttf", max(2.0, 74 * sc)), fill=(245, 230, 190, 255), anchor="mm")
            mx, my, mr = cx, cy - R * 0.42, R * 0.22                   # crescent above the letters
            d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(245, 214, 140, 255))
            d.ellipse([mx - mr * 0.55, my - mr * 1.05, mx + mr * 1.25, my + mr * 0.85], fill=(22, 26, 52, 255))
        ta = ease((lt - 0.15) / 0.3)
        d.text((w / 2, h * 0.625), "@YOUNGSPEEDISLAM", font=self.f_name, fill=ink + (int(255 * ta),), anchor="mm")
        d.text((w / 2, h * 0.655), "Daily authentic reminders", font=self.f_sub, fill=sub_col + (int(255 * ta),), anchor="mm")

        # buttons
        bw, bh = 300 * u, 56 * u
        for k, (label, done_label, y, col, dcol, t_on, t_tap) in enumerate((
                ("SUBSCRIBE", "SUBSCRIBED", h * 0.725, (214, 40, 40), (90, 90, 96), 0.2, 0.75),
                ("FOLLOW", "FOLLOWING", h * 0.81, (214, 176, 96), (150, 128, 84), 0.3, 1.3))):
            a = ease((lt - t_on) / 0.3)
            if a <= 0:
                continue
            yy = y + (1 - a) * 60 * u
            pressed = lt > t_tap + 0.12
            press = 1 - 0.06 * max(0.0, 1 - abs(lt - t_tap - 0.06) / 0.12)
            c = dcol if pressed else col
            d.rounded_rectangle([w / 2 - bw * press, yy - bh * press, w / 2 + bw * press, yy + bh * press], radius=int(bh), fill=c + (int(255 * a),))
            tc = (255, 255, 255, int(255 * a)) if k == 0 or pressed else (30, 22, 18, int(255 * a))
            txt = done_label if pressed else label
            tx = w / 2 + (16 * u if pressed else 0) - (26 * u if k == 0 else 0)
            d.text((tx, yy), txt, font=self.f_btn, fill=tc, anchor="mm")
            if pressed:
                tw = d.textlength(txt, font=self.f_btn)
                self.tick(d, tx - tw / 2 - 30 * u, yy, 1.0, tc)
            if k == 0:                                               # the bell rings after the press
                ring = math.sin((lt - t_tap - 0.2) * 22) * 0.45 * math.exp(-(lt - t_tap - 0.2) * 2.5) if lt > t_tap + 0.2 else 0.0
                bx = w / 2 + bw - 70 * u
                self.bell(d, bx, yy, 1.0, ring, (255, 255, 255, int(255 * a)))
                if lt > t_tap + 0.2:
                    k2 = min(1.0, (lt - t_tap - 0.2) / 0.8)
                    for j in (1, 2):
                        r = (30 + 22 * j) * u * k2
                        d.arc([bx - r, yy - r, bx + r, yy + r], 300, 360, fill=(255, 255, 255, int(200 * (1 - k2))), width=max(2, int(3 * u)))
                        d.arc([bx - r, yy - r, bx + r, yy + r], 180, 240, fill=(255, 255, 255, int(200 * (1 - k2))), width=max(2, int(3 * u)))
            if t_tap - 0.1 < lt < t_tap + 0.6:                       # tap ripple
                k3 = (lt - t_tap + 0.1) / 0.7
                r = 20 * u + 80 * u * k3
                px = w / 2 - bw * 0.35
                d.ellipse([px - r, yy - r, px + r, yy + r], outline=(255, 255, 255, int(230 * (1 - k3))), width=max(2, int(5 * u)))
                d.ellipse([px - 16 * u, yy - 16 * u, px + 16 * u, yy + 16 * u], fill=(255, 255, 255, int(180 * (1 - k3))))
        return self.finish(im, glow, col=(255, 220, 160), blur=24, t=t)


class EndScreen(_EndScreenBase, Stage):
    def build(self):
        self.base = vgrad(self.w, self.h, [(0, (14, 14, 34)), (0.5, (30, 28, 60)), (1, (12, 10, 24))])
        _EndScreenBase.build(self)


class EndScreenLight(_EndScreenBase, LightStage):
    band = 1.0

    def build(self):
        self.base = vgrad(self.w, self.h, [(0, (252, 246, 234)), (0.5, (246, 232, 214)), (1, (236, 220, 200))])
        _EndScreenBase.build(self)


BATCH6.update({"sirat": Sirat, "end_screen": EndScreen, "end_screen_light": EndScreenLight})


# ====================================================================== three Allah will not look at (Muslim 106)
from scenes_explainer import L_TORSO, L_UA, L_FA, _pt   # noqa: E402
from scenes_light import _POSE_POINT, _POSE_WAVE         # noqa: E402
from scenes_batch5 import bubble, _POSE_AWAY             # noqa: E402


def _hand(x, g, pose, S, i):
    """Wrist position of arm i for draw_stick geometry (no flip)."""
    hx, hy = x + pose["hip"][0] * S, g - pose["hip"][1] * S
    nx, ny = _pt(hx, hy, pose["torso"], L_TORSO * S)
    ex, ey = _pt(nx, ny + 8 * S, pose["ua"][i], L_UA * S)
    return _pt(ex, ey, pose["fa"][i], L_FA * S), (nx, ny)


class ThreeUnseen(Stage):
    """Three figures on numbered pedestals under spotlights (a giant 3 behind them). The camera visits each:
    1 a man in a long robe whose hem drags on the floor, chin up; 2 a giver pointing at the person he gave a gift to,
    with a speech bubble; 3 a seller at a stall with his hand raised in an oath over a scale and coins. After each
    reveal its spotlight goes out. The close shows all three, dark, numbers glowing for a 1/2/3 comment.
    Beats: hook, said, one, two, three, cta. Allah is not depicted: the lights going out are a symbol only."""
    text_y = 0.24
    text_zone = (0.165, 0.42)
    ambience = "night_room"

    def build(self):
        w, h, u = self.w, self.h, self.u
        self.base = vgrad(w, h, [(0, (12, 12, 28)), (0.6, (30, 26, 48)), (0.80, (40, 32, 50)), (0.801, (26, 22, 32)), (1, (14, 12, 18))])
        self.gy = h * 0.80
        self.f_big = self.font("Lora.ttf", 520)
        self.f_num = self.font("Lora.ttf", 76)
        self.f_bub = self.font("Lora.ttf", 64)

    def bd(self, name, default=4.0):
        return getattr(self, "beats", {}).get(name, (0, default))[1]

    def layout(self, t, T):
        w = self.w
        row = [(w * 0.2, 0.52), (w * 0.5, 0.52), (w * 0.8, 0.52)]
        foc = lambda i: [(w * 0.5 + (j - i) * w * 1.15, 1.0) for j in range(3)]
        keys = [(T["hook"], row), (T["one"], foc(0)), (T["two"], foc(1)), (T["three"], foc(2)), (T["cta"], row)]
        cur = keys[0][1]
        for k in range(1, len(keys)):
            tk, lay = keys[k]
            if t >= tk:
                e = ease((t - tk) / 0.75)
                prev = keys[k - 1][1] if k > 1 else row
                cur = [(lerp(p[0], q[0], e), lerp(p[1], q[1], e)) for p, q in zip(prev, lay)]
        return cur

    def lit(self, j, t, T):
        names = ("one", "two", "three")
        on = ease((t - T["hook"] - 0.2) / 0.6)
        off_t = T[names[j]] + self.bd(names[j]) - 0.95
        if t > off_t:
            on *= 1 - 0.88 * ease((t - off_t) / 0.4)
        return on

    def station(self, im, j, cx, k, L, t, T, dg):
        w, h, u = self.w, self.h, self.u
        gy = self.gy
        S = 1.2 * k * u
        d = ImageDraw.Draw(im, "RGBA")
        # spotlight cone + pool
        dg.polygon([(cx - 50 * k * u, 0), (cx + 50 * k * u, 0), (cx + 230 * k * u, gy), (cx - 230 * k * u, gy)], fill=int(34 * L))
        dg.ellipse([cx - 250 * k * u, gy - 40 * k * u, cx + 250 * k * u, gy + 40 * k * u], fill=int(120 * L))
        # pedestal with its number
        pc = (int(lerp(40, 70, L)), int(lerp(36, 58, L)), int(lerp(52, 70, L)), 255)
        d.rounded_rectangle([cx - 170 * k * u, gy, cx + 170 * k * u, gy + 110 * k * u], radius=int(16 * k * u), fill=pc)
        nf = self.font("Lora.ttf", 76 * k)
        d.text((cx, gy + 56 * k * u), str(j + 1), font=nf, fill=(255, 214, 140, int(255 * (0.45 + 0.55 * max(L, 0.35)))), anchor="mm")
        ink = (int(lerp(110, 245, L)), int(lerp(104, 236, L)), int(lerp(110, 222, L)))
        names = ("one", "two", "three")
        act = ease((t - T[names[j]] - 0.5) / 0.8) if t > T[names[j]] else 0.0
        if j == 0:                                    # the long robe dragging on the floor
            x = cx + 40 * k * u * math.sin(t * 0.8) * act
            pose = _mix(POSES["stand"], dict(POSES["stand"], torso=97, head=26), act)
            _, (nx, ny) = _hand(x, gy, pose, S, 0)
            sway = 10 * k * u * math.sin(t * 2.4)
            robe = [(nx - 20 * S, ny + 10 * S), (nx + 20 * S, ny + 10 * S), (x + 46 * S, gy), (x - 46 * S, gy),
                    (x - 46 * S - (50 + 110 * act) * S + sway, gy + 2 * S), (x - 46 * S - (40 + 100 * act) * S + sway, gy - 12 * S)]
            rc = (int(lerp(60, 120, L)), int(lerp(30, 40, L)), int(lerp(40, 50, L)), 255)
            d.polygon(robe, fill=rc)
            d.line(robe[2:5], fill=(214, 176, 96, int(255 * L)), width=max(2, int(4 * S)))
            self.fig(im, x, gy, pose, 1.2 * k, col=ink); d = ImageDraw.Draw(im, "RGBA")
            if act > 0.2:                             # dust where the hem drags
                for q in range(4):
                    r = (8 + 5 * q) * S
                    dx = x - 70 * S - (70 + 120 * act) * S - q * 26 * S
                    d.ellipse([dx - r, gy - r * 1.4, dx + r, gy + r * 0.3], fill=(150, 130, 120, int(70 * act * L)))
        elif j == 1:                                  # the giver reminds the receiver of his gift
            gx, rx = cx - 90 * k * u, cx + 110 * k * u
            give = ease((t - T["two"] - 0.1) / 0.9) if t > T["two"] else 0.0
            point = ease((t - T["two"] - 1.3) / 0.5) if t > T["two"] + 1.3 else 0.0
            pose = _mix(_mix(POSES["stand"], dict(_POSE_POINT, ua=(20, 262), fa=(10, 268)), max(give * (1 - point), 0)), dict(_POSE_POINT, head=16), point)
            self.fig(im, gx, gy, pose, 1.2 * k, col=ink)
            self.fig(im, rx, gy, POSES["sit_sad"], 1.1 * k, col=ink, flip=True); d = ImageDraw.Draw(im, "RGBA")
            (hx, hy), _ = _hand(gx, gy, pose, S, 0)
            bx = lerp(gx + 60 * S, rx - 20 * S, give)
            by = lerp(gy - 190 * S, gy - 120 * S, give) if give < 1 else gy - 120 * S
            bs = 34 * S
            d.rectangle([bx - bs, by - bs, bx + bs, by + bs], fill=(196, 60, 70, int(255 * max(L, 0.4))))
            d.rectangle([bx - bs * 0.18, by - bs, bx + bs * 0.18, by + bs], fill=(240, 210, 120, int(255 * max(L, 0.4))))
            d.rectangle([bx - bs, by - bs * 0.18, bx + bs, by + bs * 0.18], fill=(240, 210, 120, int(255 * max(L, 0.4))))
            if point > 0 and L > 0.3:
                ba = point * min(1, L * 1.4)
                bubble(d, dg, gx - 30 * S, gy - 470 * S, 110 * S, 64 * S, ba, tail=1, glow=40)
                d.text((gx - 30 * S, gy - 470 * S), "!!", font=self.font("Lora.ttf", 64 * k), fill=(200, 40, 40, int(255 * ba)), anchor="mm")
        else:                                         # the seller swears over his scale
            sx, tx = cx - 120 * k * u, cx + 90 * k * u
            oath = ease((t - T["three"] - 1.0) / 0.5) if t > T["three"] + 1.0 else 0.0
            pose = _mix(POSES["stand"], dict(_POSE_WAVE, ua=(80, 300), fa=(92, 330), head=10), oath)
            self.fig(im, sx, gy, pose, 1.2 * k, col=ink); d = ImageDraw.Draw(im, "RGBA")
            tc = (int(lerp(70, 140, L)), int(lerp(50, 100, L)), int(lerp(40, 70, L)), 255)
            ty = gy - 150 * S
            d.rectangle([tx - 150 * S, ty, tx + 150 * S, ty + 18 * S], fill=tc)
            for lx in (tx - 130 * S, tx + 120 * S):
                d.rectangle([lx, ty, lx + 12 * S, gy], fill=tc)
            for q in range(3):                        # sacks under the table
                qx = tx - 90 * S + q * 80 * S
                d.ellipse([qx - 36 * S, gy - 70 * S, qx + 36 * S, gy], fill=(150, 120, 80, int(255 * max(L, 0.4))))
            col = (214, 176, 96, int(255 * max(L, 0.4)))          # scale on the table
            px, py = tx + 40 * S, ty - 130 * S
            d.line([(px, ty), (px, py)], fill=col, width=max(2, int(5 * S)))
            tilt = 0.18 * math.sin(t * 1.6) * oath
            ax, ay = px - 70 * S * math.cos(tilt), py - 70 * S * math.sin(tilt)
            bx2, by2 = px + 70 * S * math.cos(tilt), py + 70 * S * math.sin(tilt)
            d.line([(ax, ay), (bx2, by2)], fill=col, width=max(2, int(5 * S)))
            for (qx, qy) in ((ax, ay), (bx2, by2)):
                d.chord([qx - 34 * S, qy + 34 * S, qx + 34 * S, qy + 64 * S], 0, 180, fill=col)
                d.line([(qx, qy), (qx - 30 * S, qy + 48 * S)], fill=col, width=max(1, int(2 * S)))
                d.line([(qx, qy), (qx + 30 * S, qy + 48 * S)], fill=col, width=max(1, int(2 * S)))
            for q in range(5):                        # coins
                cxq, cyq = tx - 100 * S + q * 18 * S, ty - 8 * S - (q % 2) * 10 * S
                d.ellipse([cxq - 12 * S, cyq - 7 * S, cxq + 12 * S, cyq + 7 * S], fill=(240, 200, 90, int(255 * max(L, 0.4))))
            if oath > 0 and L > 0.3:
                ba = oath * min(1, L * 1.4)
                bubble(d, dg, sx + 10 * S, gy - 480 * S, 110 * S, 64 * S, ba, tail=-1, glow=40)
                d.text((sx + 10 * S, gy - 480 * S), "!!", font=self.font("Lora.ttf", 64 * k), fill=(200, 40, 40, int(255 * ba)), anchor="mm")

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "said", "one", "two", "three", "cta"))
        im = to_img(self.base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        # the giant 3 behind the row (hook and said), then 1/2/3 glowing at the close
        a3 = ease((t - T["hook"]) / 0.5) * (1 - ease((t - T["one"]) / 0.5))
        if a3 > 0:
            z = 1.25 - 0.25 * ease((t - T["hook"]) / 0.7)
            d.text((w / 2, h * 0.60), "3", font=self.font("Lora.ttf", 520 * z), fill=(214, 176, 96, int(60 * a3)), anchor="mm")
            dg.ellipse([w * 0.2, h * 0.40, w * 0.8, h * 0.78], fill=int(50 * a3))
        lay = self.layout(t, T)
        for j in range(3):
            cx, k = lay[j]
            if -w * 0.6 < cx < w * 1.6:
                self.station(im, j, cx, k, self.lit(j, t, T), t, T, dg)
        if t > T["cta"] + 0.5:                         # numbers pulse for the comment prompt
            a = ease((t - T["cta"] - 0.5) / 0.6)
            for j in range(3):
                cx, k = lay[j]
                pulse = 0.5 + 0.5 * math.sin(t * 4 - j * 0.9)
                dg.ellipse([cx - 90 * k * u, self.gy + 10 * k * u, cx + 90 * k * u, self.gy + 100 * k * u], fill=int(150 * a * pulse))
        return self.finish(im, glow, col=(255, 220, 160), blur=24, t=t)


BATCH6["three_unseen"] = ThreeUnseen


# ====================================================================== three Allah will be against (Bukhari 2227)
from scenes_light import _POSE_LIFT, _POSE_REACH   # noqa: E402

_POSE_SHAKE = {"hip": (0, 146), "torso": 90, "head": 0, "ua": (330, 262), "fa": (2, 268), "th": (266, 274), "sh": (270, 270)}


class ThreeAgainst(ThreeUnseen):
    """Same stage as ThreeUnseen, new props; at the end of each reveal the spotlight turns red.
    1 two men shake hands over a sealed promise, then one tears it; 2 a man holds the chain of a free person in
    shackles while coins fall into his other hand; 3 a worker builds a wall brick by brick, holds out his hand, and
    the boss turns away with the money bag. Beats: hook, said, one, two, three, cta."""

    def redness(self, j, t, T):
        names = ("one", "two", "three")
        off_t = T[names[j]] + self.bd(names[j]) - 0.95
        return ease((t - off_t) / 0.4) if t > off_t else 0.0

    def station(self, im, j, cx, k, L, t, T, dg):
        w, h, u = self.w, self.h, self.u
        gy = self.gy
        S = 1.2 * k * u
        rd = self.redness(j, t, T)
        L = max(L, 0.55) if rd > 0 else L
        d = ImageDraw.Draw(im, "RGBA")
        cone = [(cx - 50 * k * u, 0), (cx + 50 * k * u, 0), (cx + 230 * k * u, gy), (cx - 230 * k * u, gy)]
        dg.polygon(cone, fill=int(34 * L * (1 - 0.5 * rd)))
        dg.ellipse([cx - 250 * k * u, gy - 40 * k * u, cx + 250 * k * u, gy + 40 * k * u], fill=int(120 * L * (1 - 0.4 * rd)))
        if rd > 0:
            d.polygon(cone, fill=(200, 20, 30, int(60 * rd)))
            d.ellipse([cx - 250 * k * u, gy - 40 * k * u, cx + 250 * k * u, gy + 40 * k * u], fill=(220, 30, 30, int(90 * rd)))
        pc = (int(lerp(40, 70, L)), int(lerp(36, 58, L)), int(lerp(52, 70, L)), 255)
        d.rounded_rectangle([cx - 170 * k * u, gy, cx + 170 * k * u, gy + 110 * k * u], radius=int(16 * k * u), fill=pc)
        ncol = (int(lerp(255, 255, rd)), int(lerp(214, 80, rd)), int(lerp(140, 80, rd)))
        d.text((cx, gy + 56 * k * u), str(j + 1), font=self.font("Lora.ttf", 76 * k), fill=ncol + (255,), anchor="mm")
        ink = (int(lerp(120, 245, L)), int(lerp(112, 236, L)), int(lerp(118, 222, L)))
        names = ("one", "two", "three")
        lt = t - T[names[j]] if t > T[names[j]] else -1.0
        D = self.bd(names[j])
        a_on = 1.0
        if j == 0:                                    # a promise in Allah's name, then torn
            ax, bx = cx - 105 * k * u, cx + 105 * k * u
            reach = ease(lt / 0.9) if lt > 0 else 0.0
            tear_t = D - 1.9
            tear = ease((lt - tear_t) / 0.35) if lt > tear_t else 0.0
            pa = _mix(_mix(POSES["stand"], _POSE_SHAKE, reach), dict(POSES["stand"], head=-10), tear)
            pb = _mix(POSES["stand"], _POSE_SHAKE, reach * (1 - 0.6 * tear))
            self.fig(im, ax, gy, pa, 1.2 * k, col=ink, flip=tear > 0.5)
            self.fig(im, bx, gy, pb, 1.2 * k, col=ink, flip=True); d = ImageDraw.Draw(im, "RGBA")
            sx, sy = cx, gy - 205 * S
            pw, ph = 58 * S, 74 * S
            if tear <= 0:
                d.rectangle([sx - pw, sy - ph, sx + pw, sy + ph], fill=(244, 232, 204, int(255 * reach)))
                for q in range(4):
                    yq = sy - ph * 0.6 + q * ph * 0.32
                    d.line([(sx - pw * 0.7, yq), (sx + pw * 0.7, yq)], fill=(150, 130, 100, int(255 * reach)), width=max(1, int(3 * S)))
                d.ellipse([sx - 14 * S, sy + ph * 0.55, sx + 14 * S, sy + ph * 0.95], fill=(190, 40, 40, int(255 * reach)))
            else:
                fly = (lt - tear_t)
                for side in (-1, 1):
                    ox = side * (8 + 90 * fly) * S
                    oy = 160 * S * fly * fly
                    rot = side * fly * 1.6
                    c, sn = math.cos(rot), math.sin(rot)
                    hw = pw / 2
                    pts = [(-hw, -ph), (hw, -ph), (hw, ph), (-hw, ph)]
                    P = [(sx + side * hw + ox + x * c - y * sn, sy + oy + x * sn + y * c) for x, y in pts]
                    d.polygon(P, fill=(244, 232, 204, int(255 * max(0, 1 - fly / 1.6))))
        elif j == 1:                                  # a free person in shackles, coins into the seller's hand
            sx, px = cx - 110 * k * u, cx + 110 * k * u
            pose_s = dict(POSES["stand"], ua=(300, 250), fa=(330, 262), head=-6)
            self.fig(im, sx, gy, pose_s, 1.2 * k, col=ink)
            self.fig(im, px, gy, dict(_POSE_BOW, torso=74, head=-55, hip=(0, 136)), 1.15 * k, col=ink, flip=True); d = ImageDraw.Draw(im, "RGBA")
            (hx, hy), _ = _hand(sx, gy, pose_s, S, 1)
            (cx2, cy2), _ = _hand(sx, gy, pose_s, S, 0)
            wx, wy = px - 30 * S, gy - 150 * S                  # the bound wrists
            chain = [(lerp(hx, wx, q / 14), lerp(hy, wy, q / 14) + 40 * S * math.sin(math.pi * q / 14)) for q in range(15)]
            for q, (qx, qy) in enumerate(chain):
                r = 6 * S
                d.ellipse([qx - r, qy - r * 0.7, qx + r, qy + r * 0.7], outline=(170, 160, 150, 255), width=max(1, int(3 * S)))
            d.ellipse([wx - 18 * S, wy - 12 * S, wx + 18 * S, wy + 12 * S], outline=(190, 180, 170, 255), width=max(2, int(6 * S)))
            nco = int(max(0, min(7, (lt - 0.8) / 0.35))) if lt > 0 else 0
            for q in range(nco):
                fall = min(1.0, (lt - 0.8 - q * 0.35) / 0.3)
                yq = lerp(cy2 - 260 * S, cy2 - 8 * S - q * 9 * S, ease(fall))
                d.ellipse([cx2 - 16 * S, yq - 6 * S, cx2 + 16 * S, yq + 6 * S], fill=(240, 200, 90, 255))
            if 0 < lt and nco:
                dg.ellipse([cx2 - 50 * S, cy2 - 120 * S, cx2 + 50 * S, cy2 + 10 * S], fill=60)
        else:                                         # the worker builds, asks, and the boss walks off with the bag
            bxs, wkx, wallx = cx - 165 * k * u, cx + 10 * k * u, cx + 150 * k * u
            ask_t = D - 3.2
            rows = int(min(7, max(0, lt / (ask_t / 7)))) if lt > 0 else 0
            for r in range(rows):
                for q in range(2):
                    x0 = wallx - 60 * S + q * 60 * S + (30 * S if r % 2 else 0)
                    y0 = gy - (r + 1) * 30 * S
                    d.rectangle([x0, y0, x0 + 56 * S, y0 + 26 * S], fill=(176, 96, 70, 255), outline=(110, 60, 50, 255))
            if lt < ask_t:
                ph = 0.5 + 0.5 * math.sin(lt * 4)
                pose_w = _mix(_POSE_LIFT, POSES["stand"], ph)
                self.fig(im, wkx, gy, pose_w, 1.2 * k, col=ink)
            else:
                pose_w = _mix(POSES["stand"], dict(_POSE_REACH, ua=(330, 262), fa=(350, 268), torso=78, hip=(0, 140)), ease((lt - ask_t) / 0.5))
                self.fig(im, wkx, gy, pose_w, 1.2 * k, col=ink, flip=True)
            turn = ease((lt - ask_t - 1.0) / 0.4) if lt > ask_t + 1.0 else 0.0
            pose_b = dict(POSES["stand"], ua=(280, 250), fa=(272, 262), head=8)
            self.fig(im, bxs - 40 * S * turn, gy, pose_b, 1.2 * k, col=ink, flip=turn > 0.5); d = ImageDraw.Draw(im, "RGBA")
            (mx, my), _ = _hand(bxs - 40 * S * turn, gy, pose_b, S, 0)
            if turn > 0.5:
                mx = 2 * (bxs - 40 * S * turn) - mx
            d.ellipse([mx - 30 * S, my - 10 * S, mx + 30 * S, my + 46 * S], fill=(200, 160, 80, 255))
            d.polygon([(mx - 12 * S, my - 8 * S), (mx + 12 * S, my - 8 * S), (mx, my - 26 * S)], fill=(200, 160, 80, 255))
            d.text((mx, my + 20 * S), "$", font=self.font("Lora.ttf", 30 * k), fill=(90, 60, 20, 255), anchor="mm")
            if lt > ask_t + 0.2 and rd < 1:
                ba = ease((lt - ask_t - 0.2) / 0.3) * (1 - rd)
                bubble(d, dg, wkx + 30 * S, gy - 470 * S, 90 * S, 64 * S, ba, tail=-1, glow=40)
                d.text((wkx + 30 * S, gy - 470 * S), "?", font=self.font("Lora.ttf", 64 * k), fill=(60, 60, 70, int(255 * ba)), anchor="mm")


BATCH6["three_against"] = ThreeAgainst


# ====================================================================== Ayat al-Kursi before sleep (Bukhari 2311)
class NightGuard(Stage):
    """A quiet night town; one house cut open to show a person asleep. Dark wisps drift around it; on "a guard",
    a golden dome forms over the house and pushes them away; the sleeper rests (Zzz) under a ring of stars; then
    dawn breaks, the dome melts into sunlight and the sleeper sits up. Nobody from the story is depicted (the
    thief who was Shaytan is not shown: the wisps are abstract). Beats: hook, guard, truth, ayah, cta."""
    text_y = 0.24
    text_zone = (0.165, 0.42)
    ambience = "night_room"

    def build(self):
        w, h, u, rng = self.w, self.h, self.u, self.rng
        self.night = vgrad(w, h, [(0, (8, 10, 30)), (0.55, (22, 26, 60)), (0.84, (34, 36, 70)), (0.841, (14, 14, 26)), (1, (8, 8, 16))])
        self.dawn = vgrad(w, h, [(0, (40, 60, 110)), (0.45, (150, 120, 150)), (0.70, (250, 170, 120)), (0.84, (255, 210, 150)), (0.841, (40, 30, 34)), (1, (20, 16, 20))])
        self.gy = h * 0.84
        self.stars = [(rng.uniform(0, w), rng.uniform(0, h * 0.62), rng.uniform(0.6, 2.0), rng.uniform(0, 6)) for _ in range(110)]
        self.town = []
        x = -20 * u
        while x < w + 20 * u:
            bw = rng.uniform(70, 130) * u
            self.town.append((x, bw, rng.uniform(60, 150) * u, rng.random() < 0.35))
            x += bw + rng.uniform(4, 16) * u
        self.wisps = [(rng.uniform(0, 6.28), rng.uniform(0.6, 1.2), rng.uniform(0.8, 1.3)) for _ in range(6)]

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "guard", "truth", "ayah", "cta"))
        dur = lambda k: getattr(self, "beats", {}).get(k, (0, 5.0))[1]
        day = ease((t - T["cta"] - 0.2) / 2.2) if t > T["cta"] else 0.0
        base = (np.asarray(self.night, np.float32) * (1 - day) + np.asarray(self.dawn, np.float32) * day).astype(np.uint8)
        im = to_img(base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        gy, hx = self.gy, w * 0.5
        # stars and moon (fade at dawn); a ring of stars during the ayah
        ring = ease((t - T["ayah"]) / 1.2) * (1 - day) if t > T["ayah"] else 0.0
        for i, (sx, sy, br, sd) in enumerate(self.stars):
            tw = 0.55 + 0.45 * math.sin(t * 1.8 + sd)
            x, y = sx, sy
            if ring > 0 and i < 40:
                q = i / 40 * math.tau + t * 0.05
                x = lerp(sx, w * 0.5 + math.cos(q) * w * 0.36, ring)
                y = lerp(sy, h * 0.56 + math.sin(q) * w * 0.20, ring)
            r = br * u * (1 + 0.5 * ring * (i < 40))
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 230, int(200 * tw * (1 - day))))
        mx, my, mr = w * 0.84, h * 0.535, 40 * u
        d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(250, 238, 200, int(255 * (1 - day))))
        d.ellipse([mx - mr * 0.55, my - mr * 1.1, mx + mr * 1.35, my + mr * 0.8], fill=tuple(int(c) for c in base[int(my), int(mx)]) + (int(255 * (1 - day)),))
        dg.ellipse([mx - mr * 2.4, my - mr * 2.4, mx + mr * 2.4, my + mr * 2.4], fill=int(50 * (1 - day)))
        if day > 0:                                           # the sun rises behind the town
            sy = lerp(gy + 60 * u, gy - 120 * u, day)
            sx_ = w * 0.18
            dg.ellipse([sx_ - 260 * u, sy - 260 * u, sx_ + 260 * u, sy + 260 * u], fill=int(160 * day))
            d.ellipse([sx_ - 90 * u, sy - 90 * u, sx_ + 90 * u, sy + 90 * u], fill=(255, 236, 190, int(255 * day)))
            gcol = tuple(int(c) for c in base[min(h - 1, int(gy) + 4), 5])
            d.rectangle([0, gy, w, h], fill=gcol + (255,))                 # keep the sun behind the ground
            dg.rectangle([0, gy, w, h], fill=0)
        # the town silhouette
        for x, bw, bh, lit in self.town:
            if abs(x + bw / 2 - hx) < w * 0.24:
                continue
            col = (int(lerp(16, 60, day)), int(lerp(16, 44, day)), int(lerp(32, 52, day)), 255)
            d.rectangle([x, gy - bh, x + bw, gy], fill=col)
            if lit and day < 0.8:
                d.rectangle([x + bw * 0.4, gy - bh * 0.6, x + bw * 0.6, gy - bh * 0.4], fill=(255, 210, 130, int(180 * (1 - day))))
        # dark wisps (abstract): close in the hook, pushed out once the guard appears
        dome = ease((t - T["guard"] - 0.55 * dur("guard")) / 0.9) if t > T["guard"] else 0.0
        fade_w = 1 - ease((t - T["ayah"]) / 1.0) if t > T["ayah"] else 1.0
        R = w * 0.44
        for k, (ph, sp, sz) in enumerate(self.wisps):
            if fade_w <= 0:
                break
            ang = ph + t * 0.45 * sp
            rad = lerp(w * 0.34, w * 0.62, dome) + 30 * u * math.sin(t * 1.3 + k)
            for q in range(9):
                a2 = ang - q * 0.07
                x = hx + math.cos(a2) * rad
                y = gy - abs(math.sin(a2)) * rad * 0.9 - 40 * u
                r = (26 - q * 2.2) * u * sz
                d.ellipse([x - r, y - r, x + r, y + r], fill=(6, 4, 12, int(120 * fade_w * (1 - q / 10))))
        # the house, cut open
        hw, wh = w * 0.28, h * 0.13
        wall = (int(lerp(60, 120, day)), int(lerp(48, 96, day)), int(lerp(60, 90, day)), 255)
        inner = (int(lerp(70, 210, day)), int(lerp(52, 176, day)), int(lerp(46, 140, day)), 255)
        d.rectangle([hx - hw, gy - wh, hx + hw, gy], fill=wall)
        d.rectangle([hx - hw + 14 * u, gy - wh + 14 * u, hx + hw - 14 * u, gy], fill=inner)
        d.polygon([(hx - hw - 24 * u, gy - wh), (hx + hw + 24 * u, gy - wh), (hx, gy - wh - h * 0.07)], fill=wall)
        lamp = 1 - day
        dg.ellipse([hx + hw * 0.55 - 70 * u, gy - wh * 0.75 - 70 * u, hx + hw * 0.55 + 70 * u, gy - wh * 0.75 + 70 * u], fill=int(110 * lamp))
        d.ellipse([hx + hw * 0.55 - 14 * u, gy - wh * 0.75 - 14 * u, hx + hw * 0.55 + 14 * u, gy - wh * 0.75 + 14 * u], fill=(255, 220, 150, int(255 * max(lamp, 0.2))))
        # the bed and the sleeper (sits up at dawn)
        bx0, bx1, by = hx - hw * 0.75, hx + hw * 0.35, gy - 46 * u
        d.rectangle([bx0, by, bx1, by + 22 * u], fill=(140, 100, 80, 255))
        d.rectangle([bx0, by + 22 * u, bx0 + 10 * u, gy], fill=(120, 84, 66, 255))
        d.rectangle([bx1 - 10 * u, by + 22 * u, bx1, gy], fill=(120, 84, 66, 255))
        wake = ease((t - T["cta"] - 1.6) / 0.8) if t > T["cta"] + 1.6 else 0.0
        hxh, hyh = lerp(bx0 + 36 * u, bx0 + 70 * u, wake), lerp(by - 16 * u, by - 92 * u, wake)
        d.rounded_rectangle([bx0 + 6 * u, by - 22 * u, bx0 + 66 * u, by + 2 * u], radius=int(10 * u), fill=(236, 230, 220, 255))
        d.line([(hxh, hyh), (lerp(bx0 + 90 * u, bx0 + 72 * u, wake), lerp(by - 10 * u, by - 10 * u, wake))], fill=(236, 226, 214, 255), width=max(3, int(8 * u)))
        d.ellipse([hxh - 20 * u, hyh - 20 * u, hxh + 20 * u, hyh + 20 * u], fill=(236, 226, 214, 255))
        breath = 4 * u * math.sin(t * 1.6) * (1 - wake)
        d.rounded_rectangle([bx0 + 60 * u, by - 26 * u - breath, bx1 - 6 * u, by + 6 * u], radius=int(14 * u), fill=(90, 110, 170, 255))
        if T["truth"] < t < T["cta"] + 1.6:              # Zzz
            for q in range(3):
                k3 = ((t - T["truth"]) * 0.5 + q / 3) % 1.0
                zx, zy = bx0 + 60 * u + k3 * 90 * u, by - 40 * u - k3 * 160 * u
                d.text((zx, zy), "z", font=self.font("Lora.ttf", 30 + 20 * k3), fill=(230, 230, 255, int(200 * (1 - k3))), anchor="mm")
        # the guard: a golden dome over the house
        if dome > 0:
            a = dome * (1 - 0.7 * day)
            box = [hx - R, gy - R, hx + R, gy + R]
            dg.pieslice(box, 180, 360, fill=int(60 * a))
            d.arc(box, 180, 360, fill=(255, 214, 130, int(230 * a)), width=max(2, int(5 * u)))
            for q in range(3):                             # pulses travelling up the dome
                k4 = ((t - T["guard"]) * 0.35 + q / 3) % 1.0
                rr = R * (0.6 + 0.4 * k4)
                d.arc([hx - rr, gy - rr, hx + rr, gy + rr], 180, 360, fill=(255, 220, 150, int(90 * a * (1 - k4))), width=max(1, int(3 * u)))
            for q in range(14):                            # rising sparks along the rim
                k5 = ((t * 0.3 + q / 14) % 1.0)
                ang = math.pi + q / 14 * math.pi
                sx, sy = hx + math.cos(ang) * R, gy + math.sin(ang) * R - k5 * 30 * u
                d.ellipse([sx - 3 * u, sy - 3 * u, sx + 3 * u, sy + 3 * u], fill=(255, 230, 170, int(200 * a * (1 - k5))))
        return self.finish(im, glow, col=(255, 214, 150), blur=24, t=t)


BATCH6["night_guard"] = NightGuard


# ====================================================================== Part 2: Muslim 107
from scenes_explainer import R_HEAD           # noqa: E402
from scenes_light import _POSE_OLD             # noqa: E402
from scenes_batch5 import _POSE_PROUD, _POSE_HIPS   # noqa: E402


def _head(x, g, pose, S, flip=False):
    A = (lambda a: 180 - a) if flip else (lambda a: a)
    hx, hy = x + (-1 if flip else 1) * pose["hip"][0] * S, g - pose["hip"][1] * S
    nx, ny = _pt(hx, hy, A(pose["torso"]), L_TORSO * S)
    return _pt(nx, ny, A(pose["torso"] + pose["head"]), (R_HEAD + 8) * S), (nx, ny)


class ThreeUnseen2(ThreeUnseen):
    """Part 2 of ThreeUnseen (same pedestals, spotlights that go out). New props:
    1 an old man with a cane walks toward a doorway glowing red (a symbol, nothing shown inside);
    2 a king in a crown speaks from a podium (speech bubble);
    3 a poor man with a patched bundle turns his chin up at a seated person who reaches out to him."""

    def station(self, im, j, cx, k, L, t, T, dg):
        w, h, u = self.w, self.h, self.u
        gy = self.gy
        S = 1.2 * k * u
        d = ImageDraw.Draw(im, "RGBA")
        dg.polygon([(cx - 50 * k * u, 0), (cx + 50 * k * u, 0), (cx + 230 * k * u, gy), (cx - 230 * k * u, gy)], fill=int(34 * L))
        dg.ellipse([cx - 250 * k * u, gy - 40 * k * u, cx + 250 * k * u, gy + 40 * k * u], fill=int(120 * L))
        pc = (int(lerp(40, 70, L)), int(lerp(36, 58, L)), int(lerp(52, 70, L)), 255)
        d.rounded_rectangle([cx - 170 * k * u, gy, cx + 170 * k * u, gy + 110 * k * u], radius=int(16 * k * u), fill=pc)
        d.text((cx, gy + 56 * k * u), str(j + 1), font=self.font("Lora.ttf", 76 * k), fill=(255, 214, 140, int(255 * (0.45 + 0.55 * max(L, 0.35)))), anchor="mm")
        ink = (int(lerp(110, 245, L)), int(lerp(104, 236, L)), int(lerp(110, 222, L)))
        names = ("one", "two", "three")
        lt = t - T[names[j]] if t > T[names[j]] else -1.0
        act = ease((lt - 0.3) / 0.8) if lt > 0 else 0.0
        if j == 0:                                    # old man with a cane, toward a red-lit doorway
            dx = cx + 120 * k * u
            d.rectangle([dx - 46 * S, gy - 250 * S, dx + 46 * S, gy], fill=(30, 12, 16, 255))
            d.rectangle([dx - 46 * S, gy - 250 * S, dx + 46 * S, gy], outline=(90, 60, 60, 255), width=max(2, int(6 * S)))
            red = 0.35 + 0.65 * act
            d.rectangle([dx - 38 * S, gy - 242 * S, dx + 38 * S, gy], fill=(170, 30, 40, int(150 * red)))
            dg.rectangle([dx - 40 * S, gy - 244 * S, dx + 40 * S, gy], fill=int(70 * red * L))
            d.polygon([(dx - 38 * S, gy), (dx + 38 * S, gy), (dx - 10 * S, gy + 40 * S), (dx - 150 * S, gy + 40 * S)], fill=(170, 30, 40, int(60 * red)))
            x = cx - 120 * k * u + 70 * k * u * act + 6 * k * u * math.sin(t * 3) * act
            self.fig(im, x, gy, _POSE_OLD, 1.2 * k, col=ink); d = ImageDraw.Draw(im, "RGBA")
            (hx, hy), _ = _hand(x, gy, _POSE_OLD, S, 0)
            d.line([(hx, hy), (hx + 14 * S, gy)], fill=(150, 110, 80, 255), width=max(2, int(6 * S)))
            (hcx, hcy), _ = _head(x, gy, _POSE_OLD, S)
            d.chord([hcx - R_HEAD * S, hcy - R_HEAD * S, hcx + R_HEAD * S, hcy + R_HEAD * S], 180, 360, fill=(200, 200, 205, 255))   # grey hair
        elif j == 1:                                  # the king speaks from his podium
            kx = cx - 40 * k * u
            pose = dict(POSES["stand"], ua=(300, 250), fa=(40, 262), head=10) if act > 0 else POSES["stand"]
            pose = _mix(POSES["stand"], pose, act)
            robe = [(kx - 24 * S, gy - 300 * S), (kx + 24 * S, gy - 300 * S), (kx + 60 * S, gy), (kx - 60 * S, gy)]
            d.polygon(robe, fill=(120, 30, 50, 255))
            self.fig(im, kx, gy, pose, 1.2 * k, col=ink); d = ImageDraw.Draw(im, "RGBA")
            (hcx, hcy), _ = _head(kx, gy, pose, S)
            cy0 = hcy - R_HEAD * S * 0.7
            crown = [(hcx - 26 * S, cy0), (hcx - 26 * S, cy0 - 30 * S), (hcx - 13 * S, cy0 - 14 * S), (hcx, cy0 - 36 * S),
                     (hcx + 13 * S, cy0 - 14 * S), (hcx + 26 * S, cy0 - 30 * S), (hcx + 26 * S, cy0)]
            d.polygon(crown, fill=(240, 200, 80, 255))
            dg.polygon(crown, fill=int(120 * L))
            px = cx + 110 * k * u
            d.polygon([(px - 70 * S, gy - 200 * S), (px + 70 * S, gy - 200 * S), (px + 50 * S, gy), (px - 50 * S, gy)], fill=(110, 80, 60, 255))
            d.ellipse([px - 22 * S, gy - 150 * S, px + 22 * S, gy - 106 * S], fill=(214, 176, 96, 255))
            talk = ease((lt - 2.3) / 0.3) if lt > 2.3 else 0.0
            if talk > 0 and L > 0.3:
                ba = talk * min(1, L * 1.4)
                bubble(d, dg, kx + 40 * S, gy - 500 * S, 110 * S, 64 * S, ba, tail=-1, glow=40)
                d.text((kx + 40 * S, gy - 500 * S), "!!", font=self.font("Lora.ttf", 64 * k), fill=(200, 40, 40, int(255 * ba)), anchor="mm")
        else:                                         # the proud poor man turns away from someone reaching out
            mx, sx = cx - 70 * k * u, cx + 130 * k * u
            turn = ease((lt - 2.4) / 0.4) if lt > 2.4 else 0.0
            pose = _mix(POSES["stand"], dict(_POSE_HIPS, head=28, torso=96), act)
            sit = dict(POSES["sit_sad"]); sit["ua"] = (40, sit["ua"][1]); sit["fa"] = (60, sit["fa"][1]); sit["head"] = 12
            self.fig(im, sx, gy, _mix(POSES["sit_sad"], sit, act), 1.1 * k, col=ink, flip=True)
            self.fig(im, mx, gy, pose, 1.2 * k, col=ink, flip=turn > 0.5); d = ImageDraw.Draw(im, "RGBA")
            # bundle on a stick, with patches
            (hcx, hcy), (nx, ny) = _head(mx, gy, pose, S, flip=turn > 0.5)
            side = 1 if turn > 0.5 else -1
            st0, st1 = (nx + side * 10 * S, ny + 10 * S), (nx - side * 90 * S, ny - 70 * S)
            d.line([st0, st1], fill=(150, 110, 80, 255), width=max(2, int(5 * S)))
            d.ellipse([st1[0] - 34 * S, st1[1] - 6 * S, st1[0] + 34 * S, st1[1] + 52 * S], fill=(130, 110, 90, 255))
            for q, col in enumerate(((180, 150, 110), (100, 120, 140))):
                px_, py_ = st1[0] - 14 * S + q * 22 * S, st1[1] + 12 * S + q * 12 * S
                d.rectangle([px_ - 8 * S, py_ - 8 * S, px_ + 8 * S, py_ + 8 * S], fill=col + (255,))
        return None


BATCH6["three_unseen2"] = ThreeUnseen2


# ====================================================================== batch 7 (Dec 15 2026)
from scenes_light import _POSE_DUA, _POSE_TIRED   # noqa: E402


class HypocriteMasks(ThreeUnseen):
    """Pedestal series (YouTube). Each figure wears a smiling mask; at the end of its reveal the mask drops and the
    face behind it is dark, and the spotlight goes out. 1 a liar talking to a listener; 2 a borrower holding coins,
    promising to pay back; 3 a man hiding a box he was trusted with behind his back. Beats: hook, said, one, two,
    three, cta."""

    def mask(self, d, x, g, pose, S, drop, flip=False):
        (hcx, hcy), _ = _head(x, g, pose, S, flip=flip)
        r = R_HEAD * S
        if drop > 0:                                 # the face behind the mask
            d.ellipse([hcx - r, hcy - r, hcx + r, hcy + r], fill=(40, 34, 44, 255))
        mx = hcx + 40 * S * drop
        my = lerp(hcy, g - 10 * S, ease(drop) ** 2)
        rot = 2.4 * drop
        if drop >= 1:
            my = g - 10 * S
        mw, mh = r * 1.35, r * 1.5
        pts = []
        for q in range(20):
            a = q / 20 * math.tau
            px, py = math.cos(a) * mw, math.sin(a) * mh
            pts.append((mx + px * math.cos(rot) - py * math.sin(rot), my + px * math.sin(rot) + py * math.cos(rot)))
        d.polygon(pts, fill=(250, 244, 232, 255), outline=(200, 180, 150, 255))
        c, s_ = math.cos(rot), math.sin(rot)
        P = lambda px, py: (mx + px * c - py * s_, my + px * s_ + py * c)
        for ex in (-0.45, 0.45):
            e = P(ex * mw, -0.25 * mh)
            d.ellipse([e[0] - 3 * S, e[1] - 3 * S, e[0] + 3 * S, e[1] + 3 * S], fill=(40, 30, 30, 255))
        sm = [P(px * mw, 0.25 * mh + 0.25 * mh * (1 - px * px * 4)) for px in np.linspace(-0.45, 0.45, 9)]
        d.line(sm, fill=(190, 60, 60, 255), width=max(2, int(3 * S)))

    def station(self, im, j, cx, k, L, t, T, dg):
        w, h, u = self.w, self.h, self.u
        gy = self.gy
        S = 1.2 * k * u
        d = ImageDraw.Draw(im, "RGBA")
        dg.polygon([(cx - 50 * k * u, 0), (cx + 50 * k * u, 0), (cx + 230 * k * u, gy), (cx - 230 * k * u, gy)], fill=int(34 * L))
        dg.ellipse([cx - 250 * k * u, gy - 40 * k * u, cx + 250 * k * u, gy + 40 * k * u], fill=int(120 * L))
        pc = (int(lerp(40, 70, L)), int(lerp(36, 58, L)), int(lerp(52, 70, L)), 255)
        d.rounded_rectangle([cx - 170 * k * u, gy, cx + 170 * k * u, gy + 110 * k * u], radius=int(16 * k * u), fill=pc)
        d.text((cx, gy + 56 * k * u), str(j + 1), font=self.font("Lora.ttf", 76 * k), fill=(255, 214, 140, int(255 * (0.45 + 0.55 * max(L, 0.35)))), anchor="mm")
        ink = (int(lerp(110, 245, L)), int(lerp(104, 236, L)), int(lerp(110, 222, L)))
        names = ("one", "two", "three")
        lt = t - T[names[j]] if t > T[names[j]] else -1.0
        D = self.bd(names[j])
        act = ease((lt - 0.3) / 0.7) if lt > 0 else 0.0
        drop = min(1.0, max(0.0, (lt - (D - 1.5)) / 0.6)) if lt > 0 else 0.0
        hx_, lx = cx - 70 * k * u, cx + 110 * k * u
        if j == 0:
            pose = _mix(POSES["stand"], dict(_POSE_POINT, ua=(20, 262), fa=(40, 268)), act)
            self.fig(im, lx, gy, POSES["stand"], 1.1 * k, col=ink, flip=True)
        elif j == 1:
            pose = _mix(POSES["stand"], dict(POSES["stand"], ua=(320, 262), fa=(350, 268)), act)
            self.fig(im, lx, gy, dict(POSES["stand"], ua=(220, 262), fa=(200, 268)), 1.1 * k, col=ink, flip=True)
        else:
            pose = _mix(POSES["stand"], dict(POSES["stand"], ua=(240, 300), fa=(210, 268), head=6), act)
        self.fig(im, hx_, gy, pose, 1.2 * k, col=ink); d = ImageDraw.Draw(im, "RGBA")
        if j == 1 and act > 0:                       # coins in the borrower's hand
            (cx2, cy2), _ = _hand(hx_, gy, pose, S, 0)
            for q in range(4):
                d.ellipse([cx2 - 14 * S, cy2 - 8 * S - q * 8 * S, cx2 + 14 * S, cy2 - q * 8 * S], fill=(240, 200, 90, 255))
        if j == 2:                                   # the box he was trusted with, hidden behind his back
            (bx, by), _ = _hand(hx_, gy, pose, S, 0)
            bs = 30 * S
            d.rectangle([bx - bs - 10 * S, by - bs, bx + bs - 10 * S, by + bs * 0.6], fill=(150, 100, 60, 255), outline=(214, 176, 96, 255), width=max(2, int(3 * S)))
            d.rectangle([bx - 18 * S, by - bs * 0.2, bx - 2 * S, by + bs * 0.1], fill=(214, 176, 96, 255))
        self.mask(d, hx_, gy, pose, S, drop)
        if drop > 0 and drop < 1:
            dg.ellipse([hx_ - 60 * S, gy - 60 * S, hx_ + 120 * S, gy + 20 * S], fill=int(60 * (1 - drop)))
        return None


BATCH6["hypocrite_masks"] = HypocriteMasks


class WarLove(Stage):
    """Hadith qudsi (Bukhari 6502). A storm with lightning gathers over a man who raises his fist at someone praying;
    then the worshipper climbs a staircase whose steps light up one by one; at the top a calm glow surrounds him,
    soft sparks at his ear and eye ("his hearing… his sight"), and gentle gold falls into his raised hands when he asks.
    Nothing stands for Allah: no light source above, no figure. Beats: hook, war, nawafil, love, asks, cta."""
    text_y = 0.24
    text_zone = (0.165, 0.42)
    ambience = "night_room"

    def build(self):
        w, h, u, rng = self.w, self.h, self.u, self.rng
        self.base = vgrad(w, h, [(0, (12, 12, 26)), (0.6, (28, 24, 46)), (0.86, (36, 30, 46)), (0.861, (20, 18, 26)), (1, (10, 10, 14))])
        self.gy = h * 0.86
        self.clouds = [(rng.uniform(-0.1, 0.55) * w, rng.uniform(0.47, 0.56) * h, rng.uniform(60, 120) * u) for _ in range(14)]
        self.steps = [(w * (0.30 + 0.085 * i), self.gy - i * h * 0.038) for i in range(7)]
        self.sparks = [(rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(0.6, 1.4)) for _ in range(40)]

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "war", "nawafil", "love", "asks", "cta"))
        im = to_img(self.base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        gy = self.gy
        climb = ease((t - T["nawafil"]) / 1.0) if t > T["nawafil"] else 0.0      # switch to the staircase
        storm = (1 - climb) * (0.5 + 0.5 * ease((t - T["war"]) / 0.8) if t > T["war"] else 0.5) if t > T["hook"] else 0.0
        warm = ease((t - T["love"]) / 1.2) if t > T["love"] else 0.0
        if warm > 0:
            tx, ty = self.steps[-1]
            dg.ellipse([tx - w * 0.45, ty - h * 0.25, tx + w * 0.45, ty + h * 0.12], fill=int(45 * warm))
        # left: the storm over the hostile man
        if storm > 0.01:
            for cx, cy, r in self.clouds:
                d.ellipse([cx - r, cy - r * 0.55, cx + r, cy + r * 0.55], fill=(60, 50, 64, int(220 * storm)))
            fl = 0.0
            if t > T["war"]:
                for k in range(4):
                    tk = T["war"] + 0.9 + k * 1.6
                    if tk < t < tk + 0.25:
                        fl = 1 - (t - tk) / 0.25
                        x0 = w * (0.14 + 0.08 * k % 0.3)
                        pts = [(x0, h * 0.55)]
                        for q in range(6):
                            pts.append((pts[-1][0] + (18 if q % 2 else -14) * u, pts[-1][1] + 38 * u))
                        d.line(pts, fill=(255, 240, 220, int(255 * fl)), width=max(2, int(5 * u)))
                        dg.line(pts, fill=int(255 * fl), width=int(26 * u))
            if fl > 0:
                d.rectangle([0, 0, w, h], fill=(180, 40, 50, int(40 * fl * storm)))
            hx = w * 0.24
            fist = ease((t - T["war"] - 0.3) / 0.5) if t > T["war"] else 0.0
            pose = _mix(POSES["stand"], dict(POSES["stand"], ua=(60, 262), fa=(80, 268), head=-6, torso=84), fist)
            self.fig(im, hx, gy, pose, 1.2, col=(150, 130, 140), alpha=storm); d = ImageDraw.Draw(im, "RGBA")
        # the worshipper: praying on the right, then climbing
        n_on = 0
        if climb > 0:
            k_c = (t - T["nawafil"] - 0.6) / max(0.5, self.beats.get("nawafil", (0, 5))[1] - 1.2) if hasattr(self, "beats") else 0
            n_on = int(max(0, min(7, k_c * 7 + 1)))
            for i, (sx, sy) in enumerate(self.steps):
                lit = 1.0 if i < n_on else 0.25
                col = (int(lerp(70, 240, lit)), int(lerp(62, 200, lit)), int(lerp(80, 130, lit)), int(255 * climb))
                d.rectangle([sx - w * 0.06, sy - h * 0.012, sx + w * 0.06, sy], fill=col)
                d.rectangle([sx - w * 0.06, sy, sx + w * 0.06, gy], fill=(40, 34, 48, int(200 * climb)))
                if i < n_on:
                    dg.rectangle([sx - w * 0.06, sy - h * 0.02, sx + w * 0.06, sy], fill=int(150 * climb))
        if climb <= 0:
            px, py, pose = w * 0.70, gy, _POSE_DUA
        else:
            si = max(0, n_on - 1)
            sx, sy = self.steps[min(si, 6)]
            px, py = lerp(w * 0.70, sx, climb), lerp(gy, sy - h * 0.012, climb)
            pose = run_pose(t, 6) if n_on < 7 and t < T["love"] else POSES["stand"]
            if t > T["asks"]:
                pose = _mix(POSES["stand"], _POSE_DUA, ease((t - T["asks"]) / 0.6))
        dg.ellipse([px - 120 * u, py - 330 * u, px + 120 * u, py + 20 * u], fill=int(70 + 110 * warm))
        self.fig(im, px, py, pose, 1.1, col=(250, 240, 220)); d = ImageDraw.Draw(im, "RGBA")
        if warm > 0:                                   # calm rings and sparks at the ear and the eye
            (hcx, hcy), _ = _head(px, py, pose, 1.1 * u)
            for q in range(3):
                kq = ((t - T["love"]) * 0.4 + q / 3) % 1.0
                rr = (60 + 160 * kq) * u
                d.ellipse([px - rr, hcy - rr * 0.9, px + rr, hcy + rr * 0.9], outline=(255, 220, 150, int(120 * warm * (1 - kq))), width=max(2, int(3 * u)))
            L = self.beats.get("love", (0, 5))[1] if hasattr(self, "beats") else 5
            for spot, (ox, oy), t0 in (("ear", (-14, 0), 0.25), ("eye", (10, -6), 0.6)):
                ks = ease((t - T["love"] - t0 * L) / 0.4) if t > T["love"] + t0 * L else 0.0
                if ks > 0:
                    sx, sy = hcx + ox * u, hcy + oy * u
                    rr = (8 + 4 * math.sin(t * 6)) * u
                    d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=(255, 236, 170, int(255 * ks)))
                    dg.ellipse([sx - 40 * u, sy - 40 * u, sx + 40 * u, sy + 40 * u], fill=int(200 * ks))
        if t > T["asks"] + 0.4:                        # gold falls gently into raised hands
            a = ease((t - T["asks"] - 0.4) / 0.6)
            for ox, ph, sp in self.sparks:
                k6 = ((t * 0.35 * sp + ph) % 1.0)
                x = px + ox * 90 * u
                y = lerp(h * 0.47, py - 230 * u, k6)
                d.ellipse([x - 4 * u, y - 4 * u, x + 4 * u, y + 4 * u], fill=(255, 226, 150, int(220 * a * (1 - k6 * 0.5))))
        return self.finish(im, glow, col=(255, 214, 150), blur=24, t=t)


BATCH6["war_love"] = WarLove


class Counter100(LightStage):
    """Light theme. A ring of 100 beads fills with gold while a counter runs 0 -> 100; then the middle of the ring shows
    each reward in turn: 10 chains breaking (ten slaves freed), +100 good deeds, a 10x10 grid of dark dots wiped away
    (100 sins), a shield with a sun crossing to a moon above it (protection till night). The close shows the full ring
    with the four rewards orbiting. Beats: hook, dhikr, slaves, good, sins, shield, cta."""
    text_y = 0.24
    text_zone = (0.165, 0.42)
    band = 1.0
    ambience = "night_room"

    def build(self):
        w, h, u = self.w, self.h, self.u
        self.base = vgrad(w, h, [(0, (253, 248, 238)), (0.55, (248, 236, 218)), (1, (238, 220, 198))])
        self.cx, self.cy, self.R = w * 0.5, h * 0.69, w * 0.32
        self.f_cnt = self.font("Lora.ttf", 150)
        self.f_lab = self.font("Lora.ttf", 56)
        self.f_big = self.font("Lora.ttf", 170)

    def chain(self, d, x, y, s, brk, a):
        u = self.u
        col = (110, 100, 92, int(255 * a))
        lw, lh = 26 * u * s, 15 * u * s
        for side in (-1, 1):                          # two links that pull apart when the chain breaks
            ox = side * (lw * 0.55 + 22 * u * s * brk)
            oy = side * 5 * u * s * brk
            rot = side * 0.4 * brk
            pts = [(x + ox + math.cos(q / 16 * math.tau) * lw * math.cos(rot) - math.sin(q / 16 * math.tau) * lh * math.sin(rot),
                    y + oy + math.cos(q / 16 * math.tau) * lw * math.sin(rot) + math.sin(q / 16 * math.tau) * lh * math.cos(rot)) for q in range(17)]
            d.line(pts, fill=col, width=max(3, int(6 * u * s)))
        if 0.05 < brk < 1:
            for q in range(6):
                ang = q / 6 * math.tau
                r = 46 * u * s * brk
                d.line([(x, y), (x + math.cos(ang) * r, y + math.sin(ang) * r)], fill=(240, 180, 60, int(230 * a * (1 - brk))), width=max(2, int(4 * u)))

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "dhikr", "slaves", "good", "sins", "shield", "cta"))
        bd = lambda k: self.beats.get(k, (0, 5))[1] if hasattr(self, "beats") else 5
        im = to_img(self.base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        cx, cy, R = self.cx, self.cy, self.R
        # the bead ring
        n = 0
        if t > T["dhikr"]:
            n = int(min(100, max(0, (t - T["dhikr"] - 0.3) / max(1.0, bd("dhikr") - 0.8) * 100)))
        appear = ease((t - T["hook"]) / 0.8)
        for i in range(100):
            ang = -math.pi / 2 + i / 100 * math.tau
            bx, by = cx + math.cos(ang) * R, cy + math.sin(ang) * R
            r = 11 * u
            on = i < n
            col = (214, 160, 60) if on else (210, 198, 180)
            d.ellipse([bx - r, by - r, bx + r, by + r], fill=col + (int(255 * appear),))
            if on and i >= n - 3:
                dg.ellipse([bx - 30 * u, by - 30 * u, bx + 30 * u, by + 30 * u], fill=120)
        ink = (60, 46, 36)
        mid = None
        for k in ("cta", "shield", "sins", "good", "slaves"):
            if t > T[k]:
                mid = k
                break
        fade_in = ease((t - T[mid]) / 0.5) if mid else 0.0
        if mid is None or mid == "cta":
            num = n if mid is None else 100
            a = appear * (1 if mid is None else ease((t - T["cta"]) / 0.5))
            d.text((cx, cy - 10 * u), str(num), font=self.f_cnt, fill=ink + (int(255 * a),), anchor="mm")
            d.text((cx, cy + 90 * u), "TIMES", font=self.f_lab, fill=(150, 120, 90, int(255 * a)), anchor="mm")
            if mid == "cta":
                dg.ellipse([cx - R * 1.2, cy - R * 1.2, cx + R * 1.2, cy + R * 1.2], fill=int(60 * a))
                for q, icon in enumerate(("10", "+100", "-100", "")):
                    ang = t * 0.5 + q / 4 * math.tau
                    ox, oy = cx + math.cos(ang) * R * 1.0, cy + math.sin(ang) * R * 1.0
                    d.ellipse([ox - 46 * u, oy - 46 * u, ox + 46 * u, oy + 46 * u], fill=(255, 250, 240, int(255 * a)), outline=(214, 160, 60, int(255 * a)), width=max(2, int(4 * u)))
                    if icon:
                        d.text((ox, oy), icon, font=self.font("Lora.ttf", 30), fill=(120, 80, 40, int(255 * a)), anchor="mm")
                    else:
                        d.polygon([(ox - 18 * u, oy - 20 * u), (ox + 18 * u, oy - 20 * u), (ox + 18 * u, oy + 2 * u), (ox, oy + 22 * u), (ox - 18 * u, oy + 2 * u)], fill=(214, 160, 60, int(255 * a)))
        elif mid == "slaves":
            lt = t - T["slaves"]
            for q in range(10):
                x = cx + ((q % 5) - 2) * 100 * u
                y = cy - 70 * u + (q // 5) * 120 * u
                brk = ease((lt - 1.0 - q * 0.22) / 0.4) if lt > 1.0 + q * 0.22 else 0.0
                self.chain(d, x, y, 0.92, brk, fade_in)
            d.text((cx, cy + 150 * u), "×10", font=self.f_lab, fill=(150, 110, 60, int(255 * fade_in)), anchor="mm")
        elif mid == "good":
            d.text((cx, cy - 20 * u), "+100", font=self.f_big, fill=(60, 140, 80, int(255 * fade_in)), anchor="mm")
            dg.ellipse([cx - 220 * u, cy - 160 * u, cx + 220 * u, cy + 120 * u], fill=int(90 * fade_in))
            d.text((cx, cy + 110 * u), "GOOD DEEDS", font=self.f_lab, fill=(80, 130, 90, int(255 * fade_in)), anchor="mm")
        elif mid == "sins":
            lt = t - T["sins"]
            wipe = ease((lt - 0.8) / max(0.8, bd("sins") - 1.6))
            for q in range(100):
                gx, gy2 = q % 10, q // 10
                x = cx - 4.5 * 34 * u + gx * 34 * u
                y = cy - 4.5 * 30 * u + gy2 * 30 * u - 20 * u
                gone = (gx + gy2 * 0.3) / 12.7 < wipe
                if not gone:
                    d.ellipse([x - 10 * u, y - 10 * u, x + 10 * u, y + 10 * u], fill=(60, 50, 50, int(230 * fade_in)))
                elif (gx + gy2 * 0.3) / 12.7 > wipe - 0.08:
                    dg.ellipse([x - 22 * u, y - 22 * u, x + 22 * u, y + 22 * u], fill=160)
            d.text((cx, cy + 150 * u), "−100", font=self.f_lab, fill=(170, 70, 60, int(255 * fade_in)), anchor="mm")
        elif mid == "shield":
            lt = t - T["shield"]
            sw, sh = 150 * u, 190 * u
            pts = [(cx - sw, cy - sh * 0.6), (cx, cy - sh * 0.8), (cx + sw, cy - sh * 0.6), (cx + sw * 0.9, cy + sh * 0.2), (cx, cy + sh * 0.85), (cx - sw * 0.9, cy + sh * 0.2)]
            d.polygon(pts, fill=(214, 160, 60, int(255 * fade_in)))
            d.polygon([(cx + (x - cx) * 0.8, cy + (y - cy) * 0.8) for x, y in pts], fill=(240, 200, 110, int(255 * fade_in)))
            dg.polygon(pts, fill=int(120 * fade_in))
            k = ease(lt / max(1.0, bd("shield") - 0.4))
            ang = math.pi + k * math.pi
            ox, oy = cx + math.cos(ang) * R * 0.75, cy - 40 * u + math.sin(ang) * R * 0.75
            if k < 0.5:
                d.ellipse([ox - 30 * u, oy - 30 * u, ox + 30 * u, oy + 30 * u], fill=(255, 190, 70, int(255 * fade_in)))
            else:
                d.ellipse([ox - 26 * u, oy - 26 * u, ox + 26 * u, oy + 26 * u], fill=(120, 130, 170, int(255 * fade_in)))
                d.ellipse([ox - 14 * u, oy - 30 * u, ox + 34 * u, oy + 20 * u], fill=tuple(int(c) for c in self.base[int(oy), int(ox)]) + (int(255 * fade_in),))
        return self.finish(im, glow, col=(255, 220, 150), blur=22, t=t)


BATCH6["counter100"] = Counter100


class DoThree(LightStage):
    """Light theme, two figures on a warm floor. Each deed plays, then a golden wipe shows the same deed returned:
    1 he lifts a heavy sack off a tired man -> on a golden floor his own dark sack floats up and dissolves;
    2 he drapes a cloth over a dark stain on the other man -> a golden cloth settles over dark spots on himself;
    3 he steadies the other man from behind as he climbs a step -> a soft glow rises behind him.
    Nothing stands for Allah: the returns are only light and objects. Beats: hook, one, two, three, cta."""
    text_y = 0.24
    text_zone = (0.165, 0.50)
    band = 1.0
    ambience = "night_room"

    def build(self):
        w, h, u = self.w, self.h, self.u
        self.base = vgrad(w, h, [(0, (253, 249, 240)), (0.6, (247, 236, 220)), (0.84, (238, 222, 200)), (0.841, (214, 196, 170)), (1, (200, 180, 154))])
        self.gold = vgrad(w, h, [(0, (255, 248, 226)), (0.6, (252, 232, 186)), (0.84, (246, 214, 150)), (0.841, (226, 190, 120)), (1, (210, 172, 104))])
        self.gy = h * 0.84

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "one", "two", "three", "cta"))
        bd = lambda k: self.beats.get(k, (0, 6))[1] if hasattr(self, "beats") else 6
        cur = "hook"
        for k in ("cta", "three", "two", "one"):
            if t > T[k]:
                cur = k
                break
        lt = t - T[cur]
        D = bd(cur)
        mirror = ease((lt - D * 0.58) / 0.7) if cur in ("one", "two", "three") else (1.0 if cur == "cta" else 0.0)
        base = (np.asarray(self.base, np.float32) * (1 - mirror) + np.asarray(self.gold, np.float32) * mirror).astype(np.uint8)
        im = to_img(base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        gy = self.gy
        ink = (60, 48, 40)
        ax, bx = w * 0.38, w * 0.64
        S = 1.25 * u
        if cur == "hook":
            a = ease(lt / 0.6)
            for q, lab in enumerate(("1", "2", "3")):
                x = w * (0.25 + 0.25 * q)
                y = h * 0.66
                pop = ease((lt - 0.3 * q) / 0.4)
                r = 78 * u * pop
                if r > 1:
                    dg.ellipse([x - r * 1.6, y - r * 1.6, x + r * 1.6, y + r * 1.6], fill=int(90 * pop))
                    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 240, 255), outline=(214, 160, 60, 255), width=max(2, int(6 * u)))
                    d.text((x, y), lab, font=self.font("Lora.ttf", 90 * pop), fill=(150, 100, 40, 255), anchor="mm")
        elif cur == "one":
            act = ease((lt - 0.4) / 1.4)
            if mirror < 0.5:
                self.fig(im, bx, gy, _mix(_POSE_TIRED, POSES["stand"], act), 1.2, col=ink, flip=True)
                self.fig(im, ax, gy, _mix(POSES["stand"], _POSE_LIFT, act), 1.25, col=ink); d = ImageDraw.Draw(im, "RGBA")
                sx = lerp(bx, (ax + bx) / 2, act)
                sy = lerp(gy - 290 * S, gy - 230 * S, act)
                d.ellipse([sx - 60 * S, sy - 45 * S, sx + 60 * S, sy + 45 * S], fill=(120, 96, 70, 255))
                d.line([(sx - 20 * S, sy - 45 * S), (sx, sy - 62 * S), (sx + 20 * S, sy - 45 * S)], fill=(90, 70, 50, 255), width=max(2, int(4 * S)))
            else:
                self.fig(im, w * 0.5, gy, POSES["look_up"], 1.25, col=ink); d = ImageDraw.Draw(im, "RGBA")
                k = ease((lt - D * 0.58 - 0.4) / 1.4)
                sy = lerp(gy - 300 * S, h * 0.50, k)
                d.ellipse([w * 0.5 - 70 * S, sy - 55 * S, w * 0.5 + 70 * S, sy + 55 * S], fill=(70, 56, 50, int(255 * (1 - k))))
                for q in range(10):
                    ang = q / 10 * math.tau
                    r = 90 * S * k
                    d.ellipse([w * 0.5 + math.cos(ang) * r - 6 * u, sy + math.sin(ang) * r - 6 * u, w * 0.5 + math.cos(ang) * r + 6 * u, sy + math.sin(ang) * r + 6 * u], fill=(255, 220, 140, int(230 * k * (1 - k * 0.6))))
                dg.ellipse([w * 0.5 - 200 * u, gy - 500 * u, w * 0.5 + 200 * u, gy + 20 * u], fill=int(100 * mirror))
        elif cur == "two":
            act = ease((lt - 0.4) / 1.4)
            if mirror < 0.5:
                self.fig(im, bx, gy, dict(_POSE_BOW, torso=80, head=-30), 1.2, col=ink, flip=True)
                pose = _mix(POSES["stand"], dict(POSES["stand"], ua=(340, 330), fa=(350, 340)), act)
                self.fig(im, ax, gy, pose, 1.25, col=ink); d = ImageDraw.Draw(im, "RGBA")
                st = (bx - 10 * S, gy - 200 * S)
                d.ellipse([st[0] - 34 * S, st[1] - 26 * S, st[0] + 34 * S, st[1] + 26 * S], fill=(50, 40, 40, 255))
                cy0 = lerp(gy - 330 * S, gy - 250 * S, act)
                cl = [(bx - 90 * S, cy0), (bx + 70 * S, cy0 + 10 * S * act), (bx + 60 * S, cy0 + 120 * S * act + 10 * S), (bx - 80 * S, cy0 + 110 * S * act + 10 * S)]
                d.polygon(cl, fill=(120, 150, 200, int(255 * min(1, act * 2))))
            else:
                self.fig(im, w * 0.5, gy, POSES["stand"], 1.25, col=ink); d = ImageDraw.Draw(im, "RGBA")
                k = ease((lt - D * 0.58 - 0.3) / 1.2)
                for (ox, oy) in ((-20, -230), (24, -170), (-10, -110)):
                    d.ellipse([w * 0.5 + ox * S - 20 * S, gy + oy * S - 16 * S, w * 0.5 + ox * S + 20 * S, gy + oy * S + 16 * S], fill=(50, 40, 40, 255))
                cy0 = lerp(h * 0.50, gy - 330 * S, k)
                cl = [(w * 0.5 - 110 * S, cy0), (w * 0.5 + 110 * S, cy0), (w * 0.5 + 120 * S, cy0 + 300 * S * k), (w * 0.5 - 120 * S, cy0 + 300 * S * k)]
                d.polygon(cl, fill=(240, 200, 110, int(235 * k)))
                dg.polygon(cl, fill=int(120 * k))
        elif cur == "three":
            act = ease((lt - 0.4) / 1.6)
            stx = w * 0.62
            d.rectangle([stx - 10 * u, gy - 120 * u, w, gy], fill=(200, 176, 140, 255))
            if mirror < 0.5:
                bx2 = lerp(w * 0.52, w * 0.70, act)
                by2 = lerp(gy, gy - 120 * u, ease((act - 0.4) / 0.6))
                self.fig(im, bx2, by2, run_pose(t, 6) if act < 1 else POSES["stand"], 1.2, col=ink)
                self.fig(im, bx2 - 120 * u, gy, dict(_POSE_REACH, torso=80), 1.25, col=ink); d = ImageDraw.Draw(im, "RGBA")
            else:
                self.fig(im, w * 0.70, gy - 120 * u, POSES["stand"], 1.2, col=ink)
                self.fig(im, w * 0.40, gy, POSES["stand"], 1.25, col=ink); d = ImageDraw.Draw(im, "RGBA")
                k = ease((lt - D * 0.58 - 0.3) / 1.0)
                dg.ellipse([w * 0.40 - 230 * u, gy - 480 * u, w * 0.40 + 60 * u, gy + 20 * u], fill=int(190 * k))
                for q in range(12):
                    k7 = ((t * 0.4 + q / 12) % 1.0)
                    x = w * 0.40 - 90 * u + math.sin(q * 2.3) * 70 * u
                    y = gy - k7 * 420 * u
                    d.ellipse([x - 4 * u, y - 4 * u, x + 4 * u, y + 4 * u], fill=(255, 220, 140, int(220 * k * (1 - k7))))
        else:                                          # close: the two stand together in gold
            a = ease(lt / 0.8)
            self.fig(im, ax, gy, POSES["stand"], 1.25, col=ink)
            self.fig(im, bx, gy, dict(POSES["stand"], ua=(250, 262)), 1.2, col=ink, flip=True); d = ImageDraw.Draw(im, "RGBA")
            dg.ellipse([w * 0.5 - 330 * u, gy - 520 * u, w * 0.5 + 330 * u, gy + 40 * u], fill=int(110 * a))
        return self.finish(im, glow, col=(255, 220, 150), blur=22, t=t)


BATCH6["do_three"] = DoThree


# ====================================================================== the People of the Cave (Al-Kahf 18:10, 18:18, 18:25)
from scenes_light import draw_dog   # noqa: E402


class CaveSleepers(Stage):
    """A cave in cut-away with its mouth open to the sky. Four young men (silhouettes) walk in and sit in dua; then they
    lie asleep, rolling gently to the right and left, a dog at the entrance with its forelegs stretched and a sun ray
    sliding across the wall; then days and nights flash past outside, vines grow over the mouth, dust gathers, and a
    counter runs to 309 years; at dawn they sit up; the name of the surah glows on the wall at the close.
    Beats: hook, youths, asleep, years, explain, cta."""
    text_y = 0.24
    text_zone = (0.165, 0.42)
    ambience = "night_room"

    def build(self):
        w, h, u, rng = self.w, self.h, self.u, self.rng
        self.base = vgrad(w, h, [(0, (16, 14, 30)), (0.45, (40, 30, 44)), (1, (20, 14, 16))])
        self.gy = h * 0.86
        self.mx = w * 0.80                         # the cave mouth
        self.rock = []
        for i in range(60):
            self.rock.append((rng.uniform(0, w), rng.uniform(h * 0.46, h), rng.uniform(6, 20) * u))
        self.f_cnt = self.font("Lora.ttf", 110)
        self.f_cap = self.font("Lora.ttf", 34)
        self.f_ar = self.font("Amiri-Regular.ttf", 92)

    def sky_col(self, t, T):
        """Colour seen through the mouth: dawn, then a fast day/night flicker during the years, then dawn again."""
        dawn = (240, 170, 120); day = (150, 200, 240); night = (20, 24, 60)
        if T["years"] < t < T["explain"]:
            k = 0.5 + 0.5 * math.sin((t - T["years"]) * 9.0)
            return tuple(int(lerp(night[i], day[i], k)) for i in range(3)), k
        if t >= T["explain"]:
            return dawn, 0.8
        return tuple(int(lerp(dawn[i], night[i], 0.25)) for i in range(3)), 0.6

    def sleeper(self, d, x, y, s, roll, col):
        """A person lying asleep under a cloak; roll (-1..1) turns him to the right and to the left."""
        u = self.u
        hr = 17 * u * s
        lift = 10 * u * s * roll
        d.ellipse([x - hr, y - hr * 2 + 6 * u * s, x + hr, y + 6 * u * s], fill=col)
        cloak = (int(110 + 30 * roll), int(84 + 20 * roll), 70, 255)
        d.rounded_rectangle([x + hr * 0.6, y - 34 * u * s - lift, x + 190 * u * s, y + 4 * u * s], radius=int(18 * u * s), fill=cloak)
        d.line([(x + 40 * u * s, y - 30 * u * s - lift), (x + 170 * u * s, y - 26 * u * s - lift)], fill=(150, 120, 96, 255), width=max(1, int(3 * u * s)))

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "youths", "asleep", "years", "explain", "cta"))
        bd = lambda k: self.beats.get(k, (0, 5))[1] if hasattr(self, "beats") else 5
        im = to_img(self.base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        gy, mx = self.gy, self.mx
        sky, bright = self.sky_col(t, T)
        # rock everywhere, then the arched chamber and the arched mouth cut into it
        rockc = (58, 44, 46, 255)
        d.rectangle([0, h * 0.45, w, h], fill=rockc)
        for x, y, r in self.rock:
            d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(70, 54, 56, 255))
        x0, x1, top = w * 0.05, mx - 40 * u, h * 0.53
        arch = [(x0 + (x1 - x0) * (0.5 - 0.5 * math.cos(q / 30 * math.pi)), gy - (gy - top) * math.sin(q / 30 * math.pi) ** 0.55) for q in range(31)]
        d.polygon(arch, fill=(30, 22, 26, 255))
        mo = [(mx - 70 * u + (w * 0.98 - mx + 70 * u) * (0.5 - 0.5 * math.cos(q / 24 * math.pi)), gy - (gy - h * 0.62) * math.sin(q / 24 * math.pi) ** 0.6) for q in range(25)]
        d.polygon(mo, fill=sky + (255,))
        dg.polygon(mo, fill=int(90 * bright))
        d.rectangle([mx - 70 * u, gy - 26 * u, w, gy], fill=(int(sky[0] * 0.5), int(sky[1] * 0.45), int(sky[2] * 0.4), 255))
        d.rectangle([0, gy, w, h], fill=(44, 32, 34, 255))
        # chamber warmth near the mouth and the sliding sun ray
        dg.polygon([(mx - 70 * u, h * 0.62), (mx - 70 * u, gy), (w * 0.30, gy)], fill=int(50 * bright))
        if T["asleep"] < t < T["explain"] + 1:
            k = ((t - T["asleep"]) / max(1.0, bd("asleep"))) % 1.0
            rx = lerp(mx - 80 * u, w * 0.12, k)
            dg.polygon([(mx - 70 * u, h * 0.64), (mx - 70 * u, h * 0.70), (rx, h * 0.60 + 20 * u), (rx + 40 * u, h * 0.60)], fill=110)
        ink = (230, 220, 206, 255)
        xs = [w * (0.14 + 0.15 * i) for i in range(4)]
        if t < T["asleep"]:                         # walk in, then dua
            walk = ease((t - T["hook"] - 0.3) / 2.2)
            for i, x in enumerate(xs):
                xi = lerp(mx + 60 * u + i * 70 * u, x, min(1, walk * 1.1 - i * 0.03))
                pose = run_pose(t + i, 5) if walk < 1 else (_POSE_DUA if t > T["youths"] + 0.6 else POSES["stand"])
                self.fig(im, xi, gy, pose, 1.05, col=ink[:3])
            d = ImageDraw.Draw(im, "RGBA")
        elif t < T["explain"]:                      # asleep, rolling right and left
            for i, x in enumerate(xs):
                roll = math.sin(t * 0.8 + i * 1.3)
                self.sleeper(d, x - 40 * u, gy - 4 * u, 0.78, roll, ink)
        else:                                       # awake at dawn
            up = ease((t - T["explain"]) / 1.0)
            for i, x in enumerate(xs):
                if up < 0.5:
                    self.sleeper(d, x - 40 * u, gy - 4 * u, 0.78, 0, ink)
                else:
                    self.fig(im, x, gy, _POSE_DUA if i % 2 else POSES["look_up"], 1.05, col=ink[:3])
            d = ImageDraw.Draw(im, "RGBA")
        if t > T["asleep"] - 0.4:                   # the dog at the entrance, forelegs stretched
            a = ease((t - T["asleep"] + 0.4) / 0.8)
            draw_dog(d, mx - 10 * u, gy, 0.75 * u, t, "lie", col=(150, 116, 84), tongue=0.0, facing=1)
        if T["years"] < t:                          # vines over the mouth, dust, the counter
            grow = ease((t - T["years"]) / max(1.0, bd("years")))
            for q in range(7):
                vx = mx - 60 * u + q * 26 * u
                L = (60 + 30 * (q % 3)) * u * grow
                d.line([(vx, h * 0.60), (vx + 6 * u * math.sin(q), h * 0.60 + L)], fill=(70, 110, 60, 255), width=max(2, int(4 * u)))
                for r_ in range(3):
                    ly = h * 0.60 + L * (r_ + 1) / 4
                    d.ellipse([vx - 7 * u, ly - 4 * u, vx + 7 * u, ly + 4 * u], fill=(90, 140, 70, int(255 * grow)))
            if t < T["explain"] + 0.6:
                n = int(309 * min(1.0, (t - T["years"] - 0.3) / max(1.0, bd("years") - 0.8)))
                ca = ease((t - T["years"]) / 0.4) * (1 - ease((t - T["explain"]) / 0.6))
                d.text((w * 0.42, h * 0.505), f"{max(0, n)}", font=self.f_cnt, fill=(255, 226, 160, int(255 * ca)), anchor="mm")
                d.text((w * 0.42, h * 0.548), "YEARS", font=self.f_cap, fill=(255, 226, 160, int(220 * ca)), anchor="mm")
        if t > T["cta"] - 0.2:                      # the surah's name on the wall
            a = ease((t - T["cta"] + 0.2) / 0.8)
            d.text((w * 0.42, h * 0.52), "سُورَةُ الْكَهْفِ", font=self.f_ar, fill=(255, 220, 150, int(255 * a)), anchor="mm", direction="rtl", language="ar")
            dg.ellipse([w * 0.12, h * 0.46, w * 0.72, h * 0.58], fill=int(90 * a))
        return self.finish(im, glow, col=(255, 210, 150), blur=24, t=t)


BATCH6["cave_sleepers"] = CaveSleepers


# ====================================================================== gratitude (Ibrahim 14:7, Muslim 2734)
class GratitudePlant(LightStage):
    """Light theme. A person sits on the floor at a cloth with bread and a glass of water; a small pot on the
    windowsill. Each "al-hamdu lillah" floats up from him in gold Arabic to the plant, which grows a step: after the
    ayah it shoots up, after the morsel and the drink it gains leaves, at sunrise it blooms; petals drift at the close.
    Beats: hook, ayah, hadith, explain, cta."""
    text_y = 0.24
    text_zone = (0.165, 0.42)
    band = 1.0
    ambience = "night_room"

    def build(self):
        w, h, u, rng = self.w, self.h, self.u, self.rng
        self.base = vgrad(w, h, [(0, (252, 247, 236)), (0.6, (246, 234, 214)), (0.86, (236, 218, 194)), (0.861, (206, 176, 140)), (1, (190, 160, 124))])
        self.gy = h * 0.89
        self.f_ar = self.font("Amiri-Regular.ttf", 96)
        self.leaves = [(rng.uniform(0.15, 0.98), rng.choice((-1, 1)), rng.uniform(0.8, 1.2)) for _ in range(16)]
        self.leaves.sort()
        self.petals = [(rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0.6, 1.4)) for _ in range(24)]

    def growth(self, t, T, bd):
        g = 0.12
        g += 0.33 * ease((t - T["ayah"] - 0.8) / 2.0) if t > T["ayah"] else 0
        hd = bd("hadith")
        g += 0.15 * ease((t - T["hadith"] - 0.45 * hd) / 1.0) if t > T["hadith"] else 0
        g += 0.15 * ease((t - T["hadith"] - 0.85 * hd) / 1.0) if t > T["hadith"] else 0
        g += 0.25 * ease((t - T["explain"] - 0.5) / 2.0) if t > T["explain"] else 0
        return min(1.0, g)

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "ayah", "hadith", "explain", "cta"))
        bd = lambda k: self.beats.get(k, (0, 5))[1] if hasattr(self, "beats") else 5
        im = to_img(self.base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        gy = self.gy
        # window with the morning sky (brightens at sunrise)
        sun = ease((t - T["explain"]) / 2.5) if t > T["explain"] else 0.0
        wx0, wx1, wy0, wy1 = w * 0.48, w * 0.96, h * 0.45, h * 0.745
        top = (int(lerp(170, 150, sun)), int(lerp(190, 205, sun)), int(lerp(220, 240, sun)))
        bot = (int(lerp(230, 255, sun)), int(lerp(200, 226, sun)), int(lerp(180, 170, sun)))
        for k in range(20):
            y0 = wy0 + (wy1 - wy0) * k / 20
            c = tuple(int(lerp(top[i], bot[i], k / 19)) for i in range(3))
            d.rectangle([wx0, y0, wx1, y0 + (wy1 - wy0) / 20 + 1], fill=c + (255,))
        sx, sy = w * 0.80, lerp(wy1 + 40 * u, wy0 + 90 * u, sun)
        d.ellipse([sx - 46 * u, sy - 46 * u, sx + 46 * u, sy + 46 * u], fill=(255, 220, 150, int(255 * max(0.25, sun))))
        d.rectangle([wx0, wy1, wx1, wy1 + 2 * u], fill=(0, 0, 0, 0))
        d.rectangle([wx0 - 10 * u, wy0 - 10 * u, wx1 + 10 * u, wy0], fill=(200, 176, 146, 255))
        d.rectangle([wx0 - 10 * u, wy0, wx0, wy1], fill=(200, 176, 146, 255))
        d.rectangle([wx1, wy0, wx1 + 10 * u, wy1], fill=(200, 176, 146, 255))
        d.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], fill=(200, 176, 146, 255), width=max(2, int(6 * u)))
        d.rectangle([wx0 - 30 * u, wy1, wx1 + 30 * u, wy1 + 18 * u], fill=(186, 150, 112, 255))   # sill
        dg.polygon([(wx0, wy0), (wx1, wy0), (w * 0.62, gy), (w * 0.20, gy)], fill=int(26 + 40 * sun))
        # the plant in its pot on the sill
        G = self.growth(t, T, bd)
        px, py = w * 0.75, wy1
        d.polygon([(px - 62 * u, py - 104 * u), (px + 62 * u, py - 104 * u), (px + 45 * u, py), (px - 45 * u, py)], fill=(190, 104, 70, 255))
        d.rectangle([px - 70 * u, py - 120 * u, px + 70 * u, py - 100 * u], fill=(170, 90, 60, 255))
        py -= 30 * u
        stem_h = 50 * u + 380 * u * G
        tipx = px + 10 * u * math.sin(t * 1.1) * G
        stem = [(lerp(px, tipx, q / 12) + 8 * u * math.sin(q * 0.7) * G, py - 80 * u - stem_h * q / 12) for q in range(13)]
        d.line(stem, fill=(80, 130, 70, 255), width=max(3, int(11 * u)))
        n_leaf = int(len(self.leaves) * G)
        for i, (f, side, sz) in enumerate(self.leaves[:n_leaf]):
            q = min(12, int(f * 12))
            lx, ly = stem[q]
            L = 66 * u * sz
            ang = -0.5 if side > 0 else math.pi + 0.5
            ex, ey = lx + math.cos(ang) * L, ly + math.sin(ang) * L
            d.polygon([(lx, ly), ((lx + ex) / 2 + 12 * u * side * 0, (ly + ey) / 2 - 14 * u), (ex, ey), ((lx + ex) / 2, (ly + ey) / 2 + 10 * u)], fill=(96, 160, 84, 255))
        bloom = ease((G - 0.85) / 0.15)
        if bloom > 0:
            for i in range(5):
                f, side, _ = self.leaves[min(len(self.leaves) - 1, 3 + i * 3)]
                q = min(12, int(f * 12))
                bx, by = stem[q][0] + side * 34 * u, stem[q][1] - 26 * u
                if i == 4:
                    bx, by = stem[-1][0], stem[-1][1] - 14 * u
                r = 26 * u * bloom
                for k in range(5):
                    a = k / 5 * math.tau + t * 0.3
                    d.ellipse([bx + math.cos(a) * r - r * 0.8, by + math.sin(a) * r - r * 0.8, bx + math.cos(a) * r + r * 0.8, by + math.sin(a) * r + r * 0.8], fill=(250, 170, 190, 255))
                d.ellipse([bx - r * 0.5, by - r * 0.5, bx + r * 0.5, by + r * 0.5], fill=(250, 210, 110, 255))
                dg.ellipse([bx - 40 * u, by - 40 * u, bx + 40 * u, by + 40 * u], fill=int(100 * bloom))
        # floor cloth, bread, water, the person
        d.polygon([(w * 0.30, gy), (w * 0.72, gy), (w * 0.76, gy + 50 * u), (w * 0.26, gy + 50 * u)], fill=(214, 120, 90, 255))
        hd = bd("hadith")
        eat = 0.0; drink = 0.0
        if t > T["hadith"]:
            lt = t - T["hadith"]
            eat = max(0.0, 1 - abs(lt - 0.35 * hd) / 0.6)
            drink = max(0.0, 1 - abs(lt - 0.75 * hd) / 0.6)
        d.ellipse([w * 0.42, gy + 4 * u, w * 0.56, gy + 32 * u], fill=(245, 240, 230, 255))
        if eat < 0.5 or t < T["hadith"]:
            d.ellipse([w * 0.45, gy - 2 * u, w * 0.53, gy + 22 * u], fill=(210, 160, 90, 255))
        if drink < 0.3:
            d.rectangle([w * 0.60, gy - 52 * u, w * 0.645, gy + 14 * u], fill=(170, 210, 236, 230))
        man = w * 0.22
        arm = max(eat, drink)
        pose = _mix(POSES["sit_up"], dict(POSES["sit_up"], ua=(10, POSES["sit_up"]["ua"][1]), fa=(140, POSES["sit_up"]["fa"][1])), arm)
        if t > T["explain"] + 0.5:
            pose = _mix(POSES["sit_up"], _POSE_DUA, ease((t - T["explain"] - 0.5) / 0.6)) if False else POSES["sit_up"]
        self.fig(im, man, gy, pose, 1.7, col=(60, 48, 40)); d = ImageDraw.Draw(im, "RGBA")
        # "al-hamdu lillah" floating from him to the plant
        moments = []
        if t > T["hadith"]:
            moments += [T["hadith"] + 0.35 * hd + 0.4, T["hadith"] + 0.75 * hd + 0.4]
        moments.append(T["ayah"] + 0.6)
        moments.append(T["explain"] + 0.4)
        for m in moments:
            if m < t < m + 2.0:
                k = (t - m) / 2.0
                x = lerp(man + 60 * u, px, ease(k))
                y = lerp(gy - 380 * u, py - 200 * u - 300 * u * ease(k), ease(k)) - 70 * u * math.sin(k * math.pi)
                a = min(1, k * 4) * (1 - ease((k - 0.75) / 0.25))
                d.text((x, y), "الحمد لله", font=self.f_ar, fill=(196, 140, 40, int(255 * a)), anchor="mm", direction="rtl", language="ar")
                dg.ellipse([x - 90 * u, y - 40 * u, x + 90 * u, y + 40 * u], fill=int(110 * a))
        if t > T["cta"]:                               # petals drifting
            a = ease((t - T["cta"]) / 0.8)
            for fx, ph, sp in self.petals:
                k = (t * 0.12 * sp + ph) % 1.0
                x = w * (0.45 + 0.5 * fx) + 30 * u * math.sin(t + ph * 6)
                y = lerp(h * 0.47, gy, k)
                d.ellipse([x - 6 * u, y - 4 * u, x + 6 * u, y + 4 * u], fill=(250, 170, 190, int(220 * a * (1 - k))))
        return self.finish(im, glow, col=(255, 220, 150), blur=22, t=t)


BATCH6["gratitude_plant"] = GratitudePlant


# ====================================================================== batch 8 (Dec 25 2026)
class RainLand(LightStage):
    """Light theme. Dry cracked land under a pale sky; clouds gather and rain falls (on the ayah) - the cracks close,
    the soil darkens, sprouts rise, then garden plants and golden grain grow; a man stands with his hands raised
    in dua when the hadith is read; at the close the sun breaks through and a rainbow arcs.
    Beats: hook, ayah, dua, explain, cta."""
    text_y = 0.24
    text_zone = (0.165, 0.42)
    band = 1.0
    ambience = "night_room"

    def build(self):
        w, h, u, rng = self.w, self.h, self.u, self.rng
        self.sky_dry = vgrad(w, h, [(0, (250, 240, 220)), (0.6, (245, 222, 186)), (0.80, (236, 206, 166)), (0.801, (196, 150, 104)), (1, (170, 124, 84))])
        self.sky_wet = vgrad(w, h, [(0, (222, 230, 238)), (0.6, (200, 214, 226)), (0.80, (190, 206, 214)), (0.801, (120, 96, 72)), (1, (96, 74, 56))])
        self.gy = h * 0.80
        self.cracks = []
        for _ in range(26):
            x, y = rng.uniform(0, w), rng.uniform(self.gy + 20 * u, h)
            pts = [(x, y)]
            for q in range(4):
                x += rng.uniform(-50, 50) * u; y += rng.uniform(-14, 14) * u
                pts.append((x, y))
            self.cracks.append(pts)
        self.drops = [(rng.uniform(0, w), rng.uniform(0, 1), rng.uniform(0.7, 1.3)) for _ in range(150)]
        self.plants = sorted([(rng.uniform(0.02, 0.98), rng.uniform(0, 1), rng.random() < 0.45) for _ in range(34)])
        self.clouds = [(rng.uniform(-0.1, 1.1) * w, rng.uniform(0.44, 0.55) * h, rng.uniform(80, 150) * u) for _ in range(12)]

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "ayah", "dua", "explain", "cta"))
        wet = ease((t - T["ayah"] - 0.5) / 2.5) if t > T["ayah"] else 0.0
        sun = ease((t - T["cta"] + 0.3) / 1.2) if t > T["cta"] - 0.3 else 0.0
        base = (np.asarray(self.sky_dry, np.float32) * (1 - wet * (1 - sun * 0.6)) + np.asarray(self.sky_wet, np.float32) * wet * (1 - sun * 0.6)).astype(np.uint8)
        im = to_img(base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        gy = self.gy
        cl = ease((t - T["hook"] - 0.2) / 1.6) * (1 - 0.7 * sun)
        for cx, cy, r in self.clouds:                  # clouds gather from the sides
            x = lerp(cx + (-w * 0.5 if cx < w / 2 else w * 0.5), cx, cl)
            d.ellipse([x - r, cy - r * 0.5, x + r, cy + r * 0.5], fill=(170, 176, 190, int(230 * cl)))
        if sun > 0:
            dg.ellipse([w * 0.6, h * 0.40, w * 1.1, h * 0.66], fill=int(150 * sun))
            for k, col in enumerate(((240, 90, 90), (250, 170, 70), (250, 230, 90), (110, 200, 110), (90, 150, 230), (150, 110, 210))):
                r = w * (0.50 - k * 0.018)
                d.arc([w * 0.5 - r, gy - r * 0.85, w * 0.5 + r, gy + r * 0.85], 190, 350, fill=col + (int(120 * sun),), width=max(3, int(12 * u)))
        for pts in self.cracks:                        # cracks close as the soil drinks
            d.line(pts, fill=(120, 80, 50, int(230 * (1 - wet))), width=max(2, int(4 * u)))
        grow = ease((t - T["ayah"] - 1.8) / 4.0) if t > T["ayah"] else 0.0
        grow2 = ease((t - T["explain"]) / 3.0) if t > T["explain"] else 0.0
        for fx, ph, grain in self.plants:
            g = max(0.0, min(1.0, grow * 1.3 - ph * 0.3)) * 0.55 + 0.45 * grow2
            if g <= 0:
                continue
            x = fx * w
            H = (40 + 160 * g) * u
            sway = 6 * u * math.sin(t * 1.4 + fx * 9)
            if grain:
                d.line([(x, gy), (x + sway, gy - H)], fill=(170, 150, 60, 255), width=max(2, int(4 * u)))
                if g > 0.6:
                    for q in range(5):
                        yy = gy - H + q * 9 * u
                        d.ellipse([x + sway - 7 * u, yy - 5 * u, x + sway + 7 * u, yy + 5 * u], fill=(226, 186, 80, 255))
            else:
                d.line([(x, gy), (x + sway, gy - H)], fill=(70, 140, 70, 255), width=max(2, int(5 * u)))
                for q in range(int(2 + 4 * g)):
                    yy = gy - H * (0.25 + 0.15 * q)
                    s = 1 if q % 2 else -1
                    d.ellipse([x + sway * 0.6 + s * 4 * u - (14 if s < 0 else 0) * u * 1.6, yy - 7 * u, x + sway * 0.6 + s * 4 * u + (14 if s > 0 else 0) * u * 1.6, yy + 7 * u], fill=(96, 170, 84, 255))
                if g > 0.85:
                    d.ellipse([x + sway - 9 * u, gy - H - 9 * u, x + sway + 9 * u, gy - H + 9 * u], fill=(250, 170, 190, 255))
        dua = ease((t - T["dua"] - 0.4) / 0.6) if t > T["dua"] else 0.0
        pose = _mix(POSES["look_up"], dict(POSES["stand"], ua=(60, 120), fa=(80, 100), head=14), dua)
        self.fig(im, w * 0.30, gy, pose, 1.35, col=(60, 50, 44)); d = ImageDraw.Draw(im, "RGBA")
        r0 = min(T["ayah"] + 0.2, T["hook"] + 2.2)       # rain starts inside the hook, before second 5
        rain = ease((t - r0) / 0.8) * (1 - sun) if t > r0 else 0.0
        if rain > 0:
            for x, ph, sp in self.drops:
                k = (t * 1.4 * sp + ph) % 1.0
                y = lerp(h * 0.50, gy + 30 * u, k)
                d.line([(x, y), (x - 6 * u, y + 30 * u)], fill=(120, 150, 190, int(180 * rain)), width=max(1, int(3 * u)))
        return self.finish(im, glow, col=(255, 230, 170), blur=22, t=t)


class GuaranteeScroll(Stage):
    """Dark and gold. A parchment unrolls: "ضمان" (guarantee) at the top, two wax seals stamp in; #1 a speech
    bubble with a lock (the tongue) while words like LIES, BACKBITING, INSULTS are struck out; #2 a lowered eye with a
    lock and a closed door (chastity, privacy); at the close "الجنة" glows at the foot of the scroll.
    Beats: hook, said, one, two, cta."""
    text_y = 0.24
    text_zone = (0.165, 0.42)
    ambience = "night_room"

    def build(self):
        w, h, u = self.w, self.h, self.u
        self.base = vgrad(w, h, [(0, (16, 14, 30)), (0.6, (32, 26, 44)), (1, (14, 12, 20))])
        self.f_ar = self.font("Amiri-Regular.ttf", 84)
        self.f_lab = self.font("Lora.ttf", 54)

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "said", "one", "two", "cta"))
        bd = lambda k: self.beats.get(k, (0, 5))[1] if hasattr(self, "beats") else 5
        im = to_img(self.base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        cx, y0 = w * 0.5, h * 0.555
        un = ease((t - T["hook"] - 0.2) / 1.2)
        y1 = lerp(y0 + 40 * u, h * 0.95, un)
        pw = w * 0.36
        dg.rectangle([cx - pw - 30 * u, y0 - 20 * u, cx + pw + 30 * u, y1 + 20 * u], fill=60)
        d.rectangle([cx - pw, y0, cx + pw, y1], fill=(240, 226, 196, 255))
        for yy in (y0, y1):
            d.rounded_rectangle([cx - pw - 24 * u, yy - 18 * u, cx + pw + 24 * u, yy + 18 * u], radius=int(18 * u), fill=(196, 160, 110, 255))
        if un < 0.95:
            return self.finish(im, glow, col=(255, 214, 150), blur=22, t=t)
        ink = (80, 56, 36)
        d.text((cx, y0 + 70 * u), "ضَمَان", font=self.f_ar, fill=ink + (255,), anchor="mm", direction="rtl", language="ar")
        d.line([(cx - pw * 0.6, y0 + 130 * u), (cx + pw * 0.6, y0 + 130 * u)], fill=(180, 140, 90, 255), width=max(2, int(3 * u)))
        slots = [(cx - pw * 0.46, h * 0.705), (cx + pw * 0.46, h * 0.705)]
        for k, (sx, sy) in enumerate(slots):           # wax seals stamp in on "said"
            st = T["said"] + bd("said") * (0.45 + 0.3 * k)
            a = ease((t - st) / 0.25) if t > st else 0.0
            if a <= 0:
                continue
            u = self.u
            r = 118 * u * (1 + 0.4 * (1 - a))
            d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(176, 40, 44, int(255 * a)))
            d.ellipse([sx - r * 0.78, sy - r * 0.78, sx + r * 0.78, sy + r * 0.78], outline=(220, 90, 80, int(255 * a)), width=max(2, int(4 * u)))
            u = self.u * 1.5
            if k == 0:                                 # speech bubble with a lock: the tongue
                d.rounded_rectangle([sx - 38 * u, sy - 30 * u, sx + 38 * u, sy + 16 * u], radius=int(14 * u), fill=(250, 236, 220, int(255 * a)))
                d.polygon([(sx - 16 * u, sy + 14 * u), (sx - 4 * u, sy + 14 * u), (sx - 20 * u, sy + 32 * u)], fill=(250, 236, 220, int(255 * a)))
            else:                                      # a lowered eye: chastity
                d.chord([sx - 40 * u, sy - 22 * u, sx + 40 * u, sy + 22 * u], 0, 180, fill=(250, 236, 220, int(255 * a)))
                d.line([(sx - 40 * u, sy), (sx + 40 * u, sy)], fill=(250, 236, 220, int(255 * a)), width=max(2, int(5 * u)))
                for q in range(5):
                    lx = sx - 30 * u + q * 15 * u
                    d.line([(lx, sy + 18 * u), (lx - 3 * u, sy + 30 * u)], fill=(250, 236, 220, int(255 * a)), width=max(1, int(3 * u)))
            lx, ly = sx + 38 * u, sy + 30 * u           # the lock
            d.rectangle([lx - 16 * u, ly - 6 * u, lx + 16 * u, ly + 20 * u], fill=(230, 190, 90, int(255 * a)))
            d.arc([lx - 11 * u, ly - 22 * u, lx + 11 * u, ly + 6 * u], 180, 360, fill=(230, 190, 90, int(255 * a)), width=max(2, int(4 * u)))
        u = self.u
        for k, (name, words) in enumerate((("one", ("LIES", "BACKBITING", "INSULTS")), ("two", ("WHAT YOU LOOK AT", "IN PRIVATE")))):
            if T[name] < t < T[name] + bd(name) + 0.4:
                lt = t - T[name]
                sx, sy = slots[k]
                dg.ellipse([sx - 180 * u, sy - 180 * u, sx + 180 * u, sy + 180 * u], fill=int(140 * ease(lt / 0.4)))
                for q, wd in enumerate(words):
                    a = ease((lt - 0.6 - q * 0.5) / 0.3)
                    yy = h * 0.815 + q * 58 * u
                    d.text((cx, yy), wd, font=self.f_lab, fill=(110, 60, 50, int(255 * a)), anchor="mm")
                    strike = ease((lt - 0.9 - q * 0.5) / 0.3)
                    if strike > 0:
                        tw = d.textlength(wd, font=self.f_lab)
                        d.line([(cx - tw / 2 - 6 * u, yy), (cx - tw / 2 - 6 * u + (tw + 12 * u) * strike, yy)], fill=(190, 40, 40, int(255 * a)), width=max(2, int(5 * u)))
        if t > T["cta"] - 0.2:
            a = ease((t - T["cta"] + 0.2) / 0.8)
            d.text((cx, h * 0.86), "الْجَنَّة", font=self.f_ar, fill=(150, 96, 24, int(255 * a)), anchor="mm", direction="rtl", language="ar")
            dg.ellipse([cx - 260 * u, h * 0.80, cx + 260 * u, h * 0.92], fill=int(70 * a))
        return self.finish(im, glow, col=(255, 214, 150), blur=22, t=t)


class Killer99(Stage):
    """Dusk road between two villages: a dark one on the left (where he came from), a lit one on the right (where he
    hoped to repent). A tally counts 99; he walks out; a monk at a small hut shakes his head, a red flash, the monk is
    gone and the tally reads 100; a man points him right; he walks, collapses midway and pushes his chest toward the
    right; the right village slides closer, the left one away, a measuring line shows "1 span" closer; dawn breaks.
    No angels are shown. Beats: hook, said, monk, death, span, explain, cta."""
    text_y = 0.24
    text_zone = (0.165, 0.42)
    ambience = "night_room"

    def build(self):
        w, h, u, rng = self.w, self.h, self.u, self.rng
        self.dusk = vgrad(w, h, [(0, (20, 16, 34)), (0.6, (70, 40, 60)), (0.82, (120, 70, 70)), (0.821, (50, 36, 40)), (1, (30, 22, 26))])
        self.dawn = vgrad(w, h, [(0, (60, 80, 130)), (0.6, (200, 150, 150)), (0.82, (250, 200, 150)), (0.821, (90, 70, 60)), (1, (60, 46, 40))])
        self.gy = h * 0.84
        self.f_cnt = self.font("Lora.ttf", 150)
        self.f_lab = self.font("Lora.ttf", 46)

    def village(self, d, dg, x, s, lit, a):
        u, gy = self.u, self.gy
        for k, (ox, hw, hh) in enumerate(((-80, 46, 90), (0, 56, 130), (80, 44, 80))):
            bx = x + ox * u * s
            col = (int(lerp(40, 150, lit)), int(lerp(30, 120, lit)), int(lerp(40, 90, lit)), int(255 * a))
            d.rectangle([bx - hw * u * s, gy - hh * u * s, bx + hw * u * s, gy], fill=col)
            d.polygon([(bx - (hw + 10) * u * s, gy - hh * u * s), (bx + (hw + 10) * u * s, gy - hh * u * s), (bx, gy - (hh + 50) * u * s)], fill=col)
            wcol = (255, 214, 140, int(255 * a)) if lit > 0.5 else (150, 30, 30, int(200 * a))
            d.rectangle([bx - 10 * u * s, gy - hh * 0.6 * u * s, bx + 10 * u * s, gy - hh * 0.4 * u * s], fill=wcol)
        if lit > 0.5:
            dg.ellipse([x - 200 * u * s, gy - 260 * u * s, x + 200 * u * s, gy + 40 * u], fill=int(110 * a))

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "said", "monk", "death", "span", "explain", "cta"))
        bd = lambda k: self.beats.get(k, (0, 5))[1] if hasattr(self, "beats") else 5
        day = ease((t - T["explain"]) / 2.0) if t > T["explain"] else 0.0
        base = (np.asarray(self.dusk, np.float32) * (1 - day) + np.asarray(self.dawn, np.float32) * day).astype(np.uint8)
        im = to_img(base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        gy = self.gy
        mv = ease((t - T["span"] - 0.2) / 1.6) if t > T["span"] else 0.0
        lx, rx = lerp(w * 0.13, w * -0.02, mv), lerp(w * 0.87, w * 0.74, mv)
        self.village(d, dg, lx, 1.45, 0.0, 1.0)
        self.village(d, dg, rx, 1.45, 1.0, 1.0)
        d.rectangle([0, gy, w, gy + 10 * u], fill=(120, 96, 80, 255))
        ink = (232, 222, 210)
        # tally
        if t < T["death"] + 0.5:
            n = 99 if t < T["monk"] + bd("monk") * 0.55 else 100
            a = ease((t - T["hook"]) / 0.4) * (1 - ease((t - T["death"]) / 0.5))
            d.text((w * 0.5, h * 0.53), str(n), font=self.f_cnt, fill=(220, 70, 60, int(255 * a)) if n == 100 else (240, 200, 180, int(255 * a)), anchor="mm")
        # the monk's hut
        hx = w * 0.40
        if t < T["death"]:
            d.rectangle([hx - 75 * u, gy - 135 * u, hx + 75 * u, gy], fill=(80, 66, 70, 255))
            d.polygon([(hx - 96 * u, gy - 135 * u), (hx + 96 * u, gy - 135 * u), (hx, gy - 210 * u)], fill=(80, 66, 70, 255))
            gone = ease((t - T["monk"] - bd("monk") * 0.55) / 0.4) if t > T["monk"] else 0.0
            if gone < 1:
                shake = math.sin(t * 9) * 10 if T["monk"] + 0.6 < t < T["monk"] + bd("monk") * 0.5 else 0
                self.fig(im, hx + 120 * u, gy, dict(POSES["stand"], head=shake), 1.6, col=(200, 190, 180), alpha=1 - gone, flip=True); d = ImageDraw.Draw(im, "RGBA")
            fl = 1 - abs(t - (T["monk"] + bd("monk") * 0.55)) / 0.25
            if fl > 0:
                d.rectangle([0, 0, w, h], fill=(200, 30, 30, int(90 * fl)))
        # the man's path
        if t < T["said"] + 0.3:
            mx, pose = lx + 110 * u, POSES["stand"]
        elif t < T["monk"]:
            k = ease((t - T["said"] - 0.3) / max(1.0, bd("said") - 0.6))
            mx, pose = lerp(lx + 110 * u, hx - 40 * u, k), run_pose(t, 7) if k < 1 else POSES["stand"]
        elif t < T["death"]:
            mx, pose = hx - 40 * u, POSES["stand"]
        else:
            k = ease((t - T["death"] - 0.2) / max(1.0, bd("death") * 0.55))
            mx = lerp(hx - 40 * u, w * 0.50, k)
            pose = run_pose(t, 6) if k < 1 else POSES["stand"]
            fall = ease((t - T["death"] - bd("death") * 0.6) / 0.7) if t > T["death"] + bd("death") * 0.6 else 0.0
            if fall > 0:
                pose = _mix(POSES["stand"], dict(_DRAG, ua=(10, 0), fa=(0, 350)), fall)
        if t > T["death"] - 0.6 and t < T["death"] + 1.6:          # someone points him to the right
            a = ease((t - T["death"] + 0.6) / 0.4) * (1 - ease((t - T["death"] - 1.1) / 0.5))
            self.fig(im, w * 0.50, gy, dict(_POSE_POINT, ua=(10, 262), fa=(10, 268)), 1.55, col=(190, 200, 190), alpha=a); d = ImageDraw.Draw(im, "RGBA")
        self.fig(im, mx, gy, pose, 1.7, col=ink); d = ImageDraw.Draw(im, "RGBA")
        # the measuring line
        if t > T["span"] + 1.6:
            a = ease((t - T["span"] - 1.6) / 0.5)
            yy = gy + 40 * u
            d.line([(lx, yy), (mx, yy)], fill=(200, 120, 110, int(220 * a)), width=max(2, int(4 * u)))
            d.line([(mx, yy), (rx, yy)], fill=(255, 214, 140, int(255 * a)), width=max(3, int(6 * u)))
            for xx in (lx, mx, rx):
                d.line([(xx, yy - 14 * u), (xx, yy + 14 * u)], fill=(240, 230, 220, int(255 * a)), width=max(2, int(4 * u)))
            d.text(((mx + rx) / 2, yy + 46 * u), "1 SPAN CLOSER", font=self.f_lab, fill=(255, 214, 140, int(255 * a)), anchor="mm")
            dg.ellipse([mx - 120 * u, gy - 160 * u, mx + 120 * u, gy + 40 * u], fill=int(150 * a))
        return self.finish(im, glow, col=(255, 214, 150), blur=24, t=t)


BATCH6.update({"rain_land": RainLand, "guarantee_scroll": GuaranteeScroll, "killer_99": Killer99})
