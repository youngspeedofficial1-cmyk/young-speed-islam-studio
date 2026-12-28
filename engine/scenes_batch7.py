"""Batch-7 scenes (Dec 28 2026): five sahih stories of forgiveness.

ashes_wind   (Bukhari 3481)  deathbed, ashes blown away, gathered back into a standing man
desert_camel (Muslim 2747)   desert, a camel lost and found, the man jumps for joy
debt_ledger  (Bukhari 2078)  a merchant's shop: a struggling debtor, the IOU torn up, a calendar of respite
thorn_road   (Bukhari 2472)  a man moves a thorny branch off the path; then a modern pavement
sworn_oath   (Muslim 2621)   a man points and swears; the other is forgiven, his own tower of deeds collapses

Stick figures only. Allah is never depicted: no figure, face, hand or light-source stands for Him.
"""
import math
import numpy as np
from PIL import Image, ImageDraw

from scenes import vgrad, to_img
from scenes_batch2 import Stage, ease, lerp
from scenes_explainer import POSES
from scenes_light import _mix, LightStage, _POSE_POINT
from scenes_batch5 import _T
from scenes_batch6 import _POSE_BOW, _POSE_SHAKE, run_pose

_LIE = {"hip": (0, 14), "torso": 180, "head": 0, "ua": (352, 8), "fa": (0, 4), "th": (2, 358), "sh": (0, 356)}
_JOY = {"hip": (0, 146), "torso": 92, "head": 20, "ua": (60, 120), "fa": (75, 105), "th": (250, 290), "sh": (265, 275)}
_LIFT = {"hip": (0, 140), "torso": 70, "head": -20, "ua": (300, 300), "fa": (330, 330), "th": (262, 280), "sh": (268, 272)}
_THROW = {"hip": (0, 146), "torso": 86, "head": 4, "ua": (20, 250), "fa": (30, 260), "th": (262, 280), "sh": (268, 272)}
_PALMS = {"hip": (0, 146), "torso": 88, "head": -26, "ua": (300, 240), "fa": (340, 200), "th": (266, 274), "sh": (270, 270)}


def _bd(sc, k, default=5.0):
    return getattr(sc, "beats", {}).get(k, (0, default))[1]


def _k(t, t0, dur):
    return ease((t - t0) / dur) if t > t0 else 0.0


