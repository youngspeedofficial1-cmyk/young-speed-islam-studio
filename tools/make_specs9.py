"""Batch 9 (Dec 28 2026): five sahih stories of surprising forgiveness, built on the killer_99 formula
(shock hook under 4.5 s, story, verified quote cards, one explanation line, share line, end screen).
python3 make_specs9.py scripts   -> writes narration scripts into the relay repo
python3 make_specs9.py           -> writes videos_<name>.json (needs the narration scripts in scripts/ or scripts/done/)"""
import json, re, os, sys, unicodedata
V = "/home/claude/urdu_status/v2"
B = json.load(open('/home/claude/hadith_data/bukhari.json'))['hadiths']; M = json.load(open('/home/claude/hadith_data/muslim.json'))['hadiths']
ar = lambda H, i: re.sub(r'\s*\n\s*', ' ', [h for h in H if h['idInBook'] == i][0]['arabic'])
def qv(f, s, a):
    Q = json.load(open(f'{V}/data/quran/{f}.json')); x = Q[str(s)]; e = x[str(a)] if isinstance(x, dict) else x[a - 1]; e = e['text'] if isinstance(e, dict) else e
    return unicodedata.normalize("NFKC", re.sub(r"\[\d+\]", "", re.sub(r"^\(\d+\)\s*", "", e)).strip())
src = lambda ref, url, grade, wording, arabic: {"ref": ref, "url": url, "grade": grade, "wording": wording, "arabic": arabic, "arabic_source": "AhmedBaset/hadith-json", "checked": "2026-12-28"}
END = dict(text="Follow & Subscribe for a daily reminder 🤍", text2="روزانہ یاد دہانی کے لیے فالو اور سبسکرائب کریں", beat="end", mood="soft", claim="interpretation",
           say="Follow and subscribe, for a daily reminder.")
COMMON = {"voice_lang": "en", "text_lang": "en", "text2_lang": "ur", "voice_engine": "clips", "clips_dir": "clips", "clip_mood_pitch": False, "thumb_y": 0.30,
          "voice_note": "English: en-US-AndrewNeural -16% via the GitHub edge-tts relay", "ai_disclosure": "not needed (animated, stock TTS narration, no music)"}
P = "The Prophet, peace be upon him, said: "
VIDS = []
def video(name, scene, lines, end_scene, **kw):
    VIDS.append((name, scene, lines + [dict(END, scene=end_scene)], kw))

