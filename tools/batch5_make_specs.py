import json, re
B=json.load(open('/home/claude/hadith_data/bukhari.json')); B=B['hadiths'] if isinstance(B,dict) else B
M=json.load(open('/home/claude/hadith_data/muslim.json')); M=M['hadiths'] if isinstance(M,dict) else M
QA=json.load(open('/home/claude/urdu_status/v2/data/quran/tanzil_simple.json'))
QE=json.load(open('/home/claude/urdu_status/v2/data/quran/english_saheeh.json'))
QU=json.load(open('/home/claude/urdu_status/v2/data/quran/urdu_junagarhi.json'))
def ar(hs, i): return re.sub(r'\s*\n\s*', ' ', [h for h in hs if h['idInBook'] == i][0]['arabic'])
def verse(Q, s, v):
    x = Q[str(s)]
    e = x[str(v)] if isinstance(x, dict) else x[v - 1]
    t = e["text"] if isinstance(e, dict) else e
    t = re.sub(r"^\(\d+\)\s*", "", t)
    return re.sub(r"\[\d+\]", "", t).strip()
def src(ref, url, grade, wording, arabic):
    return {"ref": ref, "url": url, "grade": grade, "wording": wording, "arabic": arabic, "arabic_source": "AhmedBaset/hadith-json", "checked": "2026-12-04"}
def bg(name, at, pan=0.0, gain=-4.0): return {"clip": f"clips/bg/{name}.wav", "at": at, "pan": pan, "gain": gain}
NAR = {}
for n in ("word_chasm_en", "three_judged_en", "atom_pride_en", "wet_grain_en", "two_roads_en"):
    NAR[n] = [l.get("say_en") for l in json.load(open(f"/home/claude/young-speed-islam-studio/scripts/{n}.json"))["videos"][0]["lines"]]
COMMON = {"voice_lang": "en", "text_lang": "en", "text2_lang": "ur", "voice_engine": "clips", "clips_dir": "clips", "clip_mood_pitch": False,
          "sfx": "dramatic", "thumb_y": 0.30, "voice_note": "English: en-US-AndrewNeural -16% via the GitHub edge-tts relay; characters: OmniVoice designed voices",
          "murmur_clips": ["clips/bg/bg_elder_01.wav", "clips/bg/bg_young_02.wav", "clips/bg/bg_middle_02.wav", "clips/bg/bg_woman_00.wav", "clips/bg/bg_woman_01.wav"]}
V = []
# ---------------- 1
R1, R2 = "Sahih al-Bukhari 6477", "Sahih Muslim 2988"
import unicodedata
qa, qe, qu = verse(QA, 50, 18), verse(QE, 50, 18), unicodedata.normalize("NFKC", verse(QU, 50, 18))
V.append(dict(name="word_chasm_en", scene="word_chasm", theme="dark", hook_type="bold_claim", style="premium_cinematic",
  topic="a word said thoughtlessly drops a person into the Fire (Bukhari 6477, Muslim 2988; Qaf 50:18)", title="One Word",
  thumb_title="One {Word} Can Drop You", thumb_title_ur="ایک بات… جو آگ میں گرا دے", thumb_t=11.5,
  hashtags=["#islamicreminder", "#hadith", "#tongue", "#speakgood", "#akhirah", "#sunnah", "#muslim"],
  sources=[src(R1, "https://sunnah.com/bukhari:6477", "sahih (agreed upon)", "English per sunnah.com Riyad as-Salihin 1514 (Bukhari & Muslim)", ar(B, 6238)),
           src(R2, "https://sunnah.com/muslim:2988a", "sahih (Muslim)", "Arabic of Muslim's wording (east and west)", ar(M, 7296))],
  lines=[
   dict(text="One sentence. That's all it can take. 💬", text2="ایک جملہ… بس اتنا ہی کافی ہے", beat="hook", mood="question", sfx="hit", amb=["wind@-22"], claim="interpretation"),
   dict(text="The Prophet ﷺ said: “A person utters a word {thoughtlessly}…”", text2="”بندہ بغیر سوچے ایک {بات} کہہ دیتا ہے…“", beat="said", mood="neutral", amb=["wind@-22"],
        text0="إِنَّ الْعَبْدَ لَيَتَكَلَّمُ بِالْكَلِمَةِ مَا يَتَبَيَّنُ فِيهَا", text0_ref=R1),
   dict(text="“…and, as a result of this, he will fall down into the fire of Hell deeper than the distance between the {east and the west}.”", text2="”…اور اس کی وجہ سے آگ میں مشرق و مغرب کے فاصلے سے بھی {زیادہ گہرا} گر جاتا ہے“", beat="falls", mood="heavy", sfx="rise", amb=["wind@-16"],
        text0="يَنْزِلُ بِهَا فِي النَّارِ أَبْعَدَ مَا بَيْنَ الْمَشْرِقِ وَالْمَغْرِبِ", text0_ref=R2, sub="(Bukhari 6477, Muslim 2988)", zone_end=0.47),
   dict(text="A joke… a lie… a word in anger… 👀", text2="ایک مذاق… ایک جھوٹ… غصے کی ایک بات…", beat="flash", speak=False, silent_dur=4.8, hold=5.0, mood="heavy", claim="interpretation",
        amb=["murmur@-26"], bg=[bg("bgx_youngm_00", 0.25, -0.5), bg("bgx_youngm_01", 1.9, 0.0), bg("bgx_middlem_00", 3.3, 0.5, -3.0)]),
   dict(text=f"Allah says: “{qe}”", text2=f"”{qu}“", beat="record", mood="firm", quran="50:18", text0=qa, text0_quran="50:18", sub="(Qaf 50:18)"),
   dict(text="So think before you speak. Comment: “I will guard my tongue” 🤐", text2="بولنے سے پہلے سوچیں", beat="cta", mood="soft", claim="interpretation", hold=1.2)]))