# ------------------------------------------------------------------------------------------------ 1
class AshesWind(Stage):
    """Night room. A man lies on his deathbed with his two sons beside him. Fire glow, then his ashes blow
    away on the wind; the particles are gathered back from the whole screen into a standing man, who bows
    his head; a soft gold light of forgiveness grows around him and the room turns to dawn.
    Beats: hook, sons, wind, gather, forgiven, explain, cta."""
    text_y = 0.24
    text_zone = (0.165, 0.43)
    ambience = "wind_night"

    def build(self):
        w, h, u, rng = self.w, self.h, self.u, self.rng
        self.night = vgrad(w, h, [(0, (10, 10, 22)), (0.6, (24, 22, 40)), (0.84, (34, 28, 40)), (0.841, (22, 18, 24)), (1, (14, 12, 16))])
        self.dawn = vgrad(w, h, [(0, (40, 46, 80)), (0.6, (120, 96, 110)), (0.84, (180, 130, 110)), (0.841, (60, 46, 44)), (1, (40, 30, 30))])
        self.gy = h * 0.84
        self.bed_y = self.gy - 90 * u
        n = 520
        self.p0 = np.stack([w * 0.5 + rng.uniform(-230, 200, n) * u, self.bed_y - 36 * u + rng.normal(0, 20, n) * u], 1)
        self.pv = np.stack([rng.uniform(70, 190, n) * u, rng.uniform(-70, 10, n) * u], 1)      # wind velocity px/s
        self.pph = rng.uniform(0, 6.28, n)
        self.pr = rng.uniform(2.5, 6.0, n) * u
        # gather targets: a column shaped like a standing man (head, torso, legs) at the centre
        s = 2.1 * u
        tgt = []
        for i in range(n):
            q = i / n
            if q < 0.16:
                a = rng.uniform(0, 6.28); rr = rng.uniform(0, 25) * s
                tgt.append((w * 0.5 + math.cos(a) * rr, self.gy - (146 + 112 + 33) * s + math.sin(a) * rr))
            elif q < 0.5:
                tgt.append((w * 0.5 + rng.normal(0, 6) * s, self.gy - rng.uniform(146, 258) * s))
            elif q < 0.75:
                y = rng.uniform(0, 146); side = 1 if i % 2 else -1
                tgt.append((w * 0.5 + side * (146 - y) * 0.12 * s + rng.normal(0, 4) * s, self.gy - y * s))
            else:
                y = rng.uniform(0, 110); side = 1 if i % 2 else -1
                tgt.append((w * 0.5 + side * (14 + y * 0.18) * s, self.gy - (250 - y) * s))
        self.tgt = np.array(tgt)
        self.delay = rng.uniform(0, 0.35, n)

    def wind_pos(self, s):
        s = max(0.0, s)
        p = self.p0 + self.pv * s + np.stack([40 * self.u * np.sin(self.pph * 2 + s * 1.3), 50 * self.u * np.sin(self.pph + s * 2.2)], 1)
        return p

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "sons", "wind", "gather", "forgiven", "explain", "cta"))
        day = _k(t, T["explain"] - 0.4, 2.0)
        base = (np.asarray(self.night, np.float32) * (1 - day) + np.asarray(self.dawn, np.float32) * day).astype(np.uint8)
        im = to_img(base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        gy, by = self.gy, self.bed_y
        ink = (226, 216, 204)
        wd = _bd(self, "wind")
        fire = _k(t, T["wind"] + 0.2, 0.9) * (1 - _k(t, T["wind"] + 1.6, 1.0))
        gone = _k(t, T["wind"] + 1.0, 0.8)
        room = 1 - _k(t, T["gather"], 1.2)
        # window with moon
        d.rectangle([w * 0.70, h * 0.50, w * 0.86, h * 0.64], fill=(40, 46, 80, int(255 * room)), outline=(70, 64, 80, int(255 * room)), width=max(2, int(5 * u)))
        d.line([(w * 0.78, h * 0.50), (w * 0.78, h * 0.64)], fill=(70, 64, 80, int(255 * room)), width=max(2, int(4 * u)))
        # bed
        if room > 0:
            a = int(255 * room)
            d.rectangle([w * 0.5 - 300 * u, by, w * 0.5 + 290 * u, by + 42 * u], fill=(90, 66, 52, a))
            d.rectangle([w * 0.5 - 300 * u, by + 42 * u, w * 0.5 - 276 * u, gy], fill=(80, 58, 46, a))
            d.rectangle([w * 0.5 + 262 * u, by + 42 * u, w * 0.5 + 290 * u, gy], fill=(80, 58, 46, a))
            d.rectangle([w * 0.5 - 312 * u, by - 75 * u, w * 0.5 - 290 * u, gy], fill=(80, 58, 46, a))
            d.rounded_rectangle([w * 0.5 - 282 * u, by - 26 * u, w * 0.5 - 190 * u, by + 4 * u], radius=int(12 * u), fill=(200, 190, 176, a))
            # candle
            cx = w * 0.5 + 380 * u
            d.rectangle([cx - 10 * u, gy - 70 * u, cx + 10 * u, gy], fill=(220, 210, 190, a))
            fl = 1 + 0.15 * math.sin(t * 13)
            d.ellipse([cx - 9 * u, gy - 104 * u * fl, cx + 9 * u, gy - 70 * u], fill=(255, 200, 110, a))
            dg.ellipse([cx - 120 * u, gy - 200 * u, cx + 120 * u, gy + 20 * u], fill=int(90 * room))
        # the father, lying; fades as the fire rises
        if gone < 1:
            self.fig(im, w * 0.5 + 80 * u, by, _LIE, 1.85, col=ink, alpha=(1 - gone) * room); d = ImageDraw.Draw(im, "RGBA")
        # the sons
        sa = (1 - _k(t, T["wind"] + 1.2, 0.8)) * room
        if sa > 0:
            self.fig(im, w * 0.13, gy, dict(POSES["stand"], head=-14), 1.8, col=(190, 186, 200), alpha=sa)
            self.fig(im, w * 0.90, gy, dict(POSES["stand"], head=-14), 1.8, col=(190, 186, 200), alpha=sa, flip=True)
            d = ImageDraw.Draw(im, "RGBA")
        # fire glow over the bed
        if fire > 0:
            for k in range(7):
                fx = w * 0.5 + (k - 3) * 55 * u
                fh = (120 + 60 * math.sin(t * 9 + k * 1.7)) * u * fire
                d.polygon([(fx - 34 * u, by), (fx + 34 * u, by), (fx + 6 * u * math.sin(t * 7 + k), by - fh)], fill=(255, 140 + 10 * k, 60, int(200 * fire)))
            dg.ellipse([w * 0.5 - 300 * u, by - 260 * u, w * 0.5 + 300 * u, by + 80 * u], fill=int(200 * fire))
        # particles
        tw = T["wind"] + 1.2
        if t > tw and t < T["forgiven"] + 0.6:
            s_end = max(0.5, T["gather"] - tw)
            if t < T["gather"]:
                P = self.wind_pos(t - tw); tone = min(1.0, (t - tw) / 1.5)
                col = (int(lerp(255, 170, tone)), int(lerp(150, 160, tone)), int(lerp(80, 156, tone)), 220)
                for (x, y), r in zip(P, self.pr):
                    if -20 < x < w + 20:
                        d.ellipse([x - r, y - r, x + r, y + r], fill=col)
                    elif x > w + 20:
                        xx_ = x % w
                        d.ellipse([xx_ - r, y - r, xx_ + r, y + r], fill=col)
                for k in range(9):                                       # wind streaks
                    yy = h * (0.48 + 0.045 * k); xx = ((t * 900 + k * 333) % (w * 1.6)) - w * 0.3
                    d.line([(xx, yy), (xx + 220 * u, yy - 10 * u)], fill=(150, 150, 170, 70), width=max(1, int(3 * u)))
            else:
                P0 = self.wind_pos(s_end)
                P0 = np.stack([np.mod(P0[:, 0], w * 1.0), np.clip(P0[:, 1], h * 0.45, h * 0.95)], 1)      # wrap back into view
                gd = max(1.5, _bd(self, "gather") * 0.75)
                kk = np.clip((t - T["gather"] - self.delay) / gd, 0, 1)
                kk = kk * kk * (3 - 2 * kk)
                P = P0 * (1 - kk)[:, None] + self.tgt * kk[:, None]
                fade = 1 - _k(t, T["gather"] + gd + 0.35, 0.6)
                for (x, y), r in zip(P, self.pr):
                    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 220, 150, int(230 * fade)))
                dg.ellipse([w * 0.5 - 220 * u, gy - 560 * u, w * 0.5 + 220 * u, gy + 20 * u], fill=int(90 * _k(t, T["gather"] + 0.5, 1.0)))
        # the man standing again
        st = _k(t, T["gather"] + max(1.5, _bd(self, "gather") * 0.75), 0.6)
        if st > 0:
            bow = _k(t, T["forgiven"] + 0.4, 0.8) * (1 - _k(t, T["explain"], 1.0))
            pose = _mix(POSES["stand"], _POSE_BOW, bow * 0.6)
            fg = _k(t, T["forgiven"] + _bd(self, "forgiven") * 0.6, 1.2)
            if fg > 0:
                dg.ellipse([w * 0.5 - 260 * u, gy - 600 * u, w * 0.5 + 260 * u, gy + 60 * u], fill=int(210 * fg))
            self.fig(im, w * 0.5, gy, pose, 2.1, col=ink, alpha=st); d = ImageDraw.Draw(im, "RGBA")
        return self.finish(im, glow, col=(255, 200, 130), blur=30, t=t)