# 1 -------------------------------------------------------------------------------------------------
R = "Sahih al-Bukhari 3481"
video("ashes_en", "ashes_wind", [
 dict(text="He told his sons to {burn} his body… Why? 🔥", text2="اس نے بیٹوں سے کہا: میرا جسم {جلا} دینا… کیوں؟", beat="hook", mood="question", sfx="hit", claim="interpretation", amb=["wind@-22"],
      say="He told his sons to burn his body. Why?"),
 dict(text="The Prophet ﷺ said: “A man used to do sinful deeds, and when death came to him, he said to his sons, ‘After my death, {burn} me and then crush me, and scatter the powder in the air…’”",
      text2="”ایک آدمی گناہ کرتا تھا، موت کے وقت اس نے بیٹوں سے کہا: میرے مرنے کے بعد مجھے {جلا} دینا، پیس دینا، اور راکھ ہوا میں اڑا دینا…“", beat="sons", mood="heavy", zone_end=0.505,
      text0="إِذَا أَنَا مُتُّ فَأَحْرِقُونِي ثُمَّ اطْحَنُونِي ثُمَّ ذَرُّونِي فِي الرِّيحِ", text0_ref=R,
      say=P + "A man used to do sinful deeds. When death came to him, he said to his sons: After my death, burn me, then crush me, and scatter the powder in the air."),
 dict(text="“…if Allah has control over me, He will give me such a punishment as He has never given to anyone else.’ When he died, his sons did {accordingly}.”",
      text2="”…اگر اللہ نے مجھ پر قابو پا لیا تو ایسا عذاب دے گا جو کسی کو نہ دیا ہو۔ جب وہ مرا تو بیٹوں نے {ویسا ہی} کیا“", beat="wind", mood="heavy", amb=["wind@-16+0.5"], zone_end=0.45,
      text0="فَلَمَّا مَاتَ فُعِلَ بِهِ ذَلِكَ", text0_ref=R,
      say="If Allah has control over me, He will give me such a punishment, as He has never given to anyone else. When he died, his sons did accordingly."),
 dict(text="“Allah ordered the earth saying, ‘Collect what you hold of his particles.’ It did so, and behold! There he was (the man) {standing}.”",
      text2="”اللہ نے زمین کو حکم دیا: اس کے جو ذرّے تجھ میں ہیں جمع کر۔ اس نے جمع کیے، اور وہ آدمی {کھڑا} تھا“", beat="gather", mood="heavy", sfx="rise",
      text0="فَأَمَرَ اللَّهُ الأَرْضَ، فَقَالَ اجْمَعِي مَا فِيكِ مِنْهُ", text0_ref=R,
      say="Allah ordered the earth, saying: Collect what you hold of his particles. It did so, and behold! There he was, standing."),
 dict(text="“Allah asked (him), ‘What made you do what you did?’ He replied, ‘O my Lord! I was afraid of You.’ So Allah {forgave} him.”",
      text2="”اللہ نے پوچھا: تم نے ایسا کیوں کیا؟ اس نے کہا: اے میرے رب! تیرے ڈر سے۔ تو اللہ نے اسے {معاف} کر دیا“", beat="forgiven", mood="hope", sfx="rise", zone_end=0.47,
      text0="قَالَ يَا رَبِّ، خَشْيَتُكَ", text0_ref=R, sub="(Sahih al-Bukhari 3481)",
      say="Allah asked him: What made you do what you did? He replied: O my Lord, I was afraid of You. So Allah forgave him."),
 dict(text="His belief was wrong, yet Ibn al-Qayyim said Allah forgave him for his {ignorance} and his real fear of Allah.",
      text2="اس کا عقیدہ غلط تھا، مگر ابن القیم کہتے ہیں: اللہ نے اس کی {لاعلمی} اور سچے خوف کی وجہ سے معاف کیا", beat="explain", mood="soft", claim="interpretation", amb=["birds@-24+1.0"],
      say="His belief was wrong. Yet Ibn al-Qayyim said Allah forgave him, because of his ignorance, and his real fear of Allah."),
 dict(text="Afraid your sins are too many? Fear Him, and turn back. Send this to someone 🤍", text2="گناہ زیادہ لگتے ہیں؟ اللہ سے ڈریں اور لوٹ آئیں۔ کسی کو بھیجیں", beat="cta", mood="soft", claim="interpretation", amb=["birds@-24"],
      say="Afraid your sins are too many? Fear Him, and turn back. Send this to someone."),
 ], "end_screen", theme="dark", sfx="dramatic", hook_type="question", style="animated_story",
 topic="the man who asked to be burned out of fear of Allah (Bukhari 3481, Muslim 2756)", title="Burn My Body… and Allah Forgave Him",
 thumb_title="He Asked to Be {Burned}… Why?", thumb_title_ur="مجھے جلا دینا… کیوں؟", thumb_t=20.4,
 youtube_title="Why Did This Man Ask His Sons to Burn His Body?",
 hashtags=["#islamicreminder", "#hadith", "#tawbah", "#forgiveness", "#fearofallah", "#muslim", "#islam"],
 layout_note="new layout: deathbed, ashes in the wind gathering back (particles)",
 sources=[src(R, "https://sunnah.com/bukhari:3481", "sahih (Bukhari; also Muslim 2756)", "English per sunnah.com (Muhsin Khan)", ar(B, 3335)),
          {"ref": "Ibn al-Qayyim (via Abu Amina Elias, Daily Hadith Online)", "url": "https://www.abuaminaelias.com/dailyhadithonline/2011/12/01/man-cremated-himself-fear-allah/",
           "grade": "scholar's comment", "wording": "paraphrased: forgiven because of his ignorance, not stubborn denial", "checked": "2026-12-28"}])