# ---------------- 2
R = "Sahih Muslim 1905"
a1905 = ar(M, 4787)
V.append(dict(name="three_judged_en", scene="three_judged", theme="dark", hook_type="number", style="premium_cinematic",
  topic="the first three judged on the Day of Judgment: showing off (Muslim 1905)", title="The First Three Judged",
  thumb_title="The First {3} Judged", thumb_title_ur="سب سے پہلے جن تین کا فیصلہ ہوگا", thumb_t=17.0,
  hashtags=["#islamicreminder", "#hadith", "#riya", "#sincerity", "#judgmentday", "#sunnah", "#muslim"],
  sources=[src(R, "https://sunnah.com/muslim:1905a", "sahih (Muslim)", "English per sunnah.com (lines 1, 3, 6), hadithunlocked (scholar), HadeethEnc 8899 (generous)", a1905)],
  lines=[
   dict(text="3 people with great deeds… the first to be judged. 😨", text2="تین لوگ، بڑے اعمال… اور سب سے پہلے ان کا {فیصلہ}", beat="hook", mood="question", sfx="hit", claim="interpretation"),
   dict(text="The Prophet ﷺ said: “The first of men (whose case) will be decided on the Day of Judgment will be a man who died as a {martyr}.”", text2="”قیامت کے دن سب سے پہلے جس کا فیصلہ ہوگا وہ ایک {شہید} ہوگا“", beat="said", mood="neutral",
        text0="إِنَّ أَوَّلَ النَّاسِ يُقْضَى يَوْمَ الْقِيَامَةِ عَلَيْهِ رَجُلٌ اسْتُشْهِدَ", text0_ref=R),
   dict(text="People cheered them on… 👏", text2="لوگ ان کی واہ واہ کرتے تھے…", beat="flash", speak=False, silent_dur=4.4, hold=4.6, mood="neutral", claim="interpretation",
        amb=["clap@-16", "murmur@-24"], bg=[bg("bgx_middlem_02", 0.4, -0.5, -2.0), bg("bgx_youngf_00", 1.7, 0.0, -2.0), bg("bgx_elderm_00", 3.0, 0.5, -2.0)]),
   dict(text="“You fought that you might be called a “{brave} warrior”. And you were called so.”", text2="”تم اس لیے لڑے کہ تمہیں {بہادر} کہا جائے، اور کہا گیا“", beat="brave", mood="firm", amb=["drop@-12"],
        text0="وَلَكِنَّكَ قَاتَلْتَ لأَنْ يُقَالَ جَرِيءٌ فَقَدْ قِيلَ", text0_ref=R),
   dict(text="“You acquired knowledge so that it would be said that you were a {scholar}; and you read Qur'an so that it would be said that you were a reciter, and it was said.”", text2="”تم نے علم اس لیے سیکھا کہ تمہیں {عالم} کہا جائے“", beat="scholar", mood="firm", amb=["drop@-12"],
        text0="وَلَكِنَّكَ تَعَلَّمْتَ الْعِلْمَ لِيُقَالَ عَالِمٌ", text0_ref=R, zone_end=0.43),
   dict(text="“You did that so it would be said that you were {generous}, and that was said.”", text2="”تم نے اس لیے خرچ کیا کہ تمہیں {سخی} کہا جائے، اور کہا گیا“", beat="generous", mood="firm", amb=["drop@-12"],
        text0="وَلَكِنَّكَ فَعَلْتَ لِيُقَالَ هُوَ جَوَادٌ فَقَدْ قِيلَ", text0_ref=R),
   dict(text="“…he will be dragged with his face downward and cast into {Hell}.”", text2="”اسے منہ کے بل گھسیٹ کر {آگ} میں ڈال دیا جائے گا“", beat="dragged", mood="heavy", sfx="heart", amb=["fire@-18"],
        text0="ثُمَّ أُمِرَ بِهِ فَسُحِبَ عَلَى وَجْهِهِ حَتَّى أُلْقِيَ فِي النَّارِ", text0_ref=R, sub="(Sahih Muslim 1905)"),
   dict(text="Same deeds. Different intention. Who are you really doing it for? 🤍", text2="عمل وہی، نیت الگ… آپ کس کے لیے کر رہے ہیں؟", beat="cta", mood="soft", claim="interpretation", hold=1.2)]))
