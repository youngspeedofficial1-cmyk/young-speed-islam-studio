"""stills.py SCENE beat:dur,... t1,t2,...  -> /home/claude/stills/<scene>.jpg (local time; first beat starts at 3.0)"""
import sys; sys.path.insert(0, "/home/claude/urdu_status/v2")
import urdu_reels as R
from PIL import Image
name, beats, ts = sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3].split(",")]
sc = R.SCENES[name](R.W, R.H, seed=100)
items, t0 = [], 3.0
for b in beats.split(","):
    k, dur = b.split(":"); items.append((t0, float(dur), {"beat": k})); t0 += float(dur)
sc.set_timeline(items)
ims = [sc.frame(t).convert("RGB").resize((360, 640)) for t in ts]
sheet = Image.new("RGB", (360 * len(ims), 640))
for i, im in enumerate(ims): sheet.paste(im, (360 * i, 0))
import os; os.makedirs("/home/claude/stills", exist_ok=True); sheet.save(f"/home/claude/stills/{name}.jpg", quality=85)
print([f"{t}" for t in ts])
