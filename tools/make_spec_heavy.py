"""Heavy, episode 1 (Jan 2027): Bukhari 7563, Muslim 223, Tirmidhi 2002. python3 make_spec_heavy.py [scripts]"""
import json, re, sys, unicodedata
V = "/home/claude/urdu_status/v2"
H = {k: json.load(open(f'/home/claude/hadith_data/{k}.json'))['hadiths'] for k in ("bukhari", "muslim", "tirmidhi")}
ar = lambda k, i: re.sub(r'\s*\n\s*', ' ', [h for h in H[k] if h['idInBook'] == i][0]['arabic'])
_DIA = re.compile(r'[\u064B-\u0652\u0670\u0640]')
def cut(full, start, end):
    """Excerpt of the stored text from word `start` to word `end`, matched without vowel marks."""
    idx = [i for i, c in enumerate(full) if not _DIA.match(c)]
    bare = ''.join(full[i] for i in idx)
    s0, e0 = _DIA.sub('', start), _DIA.sub('', end)
    a = bare.index(s0); b = bare.index(e0, a) + len(e0)
    j = idx[b - 1] + 1
    while j < len(full) and _DIA.match(full[j]): j += 1
    return full[idx[a]:j]
A1, A2, A3 = ar("bukhari", 7277), ar("muslim", 440), ar("tirmidhi", 2070)
x1 = cut(A1, "خَفِيفَتَانِ", "الْعَظِيمِ"); x2 = cut(A2, "وَالْحَمْدُ لِلَّهِ", "الْمِيزَانَ"); x3 = cut(A3, "مَا شَيْءٌ", "حَسَنٍ")
src = lambda ref, url, grade, wording, arabic: {"ref": ref, "url": url, "grade": grade, "wording": wording, "arabic": arabic, "arabic_source": "AhmedBaset/hadith-json", "checked": "2027-01-01"}
P = "The Prophet, peace be upon him, said: "
lines = [
 dict(text="2 words. 1 second. {Heavier} than you think ⚖️", text2="دو الفاظ۔ ایک سیکنڈ۔ آپ کی سوچ سے زیادہ {بھاری}", beat="hook", mood="question", sfx="hit", claim="interpretation",
      say="Two words. One second. Heavier than you think."),
 dict(text="The Prophet ﷺ said: “…very light (easy) for the tongue (to say), but very {heavy} in weight in the balance…”",
      text2="”دو کلمے زبان پر بہت ہلکے، مگر میزان میں بہت {بھاری} ہیں: سبحان اللہ وبحمدہ، سبحان اللہ العظیم“", beat="words", mood="hope", sfx="none", zone_end=0.47,
      text0=x1, text0_ref="Sahih al-Bukhari 7563", sub="(Sahih al-Bukhari 7563)",
      say=P + "two words are very light on the tongue, but very heavy in the balance. SubhanAllahi wa bihamdihi. SubhanAllahil Azeem."),
 dict(text="And: “…al-Hamdu Lillah (all praise and gratitude is for Allah alone) fills the {scale}…”", text2="”…الحمد للہ میزان کو {بھر} دیتا ہے“", beat="hamd", mood="hope", sfx="none",
      text0=x2, text0_ref="Sahih Muslim 223", sub="(Sahih Muslim 223)",
      say="And: Alhamdulillah fills the scale."),
 dict(text="But one thing is heavier than {anything}…", text2="مگر ایک چیز ہر چیز سے زیادہ {بھاری} ہے…", beat="calm", mood="question", sfx="none", claim="interpretation",
      say="But one thing, is heavier than anything."),
 dict(text="“Nothing is heavier on the believer's Scale on the Day of Judgment than good {character}.”", text2="”قیامت کے دن مومن کی میزان میں اچھے {اخلاق} سے زیادہ بھاری کوئی چیز نہیں“", beat="character", mood="firm", sfx="hit",
      text0=x3, text0_ref="Jami' at-Tirmidhi 2002", sub="(Jami' at-Tirmidhi 2002)",
      say=P + "Nothing is heavier on the believer's Scale on the Day of Judgment, than good character."),
 dict(text="The words take a second. The character takes a {lifetime}.", text2="الفاظ ایک سیکنڈ لیتے ہیں، اخلاق پوری {زندگی}", beat="meaning", mood="soft", sfx="none", claim="interpretation",
      say="The words take a second. The character takes a lifetime."),
 dict(text="Say the two words now 🤍 Which is harder for you: the words or the character?", text2="ابھی یہ دو کلمے کہیں۔ آپ کے لیے کیا مشکل ہے: الفاظ یا اخلاق؟", beat="cta", mood="soft", sfx="none", claim="interpretation",
      say="Say the two words now. Which is harder for you? The words, or the character?"),
 dict(text="Follow & Subscribe for a daily reminder 🤍", text2="روزانہ یاد دہانی کے لیے فالو اور سبسکرائب کریں", beat="end", mood="soft", claim="interpretation", scene="end_screen",
      say="Follow and subscribe, for a daily reminder."),
]
name = "heavy_ep1_en"
if len(sys.argv) > 1 and sys.argv[1] == "scripts":
    json.dump({"videos": [{"name": name, "voice_en": "en-US-AndrewNeural", "rate_en": "-16%", "lines": [{"say_en": l["say"]} for l in lines]}]},
              open(f"/tmp/ysis/scripts/{name}.json", "w"), indent=1, ensure_ascii=False); print("script written"); sys.exit()
for ln in lines:
    ln.setdefault("scene", "heavy_scale"); ln["text2"] = unicodedata.normalize("NFKC", ln["text2"])
spec = {"voice_lang": "en", "text_lang": "en", "text2_lang": "ur", "voice_engine": "clips", "clips_dir": "clips", "clip_mood_pitch": False, "thumb_y": 0.25,
        "name": name, "theme": "dark", "sfx": "dramatic", "hook_type": "bold_claim", "style": "explainer", "series": "Heavy",
        "topic": "what is heavy on the Scale: the two words (Bukhari 7563), Alhamdulillah (Muslim 223), good character (Tirmidhi 2002)",
        "title": "Light on the Tongue, Heavy on the Scale", "thumb_title": "2 Words. {Heavy.}", "thumb_title_ur": "دو الفاظ… بہت بھاری", "thumb_t": 26.8,
        "youtube_title": "What's the Heaviest Thing on Your Scale on Judgment Day?",
        "hashtags": ["#judgmentday", "#hadith", "#dhikr", "#goodcharacter", "#islam", "#islamicreminder", "#shorts"],
        "layout_note": "new series layout: Heavy (symbolic balance, dark)", "ai_disclosure": "not needed (animated, stock TTS narration, no music)",
        "voice_note": "English: en-US-AndrewNeural -16% via the GitHub edge-tts relay",
        "sources": [src("Sahih al-Bukhari 7563", "https://sunnah.com/bukhari:7563", "sahih (also Muslim 2694)", "English per sunnah.com (Muhsin Khan), excerpt", A1),
                    src("Sahih Muslim 223", "https://sunnah.com/muslim:223", "sahih", "English per sunnah.com (Abdul Hamid Siddiqui), excerpt", A2),
                    src("Jami' at-Tirmidhi 2002", "https://sunnah.com/tirmidhi:2002", "sahih (Darussalam); 2003 is the Hasan chain", "English per sunnah.com", A3)],
        "lines": lines}
json.dump({"videos": [spec]}, open(f"{V}/videos_{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("spec written:", x1, "|", x2, "|", x3)
