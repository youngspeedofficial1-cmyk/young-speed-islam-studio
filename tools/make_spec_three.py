import json, re
M=json.load(open('/home/claude/hadith_data/muslim.json'))['hadiths']
AR=re.sub(r'\s*\n\s*',' ',[h for h in M if h['idInBook']==199][0]['arabic'])
NAR=[l.get("say_en") for l in json.load(open('/tmp/ysis/scripts/three_unseen_en.json'))['videos'][0]['lines']]
R="Sahih Muslim 106"
src={"ref":R,"url":"https://sunnah.com/muslim:106a","grade":"sahih (Muslim)","wording":"English per sunnah.com (Abdul Hamid Siddiqui); plain labels from the sunnah.com chapter title",
     "arabic":AR,"arabic_source":"AhmedBaset/hadith-json","checked":"2026-12-12"}
bg=lambda c,at,pan=0.0,gain=-3.0: {"clip":f"clips/bg/{c}.wav","at":at,"pan":pan,"gain":gain}
lines=[
 dict(text="3 people Allah will not even look at on the Day of Judgment 😨", text2="تین لوگ… جن کی طرف قیامت کے دن اللہ دیکھے گا بھی نہیں", beat="hook", mood="question", sfx="hit", amb=["whoosh@-12"], claim="interpretation"),
 dict(text="The Prophet ﷺ said: “Three are the (persons) with whom Allah would neither speak on the Day of Resurrection, nor would {look at them}…”", text2="”تین لوگ ایسے ہیں جن سے قیامت کے دن اللہ نہ بات کرے گا، نہ ان کی طرف {دیکھے گا}…“", beat="said", mood="heavy",
      text0="ثَلاَثَةٌ لاَ يُكَلِّمُهُمُ اللَّهُ يَوْمَ الْقِيَامَةِ وَلاَ يَنْظُرُ إِلَيْهِمْ", text0_ref=R, zone_end=0.47),
 dict(text="#1 “The {dragger} of lower garment”", text2="۱۔ ”تہبند {لٹکانے} والا“", label="garment hanging below the ankles", beat="one", mood="firm", sfx="hit", amb=["thud@-10+3.25"], hold=4.2,
      text0="الْمُسْبِلُ", text0_ref=R),
 dict(text="#2 “The {recounter} of obligation”", text2="۲۔ ”{احسان} جتانے والا“", label="reminding others of one's gift", beat="two", mood="firm", sfx="hit", amb=["thud@-10+5.05"], hold=6.0,
      text0="وَالْمَنَّانُ", text0_ref=R, bg=[bg("bgx_middlem_03", 3.25, -0.3)]),
 dict(text="#3 “The seller of goods by {false oath}”", text2="۳۔ ”{جھوٹی قسم} سے مال بیچنے والا“", label="selling goods by means of a false oath", beat="three", mood="firm", sfx="hit", amb=["thud@-10+5.85","murmur@-28"], hold=6.8,
      text0="وَالْمُنَفِّقُ سِلْعَتَهُ بِالْحَلِفِ الْكَاذِبِ", text0_ref=R, sub="(Sahih Muslim 106)", bg=[bg("bgx_youngm_06", 3.95, -0.3)]),
 dict(text="Which one do people take lightly today? Comment 1, 2 or 3 👇", text2="آج لوگ کسے ہلکا سمجھتے ہیں؟ کمنٹ کریں: ۱، ۲ یا ۳", beat="cta", mood="soft", claim="interpretation"),
 dict(text="Follow & Subscribe for a daily reminder 🤍", text2="روزانہ یاد دہانی کے لیے فالو اور سبسکرائب کریں", beat="end", mood="soft", claim="interpretation", hold=2.2, scene="end_screen")]
for ln, say in zip(lines, NAR):
    ln.setdefault("scene","three_unseen")
    if say: ln["say"]=say
spec={"voice_lang":"en","text_lang":"en","text2_lang":"ur","voice_engine":"clips","clips_dir":"clips","clip_mood_pitch":False,"sfx":"dramatic",
 "voice_note":"English: en-US-AndrewNeural -16% via the GitHub edge-tts relay; characters: OmniVoice designed voices",
 "name":"three_unseen_en","theme":"dark","hook_type":"number","style":"premium_cinematic",
 "topic":"three whom Allah will not speak to or look at on the Day of Judgment (Muslim 106)","title":"3 People Allah Will Not Look At",
 "thumb_title":"Allah Won't Look At {3} People","thumb_title_ur":"تین لوگ جن کی طرف اللہ نہیں دیکھے گا","thumb_t":4.5,"thumb_y":0.30,
 "hashtags":["#islamicreminder","#hadith","#judgmentday","#akhirah","#sunnah","#muslim","#islam"],
 "ai_disclosure":"not needed (animated stick figures, stock TTS narration, generic character voices, no music)",
 "murmur_clips":["clips/bg/bg_elder_01.wav","clips/bg/bg_young_02.wav","clips/bg/bg_middle_02.wav","clips/bg/bg_woman_00.wav","clips/bg/bg_woman_01.wav"],
 "sources":[src],"lines":lines}
json.dump({"videos":[spec]},open("/home/claude/urdu_status/v2/videos_three_unseen_en.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