# 2 -------------------------------------------------------------------------------------------------
R = "Sahih Muslim 2747"
video("lost_camel_en", "desert_camel", [
 dict(text="Lost in the desert… no food, no water, no {camel} 🐪", text2="صحرا میں گم… نہ کھانا، نہ پانی، نہ {اونٹ}", beat="hook", mood="question", sfx="hit", claim="interpretation", amb=["wind@-22"],
      say="Lost in the desert, no food, no water, no camel."),
 dict(text="The Prophet ﷺ said: “…one amongst you is upon the camel in a waterless desert and there is upon (that camel) his provision of food and drink also and it is {lost} by him”",
      text2="”…تم میں سے کوئی بے آب صحرا میں اونٹ پر ہو، اسی پر اس کا کھانا پانی ہو، اور وہ اونٹ {گم} ہو جائے“", beat="lost", mood="heavy", zone_end=0.47,
      text0="كَانَ عَلَى رَاحِلَتِهِ بِأَرْضِ فَلاَةٍ فَانْفَلَتَتْ مِنْهُ وَعَلَيْهَا طَعَامُهُ وَشَرَابُهُ", text0_ref=R,
      say=P + "One of you is on his camel in a waterless desert, carrying his food and drink. And it is lost by him."),
 dict(text="“…lies down in the shadow and is {disappointed} about his camel…”", text2="”…وہ سائے میں لیٹ جاتا ہے، اپنے اونٹ سے {مایوس}…“", beat="despair", mood="heavy",
      text0="فَأَتَى شَجَرَةً فَاضْطَجَعَ فِي ظِلِّهَا", text0_ref=R,
      say="He lies down in the shade, hopeless about his camel."),
 dict(text="“…and there he finds that camel {standing} before him. He takes hold of his nosestring and then out of boundless joy…”",
      text2="”…اور اچانک وہ اونٹ اس کے سامنے {کھڑا} ہے! وہ اس کی نکیل پکڑتا ہے، اور بے پناہ خوشی میں…“", beat="found", mood="hope", sfx="rise",
      text0="فَبَيْنَا هُوَ كَذَلِكَ إِذَا هُوَ بِهَا قَائِمَةً عِنْدَهُ فَأَخَذَ بِخِطَامِهَا", text0_ref=R,
      say="And there he finds that camel, standing before him! He takes hold of its rope, out of boundless joy."),
 dict(text="“Allah is more pleased with the repentance of a servant as he turns towards Him for {repentance} than this…”",
      text2="”اللہ اپنے بندے کی {توبہ} سے، جب وہ اس کی طرف لوٹتا ہے، اس آدمی سے بھی زیادہ خوش ہوتا ہے“", beat="joy", mood="hope", sfx="rise", zone_end=0.47,
      text0="لَلَّهُ أَشَدُّ فَرَحًا بِتَوْبَةِ عَبْدِهِ حِينَ يَتُوبُ إِلَيْهِ", text0_ref=R, sub="(Sahih Muslim 2747)",
      say="Allah is more pleased with the repentance of His servant, when he turns to Him, than this man."),
 dict(text="So the door is not closed. When you come back, Allah is {happier} than that man in the desert.", text2="دروازہ بند نہیں۔ جب آپ لوٹتے ہیں تو اللہ اس آدمی سے بھی {زیادہ} خوش ہوتا ہے", beat="explain", mood="soft", claim="interpretation", amb=["birds@-24+1.0"],
      say="So the door is not closed. When you come back, Allah is happier than that man in the desert."),
 dict(text="Make tawbah tonight, and send this to a friend 🤍", text2="آج رات توبہ کریں، اور کسی دوست کو بھیجیں", beat="cta", mood="soft", claim="interpretation", amb=["birds@-24"],
      say="Make tawbah tonight. And send this to a friend."),
 ], "end_screen_light", theme="light", sfx="calm", hook_type="bold_claim", style="animated_story",
 topic="Allah's joy at repentance: the man who lost his camel in the desert (Muslim 2747)", title="Lost in the Desert… Then This",
 thumb_title="Lost in the {Desert}…", thumb_title_ur="صحرا میں گم…", thumb_t=22.0,
 youtube_title="How Happy Is Allah When You Repent?",
 hashtags=["#islamicreminder", "#hadith", "#tawbah", "#repentance", "#allah", "#muslim", "#islam"],
 layout_note="new layout: desert with camel (light theme)",
 sources=[src(R, "https://sunnah.com/muslim:2747a", "sahih (Muslim; also Bukhari 6309)", "English per sunnah.com (Abdul Hamid Siddiqui), excerpts", ar(M, 6790))])