# ------------------------------------------------------------------------------------------------ 2
def _camel(d, x, gy, s, col, t, walking, flip=False, packs=True, a=255):
    """A camel facing right (flip = facing left), standing on gy."""
    fx = -1 if flip else 1
    X = lambda v: x + fx * v * s
    c = col + (a,)
    by = gy - 170 * s
    for i, lx in enumerate((-70, -40, 50, 80)):
        sw = 16 * math.sin(t * 7 + i * 1.6) if walking else 0
        d.line([(X(lx), by + 20 * s), (X(lx + sw), gy)], fill=c, width=max(3, int(13 * s)))
    d.ellipse([X(-110) if not flip else X(110), by - 50 * s, X(110) if not flip else X(-110), by + 40 * s], fill=c)
    hx0, hx1 = sorted((X(-50), X(40)))
    d.ellipse([hx0, by - 110 * s, hx1, by - 10 * s], fill=c)                               # hump
    d.line([(X(95), by - 10 * s), (X(150), by - 90 * s), (X(160), by - 130 * s)], fill=c, width=max(4, int(26 * s)), joint="curve")
    hx, hy = X(178), by - 132 * s
    h0, h1 = sorted((X(140), X(205)))
    d.ellipse([h0, hy - 20 * s, h1, hy + 16 * s], fill=c)   # head
    if packs:
        pk = (150, 80, 60, a)
        p0, p1 = sorted((X(-80), X(-10)))
        d.rounded_rectangle([p0, by - 40 * s, p1, by + 30 * s], radius=int(10 * s), fill=pk)
        q0, q1 = sorted((X(10), X(70)))
        d.ellipse([q0, by - 36 * s, q1, by + 24 * s], fill=(90, 120, 160, a))                # water skin