# ---------------- 3
R = "Sahih Muslim 91"
V.append(dict(name="atom_pride_en", scene="atom_pride", theme="light", hook_type="bold_claim", style="explainer",
  topic="an atom's weight of arrogance (Muslim 91)", title="An Atom of Arrogance",
  thumb_title="Smaller Than an {Atom}", thumb_title_ur="ذرہ برابر تکبر", thumb_t=26.0,
  hashtags=["#islamicreminder", "#hadith", "#arrogance", "#humility", "#heart", "#sunnah", "#muslim"],
  sources=[src(R, "https://sunnah.com/muslim:91a", "sahih (Muslim)", "English per IslamQA 9229 quoting Muslim 91", ar(M, 171))],
  lines=[
   dict(text="Something smaller than an {atom}… can keep you out of Paradise. 🔬", text2="ایک {ذرہ}… جو جنت سے روک دے", beat="hook", mood="question", sfx="hit", claim="interpretation"),
   dict(text="The Prophet ﷺ said: “No one who has an {atom's-weight} of arrogance in his heart will enter Paradise.”", text2="”جس کے دل میں {ذرہ برابر} تکبر ہو وہ جنت میں نہیں جائے گا“", beat="said", mood="firm",
        text0="لاَ يَدْخُلُ الْجَنَّةَ مَنْ كَانَ فِي قَلْبِهِ مِثْقَالُ ذَرَّةٍ مِنْ كِبْرٍ", text0_ref=R),
   dict(text="A man said, “O Messenger of Allah, what if a man likes his {clothes} and his shoes to look good?”", text2="”ایک شخص نے پوچھا: اگر کوئی اچھے {کپڑے} اور جوتے پسند کرے؟“", beat="asked", mood="question",
        text0="إِنَّ الرَّجُلَ يُحِبُّ أَنْ يَكُونَ ثَوْبُهُ حَسَنًا وَنَعْلُهُ حَسَنَةً", text0_ref=R),
   dict(text="He said, “Allah is Beautiful and loves {beauty}.”", text2="”اللہ خوبصورت ہے اور {خوبصورتی} کو پسند کرتا ہے“", beat="beauty", mood="hope",
        text0="إِنَّ اللَّهَ جَمِيلٌ يُحِبُّ الْجَمَالَ", text0_ref=R),
   dict(text="Sound familiar? 👀", text2="کیا یہ جانا پہچانا لگتا ہے؟", beat="flash", speak=False, silent_dur=4.6, hold=4.8, mood="heavy", claim="interpretation",
        bg=[bg("bgx_youngm_02", 0.3, -0.3), bg("bgx_youngm_03", 1.9, -0.3)]),
   dict(text="“Arrogance means {rejecting the truth} and looking down on people.”", text2="”تکبر {حق کو ٹھکرانا} اور لوگوں کو حقیر سمجھنا ہے“", beat="define", mood="firm",
        text0="الْكِبْرُ بَطَرُ الْحَقِّ وَغَمْطُ النَّاسِ", text0_ref=R, sub="(Sahih Muslim 91)"),
   dict(text="Check your heart today. Comment: “Ya Allah, make me humble” 🤲", text2="آج اپنا دل دیکھیں۔ کمنٹ کریں: یا اللہ مجھے عاجزی دے", beat="cta", mood="soft", claim="interpretation", hold=1.2)]))
