import json, re
B=json.load(open('/home/claude/hadith_data/bukhari.json'))['hadiths']
AR=re.sub(r'\s*\n\s*',' ',[h for h in B if h['idInBook']==7154][0]['arabic'])
NAR=[l.get("say_en") for l in json.load(open('/tmp/ysis/scripts/sirat_en.json'))['videos'][0]['lines']]
R="Sahih al-Bukhari 7439"
src={"ref":R,"url":"https://sunnah.com/bukhari:7439","grade":"sahih (agreed upon; also Muslim 183)","wording":"English per sunnah.com (Muhsin Khan)",
     "arabic":AR,"arabic_source":"AhmedBaset/hadith-json","checked":"2026-12-10"}
lines=[
 dict(text="A bridge laid across Hell. How fast will you cross it? 😨", text2="جہنم پر ایک پل… آپ کتنی تیزی سے پار کریں گے؟", beat="hook", mood="question", sfx="hit", amb=["fire@-16","wind@-24"], claim="interpretation"),
 dict(text="The Prophet ﷺ said: “It is a {slippery} (bridge) on which there are clamps and (Hooks like) a thorny seed…”", text2="”وہ ایک {پھسلنے والا} پل ہے جس پر آنکڑے اور کانٹے ہیں…“", beat="said", mood="heavy", amb=["fire@-20"],
      text0="مَدْحَضَةٌ مَزِلَّةٌ، عَلَيْهِ خَطَاطِيفُ وَكَلاَلِيبُ وَحَسَكَةٌ", text0_ref=R),
 dict(text="“Some of the believers will cross the bridge as quickly as the {wink of an eye}, some others as quick as lightning, a strong wind, fast horses or she-camels.”", text2="”کچھ مومن {پلک جھپکنے} میں پار ہوں گے، کچھ بجلی، تیز ہوا، تیز گھوڑوں اور اونٹوں کی طرح“", beat="speeds", mood="hope", amb=["whoosh@-14+0.9","whoosh@-16+4.6","wind@-18+6.0"],
      text0="الْمُؤْمِنُ عَلَيْهَا كَالطَّرْفِ وَكَالْبَرْقِ وَكَالرِّيحِ وَكَأَجَاوِيدِ الْخَيْلِ وَالرِّكَابِ", text0_ref=R, zone_end=0.47),
 dict(text="“So some will be safe without any harm; some will be safe after receiving some scratches, and some will fall down into {Hell} (Fire).”", text2="”کچھ بالکل محفوظ، کچھ زخمی ہو کر بچ جائیں گے، اور کچھ {جہنم} میں گر پڑیں گے“", beat="outcomes", mood="heavy", amb=["fire@-14+6.5","drop@-12+6.2"],
      text0="فَنَاجٍ مُسَلَّمٌ وَنَاجٍ مَخْدُوشٌ وَمَكْدُوسٌ فِي نَارِ جَهَنَّمَ", text0_ref=R, zone_end=0.44),
 dict(text="“The last person will cross by being {dragged} (over the bridge).”", text2="”اور آخری شخص {گھسٹتا} ہوا پار ہوگا“", beat="last", mood="heavy", sfx="heart", amb=["fire@-20"],
      text0="حَتَّى يَمُرَّ آخِرُهُمْ يُسْحَبُ سَحْبًا", text0_ref=R, sub="(Sahih al-Bukhari 7439)", hold=0.6),
 dict(text="Your deeds will decide your speed. Comment: “Ya Allah, make it easy” 🤲", text2="آپ کے اعمال آپ کی رفتار طے کریں گے", beat="cta", mood="soft", claim="interpretation", amb=["birds@-28"]),
 dict(text="Follow & Subscribe for a daily reminder 🤍", text2="روزانہ یاد دہانی کے لیے فالو اور سبسکرائب کریں", beat="end", mood="soft", claim="interpretation", hold=2.2, scene="end_screen")]
for ln, say in zip(lines, NAR):
    ln.setdefault("scene","sirat")
    if say: ln["say"]=say
spec={"voice_lang":"en","text_lang":"en","text2_lang":"ur","voice_engine":"clips","clips_dir":"clips","clip_mood_pitch":False,"sfx":"dramatic",
 "voice_note":"English: en-US-AndrewNeural -16% via the GitHub edge-tts relay; no character voices",
 "name":"sirat_en","theme":"dark","hook_type":"question","style":"premium_cinematic",
 "topic":"crossing the bridge over Hell at different speeds (Bukhari 7439)","title":"How Fast Will You Cross?",
 "thumb_title":"How Fast Will You {Cross}?","thumb_title_ur":"آپ پل کتنی تیزی سے پار کریں گے؟","thumb_t":17.0,"thumb_y":0.28,
 "hashtags":["#islamicreminder","#hadith","#sirat","#judgmentday","#akhirah","#sunnah","#muslim"],
 "ai_disclosure":"not needed (animated stick figures, stock TTS narration, no music)",
 "sources":[src],"lines":lines}
json.dump({"videos":[spec]},open("/home/claude/urdu_status/v2/videos_sirat_en.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