class DesertCamel(LightStage):
    """Light desert: dunes, a pale hot sun, one acacia tree. The camel (food and a water skin on it) walks off
    and disappears; the man searches; lies down in the tree's shade; the camel walks back and stands by him;
    he jumps for joy with his arms up; a warm glow. Beats: hook, lost, despair, found, joy, explain, cta."""
    text_y = 0.24
    text_zone = (0.165, 0.43)
    band = 1.0
    ambience = "heat"

    def build(self):
        w, h, u, rng = self.w, self.h, self.u, self.rng
        self.base = vgrad(w, h, [(0, (252, 246, 232)), (0.5, (250, 230, 196)), (0.83, (240, 206, 160)), (0.831, (226, 184, 128)), (1, (206, 160, 104))])
        self.gy = h * 0.83
        dune = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(dune)
        for k, (yb, amp, col) in enumerate(((0.70, 40, (236, 200, 150)), (0.76, 30, (230, 190, 136)))):
            pts = [(x, h * yb + amp * u * math.sin(x / w * 6.28 * (1.2 + k * 0.5) + k)) for x in np.linspace(0, w, 60)]
            dd.polygon(pts + [(w, self.gy), (0, self.gy)], fill=col + (255,))
        self.dune = dune
        self.tx = w * 0.74

    def tree(self, d, dg):
        u, gy, x = self.u, self.gy, self.tx
        d.line([(x, gy), (x - 10 * u, gy - 160 * u), (x + 20 * u, gy - 250 * u)], fill=(110, 80, 56, 255), width=max(3, int(16 * u)), joint="curve")
        d.line([(x - 6 * u, gy - 150 * u), (x - 90 * u, gy - 230 * u)], fill=(110, 80, 56, 255), width=max(3, int(10 * u)))
        d.ellipse([x - 190 * u, gy - 300 * u, x + 170 * u, gy - 220 * u], fill=(120, 150, 90, 255))
        d.ellipse([x - 160 * u, gy - 10 * u, x + 150 * u, gy + 22 * u], fill=(190, 150, 100, 160))      # shade

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "lost", "despair", "found", "joy", "explain", "cta"))
        im = to_img(self.base); im.paste(self.dune, (0, 0), self.dune); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        gy = self.gy
        # sun + heat
        d.ellipse([w * 0.12, h * 0.47, w * 0.26, h * 0.47 + w * 0.14], fill=(255, 240, 200, 255))
        dg.ellipse([w * 0.02, h * 0.42, w * 0.36, h * 0.42 + w * 0.34], fill=120)
        self.tree(d, dg)
        ink = self.ink
        camel_col = (190, 132, 80)
        # camel path
        k_off = _k(t, T["hook"] + 0.5, 2.4)
        k_back = _k(t, T["found"] + 0.1, 1.6)
        if t < T["found"]:
            cx = lerp(w * 0.42, w * 1.35, k_off); walking = 0 < k_off < 1; cflip = False
        else:
            cx = lerp(w * -0.4, w * 0.40, k_back); walking = k_back < 1; cflip = False
        _camel(d, cx, gy, 1.5 * u, camel_col, t, walking, flip=cflip)
        # the man
        if t < T["lost"]:
            mx, pose, fl = w * 0.30, _mix(POSES["stand"], _POSE_POINT, _k(t, T["hook"] + 0.6, 0.3)), False
        elif t < T["despair"]:
            q = (t - T["lost"]) / max(1.0, _bd(self, "lost"))
            mx = w * (0.30 + 0.16 * math.sin(q * 6.28 * 1.3)); fl = math.cos(q * 6.28 * 1.3) < 0
            pose = _mix(run_pose(t, 6), dict(POSES["look_up"]), 0.3)
        elif t < T["found"]:
            k = _k(t, T["despair"], 1.4)
            mx, fl = lerp(w * 0.32, self.tx + 40 * u, k), False
            pose = run_pose(t, 5) if k < 1 else _mix(POSES["sit_sad"], _LIE, _k(t, T["despair"] + 1.8, 0.8))
        elif t < T["joy"]:
            mx, fl = self.tx + 40 * u, False
            pose = _mix(_LIE, POSES["sit_up"], _k(t, T["found"] + 1.2, 0.6))
            if t > T["found"] + 2.0:
                pose = _mix(POSES["sit_up"], POSES["stand"], _k(t, T["found"] + 2.0, 0.6))
        else:
            mx, fl = self.tx + 40 * u, False
            pose = _JOY
        jump = 0.0
        if T["joy"] < t < T["explain"]:
            jump = abs(math.sin((t - T["joy"]) * 5.2)) * 60 * u
        self.fig(im, mx, gy - jump, pose, 1.6, col=ink, flip=fl); d = ImageDraw.Draw(im, "RGBA")
        # footprints while searching
        if T["lost"] < t < T["found"]:
            for k in range(12):
                fx = w * (0.15 + 0.03 * k)
                d.ellipse([fx - 7 * u, gy + 16 * u + (k % 2) * 12 * u, fx + 7 * u, gy + 24 * u + (k % 2) * 12 * u], fill=(180, 140, 96, 150))
        # joy glow + sparkles
        jg = _k(t, T["joy"], 0.8)
        if jg > 0:
            dg.ellipse([mx - 260 * u, gy - 520 * u, mx + 260 * u, gy + 40 * u], fill=int(70 * jg))
            for k in range(10):
                a = t * 1.5 + k * 0.63; r = (170 + 40 * math.sin(t * 2 + k)) * u
                sx, sy = mx + math.cos(a) * r, gy - 220 * u + math.sin(a) * r * 0.8
                d.ellipse([sx - 6 * u, sy - 6 * u, sx + 6 * u, sy + 6 * u], fill=(250, 200, 90, int(230 * jg)))
        return self.finish(im, glow, col=(255, 236, 190), blur=30, t=t)