# ---------------- 4
R = "Sahih Muslim 102"
V.append(dict(name="wet_grain_en", scene="wet_grain", theme="light", hook_type="question", style="animated_story",
  topic="the heap of grain with the wet part hidden: whoever cheats is not of us (Muslim 102)", title="What Was Underneath?",
  thumb_title="What Was {Underneath}?", thumb_title_ur="اوپر خشک… اندر کیا تھا؟", thumb_t=14.0,
  hashtags=["#islamicreminder", "#hadith", "#honesty", "#cheating", "#business", "#sunnah", "#muslim"],
  sources=[src(R, "https://sunnah.com/muslim:102", "sahih (Muslim)", "English per sunnah.com Bulugh al-Maram 7/45 (Muslim 102)", ar(M, 190))],
  lines=[
   dict(text="At the market… 🌾", text2="بازار میں…", beat="market", speak=False, silent_dur=3.8, hold=4.0, mood="neutral", claim="interpretation",
        amb=["murmur@-22", "birds@-24"], bg=[bg("bgx_middlem_01", 0.3, 0.4, -3.0), bg("bgx_youngf_01", 2.7, -0.4, -4.0)]),
   dict(text="The top looked perfect. But what was {underneath}? 🤔", text2="اوپر سے بالکل ٹھیک… مگر {اندر} کیا تھا؟", beat="hook", mood="question", sfx="hit", amb=["murmur@-26"], claim="interpretation"),
   dict(text="“Allah's Messenger (ﷺ) once came upon a heap of grain, and when he put his hand inside it, his fingers felt some {dampness}.”", text2="”رسول اللہ ﷺ غلے کے ڈھیر کے پاس سے گزرے، ہاتھ ڈالا تو انگلیوں کو {نمی} محسوس ہوئی“", beat="hand", mood="neutral", amb=["murmur@-28"],
        text0="مَرَّ عَلَى صُبْرَةِ طَعَامٍ فَأَدْخَلَ يَدَهُ فِيهَا فَنَالَتْ أَصَابِعُهُ بَلَلاً", text0_ref=R, zone_end=0.43),
   dict(text="He asked, “What is this, O owner of the grain?” He replied, “{Rain} had fallen on it, O Allah's Messenger.”", text2="”یہ کیا ہے؟“ اس نے کہا: ”اس پر {بارش} ہو گئی تھی“", beat="asked", mood="question", amb=["rain@-18"],
        text0="مَا هَذَا يَا صَاحِبَ الطَّعَامِ", text0_ref=R),
   dict(text="He said, “Why did you not put it (the damp part) on the top of the foodstuff so that people might {see} it?”", text2="”تم نے اسے اوپر کیوں نہ رکھا تاکہ لوگ {دیکھ} لیں؟“", beat="should", mood="firm",
        text0="أَفَلاَ جَعَلْتَهُ فَوْقَ الطَّعَامِ كَىْ يَرَاهُ النَّاسُ", text0_ref=R),
   dict(text="“Whoever {cheats} has nothing to do with me.”", text2="”جو {دھوکہ} دے، وہ مجھ سے نہیں“", beat="cheats", mood="heavy", sfx="hit",
        text0="مَنْ غَشَّ فَلَيْسَ مِنِّي", text0_ref=R, sub="(Sahih Muslim 102)", hold=0.8),
   dict(text="Hidden defects. Fake reviews. Copied answers. Be the same {inside} as outside. 🤍", text2="چھپے عیب، جھوٹے ریویو، نقل… اندر باہر ایک جیسے رہیں", beat="modern", mood="soft", claim="interpretation", hold=1.2)]))
