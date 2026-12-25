import json, re, os, unicodedata
V="/home/claude/urdu_status/v2"
B=json.load(open('/home/claude/hadith_data/bukhari.json'))['hadiths']; N=json.load(open('/home/claude/hadith_data/nasai.json'))['hadiths']
ar=lambda H,i: re.sub(r'\s*\n\s*',' ',[h for h in H if h['idInBook']==i][0]['arabic'])
def nar(n):
    for p in (f'/tmp/ysis/scripts/{n}.json', f'/tmp/ysis/scripts/done/{n}.json'):
        if os.path.exists(p): return [l.get("say_en") for l in json.load(open(p))['videos'][0]['lines']]
def qv(f,s,a):
    Q=json.load(open(f'{V}/data/quran/{f}.json'));x=Q[str(s)];e=x[str(a)] if isinstance(x,dict) else x[a-1];e=e['text'] if isinstance(e,dict) else e
    return re.sub(r"\[\d+\]","",re.sub(r"^\(\d+\)\s*","",e)).strip()
src=lambda ref,url,grade,wording,arabic: {"ref":ref,"url":url,"grade":grade,"wording":wording,"arabic":arabic,"arabic_source":"AhmedBaset/hadith-json","checked":"2026-12-25"}
END=dict(text="Follow & Subscribe for a daily reminder 🤍", text2="روزانہ یاد دہانی کے لیے فالو اور سبسکرائب کریں", beat="end", mood="soft", claim="interpretation")
COMMON={"voice_lang":"en","text_lang":"en","text2_lang":"ur","voice_engine":"clips","clips_dir":"clips","clip_mood_pitch":False,"thumb_y":0.30,
        "voice_note":"English: en-US-AndrewNeural -16% via the GitHub edge-tts relay","ai_disclosure":"not needed (animated, stock TTS narration, no music)"}
