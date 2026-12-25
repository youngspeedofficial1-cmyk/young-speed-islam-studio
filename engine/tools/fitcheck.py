"""Fast text-fit check (seconds, no render): python tools/fitcheck.py videos_x.json
Prints each line that would not fit its scene's text zone, and the zone_end it would need."""
import sys, json, os, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import urdu_reels as R
spec = json.load(open(sys.argv[1], encoding="utf-8"))["videos"][0]
R.TEXT_LANG = spec.get("text_lang", R.TEXT_LANG) if hasattr(R, "TEXT_LANG") else None
lang2 = spec.get("text2_lang") or "ur"
ok = True
for i, ln in enumerate(spec["lines"]):
    sc_ = R.SCENES[ln["scene"]]
    z0, z1 = [int(R.H * v) for v in getattr(sc_, "text_zone", R.TEXT_ZONE)]
    if ln.get("zone_end"):
        z1 = int(R.H * ln["zone_end"])
    s_ = R.FIT_SCALES[-1]
    c1 = R.Caption(ln, scale=s_)
    c2 = R.Caption(ln, lang=ln.get("text2_lang", lang2), scale=R.SECOND_SCALE * s_, key="text2") if ln.get("text2") else None
    c0 = R.Caption(ln, lang="ar", scale=R.ARABIC_TOP_SCALE * s_, key="text0") if ln.get("text0") else None
    block = ((c0.content_h + R.ARABIC_TOP_GAP) if c0 else 0) + c1.content_h + ((R.SECOND_GAP + c2.content_h) if c2 else 0)
    if block > z1 - z0:
        ok = False
        print(f"line {i+1} ({ln.get('beat')}): {int(block)} px > {z1-z0} px  -> needs zone_end >= {(z0 + block + 4) / R.H:.3f}")
# missing glyphs in the Urdu row (Nastaliq) and the main row
from fontTools.ttLib import TTFont
FD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
cm = set(TTFont(os.path.join(FD, "NotoNastaliqUrdu.ttf")).getBestCmap())
for i, ln in enumerate(spec["lines"]):
    bad = sorted({c for c in ln.get("text2", "") if ord(c) > 127 and ord(c) not in cm and not (0x1F000 <= ord(c) <= 0x1FAFF)})
    if bad:
        ok = False
        print(f"line {i+1}: Urdu font lacks {''.join(bad)}  -> normalise with unicodedata.normalize('NFKC', ...)")
cm_en = set(TTFont(os.path.join(FD, "Lora.ttf")).getBestCmap())
for i, ln in enumerate(spec["lines"]):
    t_ = re.sub(r"[{}]", "", ln.get("text", ""))
    bad = sorted({c for c in t_ if ord(c) > 127 and ord(c) not in cm_en and not (0x1F000 <= ord(c) <= 0x1FAFF) and not (0x2600 <= ord(c) <= 0x27BF) and c not in "ﷺ️" and not (0x0590 <= ord(c) <= 0x08FF or 0xFB1D <= ord(c) <= 0xFEFF)})
    if bad:
        ok = False
        print(f"line {i+1}: English font lacks {''.join(bad)}  -> use plain letters")
print("FIT OK" if ok else "FIT: fix the lines above")