# ------------------------------------------------------------------------------------------------ 3
class DebtLedger(LightStage):
    """A merchant's shop: shelves of jars, a counter with stacks of coins, the merchant with his assistant.
    A struggling debtor comes in, head bowed, empty hands; an IOU card "OWED 1,000" hangs over him. The
    merchant waves: the IOU tears in two and falls; "FORGIVEN" glows over the merchant. On the ayah a calendar
    flips its pages (respite); then merchant and debtor shake hands.
    Beats: hook, merchant, forgive, ayah, explain, cta."""
    text_y = 0.24
    text_zone = (0.165, 0.43)
    band = 1.0
    ambience = "town"

    def build(self):
        w, h, u, rng = self.w, self.h, self.u, self.rng
        self.base = vgrad(w, h, [(0, (250, 244, 232)), (0.6, (240, 226, 204)), (0.84, (232, 212, 182)), (0.841, (176, 134, 96)), (1, (150, 112, 80))])
        self.gy = h * 0.84
        self.f_card = self.font("Lora.ttf", 44)
        self.f_big = self.font("Lora.ttf", 60)
        self.f_cal = self.font("Lora.ttf", 96)
        self.coins = [(rng.uniform(-150, 40), int(rng.integers(3, 9))) for _ in range(5)]

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "merchant", "forgive", "ayah", "explain", "cta"))
        im = to_img(self.base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        gy = self.gy; ink = self.ink
        # shelves with jars
        for row in range(2):
            yy = h * (0.52 + row * 0.08)
            d.rectangle([w * 0.04, yy, w * 0.46, yy + 8 * u], fill=(150, 110, 76, 255))
            for k in range(6):
                jx = w * (0.07 + 0.065 * k)
                d.rounded_rectangle([jx - 18 * u, yy - 56 * u, jx + 18 * u, yy], radius=int(8 * u), fill=((200, 160, 90), (170, 120, 80), (150, 170, 120))[(k + row) % 3] + (255,))
        # merchant + assistant behind the counter
        mx = w * 0.26
        wave = _k(t, T["forgive"] + 0.3, 0.5) * (1 - _k(t, T["ayah"], 0.6))
        shake = _k(t, T["explain"], 0.6)
        mpose = _mix(_mix(POSES["stand"], _POSE_POINT, wave), _POSE_SHAKE, shake)
        mxx = lerp(mx, w * 0.42, _k(t, T["explain"] - 0.2, 0.8))
        self.fig(im, w * 0.12, gy, dict(POSES["stand"], head=-6), 1.35, col=(110, 100, 96))
        self.fig(im, mxx, gy, mpose, 1.6, col=ink); d = ImageDraw.Draw(im, "RGBA")
        if shake < 0.2:
            d.rectangle([w * 0.06, gy - 220 * u, w * 0.48, gy], fill=(160, 112, 72, 255))
            d.rectangle([w * 0.04, gy - 236 * u, w * 0.50, gy - 220 * u], fill=(130, 90, 58, 255))
            for cx0, n in self.coins:                                                # coin stacks
                cx = w * 0.30 + cx0 * u
                for q in range(n):
                    yy = gy - 236 * u - q * 12 * u
                    d.ellipse([cx - 26 * u, yy - 10 * u, cx + 26 * u, yy + 4 * u], fill=(232, 190, 80, 255), outline=(190, 140, 40, 255), width=max(1, int(2 * u)))
        # hook: a big coin with a question
        ha = _k(t, T["hook"], 0.4) * (1 - _k(t, T["merchant"], 0.5))
        if ha > 0:
            cx, cy = w * 0.70, h * 0.62
            r = 120 * u * (0.9 + 0.1 * math.sin(t * 4))
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 196, 80, int(255 * ha)), outline=(190, 140, 40, int(255 * ha)), width=max(2, int(8 * u)))
            d.text((cx, cy), "1", font=self.f_cal, fill=(130, 90, 30, int(255 * ha)), anchor="mm")
            dg.ellipse([cx - 220 * u, cy - 220 * u, cx + 220 * u, cy + 220 * u], fill=int(140 * ha))
        # the debtor
        if t > T["merchant"]:
            k = _k(t, T["merchant"] + 0.2, 1.5)
            dx = lerp(w * 1.1, w * 0.74, k) if shake < 0.01 else lerp(w * 0.74, w * 0.60, shake)
            up = _k(t, T["ayah"] + 1.0, 1.5)
            dpose = run_pose(t, 6) if k < 1 else _mix(_mix(_POSE_BOW, _PALMS, _k(t, T["merchant"] + 2.0, 0.6)), POSES["stand"], up)
            if shake > 0:
                dpose = _POSE_SHAKE
            self.fig(im, dx, gy, dpose, 1.55, col=(96, 92, 110), flip=True); d = ImageDraw.Draw(im, "RGBA")
            # IOU card
            ca = _k(t, T["merchant"] + 1.6, 0.5)
            tear = _k(t, T["forgive"] + 0.8, 0.5)
            fall = _k(t, T["forgive"] + 1.3, 1.0)
            if ca > 0 and fall < 1:
                cx, cy = w * 0.74, h * 0.53
                al = int(255 * ca * (1 - fall))
                for side in ((-1, 0) if tear > 0 else (0,)):
                    if tear > 0:
                        off = (side * 2 + 1) * (20 + 80 * fall) * u
                        rot_y = fall * 200 * u
                        x0 = cx - 150 * u if side < 0 else cx
                        x1 = cx if side < 0 else cx + 150 * u
                        d.rectangle([x0 + off, cy - 60 * u + rot_y, x1 + off, cy + 60 * u + rot_y], fill=(255, 252, 240, al), outline=(150, 110, 70, al), width=max(1, int(3 * u)))
                    else:
                        d.rectangle([cx - 150 * u, cy - 60 * u, cx + 150 * u, cy + 60 * u], fill=(255, 252, 240, al), outline=(150, 110, 70, al), width=max(1, int(3 * u)))
                        d.text((cx, cy - 14 * u), "OWED", font=self.f_card, fill=(160, 50, 40, al), anchor="mm")
                        d.text((cx, cy + 30 * u), "1,000", font=self.f_card, fill=(60, 50, 40, al), anchor="mm")
            # FORGIVEN over the merchant
            fg = _k(t, T["forgive"] + _bd(self, "forgive") * 0.72, 0.7) * (1 - _k(t, T["ayah"] + 0.4, 0.6))
            if fg > 0:
                d.text((w * 0.30, h * 0.47), "FORGIVEN", font=self.f_big, fill=(170, 120, 30, int(255 * fg)), anchor="mm")
                dg.ellipse([mx - 260 * u, gy - 560 * u, mx + 260 * u, gy + 40 * u], fill=int(80 * fg))
        # calendar of respite on the ayah
        cal = _k(t, T["ayah"] + 0.3, 0.5) * (1 - _k(t, T["explain"], 0.5))
        if cal > 0:
            cx, cy = w * 0.52, h * 0.64
            al = int(255 * cal)
            d.rounded_rectangle([cx - 110 * u, cy - 90 * u, cx + 110 * u, cy + 100 * u], radius=int(14 * u), fill=(255, 255, 250, al), outline=(150, 110, 70, al), width=max(1, int(4 * u)))
            d.rectangle([cx - 110 * u, cy - 90 * u, cx + 110 * u, cy - 50 * u], fill=(190, 80, 60, al))
            day = 1 + int(max(0.0, t - T["ayah"] - 0.3) * 4) % 30
            d.text((cx, cy + 26 * u), str(day), font=self.f_cal, fill=(60, 50, 40, al), anchor="mm")
        if shake > 0:
            dg.ellipse([w * 0.51 - 300 * u, gy - 520 * u, w * 0.51 + 300 * u, gy + 40 * u], fill=int(60 * shake))
        return self.finish(im, glow, col=(255, 230, 170), blur=28, t=t)


