import json, re
B=json.load(open('/home/claude/hadith_data/bukhari.json'))['hadiths']; M=json.load(open('/home/claude/hadith_data/muslim.json'))['hadiths']
ar=lambda H,i: re.sub(r'\s*\n\s*',' ',[h for h in H if h['idInBook']==i][0]['arabic'])
nar=lambda n: [l.get("say_en") for l in json.load(open(f'/tmp/ysis/scripts/{n}.json'))['videos'][0]['lines']]
src=lambda ref,url,grade,wording,arabic: {"ref":ref,"url":url,"grade":grade,"wording":wording,"arabic":arabic,"arabic_source":"AhmedBaset/hadith-json","checked":"2026-12-15"}
bg=lambda c,at,pan=0.0,gain=-3.0: {"clip":f"clips/bg/{c}.wav","at":at,"pan":pan,"gain":gain}
END=dict(text="Follow & Subscribe for a daily reminder 🤍", text2="روزانہ یاد دہانی کے لیے فالو اور سبسکرائب کریں", beat="end", mood="soft", claim="interpretation", hold=2.2)
COMMON={"voice_lang":"en","text_lang":"en","text2_lang":"ur","voice_engine":"clips","clips_dir":"clips","clip_mood_pitch":False,"thumb_y":0.30,
        "voice_note":"English: en-US-AndrewNeural -16% via the GitHub edge-tts relay","ai_disclosure":"not needed (animated, stock TTS narration, generic character voices, no music)"}
