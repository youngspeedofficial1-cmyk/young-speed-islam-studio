import json, re, unicodedata
V="/home/claude/urdu_status/v2"
M=json.load(open('/home/claude/hadith_data/muslim.json'))['hadiths']
AR=re.sub(r'\s*\n\s*',' ',[h for h in M if h['idInBook']==6762][0]['arabic'])
NAR=[l.get("say_en") for l in json.load(open('/tmp/ysis/scripts/gratitude_plant_en.json'))['videos'][0]['lines']]
R="Sahih Muslim 2734"
lines=[
 dict(text="One word can make Allah increase what you have 🌱", text2="ایک لفظ… جس سے اللہ آپ کو اور زیادہ دیتا ہے", beat="hook", mood="question", sfx="hit", claim="interpretation", amb=["birds@-24"]),
 dict(text="Allah says: “If you are grateful, I will surely {increase} you [in favor]…”", text2="”اگر تم شکر گزاری کرو گے تو بیشک میں تمہیں {زیاده} دوں گا…“", beat="ayah", mood="hope", sfx="rise", quran="14:7", amb=["birds@-24"],
      text0="لَئِن شَكَرْتُمْ لَأَزِيدَنَّكُمْ", text0_quran="14:7", sub="(Ibrahim 14:7)"),
 dict(text="The Prophet ﷺ said: “Allah is {pleased} with His servant who says: Al-Hamdu lillah while taking a morsel of food and while drinking.”", text2="”اللہ اس بندے سے {راضی} ہوتا ہے جو کھا پی کر الحمد للہ کہے“", beat="hadith", mood="hope", zone_end=0.475, amb=["birds@-26"],
      text0="إِنَّ اللَّهَ لَيَرْضَى عَنِ الْعَبْدِ أَنْ يَأْكُلَ الأَكْلَةَ فَيَحْمَدَهُ عَلَيْهَا أَوْ يَشْرَبَ الشَّرْبَةَ فَيَحْمَدَهُ عَلَيْهَا", text0_ref=R, sub="(Sahih Muslim 2734)"),
 dict(text="Gratitude is not only a feeling. It is saying {Alhamdulillah} for the small things: a bite of food, a sip of water, a new morning ☀️", text2="شکر صرف احساس نہیں… چھوٹی چھوٹی نعمتوں پر الحمد للہ کہنا ہے", beat="explain", mood="soft", claim="interpretation", amb=["birds@-22"]),
 dict(text="What is one thing you are grateful for today? Comment below 👇", text2="آج آپ کس نعمت پر شکر گزار ہیں؟ کمنٹ کریں", beat="cta", mood="soft", claim="interpretation", amb=["birds@-24"]),
 dict(text="Follow & Subscribe for a daily reminder 🤍", text2="روزانہ یاد دہانی کے لیے فالو اور سبسکرائب کریں", beat="end", mood="soft", claim="interpretation", hold=2.2, scene="end_screen_light")]
for ln, say in zip(lines, NAR):
    ln.setdefault("scene","gratitude_plant")
    if say: ln["say"]=say
    if ln.get("text2"): ln["text2"]=unicodedata.normalize("NFKC", ln["text2"])
spec={"voice_lang":"en","text_lang":"en","text2_lang":"ur","voice_engine":"clips","clips_dir":"clips","clip_mood_pitch":False,"sfx":"calm",
 "voice_note":"English: en-US-AndrewNeural -16% via the GitHub edge-tts relay; no character voices",
 "name":"gratitude_plant_en","theme":"light","hook_type":"bold_claim","style":"nature_narration",
 "topic":"gratitude: if you are grateful I will increase you (Ibrahim 14:7); al-hamdu lillah for a bite and a sip (Muslim 2734)","title":"One Word That Brings More",
 "thumb_title":"One Word That Brings {More}","thumb_title_ur":"ایک لفظ جو نعمت بڑھا دے","thumb_t":27.0,"thumb_y":0.30,
 "hashtags":["#islamicreminder","#gratitude","#alhamdulillah","#quran","#hadith","#muslim","#islam"],
 "ai_disclosure":"not needed (animated, stock TTS narration, no music)",
 "layout_note":"new layout: growing-plant metaphor in a room (previous: cave story, mirrored panels, bead counter, staircase)",
 "sources":[{"ref":R,"url":"https://sunnah.com/muslim:2734a","grade":"sahih (Muslim)","wording":"English per sunnah.com (Abdul Hamid Siddiqui)","arabic":AR,"arabic_source":"AhmedBaset/hadith-json","checked":"2026-12-20"}],
 "lines":lines}
json.dump({"videos":[spec]},open(f"{V}/videos_gratitude_plant_en.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("ok")