# ------------------------------------------------------------------------------------------------ 4
def _branch(d, x, y, s, a, rot=0.0):
    pts = [(-120, 0), (-40, -6), (40, 4), (120, -4)]
    c, si = math.cos(rot), math.sin(rot)
    P = [(x + (px * c - py * si) * s, y + (px * si + py * c) * s) for px, py in pts]
    d.line(P, fill=(110, 76, 50, a), width=max(3, int(12 * s)), joint="curve")
    for i in range(9):
        px = -110 + i * 27; py = -4 if i % 2 else 4; ln = 26 if i % 2 else -26
        bx, by = x + (px * c - py * si) * s, y + (px * si + py * c) * s
        ex, ey = bx + (8 * c - ln * si) * s, by + (8 * si + ln * c) * s
        d.line([(bx, by), (ex, ey)], fill=(90, 60, 40, a), width=max(2, int(5 * s)))
    for px in (-80, 10, 90):                       # a few leaves
        bx, by = x + (px * c) * s, y + (px * si) * s - 14 * s
        d.ellipse([bx - 14 * s, by - 8 * s, bx + 14 * s, by + 8 * s], fill=(110, 150, 80, a))


class ThornRoad(LightStage):
    """Green meadow with a sandy path. A thorny branch lies across the path (pulsing ring on the hook); a man
    walks up, bends, lifts it and throws it into the grass; a gold glow (forgiven); passers-by walk the clear
    path without noticing. On "modern" the scene turns into a grey city pavement: broken glass, a nail and a
    peel appear and are picked up one by one. Beats: hook, walk, forgiven, explain, modern, cta."""
    text_y = 0.24
    text_zone = (0.165, 0.43)
    band = 1.0
    ambience = "meadow"

    def build(self):
        w, h, u, rng = self.w, self.h, self.u, self.rng
        self.meadow = vgrad(w, h, [(0, (246, 250, 240)), (0.55, (226, 240, 214)), (0.78, (190, 220, 160)), (0.781, (150, 190, 110)), (1, (120, 160, 90))])
        self.city = vgrad(w, h, [(0, (240, 242, 246)), (0.55, (214, 220, 230)), (0.78, (190, 196, 206)), (0.781, (150, 154, 162)), (1, (130, 134, 142))])
        self.gy = h * 0.84
        self.grass = [(rng.uniform(0, w), rng.uniform(h * 0.79, h), rng.uniform(10, 26)) for _ in range(90)]
        self.bldg = [(rng.uniform(0, w), rng.uniform(140, 380), rng.uniform(60, 140)) for _ in range(9)]

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "walk", "forgiven", "explain", "modern", "cta"))
        cty = _k(t, T["modern"] - 0.3, 0.9)
        base = (np.asarray(self.meadow, np.float32) * (1 - cty) + np.asarray(self.city, np.float32) * cty).astype(np.uint8)
        im = to_img(base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        gy = self.gy; ink = self.ink
        if cty > 0:
            for bx, bh, bw in self.bldg:
                d.rectangle([bx - bw * u / 2, h * 0.781 - bh * u, bx + bw * u / 2, h * 0.781], fill=(170, 176, 190, int(255 * cty)))
        if cty < 1:
            for gx, gy0, gl in self.grass:
                d.line([(gx, gy0), (gx + 4 * u, gy0 - gl * u)], fill=(90, 140, 70, int(200 * (1 - cty))), width=max(1, int(3 * u)))
        # path / pavement
        pc = tuple(int(lerp(a, b, cty)) for a, b in zip((222, 196, 150), (200, 200, 206)))
        d.rectangle([0, gy - 30 * u, w, gy + 40 * u], fill=pc + (255,))
        if cty > 0:
            for k in range(8):
                d.line([(k * w / 7, gy - 30 * u), (k * w / 7 - 30 * u, gy + 40 * u)], fill=(170, 172, 180, int(255 * cty)), width=max(1, int(3 * u)))
        # the branch
        bx0, by0 = w * 0.56, gy + 4 * u
        wd = _bd(self, "walk")
        k_walk = _k(t, T["walk"], wd * 0.45)
        lift = _k(t, T["walk"] + wd * 0.58, wd * 0.12)
        throw = _k(t, T["walk"] + wd * 0.74, wd * 0.18)
        mx = lerp(w * 0.08, w * 0.40, k_walk) if t > T["walk"] else w * 0.08
        if t > T["forgiven"] + _bd(self, "forgiven") + 0.2:
            mx = lerp(w * 0.40, w * -0.2, _k(t, T["explain"] + 0.3, 2.2))
        if cty < 1:
            if throw > 0:
                bx = lerp(mx + 60 * u, w * 0.86, throw); by = lerp(gy - 200 * u, gy + 110 * u, throw) - math.sin(throw * math.pi) * 200 * u
                _branch(d, bx, by, 1.2 * u, int(255 * (1 - cty)), rot=throw * 2.4)
            elif lift > 0:
                _branch(d, lerp(bx0, mx + 60 * u, lift), lerp(by0, gy - 200 * u, lift), 1.2 * u, 255, rot=0)
            else:
                _branch(d, bx0, by0, 1.2 * u, 255)
                pr = _k(t, T["hook"] + 0.3, 0.4) * (1 - _k(t, T["walk"] + wd * 0.5, 0.4))
                if pr > 0:
                    rr = (150 + 30 * math.sin(t * 6)) * u
                    d.ellipse([bx0 - rr, by0 - rr * 0.5, bx0 + rr, by0 + rr * 0.5], outline=(220, 80, 60, int(220 * pr)), width=max(2, int(6 * u)))
        # the man
        if t < T["walk"]:
            pose = POSES["stand"]
        elif k_walk < 1:
            pose = run_pose(t, 6)
        elif lift < 1 and throw == 0:
            pose = _mix(POSES["stand"], _LIFT, _k(t, T["walk"] + wd * 0.46, wd * 0.12))
        elif throw < 1:
            pose = _mix(_LIFT, _THROW, throw)
        else:
            pose = POSES["stand"]
        if T["explain"] + 0.3 < t < T["explain"] + 2.5:
            pose = run_pose(t, 6)
        if cty < 1:
            self.fig(im, mx, gy, pose, 1.6, col=ink, alpha=1 - cty, flip=t > T["explain"] + 0.3); d = ImageDraw.Draw(im, "RGBA")
        fg = _k(t, T["forgiven"] + 0.2, 0.8) * (1 - _k(t, T["explain"] + 0.4, 0.8))
        if fg > 0:
            dg.ellipse([mx - 250 * u, gy - 540 * u, mx + 250 * u, gy + 40 * u], fill=int(80 * fg))
            for k in range(8):
                a = t * 1.3 + k * 0.785; r = 190 * u
                sx, sy = mx + math.cos(a) * r, gy - 220 * u + math.sin(a) * r * 0.8
                d.ellipse([sx - 6 * u, sy - 6 * u, sx + 6 * u, sy + 6 * u], fill=(240, 190, 70, int(230 * fg)))
        # passers-by on the clear path (nobody notices)
        if T["explain"] < t < T["modern"]:
            for k, (sp, col) in enumerate(((0.16, (120, 130, 150)), (0.12, (150, 120, 120)))):
                px = w * (1.15 - ((t - T["explain"]) * sp + k * 0.35) % 1.4)
                self.fig(im, px, gy, run_pose(t + k, 6), 1.35, col=col, flip=True)
            d = ImageDraw.Draw(im, "RGBA")
        # modern: glass, nail, peel picked up one by one
        if cty > 0:
            md = _bd(self, "modern")
            items = [(w * 0.30, "glass"), (w * 0.55, "nail"), (w * 0.78, "peel")]
            walker = lerp(w * 0.12, w * 0.90, _k(t, T["modern"] + 0.4, md * 0.85))
            for ix, kind in items:
                taken = walker > ix + 20 * u
                a = int(255 * cty * (0 if taken else 1))
                if a <= 0:
                    sp = _k(t, T["modern"] + 0.4 + (ix - w * 0.12) / (w * 0.78) * md * 0.85, 0.6)
                    if sp < 1:
                        dg.ellipse([ix - 70 * u, gy - 70 * u, ix + 70 * u, gy + 50 * u], fill=int(200 * (1 - sp)))
                    continue
                if kind == "glass":
                    for q in range(4):
                        gx = ix + (q - 1.5) * 26 * u * 2.0
                        d.polygon([(gx, gy + 10 * u), (gx + 16 * u * 2.0, gy - 24 * u), (gx + 24 * u * 2.0, gy + 12 * u * 2.0)], fill=(170, 210, 220, a), outline=(110, 150, 170, a))
                elif kind == "nail":
                    d.line([(ix - 40 * u * 2.0, gy + 6 * u * 2.0), (ix + 40 * u * 2.0, gy - 4 * u * 2.0)], fill=(110, 110, 120, a), width=max(2, int(7 * u * 2.0)))
                    d.ellipse([ix - 50 * u * 2.0, gy - 6 * u * 2.0, ix - 32 * u * 2.0, gy + 18 * u * 2.0], fill=(110, 110, 120, a))
                else:
                    d.chord([ix - 50 * u * 2.0, gy - 26 * u * 2.0, ix + 50 * u * 2.0, gy + 30 * u * 2.0], 0, 180, fill=(240, 210, 60, a), outline=(180, 150, 40, a))
            wpose = run_pose(t, 6)
            near = min(abs(walker - ix) for ix, _ in items)
            if near < 40 * u:
                wpose = _mix(wpose, _LIFT, 1 - near / (40 * u))
            self.fig(im, walker, gy, wpose, 1.5, col=ink, alpha=cty); d = ImageDraw.Draw(im, "RGBA")
        return self.finish(im, glow, col=(255, 232, 160), blur=28, t=t)


# ------------------------------------------------------------------------------------------------ 5
class SwornOath(Stage):
    """Dark hall. On the left a man stands before his tall tower of glowing deed-blocks and points at a man
    sitting with his head down on the right; a red tint on "swear". On "reply" the light drops and a deep
    tremor shakes the frame. On "wiped" the sitting man rises in a gold glow while the blocks of the
    swearer's tower crack, fall and fade to ash, and the swearer sinks to his knees.
    Beats: hook, swear, reply, wiped, explain, cta."""
    text_y = 0.24
    text_zone = (0.165, 0.43)
    ambience = "night_room"

    def build(self):
        w, h, u, rng = self.w, self.h, self.u, self.rng
        self.base = vgrad(w, h, [(0, (12, 10, 18)), (0.6, (28, 22, 34)), (0.84, (40, 30, 40)), (0.841, (22, 16, 20)), (1, (14, 10, 12))])
        self.gy = h * 0.84
        self.blocks = [(w * 0.14 + rng.uniform(-6, 6) * u, k) for k in range(9)]
        self.fall_dir = [rng.uniform(-1, 1) for _ in range(9)]

    def frame(self, t):
        w, h, u = self.w, self.h, self.u
        T = _T(self, ("hook", "swear", "reply", "wiped", "explain", "cta"))
        im = to_img(self.base); d = ImageDraw.Draw(im, "RGBA")
        glow = Image.new("L", (w, h), 0); dg = ImageDraw.Draw(glow)
        gy = self.gy
        trem = 8 * u * math.sin(t * 40) * (1 - _k(t, T["reply"] + 1.4, 0.6)) if T["reply"] < t < T["reply"] + 2.0 else 0.0
        d.rectangle([0, gy, w, gy + 8 * u], fill=(70, 56, 60, 255))
        # tower of deeds
        wp = _bd(self, "wiped")
        for (bx, k), fdir in zip(self.blocks, self.fall_dir):
            y1 = gy - k * 54 * u
            fall = _k(t, T["wiped"] + 0.8 + (8 - k) * wp * 0.05, 0.9)
            bx2 = bx + trem + fdir * 200 * u * fall
            y = y1 + fall * (gy - y1 + 60 * u) - math.sin(fall * math.pi) * 40 * u
            a = int(255 * (1 - _k(t, T["wiped"] + 1.6 + (8 - k) * wp * 0.05, 0.8)))
            if a <= 0:
                continue
            col = (int(lerp(240, 120, fall)), int(lerp(200, 110, fall)), int(lerp(110, 110, fall)), a)
            d.rounded_rectangle([bx2 - 56 * u, y - 50 * u, bx2 + 56 * u, y], radius=int(8 * u), fill=col)
            if fall < 0.3:
                dg.rectangle([bx2 - 60 * u, y - 54 * u, bx2 + 60 * u, y + 4 * u], fill=int(80 * (1 - fall)))
            if fall > 0:
                d.line([(bx2 - 20 * u, y - 50 * u), (bx2, y - 25 * u), (bx2 - 10 * u, y)], fill=(60, 40, 30, a), width=max(2, int(4 * u)))
        # the swearer
        sx = w * 0.36 + trem
        point = _k(t, T["hook"] + 0.6, 0.5) * (1 - _k(t, T["wiped"] + 1.0, 0.6))
        kneel = _k(t, T["wiped"] + 2.0, 0.9)
        spose = _mix(_mix(POSES["stand"], _POSE_POINT, point), POSES["kneel"], kneel)
        red = _k(t, T["swear"], 0.6) * (1 - _k(t, T["reply"] + 0.4, 0.8))
        scol = (int(lerp(220, 240, red)), int(lerp(210, 120, red)), int(lerp(200, 110, red)))
        self.fig(im, sx, gy, spose, 1.65, col=scol); d = ImageDraw.Draw(im, "RGBA")
        if red > 0:
            d.rectangle([0, 0, w, h], fill=(140, 20, 20, int(45 * red)))
        # the one judged: sitting, then rises forgiven
        rx = w * 0.74 + trem
        rise = _k(t, T["wiped"] + 0.2, 1.0)
        rpose = _mix(POSES["sit_sad"], POSES["stand"], rise)
        fg = _k(t, T["wiped"], 0.9)
        if fg > 0:
            dg.ellipse([rx - 250 * u, gy - 540 * u, rx + 250 * u, gy + 40 * u], fill=int(210 * fg))
        self.fig(im, rx, gy, rpose, 1.6, col=(int(lerp(150, 250, fg)), int(lerp(146, 236, fg)), int(lerp(160, 200, fg))), flip=True); d = ImageDraw.Draw(im, "RGBA")
        # the drop of light on the reply
        dim = _k(t, T["reply"], 0.4) * (1 - _k(t, T["wiped"], 0.5))
        if dim > 0:
            d.rectangle([0, 0, w, h], fill=(0, 0, 0, int(70 * dim)))
        return self.finish(im, glow, col=(255, 210, 140), blur=28, t=t)


BATCH7 = {"ashes_wind": AshesWind, "desert_camel": DesertCamel, "debt_ledger": DebtLedger, "thorn_road": ThornRoad, "sworn_oath": SwornOath}
