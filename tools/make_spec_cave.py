import json
V="/home/claude/urdu_status/v2"
def v(f,s,a):
    Q=json.load(open(f'{V}/data/quran/{f}.json'));x=Q[str(s)];e=x[str(a)] if isinstance(x,dict) else x[a-1];return e['text'] if isinstance(e,dict) else e
NAR=[l.get("say_en") for l in json.load(open('/tmp/ysis/scripts/cave_sleepers_en.json'))['videos'][0]['lines']]
lines=[
 dict(text="They fell asleep in a cave… and woke up 309 years later 😮", text2="وہ ایک غار میں سوئے… اور ۳۰۹ سال بعد جاگے", beat="hook", mood="question", sfx="hit", amb=["wind@-22","steps@-20+0.6"] if False else ["wind@-22"], claim="interpretation"),
 dict(text="Allah says: “…when the youths retreated to the cave and said, “Our Lord, grant us from Yourself {mercy}…””", text2="”ان چند نوجوانوں نے جب غار میں پناه لی تو دعا کی کہ اے ہمارے پروردگار! ہمیں اپنے پاس سے {رحمت} عطا فرما…“", beat="youths", mood="hope", quran="18:10",
      text0="إِذْ أَوَى الْفِتْيَةُ إِلَى الْكَهْفِ فَقَالُوا رَبَّنَا آتِنَا مِن لَّدُنكَ رَحْمَةً", text0_quran="18:10", sub="(Al-Kahf 18:10)", zone_end=0.47),
 dict(text="“And you would think them awake, while they were {asleep}… while their dog stretched his forelegs at the entrance.”", text2="”آپ خیال کرتے کہ وه بیدار ہیں، حاﻻنکہ وه {سوئے} ہوئے تھے… ان کا کتا بھی چوکھٹ پر اپنے ہاتھ پھیلائے ہوئے تھا“", beat="asleep", mood="soft", quran="18:18", amb=["wind@-26"],
      text0="وَتَحْسَبُهُمْ أَيْقَاظًا وَهُمْ رُقُودٌ", text0_quran="18:18", sub="(Al-Kahf 18:18)", zone_end=0.47),
 dict(text="“And they remained in their cave for three hundred years and exceeded by {nine}.”", text2="”وه لوگ اپنے غار میں تین سو سال تک رہے اور {نو} سال اور زیاده گزارے“", beat="years", mood="firm", quran="18:25", amb=["whoosh@-14+0.2","birds@-26+1.0"],
      text0="وَلَبِثُوا فِي كَهْفِهِمْ ثَلَاثَ مِائَةٍ سِنِينَ وَازْدَادُوا تِسْعًا", text0_quran="18:25", sub="(Al-Kahf 18:25)", hold=6.0),
 dict(text="A few young men left everything to keep their {faith}… and Allah kept them safe for three centuries.", text2="چند نوجوانوں نے ایمان کی خاطر سب کچھ چھوڑا… اور اللہ نے تین صدیوں تک ان کی حفاظت کی", beat="explain", mood="hope", sfx="rise", claim="interpretation", amb=["birds@-24"]),
 dict(text="Their story is in Surah Al-Kahf. Read it this Friday. Comment: in sha Allah 🤍", text2="ان کا قصہ سورۃ الکہف میں ہے۔ اس جمعہ اسے پڑھیں", beat="cta", mood="soft", claim="interpretation", amb=["birds@-26"]),
 dict(text="Follow & Subscribe for a daily reminder 🤍", text2="روزانہ یاد دہانی کے لیے فالو اور سبسکرائب کریں", beat="end", mood="soft", claim="interpretation", hold=2.2, scene="end_screen")]
for ln, say in zip(lines, NAR):
    ln.setdefault("scene","cave_sleepers")
    if say: ln["say"]=say
spec={"voice_lang":"en","text_lang":"en","text2_lang":"ur","voice_engine":"clips","clips_dir":"clips","clip_mood_pitch":False,"sfx":"calm",
 "voice_note":"English: en-US-AndrewNeural -16% via the GitHub edge-tts relay; no character voices",
 "name":"cave_sleepers_en","theme":"dark","hook_type":"number","style":"quran_focused",
 "topic":"the People of the Cave: 309 years asleep (Al-Kahf 18:10, 18:18, 18:25)","title":"Asleep for 309 Years",
 "thumb_title":"Asleep for {309} Years","thumb_title_ur":"۳۰۹ سال کی نیند","thumb_t":24.95,"thumb_y":0.28,
 "hashtags":["#islamicreminder","#quran","#surahkahf","#quranstories","#friday","#muslim","#islam"],
 "ai_disclosure":"not needed (animated silhouettes, stock TTS narration, no music)",
 "layout_note":"new layout: Quran story cut-away scene (previous 4: pedestals, staircase, bead counter, mirrored panels)",
 "sources":[],"lines":lines}
import unicodedata
for ln in lines:
    if ln.get("text2"): ln["text2"] = unicodedata.normalize("NFKC", ln["text2"])
json.dump({"videos":[spec]},open(f"{V}/videos_cave_sleepers_en.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("ok")