def save(name, scene, lines, end_scene, **kw):
    lines=lines+[dict(END, scene=end_scene)]
    for ln, say in zip(lines, nar(name)):
        ln.setdefault("scene", scene)
        if say: ln["say"]=say
    spec={**COMMON, "name":name, **kw, "lines":lines}
    json.dump({"videos":[spec]},open(f"/home/claude/urdu_status/v2/videos_{name}.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)

# 1 hypocrite
R="Sahih al-Bukhari 33"
save("hypocrite_signs_en","hypocrite_masks",[
 dict(text="3 signs of a hypocrite. Check yourself honestly 😨", text2="منافق کی تین نشانیاں… اپنے آپ کو ایمانداری سے دیکھیں", beat="hook", mood="question", sfx="hit", amb=["whoosh@-12"], claim="interpretation"),
 dict(text="The Prophet ﷺ said: “The signs of a {hypocrite} are three:”", text2="”منافق کی {نشانیاں} تین ہیں“", beat="said", mood="heavy", text0="آيَةُ الْمُنَافِقِ ثَلاَثٌ", text0_ref=R),
 dict(text="#1 “Whenever he speaks, he tells a {lie}.”", text2="۱۔ ”جب بات کرے تو {جھوٹ} بولے“", beat="one", mood="firm", sfx="hit", amb=["thud@-10+5.4"], hold=6.4,
      text0="إِذَا حَدَّثَ كَذَبَ", text0_ref=R, bg=[bg("bgx_youngm_01", 3.6, -0.3)]),
 dict(text="#2 “Whenever he promises, he always {breaks} it (his promise).”", text2="۲۔ ”جب وعدہ کرے تو {توڑ} دے“", beat="two", mood="firm", sfx="hit", amb=["thud@-10+7.0"], hold=8.0,
      text0="وَإِذَا وَعَدَ أَخْلَفَ", text0_ref=R, bg=[bg("bgx_middlem_06", 4.2, -0.3)]),
 dict(text="#3 “If you trust him, he proves to be {dishonest}.”", text2="۳۔ ”جب امانت دی جائے تو {خیانت} کرے“", beat="three", mood="firm", sfx="hit", amb=["thud@-10+6.95"], hold=7.9,
      text0="وَإِذَا اؤْتُمِنَ خَانَ", text0_ref=R, sub="(Sahih al-Bukhari 33)", bg=[bg("bgx_youngm_05", 4.5, -0.3)]),
 dict(text="Which one do you need to fix today? Comment 1, 2 or 3 👇", text2="آج آپ کو کون سی ٹھیک کرنی ہے؟ کمنٹ کریں: ۱، ۲ یا ۳", beat="cta", mood="soft", claim="interpretation")],
 "end_screen", theme="dark", sfx="dramatic", hook_type="number", style="premium_cinematic",
 topic="the three signs of a hypocrite (Bukhari 33)", title="3 Signs of a Hypocrite", thumb_title="{3} Signs of a Hypocrite", thumb_title_ur="منافق کی تین نشانیاں", thumb_t=4.5,
 hashtags=["#islamicreminder","#hadith","#hypocrisy","#honesty","#sunnah","#muslim","#islam"],
 sources=[src(R,"https://sunnah.com/bukhari:33","sahih (Bukhari; also Muslim 59)","English per sunnah.com (Muhsin Khan)",ar(B,33))])

# 2 war / love (hadith qudsi)
R="Sahih al-Bukhari 6502"
save("war_love_en","war_love",[
 dict(text="Allah declares war on one kind of person… and loves another 😨", text2="اللہ ایک شخص سے جنگ کا اعلان کرتا ہے… اور دوسرے سے محبت", beat="hook", mood="question", sfx="hit", amb=["wind@-20"], claim="interpretation"),
 dict(text="The Prophet ﷺ said: “Allah said, ‘I will declare {war} against him who shows hostility to a pious worshipper of Mine.’”", text2="”اللہ فرماتا ہے: جو میرے ولی سے دشمنی کرے، میں اس سے {جنگ} کا اعلان کرتا ہوں“", beat="war", mood="heavy", amb=["wind@-16","thud@-14+0.9","thud@-14+2.5","thud@-14+4.1"],
      text0="مَنْ عَادَى لِي وَلِيًّا فَقَدْ آذَنْتُهُ بِالْحَرْبِ", text0_ref=R, zone_end=0.44),
 dict(text="“And My slave keeps on coming closer to Me through performing Nawafil… till I {love} him,”", text2="”میرا بندہ نوافل کے ذریعے میرے قریب ہوتا رہتا ہے یہاں تک کہ میں اس سے {محبت} کرنے لگتا ہوں“", beat="nawafil", mood="hope", sfx="steps",
      text0="وَمَا يَزَالُ عَبْدِي يَتَقَرَّبُ إِلَىَّ بِالنَّوَافِلِ حَتَّى أُحِبَّهُ", text0_ref=R),
 dict(text="“so I become his sense of {hearing} with which he hears, and his sense of sight with which he sees,”", text2="”تو میں اس کا کان بن جاتا ہوں جس سے وہ سنتا ہے، اور اس کی آنکھ جس سے وہ دیکھتا ہے“", beat="love", mood="hope", sfx="rise",
      text0="فَإِذَا أَحْبَبْتُهُ كُنْتُ سَمْعَهُ الَّذِي يَسْمَعُ بِهِ، وَبَصَرَهُ الَّذِي يُبْصِرُ بِهِ", text0_ref=R),
 dict(text="“and if he asks Me, I will {give} him”", text2="”اور اگر وہ مجھ سے مانگے تو میں اسے ضرور {دوں} گا“", beat="asks", mood="hope",
      text0="وَإِنْ سَأَلَنِي لأُعْطِيَنَّهُ", text0_ref=R, sub="(Sahih al-Bukhari 6502)", hold=0.6),
 dict(text="Start with one extra prayer today. Comment: Ameen 🤲", text2="آج ایک نفل نماز سے شروع کریں۔ کمنٹ کریں: آمین", beat="cta", mood="soft", claim="interpretation")],
 "end_screen", theme="dark", sfx="dramatic", hook_type="bold_claim", style="premium_cinematic",
 topic="hadith qudsi: war on whoever harms Allah's friend; nawafil bring His love (Bukhari 6502)", title="When Allah Declares War", thumb_title="When Allah Declares {War}", thumb_title_ur="جب اللہ جنگ کا اعلان کرے", thumb_t=26.0,
 hashtags=["#islamicreminder","#hadithqudsi","#hadith","#nawafil","#sunnah","#muslim","#islam"],
 sources=[src(R,"https://sunnah.com/bukhari:6502","sahih (Bukhari)","English per sunnah.com (Muhsin Khan)",ar(B,6263))])

# 3 dhikr 100
R="Sahih al-Bukhari 6403"; R2="Sahih al-Bukhari 3293"
save("dhikr100_en","counter100",[
 dict(text="Say this 100 times today… and look at the reward 😮", text2="آج یہ سو بار پڑھیں… اور اجر دیکھیں", beat="hook", mood="question", sfx="hit", claim="interpretation"),
 dict(text="“None has the right to be worshipped but {Allah}, the Alone Who has no partners, to Him belongs Dominion and to Him belong all the Praises, and He has power over all things”", text2="”اللہ کے سوا کوئی معبود نہیں، وہ اکیلا ہے… اور وہ ہر چیز پر قادر ہے“", beat="dhikr", mood="soft", zone_end=0.49, label="say:",
      text0="لاَ إِلَهَ إِلاَّ اللَّهُ وَحْدَهُ لاَ شَرِيكَ لَهُ، لَهُ الْمُلْكُ، وَلَهُ الْحَمْدُ، وَهُوَ عَلَى كُلِّ شَىْءٍ قَدِيرٌ", text0_ref=R2),
 dict(text="The Prophet ﷺ said: “Whoever says… one hundred times will get the same reward as given for manumitting {ten slaves};”", text2="”جو اسے سو بار کہے، اسے {دس غلام} آزاد کرنے کا ثواب ملے گا“", beat="slaves", mood="hope", amb=["clap@-22+3.0"],
      text0="فِي يَوْمٍ مِائَةَ مَرَّةٍ، كَانَتْ لَهُ عَدْلَ عَشْرِ رِقَابٍ", text0_ref=R),
 dict(text="“and one hundred {good deeds} will be written in his accounts,”", text2="”اور اس کے لیے سو {نیکیاں} لکھی جائیں گی“", beat="good", mood="hope", sfx="rise", text0="وَكُتِبَ لَهُ مِائَةُ حَسَنَةٍ", text0_ref=R),
 dict(text="“and one hundred {sins} will be deducted from his accounts,”", text2="”اور اس کے سو {گناہ} مٹا دیے جائیں گے“", beat="sins", mood="hope", amb=["whoosh@-14+0.8"], text0="وَمُحِيَتْ عَنْهُ مِائَةُ سَيِّئَةٍ", text0_ref=R),
 dict(text="“and it (his saying) will be a {shield} for him from Satan on that day till night”", text2="”اور یہ اس دن شام تک شیطان سے اس کی {ڈھال} ہوگا“", beat="shield", mood="firm",
      text0="وَكَانَتْ لَهُ حِرْزًا مِنَ الشَّيْطَانِ يَوْمَهُ ذَلِكَ، حَتَّى يُمْسِيَ", text0_ref=R, sub="(Sahih al-Bukhari 6403)"),
 dict(text="It takes less than 10 minutes. Send this to someone today 🤍", text2="دس منٹ سے بھی کم۔ آج کسی کو بھیج دیں", beat="cta", mood="soft", claim="interpretation")],
 "end_screen_light", theme="light", sfx="calm", hook_type="number", style="explainer",
 topic="say la ilaha illallah wahdahu... 100 times a day: ten slaves, +100, -100, a shield till night (Bukhari 6403)", title="Say This 100 Times Today", thumb_title="Say This {100} Times Today", thumb_title_ur="آج یہ سو بار پڑھیں", thumb_t=14.0,
 hashtags=["#islamicreminder","#dhikr","#hadith","#lailahaillallah","#sunnah","#muslim","#islam"],
 sources=[src(R,"https://sunnah.com/bukhari:6403","sahih (Bukhari; also Muslim 2691)","English per sunnah.com (Muhsin Khan)",ar(B,6164)),
          src(R2,"https://sunnah.com/bukhari:3293","sahih (Bukhari)","English of the words of the dhikr per sunnah.com (Muhsin Khan)",ar(B,3158))])

# 4 do these 3
R="Sahih Muslim 2699"
save("do_these_3_en","do_three",[
 dict(text="Do these 3 things… and Allah will do the same for you 🤍", text2="یہ تین کام کریں… اللہ آپ کے ساتھ بھی یہی کرے گا", beat="hook", mood="question", sfx="hit", claim="interpretation"),
 dict(text="#1 The Prophet ﷺ said: “He who alleviates the suffering of a brother out of the sufferings of the world, Allah would {alleviate} his suffering from the sufferings of the Day of Resurrection,”", text2="۱۔ ”جو کسی کی دنیا کی تکلیف دور کرے، اللہ قیامت کے دن اس کی تکلیف {دور} کرے گا“", beat="one", mood="hope", sfx="rise",
      text0="مَنْ نَفَّسَ عَنْ مُؤْمِنٍ كُرْبَةً مِنْ كُرَبِ الدُّنْيَا نَفَّسَ اللَّهُ عَنْهُ كُرْبَةً مِنْ كُرَبِ يَوْمِ الْقِيَامَةِ", text0_ref=R, zone_end=0.545),
 dict(text="#2 “he who conceals (the faults) of a Muslim, Allah would {conceal} his faults in the world and in the Hereafter.”", text2="۲۔ ”جو کسی مسلمان کا عیب چھپائے، اللہ دنیا و آخرت میں اس کے عیب {چھپائے} گا“", beat="two", mood="hope", sfx="rise",
      text0="وَمَنْ سَتَرَ مُسْلِمًا سَتَرَهُ اللَّهُ فِي الدُّنْيَا وَالآخِرَةِ", text0_ref=R),
 dict(text="#3 “Allah is at the back of a servant so long as the servant is at the back of his {brother}”", text2="۳۔ ”اللہ بندے کی مدد میں رہتا ہے جب تک بندہ اپنے {بھائی} کی مدد میں رہے“", beat="three", mood="hope", sfx="rise", hold=7.8,
      text0="وَاللَّهُ فِي عَوْنِ الْعَبْدِ مَا كَانَ الْعَبْدُ فِي عَوْنِ أَخِيهِ", text0_ref=R, sub="(Sahih Muslim 2699)", bg=[bg("bgx_youngm_08", 5.75, 0.3)]),
 dict(text="Who will you help today? Send this to a friend 🤍", text2="آج آپ کس کی مدد کریں گے؟ کسی دوست کو بھیجیں", beat="cta", mood="soft", claim="interpretation")],
 "end_screen_light", theme="light", sfx="calm", hook_type="number", style="animated_story",
 topic="relieve, conceal, help: Allah does the same for you (Muslim 2699)", title="Do These 3 Things", thumb_title="Do These {3} Things", thumb_title_ur="یہ تین کام کریں", thumb_t=10.0,
 hashtags=["#islamicreminder","#hadith","#kindness","#brotherhood","#sunnah","#muslim","#islam"],
 sources=[src(R,"https://sunnah.com/muslim:2699a","sahih (Muslim)","English per sunnah.com (Abdul Hamid Siddiqui)",ar(M,6687))])
print("ok")
