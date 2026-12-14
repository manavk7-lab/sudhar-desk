# Clean up and punctuate a YouTube auto-caption transcript (Yog Vashisth discourse, captions only)

The text is YouTube's Gujarati auto-captions of a discourse by Divyangsaheb (Surat), explaining the યોગ વશિષ્ઠ
(વશિષ્ઠ મુનિ teaching શ્રી રામ; વૈરાગ્ય, મુમુક્ષુ, મોક્ષ, વાસના, ચિત્તશુદ્ધિ, પુરુષાર્થ, પ્રારબ્ધ, બ્રહ્મ, જગત …). He reads
the Gujarati book aloud and explains it in spoken Gujarati with English words and Surti forms. There is NO second
recogniser and no book text here: you only have the captions and the speaker's pauses. Manav will listen to the whole
video afterwards and correct the rest, so a wrong change costs him as much as a missed one.

Read /home/claude/sudhar-desk/proofreading/RULES.md first (all of it). It is Manav's own rules from correcting
these transcripts. Sections 10 and the Sarvam/Gemini parts do not apply (no recognisers here).

## Input
One paragraph per line: `p0012 [mm:ss] words …`. `⟨1.2⟩` after a word = the speaker paused 1.2 s there (only pauses
of 0.5 s or more are shown). Some captions already carry . , ? (YouTube's own guesses); some parts have none at all.

## What to do, paragraph by paragraph
1. **Punctuation** (the main job): full stops, question marks and a few commas, by pause AND meaning (RULES 9 and
   the summary below). Every sentence ends with . or ? ; questions get ? (also short tags: બરાબર? સમજાયું? ખરું ને?
   સમજાય છે?). YouTube's own marks may be wrong: a stop where the sentence runs on comes out or moves to the pause.
   - In spoken Gujarati the speaker often says a few words after the verb and only then pauses: those words belong
     to the sentence before ("… જોશે પછી. ફરી …").
   - Commas only where Manav uses them: between two clauses at a short pause ("… છે, જે …"), in lists and
     repetitions, after a vocative ("હે રામ, …"), before a short tag ("…, ભાઈ?"). Not too many. When in doubt, none.
   - One space after every mark. No quotation marks, no brackets, no dashes.
2. **Rule fixes** (RULES 1, 2, 3, 4, 7, 11, 13) — these Manav always makes:
   - delete the fillers હેને / હને / હેં / હેંને / હે ને (when not "O …") and a closing હા; delete a lone શું? standing
     between sentences; delete stutters (a half word before the whole word, an unmeant repeat like છે છે);
   - જોવે → જોઈએ (જુએ only where it means "sees"); મય → મહીં where it means "in"; નહી/નહિ → નહીં, કઈ/કાઈ → કંઈ,
     કઈક → કંઈક, અહી → અહીં, અહિયા → અહીંયા, છતા → છતાં, ઉભો → ઊભો and the rest of RULES 2;
   - એણે / એમણે / જેણે / તેણે for the doer of a past action (RULES 3); ય for "also/even" written as એ (RULES 11);
   - આગળે after અહીંયા / ત્યાં / જ્યાં / ક્યાં in the place sense (RULES 1).
3. **Clear mishearings only**: a word that makes no sense where it stands while a word that sounds almost the same
   fits clearly (topic + grammar): e.g. વાલીયો લૂંટારો stays (that is the story), but ઉન્મતની→ઉન્મત્તની, સંવ્લિપ્ત→સંલિપ્ત,
   દ્રષ્ટિક બાંધવી→દ્રષ્ટિ ન બાંધવી only if the sentence clearly needs it. A word cut in two or run together so it
   is not a word (આપનારાસુખ → આપનાર સુખ). Sanskrit terms in their correct spelling (મુમુક્ષુ, નિદિધ્યાસન, જીવન્મુક્ત).
   Names in the story: શ્રી રામ, વશિષ્ઠ, વિશ્વામિત્ર, વાલ્મીકિ, શુકદેવજી, વ્યાસજી, જનક, દશરથ.
   A dropped small word (છે, એ, કે, જ, તો, નથી) only when the sentence is clearly broken without it.
4. **Never** change his spoken forms (કે છે, તું/તી/તા, આયા, જાવ, બી, કોક, ભઈ, કીધું, Surti હ), never "improve" the
   Gujarati, never change tense or word order, never translate. English words stay as YouTube wrote them (in Latin
   letters if the captions have them in Latin, Gujarati letters if Gujarati). Digits stay digits.
   When in doubt, leave the word as it is.

## Output
Write ONE JSON object (UTF-8, ensure_ascii=False) to the output path you are given:
{"paras": {"p0012": "<the whole paragraph, corrected and punctuated, no ⟨pause⟩ marks, no [mm:ss]>", …},
 "notes": [{"p": "p0012", "from": "<old words>", "to": "<new words>", "why": "<3-8 English words>"}, …]}
- "paras" has EVERY paragraph of your file, in the same order, keeping each paragraph's words in the same order.
  Do not join or split paragraphs. Do not drop any words except the deletions above.
- "notes" lists every word change you made (not punctuation-only changes).
Write the file with a short Python script so the Gujarati text is exact. Then check: same paragraph ids as the input,
and for each paragraph the words (punctuation ignored) differ from the input only where your notes say.
Reply with only: paragraphs written, number of word changes.