def save(name, scene, lines, end_scene, **kw):
    lines=lines+[dict(END, scene=end_scene)]
    for ln, say in zip(lines, nar(name)):
        ln.setdefault("scene", scene)
        if say: ln["say"]=say
        if ln.get("text2"): ln["text2"]=unicodedata.normalize("NFKC", ln["text2"])
    json.dump({"videos":[{**COMMON,"name":name,**kw,"lines":lines}]},open(f"{V}/videos_{name}.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)

R="Sahih al-Bukhari 1032"; RN="Sunan an-Nasa'i 1523"
save("rain_dua_en","rain_land",[
 dict(text="1 dua for {every time} it rains 🌧️ Do you know it?", text2="{ہر بارش} کی ایک دعا… کیا آپ جانتے ہیں؟", beat="hook", mood="question", sfx="hit", claim="interpretation", amb=["wind@-24"]),
 dict(text=f"Allah says: “{qv('english_saheeh',50,9).replace('blessed rain','blessed {rain}')}”", text2=f"”{qv('urdu_junagarhi',50,9)}“", beat="ayah", mood="hope", quran="50:9", amb=["rain@-14+0.3"], zone_end=0.47,
      text0=qv('tanzil_simple',50,9), text0_quran="50:9", sub="(Qaf 50:9)"),
 dict(text="“Whenever Allah's Messenger (ﷺ) saw the rain, he used to say, “O Allah! Let it be a strong fruitful {rain}.””", text2="”رسول اللہ ﷺ جب بارش دیکھتے تو فرماتے: اے اللہ! اسے فائدہ مند {بارش} بنا“", beat="dua", mood="hope", amb=["rain@-16"], zone_end=0.435,
      text0="صَيِّبًا نَافِعًا", text0_ref=R, sub="(Sahih al-Bukhari 1032)"),
 dict(text="Say: “Allahumma-j'alhu sayyiban nafi'a”. Rain is a {mercy}: ask Allah to make it a blessing, not a harm.", text2="کہیں: اللَّهُمَّ اجْعَلْهُ صَيِّبًا نَافِعًا… بارش رحمت ہے، اسے نفع والی بنانے کی دعا کریں", beat="explain", mood="soft", claim="interpretation",
      text0="اللَّهُمَّ اجْعَلْهُ صَيِّبًا نَافِعًا", text0_ref=RN, sub="(Sunan an-Nasa'i 1523)", amb=["birds@-24+1.0"]),
 dict(text="Next time it rains, say it. And send this to someone ☔", text2="اگلی بار بارش ہو تو یہ دعا پڑھیں، اور کسی کو بھیجیں", beat="cta", mood="soft", claim="interpretation", amb=["birds@-24"])],
 "end_screen_light", theme="light", sfx="calm", hook_type="bold_claim", style="nature_narration",
 topic="the dua when it rains (Bukhari 1032, Nasa'i 1523) with Qaf 50:9", title="What to Say When It Rains", thumb_title="Say This When It {Rains}", thumb_title_ur="بارش ہو تو یہ کہیں", thumb_t=27.0,
 youtube_title="What Did the Prophet ﷺ Say When It Rained?",
 hashtags=["#islamicreminder","#dua","#rain","#sunnah","#hadith","#muslim","#islam"],
 layout_note="new layout: rain on dry land (nature)",
 sources=[src(R,"https://sunnah.com/bukhari:1032","sahih (Bukhari)","English per sunnah.com (Muhsin Khan)",ar(B,1004)),
          src(RN,"https://sunnah.com/nasai:1523","sahih (al-Albani)","the full wording with 'Allahumma-j'alhu'",ar(N,1528))])

R="Sahih al-Bukhari 6474"
save("guarantee_en","guarantee_scroll",[
 dict(text="The Prophet ﷺ offered a guarantee of Paradise 📜", text2="نبی ﷺ نے جنت کی ضمانت دی", beat="hook", mood="question", sfx="hit", claim="interpretation"),
 dict(text="He said: “Whoever can guarantee (the chastity of) what is between his two jaw-bones and what is between his two legs (i.e. his tongue and his private parts), I {guarantee Paradise} for him.”", text2="”جو مجھے اپنی زبان اور اپنی شرمگاہ کی ضمانت دے، میں اسے {جنت} کی ضمانت دیتا ہوں“", beat="said", mood="firm", zone_end=0.545,
      text0="مَنْ يَضْمَنْ لِي مَا بَيْنَ لَحْيَيْهِ وَمَا بَيْنَ رِجْلَيْهِ أَضْمَنْ لَهُ الْجَنَّةَ", text0_ref=R, sub="(Sahih al-Bukhari 6474)"),
 dict(text="#1 Your {tongue}: lies, backbiting, insults.", text2="۱۔ آپ کی {زبان}: جھوٹ، غیبت، گالی", beat="one", mood="firm", sfx="hit", claim="interpretation"),
 dict(text="#2 Your {chastity}: what you look at, and what you do in private.", text2="۲۔ آپ کی {پاکدامنی}: آپ کیا دیکھتے ہیں، اور تنہائی میں کیا کرتے ہیں", beat="two", mood="firm", sfx="hit", claim="interpretation"),
 dict(text="Two things to guard. Which one is harder today? Comment 1 or 2 👇", text2="دو چیزوں کی حفاظت۔ آج کون سی مشکل ہے؟ کمنٹ کریں: ۱ یا ۲", beat="cta", mood="soft", claim="interpretation", amb=["birds@-28"])],
 "end_screen", theme="dark", sfx="dramatic", hook_type="bold_claim", style="explainer",
 topic="guard the tongue and chastity, Paradise guaranteed (Bukhari 6474)", title="A Guarantee of Paradise", thumb_title="A {Guarantee} of Paradise", thumb_title_ur="جنت کی ضمانت", thumb_t=26.5,
 youtube_title="What Did the Prophet ﷺ Guarantee Paradise For?",
 hashtags=["#islamicreminder","#hadith","#paradise","#jannah","#sunnah","#muslim","#islam"],
 layout_note="new layout: document with wax seals",
 sources=[src(R,"https://sunnah.com/bukhari:6474","sahih (Bukhari)","English per sunnah.com (Muhsin Khan)",ar(B,6235))])

R="Sahih al-Bukhari 3470"
save("killer_99_en","killer_99",[
 dict(text="He killed 100 people… and Allah forgave him 😮", text2="اس نے سو قتل کیے… اور اللہ نے اسے معاف کر دیا", beat="hook", mood="question", sfx="hit", claim="interpretation", amb=["wind@-22"]),
 dict(text="The Prophet ﷺ said: “…there was a man who had murdered {ninety-nine} persons. Then he set out asking (whether his repentance could be accepted or not).”", text2="”…ایک شخص تھا جس نے {ننانوے} قتل کیے تھے، پھر وہ پوچھنے نکلا کہ کیا اس کی توبہ قبول ہو سکتی ہے“", beat="said", mood="heavy", zone_end=0.47,
      text0="رَجُلٌ قَتَلَ تِسْعَةً وَتِسْعِينَ إِنْسَانًا ثُمَّ خَرَجَ يَسْأَلُ", text0_ref=R),
 dict(text="“He came upon a monk… The monk replied in the negative and so the man {killed} him.”", text2="”وہ ایک راہب کے پاس آیا… راہب نے کہا نہیں، تو اس نے اسے بھی {قتل} کر دیا“", beat="monk", mood="heavy", sfx="hit",
      text0="فَأَتَى رَاهِبًا فَسَأَلَهُ", text0_ref=R),
 dict(text="“…a man advised to go to such and such village… death overtook him on the way. While dying, he turned his {chest} towards that village”", text2="”…اسے ایک بستی کا بتایا گیا… راستے میں موت آ گئی، اور مرتے وقت اس نے اپنا {سینہ} اس بستی کی طرف کر دیا“", beat="death", mood="heavy", sfx="heart",
      text0="فَأَدْرَكَهُ الْمَوْتُ فَنَاءَ بِصَدْرِهِ نَحْوَهَا", text0_ref=R, zone_end=0.445),
 dict(text="“So he was found to be one span closer to the village (he was going to). So he was {forgiven}.”", text2="”وہ اس بستی کے ایک بالشت زیادہ قریب پایا گیا، تو اسے {معاف} کر دیا گیا“", beat="span", mood="hope", sfx="rise",
      text0="فَوُجِدَ إِلَى هَذِهِ أَقْرَبُ بِشِبْرٍ، فَغُفِرَ لَهُ", text0_ref=R, sub="(Sahih al-Bukhari 3470)"),
 dict(text="No sin is too big for Allah's forgiveness, if you truly turn back to Him. Start walking {today}.", text2="کوئی گناہ اللہ کی مغفرت سے بڑا نہیں، اگر سچی توبہ ہو۔ آج ہی چل پڑیں", beat="explain", mood="hope", claim="interpretation", amb=["birds@-24+1.0"]),
 dict(text="Send this to someone who thinks it's too late 🤍", text2="اسے کسی ایسے کو بھیجیں جو سمجھتا ہے کہ اب دیر ہو گئی", beat="cta", mood="soft", claim="interpretation", amb=["birds@-24"])],
 "end_screen", theme="dark", sfx="dramatic", hook_type="bold_claim", style="animated_story",
 topic="the man who killed 99 then 100 and was forgiven (Bukhari 3470)", title="He Killed 100… and Was Forgiven", thumb_title="He Killed {100}… and Was Forgiven", thumb_title_ur="سو قتل… اور معافی", thumb_t=36.0,
 youtube_title="Can Allah Forgive Someone Who Killed 100 People?",
 hashtags=["#islamicreminder","#hadith","#tawbah","#forgiveness","#sunnah","#muslim","#islam"],
 layout_note="new layout: journey between two villages",
 sources=[src(R,"https://sunnah.com/bukhari:3470","sahih (Bukhari; also Muslim 2766)","English per sunnah.com (Muhsin Khan)",ar(B,3324))])
print("ok")
