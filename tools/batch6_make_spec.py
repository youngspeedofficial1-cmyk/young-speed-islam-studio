import json, re
H=json.load(open('/home/claude/hadith_data/tirmidhi.json')); H=H['hadiths'] if isinstance(H,dict) else H
AR=re.sub(r'\s*\n\s*',' ',[h for h in H if h['idInBook']==2709][0]['arabic'])
NAR=[l.get("say_en") for l in json.load(open('/tmp/ysis/scripts/bitaqah_en.json'))['videos'][0]['lines']]
R="Jami` at-Tirmidhi 2639"
src={"ref":R,"url":"https://sunnah.com/tirmidhi:2639","grade":"sahih (Darussalam; al-Albani); at-Tirmidhi: hasan gharib; also Ibn Majah 4300",
     "wording":"English per sunnah.com (Darussalam)","arabic":AR,"arabic_source":"AhmedBaset/hadith-json","checked":"2026-12-09"}
lines=[
 dict(text="One man. Called before all of creation. 😨", text2="ایک آدمی… ساری مخلوق کے سامنے", beat="hook", mood="question", sfx="hit", amb=["wind@-22","murmur@-26"], claim="interpretation"),
 dict(text="The Prophet ﷺ said: “{Ninety-nine} scrolls will be laid out for him, each scroll is as far as the eye can see.”", text2="”اس کے سامنے {ننانوے} دفتر پھیلائے جائیں گے، ہر دفتر حدِ نگاہ تک“", beat="said", mood="heavy", amb=["whoosh@-12+1.0","murmur@-28"],
      text0="فَيَنْشُرُ عَلَيْهِ تِسْعَةً وَتِسْعِينَ سِجِلاًّ كُلُّ سِجِلٍّ مِثْلُ مَدِّ الْبَصَرِ", text0_ref=R),
 dict(text="“Do you deny any of this? Have those who recorded this wronged you?” He will say: “No, O Lord!”", text2="”کیا تم اس میں سے کسی چیز کا انکار کرتے ہو؟“ … ”نہیں، اے میرے رب!“", beat="deny", speak=False, silent_dur=4.2, hold=4.4, mood="heavy", sfx="heart", amb=["wind@-20"],
      text0="أَتُنْكِرُ مِنْ هَذَا شَيْئًا أَظَلَمَكَ كَتَبَتِي الْحَافِظُونَ فَيَقُولُ لاَ يَا رَبِّ", text0_ref=R),
 dict(text="“Rather you have a {good deed} with us, so you shall not be wronged today.”", text2="”کیوں نہیں، ہمارے پاس تمہاری ایک {نیکی} ہے، آج تم پر ظلم نہیں ہوگا“", beat="good", mood="hope", sfx="rise",
      text0="بَلَى إِنَّ لَكَ عِنْدَنَا حَسَنَةً فَإِنَّهُ لاَ ظُلْمَ عَلَيْكَ الْيَوْمَ", text0_ref=R),
 dict(text="“Then He will bring out a card (Bitaqah); on it will be: ‘I testify to {La Ilaha Illallah}, and I testify that Muhammad is His servant and Messenger.’”", text2="”پھر ایک {پرچی} نکالی جائے گی جس پر کلمۂ شہادت لکھا ہوگا“", beat="card", mood="hope", zone_end=0.44,
      text0="فَتَخْرُجُ بِطَاقَةٌ فِيهَا أَشْهَدُ أَنْ لاَ إِلَهَ إِلاَّ اللَّهُ وَأَشْهَدُ أَنَّ مُحَمَّدًا عَبْدُهُ وَرَسُولُهُ", text0_ref=R),
 dict(text="“…the scrolls will be light, and the card will be {heavy}, nothing is heavier than the Name of Allah.”", text2="”دفتر ہلکے ہو جائیں گے اور پرچی {بھاری}، اللہ کے نام کے مقابلے میں کوئی چیز بھاری نہیں“", beat="scale", mood="firm", zone_end=0.44, amb=["drop@-10+1.4"],
      text0="فَطَاشَتِ السِّجِلاَّتُ وَثَقُلَتِ الْبِطَاقَةُ فَلاَ يَثْقُلُ مَعَ اسْمِ اللَّهِ شَيْءٌ", text0_ref=R, sub="(Jami` at-Tirmidhi 2639)", hold=0.6),
 dict(text="Say it sincerely, and live by it. Comment: La ilaha illallah 🤍", text2="سچے دل سے کہیں اور اس پر جئیں۔ کمنٹ کریں: لا الہ الا اللہ", beat="cta", mood="soft", claim="interpretation"),
 dict(text="Follow for a daily reminder 🤍", text2="روزانہ یاد دہانی کے لیے فالو کریں", beat="follow", mood="soft", claim="interpretation", hold=1.2)]
for ln, say in zip(lines, NAR):
    ln["scene"]="bitaqah"
    if say: ln["say"]=say
spec={"voice_lang":"en","text_lang":"en","text2_lang":"ur","voice_engine":"clips","clips_dir":"clips","clip_mood_pitch":False,"sfx":"dramatic",
 "voice_note":"English: en-US-AndrewNeural -16% via the GitHub edge-tts relay; no character voices",
 "murmur_clips":["clips/bg/bg_elder_01.wav","clips/bg/bg_young_02.wav","clips/bg/bg_middle_02.wav","clips/bg/bg_woman_00.wav","clips/bg/bg_woman_01.wav"],
 "name":"bitaqah_en","theme":"dark","hook_type":"bold_claim","style":"premium_cinematic",
 "topic":"the hadith of the card: 99 scrolls of sins outweighed by the shahada (Tirmidhi 2639)","title":"99 Scrolls vs 1 Card",
 "thumb_title":"Heavier Than {99} Scrolls","thumb_title_ur":"ننانوے دفتر… اور ایک پرچی","thumb_t":25.6,"thumb_y":0.30,
 "hashtags":["#islamicreminder","#hadith","#judgmentday","#mercy","#tawheed","#sunnah","#muslim"],
 "ai_disclosure":"not needed (animated stick figures, stock TTS narration, no music)",
 "sources":[src],"lines":lines}
json.dump({"videos":[spec]},open("/home/claude/urdu_status/v2/videos_bitaqah_en.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
