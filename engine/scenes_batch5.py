"""Batch-5 scenes (Dec 2026): word_chasm, three_judged, atom_pride, wet_grain, two_roads.

Each is one continuous stage driven by beats (see each class docstring). Stick figures only; the Prophet
(peace be upon him) is never shown - where a hadith describes his action, the scene shows the object instead.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from scenes import vgrad, to_img, Motes
from scenes_batch2 import Stage, walk_pose, ease, lerp
from scenes_explainer import POSES, draw_stick, _pt, L_TORSO, L_UA, L_FA
from scenes_light import LightStage, _mix, _POSE_DUA, _POSE_OLD, draw_flame

_INF = 1e8


def _T(scene, names, first=3.0):
    T = {k: scene.bt(k) for k in names}
    if T[names[0]] > _INF:
        T[names[0]] = first
    return T


def bubble(d, dg, x, y, rw, rh, a, fill=(255, 255, 255), outline=(200, 190, 170), tail=-1, glow=50):
    """A rounded speech bubble centred at (x, y); tail points down-left (-1) or down-right (+1)."""
    if a <= 0:
        return
    al = int(240 * a)
    d.rounded_rectangle([x - rw, y - rh, x + rw, y + rh], radius=int(rh * 0.9), fill=fill + (al,), outline=outline + (int(255 * a),), width=3)
    tx = x + tail * rw * 0.45
    d.polygon([(tx - 14, y + rh - 4), (tx + tail * 30, y + rh + 34), (tx + 18, y + rh - 4)], fill=fill + (al,))
    if glow:
        dg.ellipse([x - rw * 1.5, y - rh * 2, x + rw * 1.5, y + rh * 2], fill=int(glow * a))


def heart_pts(x, y, k):
    return [(x + 16 * math.sin(q) ** 3 * k / 16, y - (13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q)) * k / 16)
            for q in np.linspace(0, math.tau, 48)]


def head_xy(x, g, pose, U):
    hx, hy = x + pose["hip"][0] * U, g - pose["hip"][1] * U
    nx, ny = _pt(hx, hy, pose["torso"], L_TORSO * U)
    return _pt(nx, ny, pose["torso"] + pose.get("head", 0), 26 * U)


_POSE_MOUTH = {"hip": (0, 146), "torso": 90, "head": -4, "ua": (300, 262), "fa": (110, 268), "th": (266, 274), "sh": (270, 270)}
_POSE_PROUD = {"hip": (0, 146), "torso": 96, "head": 22, "ua": (40, 150), "fa": (80, 100), "th": (262, 278), "sh": (266, 274)}
_POSE_HIPS = {"hip": (0, 146), "torso": 97, "head": 24, "ua": (235, 305), "fa": (330, 210), "th": (260, 280), "sh": (264, 276)}
_POSE_FALL = {"hip": (0, 146), "torso": 120, "head": 20, "ua": (60, 150), "fa": (80, 130), "th": (240, 300), "sh": (250, 290)}
_POSE_AWAY = {"hip": (0, 146), "torso": 96, "head": 24, "ua": (200, 262), "fa": (190, 268), "th": (266, 274), "sh": (270, 270)}


# ============================================================ 1. a word that drops you (Bukhari 6477 / Muslim 2988, Qaf 50:18)
class WordChasm(Stage):
    """Dusk cliff over a canyon that stretches from a sunrise glow (east) to a sunset glow (west). The man's speech
    bubble turns red and heavy and falls; the camera follows it down while the canyon walls rush past. A flashback of
    three careless words; then a glowing record page writes each word as a line; finally a hand over the mouth.
    Beats: hook, said, falls, flash, record, cta."""
    text_y = 0.24
    text_zone = (0.165, 0.42)
    ambience = "night_room"

    def build(self):
        w, h, u, rng = self.w, self.h, self.u, self.rng
        self.base = vgrad(w, h, [(0, (26, 22, 44)), (0.45, (58, 40, 66)), (0.62, (120, 70, 70)), (1, (20, 16, 26))])
        self.gy = h * 0.70
        self.edge = w * 0.40
        self.streak = [(rng.uniform(0.42, 1.0), rng.uniform(0, 1), rng.uniform(0.6, 1.4)) for _ in range(40)]
        self.stars = [(rng.uniform(0, w), rng.uniform(0, h * 0.4), rng.uniform(0.5, 1.6)) for _ in range(60)]
        self.f_lab = self.font("Lora.ttf", 34); self.f_b = self.font("Lora.ttf", 40)

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "said", "falls", "flash", "record", "cta"))
        im = to_img(self.base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        # camera depth while the word falls (0 at the surface .. 1 deep in the canyon)
        dep = ease((t - T["falls"] - 0.3) / 3.2) if t > T["falls"] else 0.0
        back = ease((t - T["flash"]) / 0.8) if t > T["flash"] else 0.0
        dep = dep * (1 - back)
        sh = dep * h * 0.9
        for sx, sy, br in self.stars:
            y = sy - sh * 0.2
            if y > -5:
                d.ellipse([sx - br, y - br, sx + br, y + br], fill=(255, 250, 230, int(120 * br / 1.6)))
        gy = self.gy - sh
        # horizon glows: east (left, sunrise gold) and west (right, sunset violet)
        hy = gy - 40 * u
        dg.ellipse([-w * 0.25, hy - 90 * u, w * 0.18, hy + 90 * u], fill=int(55 * (1 - dep)))
        dg.ellipse([w * 0.82, hy - 90 * u, w * 1.25, hy + 90 * u], fill=int(45 * (1 - dep)))
        d.rectangle([0, hy - 6 * u, w * 0.25, hy + 6 * u], fill=(255, 200, 140, int(90 * (1 - dep))))
        d.rectangle([w * 0.75, hy - 6 * u, w, hy + 6 * u], fill=(210, 170, 240, int(90 * (1 - dep))))
        if T["falls"] < t < T["flash"] and dep < 0.95:
            la = ease((t - T["falls"] - 0.2) / 0.5) * (1 - dep)
            d.text((w * 0.08, hy - 60 * u), "EAST", font=self.f_lab, fill=(255, 214, 150, int(230 * la)), anchor="lm")
            d.text((w * 0.92, hy - 60 * u), "WEST", font=self.f_lab, fill=(220, 190, 255, int(230 * la)), anchor="rm")
            d.line([(w * 0.22, hy - 60 * u), (w * 0.78, hy - 60 * u)], fill=(255, 240, 220, int(140 * la)), width=max(2, int(3 * u)))
            for k in (-1, 1):
                ax = w * 0.5 + k * w * 0.28
                d.polygon([(ax, hy - 60 * u), (ax - k * 20 * u, hy - 70 * u), (ax - k * 20 * u, hy - 50 * u)], fill=(255, 240, 220, int(160 * la)))
        # the cliff (left) and the far canyon rim (right)
        d.polygon([(0, gy), (self.edge, gy), (self.edge - 30 * u, gy + 140 * u), (self.edge - 70 * u, h + sh), (0, h + sh)], fill=(36, 28, 40, 255))
        d.polygon([(w, gy + 30 * u), (w * 0.88, gy + 30 * u), (w * 0.86, gy + 200 * u), (w * 0.84, h + sh), (w, h + sh)], fill=(30, 24, 36, 255))
        # canyon walls rushing past while falling + red glow from below
        if dep > 0:
            for xs, ys, sp in self.streak:
                yy = ((ys - t * 0.9 * sp) % 1) * h
                d.line([(w * xs * 0.9, yy), (w * xs * 0.9, yy + 90 * u * sp)], fill=(160, 110, 120, int(70 * dep)), width=max(1, int(3 * u)))
            for k in range(12):                                   # a deep red glow rising from below
                yk = h - k * h * 0.035 * dep
                d.rectangle([0, yk - h * 0.035 * dep, w, yk], fill=(190, 50, 30, int(150 * dep * (1 - k / 12) ** 1.5)))
            dg.ellipse([w * 0.1, h - 260 * u * dep, w * 0.9, h + 200 * u], fill=int(120 * dep))
        # the man on the cliff
        mx = self.edge - 120 * u
        pose = POSES["stand"]
        if t > T["cta"]:
            pose = _mix(POSES["stand"], _POSE_MOUTH, ease((t - T["cta"]) / 0.7))
        if gy < h + 50 * u:
            self.fig(im, mx, gy, pose, 1.45, col=(236, 220, 210)); d = ImageDraw.Draw(im, "RGBA")
        hx, hy0 = head_xy(mx, gy, pose, 1.45 * u)
        # the word: a bubble that turns red and falls
        if t < T["flash"] + 0.4:
            a = ease((t - T["hook"] - 0.3) / 0.4)
            heat = ease((t - T["said"] - 0.4) / 1.2) if t > T["said"] else 0.0
            col = (int(lerp(255, 196, heat)), int(lerp(255, 36, heat)), int(lerp(255, 40, heat)))
            bx, by = hx + 150 * u, hy0 - 90 * u
            if t > T["falls"]:
                q = ease((t - T["falls"]) / 0.9)
                bx = lerp(bx, w * 0.62, q)
                by = lerp(by, h * 0.58, q)                      # stays mid-screen while the world rises
                by += 10 * u * math.sin(t * 9)
            bubble(d, dg, bx, by, 110 * u, 62 * u, a * (1 - back), fill=col, outline=(110, 20, 24) if heat > 0.5 else (200, 190, 170), tail=-1, glow=30 + 60 * heat)
            for k in range(3):
                d.ellipse([bx - 50 * u + k * 50 * u - 9 * u, by - 9 * u, bx - 50 * u + k * 50 * u + 9 * u, by + 9 * u], fill=(255, 236, 230, int(230 * a * (1 - back))) if t > T["said"] + 1.0 else (60, 30, 40, int(220 * a * (1 - back))))
            if t > T["falls"]:                                   # trail
                for k in range(6):
                    d.ellipse([bx - 6 * u, by - 70 * u - k * 40 * u, bx + 6 * u, by - 58 * u - k * 40 * u], fill=(255, 140, 90, int(120 * dep * (1 - k / 6))))
        # flashback: three careless words from three people on the cliff top
        if T["flash"] < t < T["record"] + 0.6:
            fa = ease((t - T["flash"] - 0.3) / 0.5) * (1 - ease((t - T["record"]) / 0.6))
            labels = (("haha!", 0.15, 0.2), ("I swear…", 0.50, 1.9), ("!!", 0.85, 3.3))
            for txt, fx, at in labels:
                x = w * fx
                k = ease((t - T["flash"] - at) / 0.35) * fa
                self.fig(im, x, h * 0.86, POSES["stand"], 1.0, col=(220, 200, 200), alpha=fa); d = ImageDraw.Draw(im, "RGBA")
                if k > 0:
                    bubble(d, dg, x + 40 * u, h * 0.86 - 330 * u, 105 * u, 50 * u, k, fill=(255, 236, 230), tail=-1, glow=40)
                    d.text((x + 40 * u, h * 0.86 - 330 * u), txt, font=self.f_b, fill=(150, 40, 50, int(255 * k)), anchor="mm")
        # the record: a glowing page writes a line per word
        if t > T["record"] - 0.2 and t < T["cta"] + 0.8:
            ra = ease((t - T["record"] + 0.2) / 0.6) * (1 - ease((t - T["cta"]) / 0.8))
            px0, py0, pw, ph = w * 0.22, h * 0.48, w * 0.56, h * 0.34
            d.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=int(16 * u), fill=(250, 240, 214, int(240 * ra)))
            dg.rectangle([px0 - 30 * u, py0 - 30 * u, px0 + pw + 30 * u, py0 + ph + 30 * u], fill=int(110 * ra))
            nl = int(9 * ease((t - T["record"] - 0.3) / 3.5))
            for k in range(nl):
                ly = py0 + 50 * u + k * 62 * u
                L = pw * (0.55 + 0.35 * ((k * 37) % 10) / 10)
                d.line([(px0 + 40 * u, ly), (px0 + 40 * u + L - 80 * u, ly)], fill=(120, 90, 60, int(220 * ra)), width=max(2, int(5 * u)))
            if nl < 9:                                           # the quill tip
                qx, qy = px0 + 40 * u + (pw - 120 * u) * ((t * 0.9) % 1), py0 + 50 * u + nl * 62 * u
                d.line([(qx, qy), (qx + 70 * u, qy - 120 * u)], fill=(200, 170, 120, int(255 * ra)), width=max(2, int(6 * u)))
                dg.ellipse([qx - 20 * u, qy - 20 * u, qx + 20 * u, qy + 20 * u], fill=int(160 * ra))
        if t > T["cta"]:                                         # a closed, quiet bubble with a lock
            k = ease((t - T["cta"] - 0.5) / 0.6)
            bx, by = hx + 150 * u, hy0 - 90 * u
            bubble(d, dg, bx, by, 90 * u, 56 * u, k, fill=(240, 236, 226), tail=-1, glow=40)
            d.rounded_rectangle([bx - 22 * u, by - 6 * u, bx + 22 * u, by + 26 * u], radius=int(5 * u), fill=(170, 140, 80, int(255 * k)))
            d.arc([bx - 16 * u, by - 30 * u, bx + 16 * u, by + 6 * u], 180, 360, fill=(170, 140, 80, int(255 * k)), width=max(3, int(6 * u)))
        return self.finish(im, glow, col=(255, 190, 150), blur=24, t=t)


# ============================================================ 2. the first three judged (Muslim 1905)
class ThreeJudged(Stage):
    """A dark theatre. Three spotlights snap on: a fighter (shield), a scholar (book), a rich man (coins). The audience
    claps and cheers (flash). Then, one by one, each spotlight turns red and the figure drops through a trapdoor. The
    empty stage glows red; finally one small figure prays alone in a soft corner light (sincerity).
    Beats: hook, said, flash, brave, scholar, generous, dragged, cta."""
    text_y = 0.24
    text_zone = (0.165, 0.42)
    ambience = "night_room"

    def build(self):
        w, h, u, rng = self.w, self.h, self.u, self.rng
        self.base = vgrad(w, h, [(0, (14, 10, 18)), (0.6, (30, 20, 26)), (1, (12, 8, 10))])
        self.gy = h * 0.78
        self.xs = (w * 0.20, w * 0.50, w * 0.80)
        self.aud = [(rng.uniform(-0.05, 1.05) * w, rng.uniform(0, 1), rng.uniform(0.85, 1.15)) for _ in range(16)]
        self.conf = [(rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0.6, 1.4), rng.integers(0, 3)) for _ in range(50)]

    def icon(self, d, k, x, y, a, u):
        if a <= 0:
            return
        c = (240, 210, 150, int(255 * a))
        if k == 0:                                               # shield
            d.polygon([(x - 40 * u, y - 46 * u), (x + 40 * u, y - 46 * u), (x + 36 * u, y + 10 * u), (x, y + 50 * u), (x - 36 * u, y + 10 * u)], fill=c)
        elif k == 1:                                             # open book
            d.polygon([(x - 56 * u, y - 30 * u), (x, y - 20 * u), (x, y + 34 * u), (x - 56 * u, y + 24 * u)], fill=c)
            d.polygon([(x + 56 * u, y - 30 * u), (x, y - 20 * u), (x, y + 34 * u), (x + 56 * u, y + 24 * u)], fill=c)
        else:                                                    # coins
            for j in range(3):
                d.ellipse([x - 40 * u + j * 26 * u, y - 18 * u - j * 12 * u, x + 4 * u + j * 26 * u, y + 18 * u - j * 12 * u], fill=c, outline=(180, 140, 70, int(255 * a)), width=2)

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "said", "flash", "brave", "scholar", "generous", "dragged", "cta"))
        im = to_img(self.base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        gy = self.gy
        d.rectangle([0, gy, w, h], fill=(60, 40, 30, 255))                       # stage floor
        for k in range(8):
            d.line([(0, gy + k * 30 * u), (w, gy + k * 30 * u)], fill=(80, 56, 40, 255), width=1)
        d.rectangle([0, 0, w * 0.06, gy], fill=(90, 20, 30, 255)); d.rectangle([w * 0.94, 0, w, gy], fill=(90, 20, 30, 255))   # curtains
        drop_t = (T["brave"] + 1.6, T["scholar"] + 1.6, T["generous"] + 1.6)
        for k, x in enumerate(self.xs):
            on = ease((t - T["hook"] - 0.2 - k * 0.45) / 0.15)
            red = ease((t - drop_t[k] + 1.0) / 0.5) if t > drop_t[k] - 1.0 else 0.0
            off = ease((t - drop_t[k] - 0.3) / 0.6) if t > drop_t[k] else 0.0
            focus = 1.0
            if T["said"] < t < T["flash"]:
                focus = 1.0 if k == 0 else 0.35
            lamp = on * (1 - off) * focus
            col = (int(lerp(255, 255, red)), int(lerp(240, 80, red)), int(lerp(200, 60, red)))
            if lamp > 0:
                d.polygon([(x - 40 * u, 0), (x + 40 * u, 0), (x + 200 * u, gy), (x - 200 * u, gy)], fill=col + (int(46 * lamp),))
                d.ellipse([x - 210 * u, gy - 30 * u, x + 210 * u, gy + 30 * u], fill=col + (int(90 * lamp),))
                dg.ellipse([x - 200 * u, gy - 420 * u, x + 200 * u, gy + 20 * u], fill=int(90 * lamp))
            # trapdoor: opens at the drop
            if t > drop_t[k] - 0.1:
                op = ease((t - drop_t[k]) / 0.3)
                d.rectangle([x - 90 * u, gy, x + 90 * u, gy + 30 * u * op + 2], fill=(10, 6, 6, 255))
                if t > T["dragged"]:
                    rk = ease((t - T["dragged"]) / 0.8) * (1 - 0.7 * ease((t - T["cta"]) / 1.0))
                    dg.rectangle([x - 90 * u, gy - 10 * u, x + 90 * u, gy + 40 * u], fill=int(180 * rk))
                    d.rectangle([x - 90 * u, gy, x + 90 * u, gy + 30 * u], fill=(200, 50, 30, int(200 * rk)))
            # the figure
            fall = ease((t - drop_t[k]) / 0.6) if t > drop_t[k] else 0.0
            if on > 0 and fall < 1:
                pose = POSES["stand"]
                if T["flash"] < t < drop_t[k] - 1.0:
                    pose = _mix(POSES["stand"], _POSE_PROUD, ease((t - T["flash"] - 0.3 - k * 0.5) / 0.5))
                if fall > 0:
                    pose = _POSE_FALL
                layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                draw_stick(ImageDraw.Draw(layer), x, gy + fall * 520 * u, pose, s=1.6 * u, col=(250, 232, 196, int(255 * on)))
                if fall > 0:
                    ImageDraw.Draw(layer).rectangle([0, gy + 1, w, h], fill=(0, 0, 0, 0))
                im.paste(layer, (0, 0), layer); d = ImageDraw.Draw(im, "RGBA")
                hx, hy = head_xy(x, gy, pose, 1.6 * u)
                self.icon(d, k, x, hy - 130 * u, on * (1 - fall), u * 1.3)
        # the audience in the foreground, clapping during the flash
        clap = 0.0
        if T["flash"] < t < T["brave"] + 0.5:
            clap = ease((t - T["flash"]) / 0.4) * (1 - ease((t - T["brave"]) / 0.5))
        for ax, ar, sc in self.aud:
            ay = h * 0.95 + ar * 40 * u
            r = 46 * u * sc
            d.ellipse([ax - r, ay - r * 2.2, ax + r, ay - r * 0.2], fill=(18, 12, 16, 255))
            d.rounded_rectangle([ax - r * 1.5, ay - r * 0.4, ax + r * 1.5, ay + r * 2], radius=int(r), fill=(18, 12, 16, 255))
            if clap > 0:
                hp = abs(math.sin(t * 14 + ar * 9)) * 18 * u
                for s_ in (-1, 1):
                    d.ellipse([ax + s_ * hp - 14 * u, ay - r * 2.6 - 14 * u, ax + s_ * hp + 14 * u, ay - r * 2.6 + 14 * u], fill=(30, 22, 26, int(255 * clap)))
        if clap > 0:                                                  # confetti sparkle
            for cx, cy, sp, ci in self.conf:
                y = ((cy + (t - T["flash"]) * 0.25 * sp) % 1) * gy
                c = ((255, 214, 120), (255, 160, 170), (180, 220, 255))[ci]
                d.rectangle([cx * w - 5 * u, y - 3 * u, cx * w + 5 * u, y + 3 * u], fill=c + (int(220 * clap),))
        if t > T["cta"]:                                              # sincerity: one figure praying alone in a quiet light
            k = ease((t - T["cta"] - 0.2) / 1.0)
            x = w * 0.35
            d.polygon([(x - 30 * u, 0), (x + 30 * u, 0), (x + 150 * u, gy), (x - 150 * u, gy)], fill=(255, 236, 190, int(40 * k)))
            dg.ellipse([x - 200 * u, gy - 360 * u, x + 200 * u, gy + 20 * u], fill=int(120 * k))
            self.fig(im, x, gy, _POSE_DUA, 1.2, col=(255, 240, 210), alpha=k); d = ImageDraw.Draw(im, "RGBA")
        return self.finish(im, glow, col=(255, 214, 160), blur=24, t=t)


# ============================================================ 3. an atom of arrogance (Muslim 91)
class AtomPride(LightStage):
    """Light, clean lab look. A heart with a tiny dark speck; a lens zooms in until the speck is a dark atom with
    orbits. A man walks toward a golden gate that closes. Then he wears fine clothes (beauty is fine: soft gold,
    flowers). Flashback: he stands on a step, chin up, small figures below. Then 'rejecting the truth': a light
    is pushed away. At the end the speck breaks into sparkles and the heart glows.
    Beats: hook, said, asked, beauty, flash, define, cta."""
    text_y = 0.24
    text_zone = (0.165, 0.42)
    ambience = "meadow"

    def build(self):
        w, h, u, rng = self.w, self.h, self.u, self.rng
        self.base = vgrad(w, h, [(0, (236, 242, 248)), (0.5, (248, 246, 240)), (1, (236, 226, 210))])
        self.gy = h * 0.86
        self.f_lab = self.font("Lora.ttf", 36)
        self.motes = Motes(rng, 20, (0, h * 0.42, w, h), color=(255, 250, 236), r=(1.0 * u, 2.2 * u), rise=4)
        self.fl = [(rng.uniform(0.05, 0.95), rng.uniform(0, 1)) for _ in range(14)]

    def atom(self, d, dg, x, y, r, t, a, col=(40, 34, 44)):
        if a <= 0:
            return
        for k in range(3):
            ang = k * math.pi / 3 + t * 0.4
            pts = []
            for j in range(41):
                q = j / 40 * math.tau
                ex, ey = r * math.cos(q), r * 0.36 * math.sin(q)
                pts.append((x + ex * math.cos(ang) - ey * math.sin(ang), y + ex * math.sin(ang) + ey * math.cos(ang)))
            d.line(pts, fill=col + (int(200 * a),), width=max(2, int(r / 40)))
            q = t * 2.2 + k * 2.1
            ex, ey = r * math.cos(q), r * 0.36 * math.sin(q)
            px, py = x + ex * math.cos(ang) - ey * math.sin(ang), y + ex * math.sin(ang) + ey * math.cos(ang)
            d.ellipse([px - r * 0.06, py - r * 0.06, px + r * 0.06, py + r * 0.06], fill=(200, 60, 60, int(255 * a)))
        d.ellipse([x - r * 0.16, y - r * 0.16, x + r * 0.16, y + r * 0.16], fill=col + (int(255 * a),))

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "said", "asked", "beauty", "flash", "define", "cta"))
        im = to_img(self.base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        gy = self.gy
        cx, cy = w * 0.5, h * 0.63
        # ---- hook: heart + lens zoom to the atom
        if t < T["said"] + 0.6:
            a = 1 - ease((t - T["said"]) / 0.6) if t > T["said"] else 1.0
            z = ease((t - T["hook"] - 0.8) / 1.8) if t > T["hook"] else 0.0
            hk = lerp(200 * u, 430 * u, z)
            d.polygon(heart_pts(cx, cy, hk), fill=(226, 104, 116, int(255 * a * (1 - 0.7 * z))))
            sx, sy = cx + 30 * u * (1 - z), cy - 10 * u * (1 - z)
            sr = lerp(6 * u, 0, z)
            d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(30, 24, 30, int(255 * a)))
            # lens ring
            lr = lerp(90 * u, 300 * u, z)
            d.ellipse([sx - lr, sy - lr, sx + lr, sy + lr], outline=(90, 110, 140, int(220 * a)), width=max(3, int(10 * u)))
            d.line([(sx + lr * 0.7, sy + lr * 0.7), (sx + lr * 1.2, sy + lr * 1.2)], fill=(90, 110, 140, int(220 * a * (1 - z))), width=max(4, int(18 * u)))
            self.atom(d, dg, sx, sy, lr * 0.75, t, a * z)
        # ---- said: the gate of Paradise closes on the man carrying the atom
        if T["said"] - 0.2 < t < T["asked"] + 0.6:
            a = ease((t - T["said"] + 0.2) / 0.6) * (1 - ease((t - T["asked"]) / 0.6))
            gx, gtop = w * 0.70, gy - 560 * u
            dg.ellipse([gx - 300 * u, gtop - 120 * u, gx + 300 * u, gy], fill=int(150 * a))
            d.rectangle([gx - 190 * u, gtop, gx + 190 * u, gy], fill=(246, 222, 160, int(230 * a)))
            close = ease((t - T["said"] - 2.2) / 1.0)
            dw = lerp(40, 190, close) * u
            for s_ in (-1, 1):
                x0_, x1_ = sorted((gx + s_ * 190 * u - s_ * dw, gx + s_ * 190 * u))
                d.rectangle([x0_, gtop + 30 * u, x1_, gy], fill=(196, 150, 70, int(255 * a)))
            d.chord([gx - 190 * u, gtop - 110 * u, gx + 190 * u, gtop + 110 * u], 180, 360, fill=(246, 222, 160, int(230 * a)))
            q = ease((t - T["said"]) / 2.2)
            mx = lerp(w * 0.12, w * 0.40, q)
            self.fig(im, mx, gy, walk_pose((t - T["said"]) * 6, 1 - q) if q < 1 else POSES["stand"], 1.6, alpha=a); d = ImageDraw.Draw(im, "RGBA")
            hx, hy = head_xy(mx, gy, POSES["stand"], 1.6 * u)
            ax, ay = mx + 4 * u, hy + 140 * u
            self.atom(d, dg, ax, ay, 26 * u, t, a)
        # ---- asked / beauty: fine clothes and shoes (objects, no person), flowers, soft gold
        if T["asked"] - 0.2 < t < T["flash"] + 0.6:
            a = ease((t - T["asked"] + 0.2) / 0.6) * (1 - ease((t - T["flash"]) / 0.6))
            mx = w * 0.5
            if t > T["beauty"]:
                k = ease((t - T["beauty"]) / 1.0) * a
                dg.ellipse([mx - 380 * u, gy - 700 * u, mx + 380 * u, gy + 60 * u], fill=int(110 * k))
                for fx, fp in self.fl:
                    bl = ease((t - T["beauty"] - fp * 1.2) / 0.5) * a
                    x = w * fx; y = gy - 6 * u
                    for j in range(5):
                        an = j * math.tau / 5 + fp * 6
                        d.ellipse([x + 16 * u * math.cos(an) - 11 * u * bl, y - 30 * u + 16 * u * math.sin(an) - 11 * u * bl,
                                   x + 16 * u * math.cos(an) + 11 * u * bl, y - 30 * u + 16 * u * math.sin(an) + 11 * u * bl], fill=(250, 190, 200, int(230 * bl)))
                    d.ellipse([x - 7 * u, y - 37 * u, x + 7 * u, y - 23 * u], fill=(246, 200, 90, int(255 * bl)))
            # objects only (the asker was a Companion, so no figure): a fine shirt on a hanger and polished shoes on a stand
            U = 1.6 * u
            sy0 = gy - 560 * u
            d.line([(mx, sy0 - 60 * U), (mx, sy0 - 30 * U)], fill=(120, 110, 100, int(255 * a)), width=max(2, int(4 * u)))
            d.arc([mx - 14 * U, sy0 - 74 * U, mx + 14 * U, sy0 - 46 * U], 180, 360, fill=(120, 110, 100, int(255 * a)), width=max(2, int(4 * u)))
            d.line([(mx - 70 * U, sy0), (mx, sy0 - 30 * U), (mx + 70 * U, sy0)], fill=(120, 110, 100, int(255 * a)), width=max(3, int(5 * u)))
            shirt = [(mx - 70 * U, sy0), (mx - 24 * U, sy0 - 10 * U), (mx, sy0 + 10 * U), (mx + 24 * U, sy0 - 10 * U), (mx + 70 * U, sy0),
                     (mx + 100 * U, sy0 + 60 * U), (mx + 70 * U, sy0 + 76 * U), (mx + 56 * U, sy0 + 50 * U), (mx + 56 * U, sy0 + 200 * U),
                     (mx - 56 * U, sy0 + 200 * U), (mx - 56 * U, sy0 + 50 * U), (mx - 70 * U, sy0 + 76 * U), (mx - 100 * U, sy0 + 60 * U)]
            d.polygon(shirt, fill=(90, 130, 170, int(255 * a)))
            for j in range(4):
                by = sy0 + 40 * U + j * 40 * U
                d.ellipse([mx - 4 * U, by - 4 * U, mx + 4 * U, by + 4 * U], fill=(236, 232, 220, int(255 * a)))
            d.rectangle([mx - 120 * u, gy - 110 * u, mx + 120 * u, gy], fill=(200, 190, 176, int(255 * a)))
            for s_ in (-1, 1):                                    # shiny shoes on the stand
                ex = mx + s_ * 46 * u
                ex = mx + s_ * 70 * u
                shoe = [(ex - 60 * u, gy - 124 * u), (ex - 60 * u, gy - 176 * u), (ex - 24 * u, gy - 176 * u), (ex - 10 * u, gy - 156 * u),
                        (ex + 40 * u, gy - 150 * u), (ex + 62 * u, gy - 136 * u), (ex + 62 * u, gy - 124 * u)]
                d.polygon(shoe, fill=(70, 50, 40, int(255 * a)))
                d.rectangle([ex - 62 * u, gy - 124 * u, ex + 64 * u, gy - 110 * u], fill=(44, 32, 26, int(255 * a)))
                d.line([(ex - 50 * u, gy - 168 * u), (ex - 30 * u, gy - 168 * u)], fill=(140, 110, 90, int(255 * a)), width=max(2, int(3 * u)))
                sp = abs(math.sin(t * 3 + s_)) * a
                d.line([(ex + 20 * u, gy - 190 * u), (ex + 20 * u, gy - 160 * u)], fill=(255, 236, 160, int(255 * sp)), width=max(2, int(3 * u)))
                d.line([(ex + 5 * u, gy - 175 * u), (ex + 35 * u, gy - 175 * u)], fill=(255, 236, 160, int(255 * sp)), width=max(2, int(3 * u)))
        # ---- flash / define: on a step, chin up, small people below; the light of truth pushed away
        if t > T["flash"] - 0.2 and t < T["cta"] + 0.8:
            a = ease((t - T["flash"] + 0.2) / 0.6) * (1 - ease((t - T["cta"] + 0.2) / 0.8))
            sx = w * 0.42
            d.rectangle([sx - 140 * u, gy - 160 * u, sx + 140 * u, gy], fill=(200, 190, 176, int(255 * a)))
            self.fig(im, sx, gy - 160 * u, _POSE_HIPS if t < T["define"] else _POSE_AWAY, 1.7, alpha=a)
            for j, px in enumerate((0.70, 0.80, 0.90, 0.10)):
                self.fig(im, w * px, gy, POSES["stand"], 0.95, col=(120, 110, 120), alpha=a * 0.9)
            d = ImageDraw.Draw(im, "RGBA")
            if t > T["define"]:                                   # the light of truth, pushed away
                k = ease((t - T["define"]) / 0.6) * a
                lx = lerp(sx - 220 * u, w * 0.06, ease((t - T["define"] - 0.8) / 1.4))
                ly = gy - 520 * u
                lx = max(lx, w * 0.14)
                dg.ellipse([lx - 160 * u, ly - 160 * u, lx + 160 * u, ly + 160 * u], fill=int(220 * k))
                d.ellipse([lx - 70 * u, ly - 70 * u, lx + 70 * u, ly + 70 * u], fill=(255, 226, 140, int(255 * k)))
                d.text((lx, ly + 100 * u), "the truth", font=self.f_lab, fill=(150, 110, 40, int(255 * k)), anchor="ma")
            hx, hy = head_xy(sx, gy - 160 * u, _POSE_HIPS, 1.7 * u)
            self.atom(d, dg, sx + 4 * u, hy + 140 * u, 30 * u, t, a)
        # ---- cta: the speck breaks into sparkles and the heart glows
        if t > T["cta"]:
            k = ease((t - T["cta"]) / 0.8)
            d.polygon(heart_pts(cx, cy, 230 * u), fill=(232, 120, 130, int(255 * k)))
            dg.ellipse([cx - 330 * u, cy - 330 * u, cx + 330 * u, cy + 300 * u], fill=int(130 * k))
            br = ease((t - T["cta"] - 0.6) / 0.8)
            for j in range(12):
                an = j * math.tau / 12
                r = 30 * u + 220 * u * br
                d.ellipse([cx + r * math.cos(an) - 7 * u, cy - 40 * u + r * math.sin(an) - 7 * u, cx + r * math.cos(an) + 7 * u, cy - 40 * u + r * math.sin(an) + 7 * u],
                          fill=(255, 230, 150, int(255 * (1 - br) * k)))
            if br < 0.4:
                d.ellipse([cx - 10 * u, cy - 50 * u, cx + 10 * u, cy - 30 * u], fill=(30, 24, 30, int(255 * (1 - br / 0.4))))
        return self.finish(im, glow, col=(255, 226, 170), blur=24, dust=self.motes, t=t)


# ============================================================ 4. the wet grain (Muslim 102)
class WetGrain(LightStage):
    """A warm market stall with a golden heap of grain. The heap is cut open in cross-section to reveal a dark, wet
    layer hidden under the dry top; a rain cloud explains it; then the wet layer slides to the top (honest); a red
    cross marks cheating; then three modern 'hidden defect' icons. The Prophet is never shown.
    Beats: market, hook, hand, asked, should, cheats, modern."""
    text_y = 0.24
    text_zone = (0.165, 0.42)
    ambience = "meadow"

    def build(self):
        w, h, u, rng = self.w, self.h, self.u, self.rng
        self.base = vgrad(w, h, [(0, (232, 238, 244)), (0.5, (250, 240, 222)), (1, (232, 206, 170))])
        self.gy = h * 0.86
        self.grains = [(rng.uniform(-1, 1), rng.uniform(0, 1)) for _ in range(260)]
        self.drops = [(rng.uniform(-1, 1), rng.uniform(0, 1)) for _ in range(40)]
        self.f_lab = self.font("Lora.ttf", 34)

    def heap(self, d, x, base, hw, hh, wet_frac, wet_top, cut, t, u, a=1.0):
        """Cone heap. wet_frac: share of height that is wet; wet_top: wet layer sits on top (honest) if True.
        cut 0..1 opens a cross-section (front half slides down-left)."""
        dry, wet = (232, 190, 100), (122, 92, 60)
        # full cone silhouette (outer view = dry if wet hidden, else wet top visible)
        def cone(col, y0, y1):
            k0, k1 = (y0 - (base - hh)) / hh, (y1 - (base - hh)) / hh
            d.polygon([(x - hw * k0, y0), (x + hw * k0, y0), (x + hw * k1, y1), (x - hw * k1, y1)], fill=col + (int(255 * a),))
        wy = base - hh * wet_frac                                   # boundary height
        if cut <= 0:
            if wet_top:
                cone(wet, base - hh, wy + hh * 0); cone(dry, base - hh * (1 - wet_frac) if False else wy, base)
            else:
                cone(dry, base - hh, base)
        else:
            # cross-section: show layers inside
            top_col, bot_col = (wet, dry) if wet_top else (dry, wet)
            split = base - hh * (1 - wet_frac) if wet_top else base - hh * wet_frac
            cone(top_col, base - hh, split); cone(bot_col, split, base)
            if not wet_top:
                for gx, gp in self.drops[:int(30 * cut)]:            # water droplets in the wet layer
                    yy = lerp(split, base, gp); xx = x + gx * hw * (yy - (base - hh)) / hh * 0.8
                    d.ellipse([xx - 4 * u, yy - 6 * u, xx + 4 * u, yy + 6 * u], fill=(150, 200, 230, int(230 * cut * a)))
        for gx, gp in self.grains[:120]:                            # grain texture on top
            yy = lerp(base - hh * 0.95, base, gp); xx = x + gx * hw * (yy - (base - hh)) / hh * 0.9
            d.ellipse([xx - 3 * u, yy - 2 * u, xx + 3 * u, yy + 2 * u], fill=(255, 226, 150, int(150 * a)))

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("market", "hook", "hand", "asked", "should", "cheats", "modern"))
        im = to_img(self.base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        gy = self.gy
        # background stalls + awning
        for k in range(4):
            x0 = -60 * u + k * 300 * u
            d.rectangle([x0, gy - 560 * u, x0 + 260 * u, gy - 200 * u], fill=(236, 220, 196, 255))
            for j in range(5):
                d.rectangle([x0 + j * 52 * u, gy - 600 * u, x0 + j * 52 * u + 26 * u, gy - 540 * u], fill=((214, 96, 80) if (j + k) % 2 else (246, 236, 220)) + (255,))
        d.rectangle([0, gy, w, h], fill=(214, 186, 146, 255))
        # the stall table
        tx, ty = w * 0.56, gy - 190 * u
        d.rectangle([tx - 380 * u, ty, tx + 380 * u, ty + 34 * u], fill=(150, 104, 66, 255))
        for s_ in (-1, 1):
            d.rectangle([tx + s_ * 340 * u - 14 * u, ty + 34 * u, tx + s_ * 340 * u + 14 * u, gy], fill=(130, 90, 58, 255))
        cut = ease((t - T["hand"] - 0.3) / 1.0) if t > T["hand"] else 0.0
        swap = (ease((t - T["should"] - 0.3) / 1.4) if t > T["should"] else 0.0) * (1 - (ease((t - T["cheats"]) / 0.6) if t > T["cheats"] else 0.0))
        hx, hb = tx - 40 * u, ty
        if swap < 1:
            self.heap(d, hx, hb, 300 * u, 360 * u, 0.55, False, cut, t, u, a=1 - swap * 0.999)
        if swap > 0:
            self.heap(d, hx, hb, 300 * u, 360 * u, 0.45, True, 1.0, t, u, a=swap)
        if t < T["hand"] + 0.5:
            sp = abs(math.sin(t * 3))                              # 'looks perfect' sparkle on top
            for j, (ox, oy) in enumerate(((-60, -300), (40, -260), (-10, -330))):
                k = abs(math.sin(t * 3 + j)) * (1 - cut)
                d.line([(hx + ox * u, hb + oy * u - 16 * u), (hx + ox * u, hb + oy * u + 16 * u)], fill=(255, 250, 220, int(255 * k)), width=max(2, int(4 * u)))
                d.line([(hx + ox * u - 16 * u, hb + oy * u), (hx + ox * u + 16 * u, hb + oy * u)], fill=(255, 250, 220, int(255 * k)), width=max(2, int(4 * u)))
        if cut > 0 and swap < 0.5 and t < T["cheats"]:              # labels for the cross-section
            k = cut * (1 - swap * 2)
            d.text((hx - 250 * u, hb - 330 * u), "dry on top", font=self.f_lab, fill=(150, 110, 40, int(255 * k)), anchor="rm")
            d.text((hx - 300 * u, hb - 60 * u), "wet inside", font=self.f_lab, fill=(80, 60, 50, int(255 * k)), anchor="rm")
            d.line([(hx - 240 * u, hb - 330 * u), (hx - 90 * u, hb - 300 * u)], fill=(150, 110, 40, int(200 * k)), width=max(2, int(3 * u)))
            d.line([(hx - 290 * u, hb - 60 * u), (hx - 180 * u, hb - 70 * u)], fill=(80, 60, 50, int(200 * k)), width=max(2, int(3 * u)))
        if T["asked"] < t < T["should"] + 0.4:                       # rain cloud
            k = ease((t - T["asked"] - 0.6) / 0.5) * (1 - ease((t - T["should"]) / 0.4))
            cxx, cyy = hx, hb - 520 * u
            for ox, r in ((-80, 70), (0, 90), (80, 66)):
                d.ellipse([cxx + ox * u - r * u, cyy - r * u, cxx + ox * u + r * u, cyy + r * u], fill=(150, 160, 176, int(240 * k)))
            for gx, gp in self.drops:
                yy = cyy + 60 * u + ((gp + t * 1.4) % 1) * 200 * u
                xx = cxx + gx * 150 * u
                d.line([(xx, yy), (xx - 4 * u, yy + 18 * u)], fill=(120, 170, 220, int(220 * k)), width=max(2, int(3 * u)))
        if T["cheats"] < t < T["modern"] + 0.5:                      # a red cross over the hidden-wet heap
            k = ease((t - T["cheats"] - 0.2) / 0.4) * (1 - ease((t - T["modern"]) / 0.5))
            r = 300 * u
            d.ellipse([hx - r, hb - 380 * u - 0 * u, hx + r, hb - 380 * u + 2 * r], outline=(200, 60, 60, int(255 * k)), width=max(4, int(14 * u)))
            d.line([(hx - r * 0.7, hb - 380 * u + r * 0.3), (hx + r * 0.7, hb - 380 * u + r * 1.7)], fill=(200, 60, 60, int(255 * k)), width=max(4, int(14 * u)))
        if t > T["modern"]:                                          # three modern 'hidden defects'
            for j in range(3):
                k = ease((t - T["modern"] - 0.2 - j * 0.9) / 0.4)
                x, y = w * (0.2 + 0.3 * j), h * 0.56
                d.rounded_rectangle([x - 110 * u, y - 110 * u, x + 110 * u, y + 110 * u], radius=int(22 * u), fill=(255, 255, 255, int(240 * k)), outline=(200, 190, 170, int(255 * k)), width=3)
                dg.rounded_rectangle([x - 130 * u, y - 130 * u, x + 130 * u, y + 130 * u], radius=int(30 * u), fill=int(60 * k))
                ic = (90, 90, 110, int(255 * k))
                if j == 0:                                           # a product box with a crack
                    d.rectangle([x - 60 * u, y - 50 * u, x + 60 * u, y + 60 * u], outline=ic, width=max(3, int(6 * u)))
                    d.line([(x - 10 * u, y - 50 * u), (x + 10 * u, y), (x - 6 * u, y + 30 * u)], fill=(200, 60, 60, int(255 * k)), width=max(3, int(6 * u)))
                elif j == 1:                                         # five stars, two fake (outlined)
                    for s_ in range(5):
                        sx = x - 80 * u + s_ * 40 * u
                        pts = [(sx + 16 * u * math.cos(-math.pi / 2 + q * math.pi / 5) * (1 if q % 2 == 0 else 0.45),
                                y + 16 * u * math.sin(-math.pi / 2 + q * math.pi / 5) * (1 if q % 2 == 0 else 0.45)) for q in range(10)]
                        if s_ < 3:
                            d.polygon(pts, fill=(240, 190, 70, int(255 * k)))
                        else:
                            d.polygon(pts, outline=(240, 190, 70, int(255 * k)))
                else:                                                # an exam paper with copied ticks
                    d.rectangle([x - 55 * u, y - 75 * u, x + 55 * u, y + 75 * u], outline=ic, width=max(3, int(5 * u)))
                    for r_ in range(4):
                        yy = y - 50 * u + r_ * 34 * u
                        d.line([(x - 40 * u, yy), (x + 10 * u, yy)], fill=ic, width=max(2, int(4 * u)))
                        d.line([(x + 22 * u, yy), (x + 30 * u, yy + 8 * u), (x + 44 * u, yy - 10 * u)], fill=(200, 60, 60, int(255 * k)), width=max(2, int(4 * u)))
        return self.finish(im, glow, col=(255, 226, 170), blur=22, t=t)


# ============================================================ 5. two roads: truth and lies (Bukhari 6094)
class TwoRoads(LightStage):
    """A fork in a road. The left road climbs to a glowing garden gate, the right road sinks into a red valley under a
    darkening sky. Stepping stones light gold as the man walks the left road; a record page gets a gold tick. Back at
    the fork (flash), the right road's stones flicker; then they crack dark as he goes down; a red cross is written.
    Finally he turns to the left road.
    Beats: hook, truth, truthful, flash, lie, liar, cta."""
    text_y = 0.24
    text_zone = (0.165, 0.42)
    ambience = "meadow"

    def build(self):
        w, h, u, rng = self.w, self.h, self.u, self.rng
        self.base = vgrad(w, h, [(0, (226, 236, 246)), (0.5, (248, 244, 232)), (1, (226, 214, 190))])
        self.dark = vgrad(w, h, [(0, (60, 40, 50)), (0.5, (120, 60, 50)), (1, (60, 30, 30))])
        self.gy = h * 0.92
        self.f_lab = self.font("Lora.ttf", 36)
        self.motes = Motes(rng, 20, (0, h * 0.42, w, h), color=(255, 250, 236), r=(1.0 * u, 2.2 * u), rise=4)

    def road_pt(self, side, q):
        """Point on the left (-1) or right (+1) road; q 0 at the fork .. 1 at the end."""
        w, h = self.w, self.h
        fx, fy = w * 0.5, h * 0.80
        if side < 0:
            ex, ey = w * 0.20, h * 0.50
        else:
            ex, ey = w * 0.82, h * 0.70
        cxp, cyp = (fx + ex) / 2 + side * 60, (fy + ey) / 2 + 30
        x = (1 - q) ** 2 * fx + 2 * (1 - q) * q * cxp + q * q * ex
        y = (1 - q) ** 2 * fy + 2 * (1 - q) * q * cyp + q * q * ey
        return x, y

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "truth", "truthful", "flash", "lie", "liar", "cta"))
        dk = ease((t - T["lie"]) / 1.0) * (1 - ease((t - T["cta"]) / 1.0)) if t > T["lie"] else 0.0
        im = to_img(self.base); d = ImageDraw.Draw(im, "RGBA")
        if dk > 0:                                                  # the right half darkens
            dl = to_img(self.dark).convert("RGBA")
            mask = Image.linear_gradient("L").rotate(90).resize((w, h)).point(lambda v: int(v * dk))
            im = Image.composite(dl.convert("RGB"), im, mask); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        # the garden on the left end, the red valley on the right end
        gx, gyy = self.road_pt(-1, 1.0)
        gk = 0.5 + 0.5 * ease((t - T["truth"]) / 1.0)
        dg.ellipse([gx - 260 * u, gyy - 300 * u, gx + 260 * u, gyy + 120 * u], fill=int(150 * gk))
        for j, ox in enumerate((-140, 140, -60, 60)):
            d.ellipse([gx + ox * u - 60 * u, gyy - 170 * u - (j % 2) * 40 * u, gx + ox * u + 60 * u, gyy - 50 * u - (j % 2) * 40 * u], fill=(150, 196, 140, 255))
        d.rectangle([gx - 50 * u, gyy - 200 * u, gx + 50 * u, gyy], fill=(246, 222, 160, 255))
        d.chord([gx - 50 * u, gyy - 250 * u, gx + 50 * u, gyy - 150 * u], 180, 360, fill=(246, 222, 160, 255))
        rx, ryy = self.road_pt(1, 1.0)
        rk = 0.3 + 0.7 * dk
        dg.ellipse([rx - 320 * u, ryy - 200 * u, rx + 320 * u, ryy + 240 * u], fill=int(170 * rk))
        d.ellipse([rx - 260 * u, ryy - 40 * u, rx + 260 * u, ryy + 120 * u], fill=(200, 70, 40, int(220 * rk)))
        for j in range(7):
            draw_flame(d, rx - 210 * u + j * 70 * u, ryy + 40 * u, (90 + 60 * (j % 2)) * u * (0.5 + rk), 34 * u, t, j, 0.3, min(1.0, 0.4 + rk))
        # the two roads
        for side in (-1, 1):
            pts_l, pts_r = [], []
            for i in range(31):
                q = i / 30
                x, y = self.road_pt(side, q)
                wd = lerp(110, 40, q) * u
                pts_l.append((x - wd, y)); pts_r.append((x + wd, y))
            d.polygon(pts_l + pts_r[::-1], fill=(214, 196, 166, 255))
        d.polygon([(w * 0.5 - 130 * u, h * 0.80), (w * 0.5 + 130 * u, h * 0.80), (w * 0.5 + 220 * u, h), (w * 0.5 - 220 * u, h)], fill=(214, 196, 166, 255))
        # stepping stones
        N = 8
        for side in (-1, 1):
            for i in range(N):
                q = (i + 0.7) / (N + 0.5)
                x, y = self.road_pt(side, q)
                r = lerp(34, 16, q) * u
                col = (190, 176, 150)
                if side < 0 and t > T["truth"]:
                    k = ease((t - T["truth"] - 0.4 - i * 0.35) / 0.3)
                    col = tuple(int(lerp(a, b, k)) for a, b in zip(col, (246, 200, 90)))
                    if k > 0:
                        dg.ellipse([x - r * 2.4, y - r * 1.6, x + r * 2.4, y + r * 1.6], fill=int(110 * k))
                if side > 0 and T["flash"] < t < T["lie"]:
                    k = 0.5 + 0.5 * math.sin(t * 10 + i)
                    col = tuple(int(lerp(a, b, 0.4 * k)) for a, b in zip(col, (220, 90, 70)))
                if side > 0 and t > T["lie"]:
                    k = ease((t - T["lie"] - 0.4 - i * 0.35) / 0.3)
                    col = tuple(int(lerp(a, b, k)) for a, b in zip(col, (60, 40, 44)))
                d.ellipse([x - r, y - r * 0.55, x + r, y + r * 0.55], fill=col + (255,))
                if side > 0 and t > T["lie"] and k > 0.5:
                    d.line([(x - r * 0.6, y - r * 0.2), (x, y + r * 0.1), (x + r * 0.5, y - r * 0.3)], fill=(220, 80, 60, 255), width=max(1, int(2 * u)))
        # the man: at the fork, walks left (truth), back to the fork (flash), walks right (lie), turns left (cta)
        side, q = 0, 0.0
        if T["truth"] < t < T["flash"]:
            side, q = -1, ease((t - T["truth"] - 0.2) / 4.5) * 0.85
        elif T["lie"] < t < T["cta"]:
            side, q = 1, ease((t - T["lie"] - 0.2) / 4.0) * 0.8
        if side:
            x, y = self.road_pt(side, q)
        else:
            x, y = w * 0.5, h * 0.86
        sc = lerp(1.5, 0.8, q)
        walking = side != 0 and 0.02 < q < (0.84 if side < 0 else 0.79)
        pose = walk_pose(t * 6, 1.0) if walking else POSES["stand"]
        flip = side > 0
        if t > T["cta"]:
            pose = POSES["stand"]; flip = True
        self.fig(im, x, y, pose, sc, flip=flip); d = ImageDraw.Draw(im, "RGBA")
        # the record page: gold tick (truthful) / red cross (liar)
        for beat, good in (("truthful", True), ("liar", False)):
            if T[beat] < t < T[beat] + 4.5 + (2.0 if good else 0.0):
                end = T["flash"] if good else T["cta"]
                k = ease((t - T[beat] - 0.3) / 0.5) * (1 - ease((t - end) / 0.5))
                px, py = (w * 0.73, h * 0.53) if good else (w * 0.26, h * 0.53)
                d.rounded_rectangle([px - 120 * u, py - 150 * u, px + 120 * u, py + 150 * u], radius=int(16 * u), fill=(250, 242, 222, int(240 * k)))
                dg.rounded_rectangle([px - 150 * u, py - 180 * u, px + 150 * u, py + 180 * u], radius=int(24 * u), fill=int(80 * k))
                for r_ in range(3):
                    d.line([(px - 80 * u, py - 100 * u + r_ * 40 * u), (px + 80 * u, py - 100 * u + r_ * 40 * u)], fill=(170, 150, 120, int(220 * k)), width=max(2, int(4 * u)))
                m = ease((t - T[beat] - 0.9) / 0.5) * k
                if good:
                    d.line([(px - 50 * u, py + 50 * u), (px - 10 * u, py + 90 * u), (px + 60 * u, py + 10 * u)], fill=(200, 150, 40, int(255 * m)), width=max(4, int(12 * u)))
                else:
                    d.line([(px - 50 * u, py + 10 * u), (px + 50 * u, py + 100 * u)], fill=(200, 60, 60, int(255 * m)), width=max(4, int(12 * u)))
                    d.line([(px + 50 * u, py + 10 * u), (px - 50 * u, py + 100 * u)], fill=(200, 60, 60, int(255 * m)), width=max(4, int(12 * u)))
        return self.finish(im, glow, col=(255, 222, 160), blur=24, dust=self.motes, t=t)


BATCH5 = {"word_chasm": WordChasm, "three_judged": ThreeJudged, "atom_pride": AtomPride, "wet_grain": WetGrain, "two_roads": TwoRoads}
