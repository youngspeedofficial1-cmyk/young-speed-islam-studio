import json, re
M=json.load(open('/home/claude/hadith_data/muslim.json'))['hadiths']
AR=re.sub(r'\s*\n\s*',' ',[h for h in M if h['idInBook']==202][0]['arabic'])
NAR=[l.get("say_en") for l in json.load(open('/tmp/ysis/scripts/three_unseen2_en.json'))['videos'][0]['lines']]
R="Sahih Muslim 107"
src={"ref":R,"url":"https://sunnah.com/muslim:107","grade":"sahih (Muslim)","wording":"English per sunnah.com (Abdul Hamid Siddiqui)",
     "arabic":AR,"arabic_source":"AhmedBaset/hadith-json","checked":"2026-12-15"}
bg=lambda c,at,pan=0.0,gain=-3.0: {"clip":f"clips/bg/{c}.wav","at":at,"pan":pan,"gain":gain}
lines=[
 dict(text="Part 2: 3 MORE people Allah will not speak to on the Day of Judgment 😨", text2="حصہ ۲: تین اور لوگ جن سے قیامت کے دن اللہ بات نہیں کرے گا", beat="hook", mood="question", sfx="hit", amb=["whoosh@-12"], claim="interpretation"),
 dict(text="The Prophet ﷺ said: “Three (are the persons) with whom Allah would neither {speak}, nor would He absolve them on the Day of Resurrection… and there is grievous torment for them”", text2="”تین لوگ جن سے قیامت کے دن اللہ نہ {بات} کرے گا، نہ انہیں پاک کرے گا“", beat="said", mood="heavy",
      text0="ثَلاَثَةٌ لاَ يُكَلِّمُهُمُ اللَّهُ يَوْمَ الْقِيَامَةِ وَلاَ يُزَكِّيهِمْ", text0_ref=R, zone_end=0.48),
 dict(text="#1 “the aged {adulterer}”", text2="۱۔ ”{زنا} کرنے والا بوڑھا“", label="an old man who commits zina", beat="one", mood="firm", sfx="hit", amb=["thud@-10+3.25"], hold=4.2,
      text0="شَيْخٌ زَانٍ", text0_ref=R),
 dict(text="#2 “the {liar} king”", text2="۲۔ ”{جھوٹا} بادشاہ“", label="a ruler who lies", beat="two", mood="firm", sfx="hit", amb=["thud@-10+4.35"], hold=5.3,
      text0="وَمَلِكٌ كَذَّابٌ", text0_ref=R, bg=[bg("bgx_middlem_04", 2.45, -0.3)]),
 dict(text="#3 “the {proud} destitute”", text2="۳۔ ”{تکبر} کرنے والا فقیر“", label="a poor man who is arrogant", beat="three", mood="firm", sfx="hit", amb=["thud@-10+4.45"], hold=5.4,
      text0="وَعَائِلٌ مُسْتَكْبِرٌ", text0_ref=R, sub="(Sahih Muslim 107)", bg=[bg("bgx_youngm_02", 3.0, -0.3)]),
 dict(text="Which one surprised you most? Comment 1, 2 or 3 👇", text2="کس نے آپ کو سب سے زیادہ حیران کیا؟ کمنٹ کریں: ۱، ۲ یا ۳", beat="cta", mood="soft", claim="interpretation"),
 dict(text="Follow & Subscribe for a daily reminder 🤍", text2="روزانہ یاد دہانی کے لیے فالو اور سبسکرائب کریں", beat="end", mood="soft", claim="interpretation", hold=2.2, scene="end_screen")]
for ln, say in zip(lines, NAR):
    ln.setdefault("scene","three_unseen2")
    if say: ln["say"]=say
spec={"voice_lang":"en","text_lang":"en","text2_lang":"ur","voice_engine":"clips","clips_dir":"clips","clip_mood_pitch":False,"sfx":"dramatic",
 "voice_note":"English: en-US-AndrewNeural -16% via the GitHub edge-tts relay; characters: OmniVoice designed voices",
 "name":"three_unseen2_en","theme":"dark","hook_type":"number","style":"premium_cinematic",
 "topic":"Part 2: three Allah will not speak to (Muslim 107): the aged adulterer, the liar king, the proud destitute","title":"3 MORE People Allah Will Not Speak To",
 "thumb_title":"3 MORE People Allah {Won't} Speak To","thumb_title_ur":"حصہ ۲: تین اور لوگ","thumb_t":4.5,"thumb_y":0.30,
 "hashtags":["#islamicreminder","#hadith","#judgmentday","#akhirah","#sunnah","#muslim","#islam"],
 "ai_disclosure":"not needed (animated stick figures, stock TTS narration, generic character voices, no music)",
 "sources":[src],"lines":lines}
json.dump({"videos":[spec]},open("/home/claude/urdu_status/v2/videos_three_unseen2_en.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