# 3 -------------------------------------------------------------------------------------------------
R = "Sahih al-Bukhari 2078"
video("debt_forgive_en", "debt_ledger", [
 dict(text="Allah forgave him for 1 {money} habit 💰 Do you have it?", text2="ایک {پیسے} کی عادت پر اللہ نے اسے معاف کر دیا… کیا آپ میں ہے؟", beat="hook", mood="question", sfx="hit", claim="interpretation", amb=["murmur@-26"],
      say="Allah forgave him for one money habit. Do you have it?"),
 dict(text="The Prophet ﷺ said: “There was a merchant who used to lend the people, and whenever his debtor was in {straitened} circumstances,”",
      text2="”ایک تاجر لوگوں کو قرض دیتا تھا، اور جب کوئی قرض دار {تنگ دست} ہوتا“", beat="merchant", mood="neutral", amb=["murmur@-26"],
      text0="كَانَ تَاجِرٌ يُدَايِنُ النَّاسَ، فَإِذَا رَأَى مُعْسِرًا", text0_ref=R,
      say=P + "There was a merchant who used to lend the people. And whenever his debtor was in difficulty,"),
 dict(text="“he would say to his employees, ‘Forgive him so that Allah may forgive us.’ So, Allah {forgave} him.”",
      text2="”تو وہ اپنے ملازموں سے کہتا: اسے معاف کر دو، شاید اللہ ہمیں معاف کر دے۔ تو اللہ نے اسے {معاف} کر دیا“", beat="forgive", mood="hope", sfx="rise",
      text0="تَجَاوَزُوا عَنْهُ، لَعَلَّ اللَّهَ أَنْ يَتَجَاوَزَ عَنَّا، فَتَجَاوَزَ اللَّهُ عَنْهُ", text0_ref=R, sub="(Sahih al-Bukhari 2078)",
      say="he would say to his employees: Forgive him, so that Allah may forgive us. So, Allah forgave him."),
 dict(text=f"Allah says: “{qv('english_saheeh', 2, 280).replace('postponement', '{postponement}')}”", text2=f"”{qv('urdu_junagarhi', 2, 280)}“", beat="ayah", mood="hope", quran="2:280", zone_end=0.545,
      text0=qv('tanzil_simple', 2, 280), text0_quran="2:280", sub="(Al-Baqarah 2:280)",
      say="Allah says: And if someone is in hardship, then let there be postponement until a time of ease. But if you give from your right as charity, then it is better for you, if you only knew."),
 dict(text="Someone owes you and is struggling? Give them {time}, or let some of it go. One day you'll need Allah to let yours go.", text2="کوئی آپ کا مقروض اور تنگ ہے؟ اسے {مہلت} دیں یا کچھ معاف کر دیں۔ ایک دن ہمیں بھی اللہ کی معافی چاہیے", beat="explain", mood="soft", claim="interpretation",
      say="Someone owes you, and is struggling? Give them time, or let some of it go. One day, you'll need Allah to let yours go."),
 dict(text="Send this to someone who lends money 🤍", text2="یہ کسی ایسے کو بھیجیں جو قرض دیتا ہے", beat="cta", mood="soft", claim="interpretation",
      say="Send this to someone who lends money."),
 ], "end_screen_light", theme="light", sfx="calm", hook_type="bold_claim", style="explainer",
 topic="forgiving a struggling debtor (Bukhari 2078) with Al-Baqarah 2:280", title="Forgiven for One Money Habit",
 thumb_title="1 {Money} Habit Allah Loves", thumb_title_ur="پیسے کی ایک عادت", thumb_t=20.5,
 youtube_title="Which Money Habit Got a Man Forgiven by Allah?",
 hashtags=["#islamicfinance", "#halal", "#debt", "#hadith", "#islamicreminder", "#muslim", "#islam"],
 layout_note="new layout: merchant's shop, ledger and torn IOU (light theme)",
 sources=[src(R, "https://sunnah.com/bukhari:2078", "sahih (Bukhari; also Muslim 1562)", "English per sunnah.com (Muhsin Khan)", ar(B, 2003))])

