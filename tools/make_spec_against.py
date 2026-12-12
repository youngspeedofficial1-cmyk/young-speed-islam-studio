import json, re
B=json.load(open('/home/claude/hadith_data/bukhari.json'))['hadiths']
AR=re.sub(r'\s*\n\s*',' ',[h for h in B if h['idInBook']==2146][0]['arabic'])
NAR=[l.get("say_en") for l in json.load(open('/tmp/ysis/scripts/three_against_en.json'))['videos'][0]['lines']]
R="Sahih al-Bukhari 2227"
src={"ref":R,"url":"https://sunnah.com/bukhari:2227","grade":"sahih (Bukhari; also 2270)","wording":"English per sunnah.com (Muhsin Khan)",
     "arabic":AR,"arabic_source":"AhmedBaset/hadith-json","checked":"2026-12-12"}
bg=lambda c,at,pan=0.0,gain=-3.0: {"clip":f"clips/bg/{c}.wav","at":at,"pan":pan,"gain":gain}
lines=[
 dict(text="3 people Allah Himself will be against on the Day of Judgment 😨", text2="تین لوگ… جن کے خلاف قیامت کے دن خود اللہ ہوگا", beat="hook", mood="question", sfx="hit", amb=["whoosh@-12"], claim="interpretation"),
 dict(text="The Prophet ﷺ said: “Allah says, ‘I will be {against} three persons on the Day of Resurrection…’”", text2="”اللہ فرماتا ہے: قیامت کے دن تین لوگوں کا میں {خود مخالف} ہوں گا…“", beat="said", mood="heavy",
      text0="قَالَ اللَّهُ ثَلاَثَةٌ أَنَا خَصْمُهُمْ يَوْمَ الْقِيَامَةِ", text0_ref=R),
 dict(text="#1 “One who makes a covenant in My Name, but he proves {treacherous}.”", text2="۱۔ ”جو میرے نام پر عہد کرے، پھر {دھوکہ} دے“", label="a promise in Allah's name, broken", beat="one", mood="firm", sfx="hit", amb=["whoosh@-14+4.3","thud@-10+5.25"], hold=6.2,
      text0="رَجُلٌ أَعْطَى بِي ثُمَّ غَدَرَ", text0_ref=R),
 dict(text="#2 “One who sells a {free person} (as a slave) and eats the price,”", text2="۲۔ ”جو کسی {آزاد انسان} کو بیچ کر اس کی قیمت کھائے“", label="selling a free person", beat="two", mood="firm", sfx="hit", amb=["thud@-10+4.65"], hold=5.6,
      text0="وَرَجُلٌ بَاعَ حُرًّا فَأَكَلَ ثَمَنَهُ", text0_ref=R),
 dict(text="#3 “And one who employs a laborer and gets the full work done by him but does not pay him his {wages}.”", text2="۳۔ ”جو مزدور سے پورا کام لے اور اس کی {مزدوری} نہ دے“", label="not paying the worker", beat="three", mood="firm", sfx="hit", amb=["thud@-10+9.45","street@-30"], hold=10.4,
      text0="وَرَجُلٌ اسْتَأْجَرَ أَجِيرًا فَاسْتَوْفَى مِنْهُ، وَلَمْ يُعْطِ أَجْرَهُ", text0_ref=R, sub="(Sahih al-Bukhari 2227)", bg=[bg("bgx_youngm_07", 8.2, 0.3)], zone_end=0.44),
 dict(text="Which one is most common today? Comment 1, 2 or 3 👇", text2="آج سب سے عام کون سا ہے؟ کمنٹ کریں: ۱، ۲ یا ۳", beat="cta", mood="soft", claim="interpretation"),
 dict(text="Follow & Subscribe for a daily reminder 🤍", text2="روزانہ یاد دہانی کے لیے فالو اور سبسکرائب کریں", beat="end", mood="soft", claim="interpretation", hold=2.2, scene="end_screen")]
for ln, say in zip(lines, NAR):
    ln.setdefault("scene","three_against")
    if say: ln["say"]=say
spec={"voice_lang":"en","text_lang":"en","text2_lang":"ur","voice_engine":"clips","clips_dir":"clips","clip_mood_pitch":False,"sfx":"dramatic",
 "voice_note":"English: en-US-AndrewNeural -16% via the GitHub edge-tts relay; characters: OmniVoice designed voices",
 "name":"three_against_en","theme":"dark","hook_type":"number","style":"premium_cinematic",
 "topic":"three whom Allah will be against on the Day of Resurrection (Bukhari 2227, hadith qudsi)","title":"3 People Allah Will Be Against",
 "thumb_title":"Allah Will Be Against {3} People","thumb_title_ur":"تین لوگ جن کے خلاف اللہ ہوگا","thumb_t":4.5,"thumb_y":0.30,
 "hashtags":["#islamicreminder","#hadith","#judgmentday","#akhirah","#sunnah","#muslim","#islam"],
 "ai_disclosure":"not needed (animated stick figures, stock TTS narration, generic character voice, no music)",
 "murmur_clips":["clips/bg/bg_elder_01.wav","clips/bg/bg_young_02.wav","clips/bg/bg_middle_02.wav","clips/bg/bg_woman_00.wav","clips/bg/bg_woman_01.wav"],
 "sources":[src],"lines":lines}
json.dump({"videos":[spec]},open("/home/claude/urdu_status/v2/videos_three_against_en.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