# ---------------- 5
R = "Sahih al-Bukhari 6094"
V.append(dict(name="two_roads_en", scene="two_roads", theme="light", hook_type="question", style="explainer",
  topic="truthfulness leads to Paradise, lying leads to the Fire (Bukhari 6094)", title="Two Roads",
  thumb_title="Every Lie Is a {Step}", thumb_title_ur="ہر جھوٹ ایک قدم ہے", thumb_t=26.0,
  hashtags=["#islamicreminder", "#hadith", "#truth", "#lying", "#honesty", "#sunnah", "#muslim"],
  sources=[src(R, "https://sunnah.com/bukhari:6094", "sahih (agreed upon; also Muslim 2607)", "English per sunnah.com", ar(B, 5862))],
  lines=[
   dict(text="Every lie is a step. 🚶 Where does the road end?", text2="ہر جھوٹ ایک قدم ہے… راستہ کہاں ختم ہوتا ہے؟", beat="hook", mood="question", sfx="hit", amb=["wind@-24"], claim="interpretation"),
   dict(text="The Prophet ﷺ said: “Truthfulness leads to righteousness, and righteousness leads to {Paradise}.”", text2="”سچ نیکی کی طرف لے جاتا ہے، اور نیکی {جنت} کی طرف“", beat="truth", mood="hope", sfx="steps", amb=["birds@-22"],
        text0="إِنَّ الصِّدْقَ يَهْدِي إِلَى الْبِرِّ، وَإِنَّ الْبِرَّ يَهْدِي إِلَى الْجَنَّةِ", text0_ref=R),
   dict(text="“And a man keeps on telling the truth until he becomes a {truthful} person.”", text2="”آدمی سچ بولتا رہتا ہے یہاں تک کہ {سچا} بن جاتا ہے“", beat="truthful", mood="hope", amb=["birds@-24"],
        text0="وَإِنَّ الرَّجُلَ لَيَصْدُقُ حَتَّى يَكُونَ صِدِّيقًا", text0_ref=R),
   dict(text="“Just one small lie…” 👀", text2="”بس ایک چھوٹا سا جھوٹ…“", beat="flash", speak=False, silent_dur=4.0, hold=4.2, mood="heavy", claim="interpretation",
        bg=[bg("bgx_youngm_04", 0.3, -0.3), bg("bgx_youngm_05", 2.0, 0.3)]),
   dict(text="“Falsehood leads to Al-Fajur (i.e. wickedness, evil-doing), and Al-Fajur (wickedness) leads to the (Hell) {Fire}”", text2="”جھوٹ گناہ کی طرف لے جاتا ہے، اور گناہ {آگ} کی طرف“", beat="lie", mood="heavy", sfx="steps", amb=["fire@-20+1.0"],
        text0="وَإِنَّ الْكَذِبَ يَهْدِي إِلَى الْفُجُورِ، وَإِنَّ الْفُجُورَ يَهْدِي إِلَى النَّارِ", text0_ref=R),
   dict(text="“and a man may keep on telling lies till he is written before Allah, a {liar}.”", text2="”اور آدمی جھوٹ بولتا رہتا ہے یہاں تک کہ اللہ کے ہاں {جھوٹا} لکھ دیا جاتا ہے“", beat="liar", mood="firm", amb=["fire@-22"],
        text0="وَإِنَّ الرَّجُلَ لَيَكْذِبُ حَتَّى يُكْتَبَ عِنْدَ اللَّهِ كَذَّابًا", text0_ref=R, sub="(Sahih al-Bukhari 6094)"),
   dict(text="Which road are you on today? Comment: truth 🤍", text2="آج آپ کس راستے پر ہیں؟ کمنٹ کریں: سچ", beat="cta", mood="soft", claim="interpretation", hold=1.2, amb=["birds@-24"])]))
for v in V:
    sc = v.pop("scene")
    for ln, say in zip(v["lines"], NAR[v["name"]]):
        ln["scene"] = sc
        if say:
            ln["say"] = say
    spec = {**COMMON, **v}
    json.dump({"videos": [spec]}, open(f"/home/claude/urdu_status/v2/videos_{v['name']}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(v["name"], len(v["lines"]), "lines")
