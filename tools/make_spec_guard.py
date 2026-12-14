import json, re
B=json.load(open('/home/claude/hadith_data/bukhari.json'))['hadiths']
AR=re.sub(r'\s*\n\s*',' ',[h for h in B if h['idInBook']==2223][0]['arabic'])
QA=json.load(open('/home/claude/urdu_status/v2/data/quran/tanzil_simple.json'))
NAR=[l.get("say_en") for l in json.load(open('/tmp/ysis/scripts/night_guard_en.json'))['videos'][0]['lines']]
R="Sahih al-Bukhari 2311"
src={"ref":R,"url":"https://sunnah.com/bukhari:2311","grade":"sahih; in al-Bukhari as a mu'allaq report (from Uthman ibn al-Haytham), connected with a full chain by an-Nasa'i (al-Kubra) and others; also Bukhari 3275, 5010",
     "wording":"English per sunnah.com (Muhsin Khan)","arabic":AR,"arabic_source":"AhmedBaset/hadith-json","checked":"2026-12-14"}
lines=[
 dict(text="Shaytan himself revealed this… and the Prophet ﷺ said it was true 😮", text2="یہ بات شیطان نے خود بتائی… اور نبی ﷺ نے فرمایا یہ سچ ہے", beat="hook", mood="question", sfx="hit", amb=["wind@-22"], claim="interpretation"),
 dict(text="He said: “Whenever you go to bed, recite “Ayat-al-Kursi”… (If you do so), Allah will appoint a {guard} for you who will stay with you and no satan will come near you till morning.”", text2="”جب بستر پر جاؤ تو آیت الکرسی پڑھو… اللہ کی طرف سے ایک {نگہبان} تمہارے ساتھ رہے گا اور صبح تک کوئی شیطان قریب نہیں آئے گا“", beat="guard", mood="hope", sfx="rise", amb=["wind@-24"],
      text0="فَإِنَّكَ لَنْ يَزَالَ عَلَيْكَ مِنَ اللَّهِ حَافِظٌ وَلاَ يَقْرَبَنَّكَ شَيْطَانٌ حَتَّى تُصْبِحَ", text0_ref=R, zone_end=0.47),
 dict(text="The Prophet ﷺ said: “He really spoke the {truth}, although he is an absolute liar.”", text2="”اس نے تم سے {سچ} کہا، حالانکہ وہ بڑا جھوٹا ہے“", beat="truth", mood="firm",
      text0="أَمَا إِنَّهُ قَدْ صَدَقَكَ وَهُوَ كَذُوبٌ", text0_ref=R, sub="(Sahih al-Bukhari 2311)"),
 dict(text="It begins: “Allāh - there is no deity except Him, the Ever-Living, the Self-Sustaining. Neither drowsiness overtakes Him nor {sleep}.”", text2="”اللہ، اس کے سوا کوئی معبود نہیں، وہ زندہ ہے، سب کو تھامنے والا۔ اسے نہ اونگھ آتی ہے نہ {نیند}“", beat="ayah", mood="soft", quran="2:255",
      text0="اللَّهُ لَا إِلَٰهَ إِلَّا هُوَ الْحَيُّ الْقَيُّومُ لَا تَأْخُذُهُ سِنَةٌ وَلَا نَوْمٌ", text0_quran="2:255", sub="(Al-Baqarah 2:255)", zone_end=0.47),
 dict(text="Recite it tonight. And send this to someone before they sleep 🌙", text2="آج رات پڑھیں، اور سونے سے پہلے کسی کو بھیج دیں", beat="cta", mood="soft", claim="interpretation", amb=["birds@-24+2.0"]),
 dict(text="Follow & Subscribe for a daily reminder 🤍", text2="روزانہ یاد دہانی کے لیے فالو اور سبسکرائب کریں", beat="end", mood="soft", claim="interpretation", hold=2.2, scene="end_screen")]
for ln, say in zip(lines, NAR):
    ln.setdefault("scene","night_guard")
    if say: ln["say"]=say
spec={"voice_lang":"en","text_lang":"en","text2_lang":"ur","voice_engine":"clips","clips_dir":"clips","clip_mood_pitch":False,"sfx":"calm",
 "voice_note":"English: en-US-AndrewNeural -16% via the GitHub edge-tts relay; no character voices",
 "name":"night_guard_en","theme":"dark","hook_type":"bold_claim","style":"premium_cinematic",
 "topic":"Ayat al-Kursi before sleep: a guard from Allah until morning (Bukhari 2311; Al-Baqarah 2:255)","title":"A Guard Until Morning",
 "thumb_title":"Recite This {Before You Sleep}","thumb_title_ur":"سونے سے پہلے یہ پڑھیں","thumb_t":22.0,"thumb_y":0.30,
 "hashtags":["#islamicreminder","#ayatalkursi","#hadith","#beforesleep","#quran","#sunnah","#muslim"],
 "ai_disclosure":"not needed (animated, stock TTS narration, no music)",
 "sources":[src],"lines":lines}
json.dump({"videos":[spec]},open("/home/claude/urdu_status/v2/videos_night_guard_en.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