# 4 -------------------------------------------------------------------------------------------------
R = "Sahih al-Bukhari 2472"
video("thorn_branch_en", "thorn_road", [
 dict(text="A man was forgiven for moving {1 branch} 🌿", text2="ایک آدمی کو {ایک ٹہنی} ہٹانے پر معافی مل گئی", beat="hook", mood="question", sfx="hit", claim="interpretation", amb=["birds@-24"],
      say="A man was forgiven, for moving one branch."),
 dict(text="The Prophet ﷺ said: “While a man was on the way, he found a thorny {branch} of a tree there on the way and removed it.”",
      text2="”ایک آدمی راستے پر جا رہا تھا، اسے راستے میں کانٹے دار {ٹہنی} ملی تو اس نے اسے ہٹا دیا“", beat="walk", mood="neutral", amb=["birds@-24"],
      text0="بَيْنَمَا رَجُلٌ يَمْشِي بِطَرِيقٍ، وَجَدَ غُصْنَ شَوْكٍ فَأَخَذَهُ", text0_ref=R,
      say=P + "While a man was on the way, he found a thorny branch of a tree on the way, and removed it."),
 dict(text="“Allah thanked him for that deed and {forgave} him.”", text2="”اللہ نے اس کی قدر کی اور اسے {معاف} کر دیا“", beat="forgiven", mood="hope", sfx="rise",
      text0="فَشَكَرَ اللَّهُ لَهُ، فَغَفَرَ لَهُ", text0_ref=R, sub="(Sahih al-Bukhari 2472)",
      say="Allah thanked him for that deed, and forgave him."),
 dict(text="No one saw him. No one thanked him. But {Allah} did.", text2="کسی نے نہیں دیکھا، کسی نے شکریہ نہیں کہا… مگر {اللہ} نے", beat="explain", mood="soft", claim="interpretation",
      say="No one saw him. No one thanked him. But Allah did."),
 dict(text="Today it's glass on the pavement, a nail in the car park, a peel on the stairs. {Pick it up}.", text2="آج یہ فٹ پاتھ پر کانچ، پارکنگ میں کیل، سیڑھی پر چھلکا ہے… {اٹھا لیں}", beat="modern", mood="soft", claim="interpretation", amb=["street@-26"],
      say="Today, it's glass on the pavement, a nail in the car park, a peel on the stairs. Pick it up."),
 dict(text="Small deed, big reward. Send this to someone 🤍", text2="چھوٹا عمل، بڑا اجر۔ کسی کو بھیجیں", beat="cta", mood="soft", claim="interpretation", amb=["birds@-24"],
      say="Small deed. Big reward. Send this to someone."),
 ], "end_screen_light", theme="light", sfx="calm", hook_type="bold_claim", style="animated_story",
 topic="forgiven for removing a thorny branch from the road (Bukhari 2472)", title="Forgiven for Moving One Branch",
 thumb_title="Forgiven for {1 Branch}", thumb_title_ur="ایک ٹہنی… اور معافی", thumb_t=14.5,
 youtube_title="Can a Tiny Deed Get You Forgiven?",
 hashtags=["#islamicreminder", "#hadith", "#gooddeeds", "#sunnah", "#forgiveness", "#muslim", "#islam"],
 layout_note="new layout: green path with a thorny branch, then a modern street (light theme)",
 sources=[src(R, "https://sunnah.com/bukhari:2472", "sahih (Bukhari; also Muslim 1914)", "English per sunnah.com (Muhsin Khan)", ar(B, 2376))])

# 5 -------------------------------------------------------------------------------------------------
R = "Sahih Muslim 2621"
video("sworn_oath_en", "sworn_oath", [
 dict(text="He swore Allah would {never} forgive someone… ⚠️", text2="اس نے قسم کھائی کہ اللہ فلاں کو {کبھی} معاف نہیں کرے گا…", beat="hook", mood="question", sfx="hit", claim="interpretation",
      say="He swore that Allah would never forgive someone."),
 dict(text="The Prophet ﷺ stated that “a person said: Allah would not {forgive} such and such (person).”", text2="”ایک آدمی نے کہا: اللہ کی قسم! اللہ فلاں کو {معاف} نہیں کرے گا“", beat="swear", mood="heavy",
      text0="أَنَّ رَجُلاً قَالَ وَاللَّهِ لاَ يَغْفِرُ اللَّهُ لِفُلاَنٍ", text0_ref=R,
      say="The Prophet, peace be upon him, stated that a person said: By Allah, Allah will not forgive so and so."),
 dict(text="“Thereupon Allah the Exalted and Glorious, said: Who is he who adjures about Me that I would not grant {pardon} to so and so;”",
      text2="”تو اللہ عزوجل نے فرمایا: کون ہے جو میرے بارے میں قسم کھاتا ہے کہ میں فلاں کو {معاف} نہیں کروں گا؟“", beat="reply", mood="heavy", sfx="hit",
      text0="مَنْ ذَا الَّذِي يَتَأَلَّى عَلَىَّ أَنْ لاَ أَغْفِرَ لِفُلاَنٍ", text0_ref=R,
      say="Thereupon Allah, the Exalted and Glorious, said: Who is he who swears about Me, that I would not pardon so and so?"),
 dict(text="“I have granted pardon to so and so and {blotted out} his deeds (who took an oath that I would not grant pardon to him).”",
      text2="”میں نے فلاں کو معاف کر دیا، اور (قسم کھانے والے) تیرے اعمال {ضائع} کر دیے“", beat="wiped", mood="heavy", sfx="hit", zone_end=0.47,
      text0="فَإِنِّي قَدْ غَفَرْتُ لِفُلاَنٍ وَأَحْبَطْتُ عَمَلَكَ", text0_ref=R, sub="(Sahih Muslim 2621)",
      say="I have pardoned so and so, and blotted out the deeds, of the one who swore that I would not pardon him."),
 dict(text="The sinner was forgiven. The one who judged him {lost} his deeds. Never decide who Allah forgives.", text2="گناہ گار معاف ہو گیا، اور فیصلہ سنانے والے کے اعمال {ضائع} ہو گئے۔ یہ فیصلہ صرف اللہ کا ہے", beat="explain", mood="soft", claim="interpretation",
      say="The sinner was forgiven. The one who judged him, lost his deeds. Never decide who Allah forgives."),
 dict(text="Judging someone today? Make dua for them instead. Send this 🤍", text2="آج کسی کو جج کر رہے ہیں؟ اس کے لیے دعا کریں۔ آگے بھیجیں", beat="cta", mood="soft", claim="interpretation",
      say="Judging someone today? Make dua for them instead. Send this on."),
 ], "end_screen", theme="dark", sfx="dramatic", hook_type="bold_claim", style="animated_story",
 topic="the man who swore Allah would not forgive someone (Muslim 2621)", title="He Swore Allah Won't Forgive Him",
 thumb_title="He Swore Allah Would {Never} Forgive…", thumb_title_ur="اللہ معاف نہیں کرے گا؟", thumb_t=7.0,
 youtube_title="What Happens If You Say Allah Won't Forgive Someone?",
 hashtags=["#islamicreminder", "#hadith", "#judging", "#forgiveness", "#akhlaq", "#muslim", "#islam"],
 layout_note="new layout: two figures, a tower of deeds that collapses (dark theme)",
 sources=[src(R, "https://sunnah.com/muslim:2621", "sahih (Muslim)", "English per sunnah.com (Abdul Hamid Siddiqui)", ar(M, 6518))])

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "scripts":
        for name, scene, lines, kw in VIDS:
            json.dump({"videos": [{"name": name, "voice_en": "en-US-AndrewNeural", "rate_en": "-16%", "lines": [{"say_en": l["say"]} for l in lines]}]},
                      open(f"/tmp/ysis/scripts/{name}.json", "w"), indent=1, ensure_ascii=False)
        print("scripts written")
    else:
        for name, scene, lines, kw in VIDS:
            for ln in lines:
                ln.setdefault("scene", scene)
                if ln.get("text2"): ln["text2"] = unicodedata.normalize("NFKC", ln["text2"])
            json.dump({"videos": [{**COMMON, "name": name, **kw, "lines": lines}]}, open(f"{V}/videos_{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("specs written:", [v[0] for v in VIDS])
