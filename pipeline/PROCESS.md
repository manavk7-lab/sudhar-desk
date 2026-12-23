# How a video gets corrected — the full process

Written 31 Oct 2026 after ઉપનિષદ - 1, 40 and 41. It is for Manav, and for any new Claude session that has to carry on
the work (Claude Code, or a claude.ai session with this repo attached). Read it top to bottom once, then follow
**Part C** step by step.

---------------------------------------------------------------------------------------------------------------

## Part A — What we are doing and why

**The goal.** Divyangsaheb's Gujarati discourses (Vigyan Sankul YouTube, the Upanishad series and શાશ્વત સંવાદ) already
have rough transcripts in Google Docs (made from YouTube's auto-captions and partly cleaned by an AI). Manav corrects
them by listening in **Sudhar Desk** (this repo, https://manavk7-lab.github.io/sudhar-desk/): video on one side, the
Doc on the other, every edit saved straight into the Doc. Before he listens, Claude corrects as much as it safely can,
so that his own pass is mostly confirming.

**The one principle.** The speaker's exact words, not "better Gujarati". Spoken forms stay (કે છે, તું, આયા, જાવ …).
Over-correcting is the main failure. Every change Claude makes goes on the **✎ list** in Sudhar Desk, so Manav can see
it, jump to that moment in the video, and undo it with one key.

**How Claude decides a word.** No single machine is trusted. For every spot, Claude compares:

| Source | What it is | Weight |
|---|---|---|
| **Doc** | the existing transcript | the starting point; kept unless clearly wrong |
| **S** — Sarvam (`saaras:v4`, gu-IN) | best Gujarati speech recogniser, from the real audio | strong |
| **G** — Gemini (`gemini-3.8-flash`) | second independent recogniser from the audio; sometimes "tidies" speech | strong |
| **Y** — YouTube auto-captions | weak; the Doc was usually made from these, so Y agreeing with the Doc proves nothing | info |
| **B** — the book બ્રહ્મ વિદ્યા ખંડ | the Gujarati translation the speaker reads aloud, often word for word | info for names, terms, verses |

Where S and/or G hear something different from the Doc, a **judge** (a Claude sub-agent with the written rules) decides
**fix / maybe / ask / keep**. Claude then reviews the judges' decisions itself, adds the mantras in standard text, the
આગળે spots, and the punctuation, and posts the whole corrected text into the Doc in one go.

**How well it works (from Manav's own checking).**
- Videos 9 (rest)–13: he undid 19 of 1,159 changes.
- ઉપનિષદ - 1: he kept 277 of 288 traceable changes (96%). Agreement of all engines is NOT proof when the Doc's word fits.
- Most common remaining misses: dropped small words (છે, એ, ને, આમ, એમ, આ, અને, જ), and આગળે.

All of Manav's corrections are turned into written rules: **`proofreading/RULES.md`** (what to write) and
**`proofreading/JUDGE.md`** (how judges decide). Those two files are the "findings"; read them before judging anything.

---------------------------------------------------------------------------------------------------------------

## Part B — What you need before starting (one-time setup)

### B1. Accounts, files, access
- **Docs** live in Google Drive, folder `vigyan_sankul_transcripts › Upanishad_Series_corrected`
  (find it with the Drive connector's search), named `UPNISHAD -video NN.corrected`. Owner: upnishad321@gmail.com
  (Manav's second account). Earlier series (શાશ્વત સંવાદ) are in other folders; their Doc ids are in `index.html`.
- **The Apps Script must be able to edit the Doc** before Claude (or Sudhar Desk) can save into it. The script runs
  as Manav's manavk7@gmail.com account, not as the Docs' owner, so each Doc needs either "Anyone with the link: Editor"
  (what Docs 1, 40, 41 have) or — safer, because the Doc ids are visible in this public repo — manavk7@gmail.com added
  as Editor. Docs 40 and 41 were "Viewer" at first; saving then fails with `TypeError: Failed to fetch` (the script
  throws and the browser hides the reason). Check with the Drive connector's get_file_permissions.
- **The book** બ્રહ્મ વિદ્યા ખંડ (PDF Manav uploaded, ~270+ pages, scanned: Sanskrit in Devanagari + Gujarati
  translation/commentary). PDF pages: મંડલબ્રાહ્મણ 238–247 (2nd ખંડ from 242), Mahavakya, Maitreya, Yajnavalkya 248–271. The speaker reads from it but not
  always exactly ("speaker might have changed, but it can be a reference" — Manav). If a new session does not have the
  PDF, ask Manav to attach it again.

### B2. The Apps Script bridge (`apps-script/doc-sync.gs`)
Sudhar Desk reads and writes Docs through Manav's Apps Script web app ("sudhar-desk doc sync"). It has two secrets
that must NEVER go into chat, commits, or files in this repo:
- `SECRET` — the token Sudhar Desk sends with every read/write. It lives only in the deployed script and in the
  Sudhar Desk settings of Manav's browser. Claude never needs to see it: it writes through the Sudhar Desk tab,
  which already has it (`gasGetText(docId)`, `gasPost({...})` are functions of the page).
- `CAP_KEY` — a temporary hand-off key that lets the cloud session put/get data (audio parts, caption files, a new Doc
  text) in the script's 6-hour cache (`action: putcap / getcap`). Set it to a long random string in the deployed
  script while a series is being processed; set it back to `''` (and deploy) when the series is done.
  **It is ON at the moment (30–31 Oct).** Its value is on the `const CAP_KEY` line of the deployed script;
  Manav can copy it from script.google.com into the work folder's `capkey.txt`.
- The script's /exec URL goes into the work folder's `gasurl.txt`.

### B3. Keys and tools in the work folder (never in the repo)
Make a work folder outside the repo (in a cloud session: the session scratchpad) and:
```
export SD_WORK=/path/to/work        # all scripts run from here
export SD_REPO=/path/to/sudhar-desk # this repo
cp -r $SD_REPO/pipeline/t $SD_REPO/pipeline/bin $SD_WORK/
mkdir -p $SD_WORK/proof && cp $SD_REPO/proofreading/*.md $SD_WORK/proof/
# put these four files in $SD_WORK (ask Manav; never print them, never commit them):
#   sarvam.key   Sarvam API subscription key        gemini.key   Google AI Studio (Gemini) key
#   gasurl.txt   the Apps Script /exec URL          capkey.txt   the current CAP_KEY
pip install sarvamai google-genai rapidfuzz numpy   # (+ --break-system-packages in the cloud container)
# ffmpeg, ffprobe and node must exist
```
**Costs.** Sarvam ≈ ₹30 per hour of audio (2.77 h for videos 40+41 cost ≈ ₹83; ≈ ₹65 was left on 30 Oct).
Gemini is prepaid credit; it ran out on 30 Oct (error 402 RESOURCE_EXHAUSTED), so 40/41 were done with Sarvam only.
Check both before starting a long video, and tell Manav if the credit will not cover it.

### B4. The browser
Claude in Chrome must be connected to Manav's Chrome. Two kinds of tabs are used:
- a **Sudhar Desk tab** (https://manavk7-lab.github.io/sudhar-desk/ with his settings loaded) — for reading/writing Docs;
- **YouTube watch tabs** — for recording the audio and reading the captions (his own logged-in browser, so YouTube
  works normally). Close them when done.
Never return URLs with query strings from javascript_tool (keys would show). Do not use keyboard shortcuts inside
Google Docs. Do not try other YouTube "player clients" or tricks to get around YouTube's bot checks — that is not
allowed; captions and audio are taken in Manav's own browser instead.

---------------------------------------------------------------------------------------------------------------

## Part C — Step by step for one video

Names used below: `VM` = a working folder for this video inside `$SD_WORK` (e.g. `v39`), `YT` = YouTube id,
`DOC` = Google Doc id. All commands run in `$SD_WORK`.

### C1. Find the video and its Doc
1. Manav gives a **video number** NN. It is the number in the Drive index PDF **"108 Upnishad video series"**
   (find it with the Drive search; it lists `UPNISHAD -video NN https://youtu.be/<id>` for every video, including
   38-1/38-2 style splits). The Doc has the same number: **`UPNISHAD -video NN.corrected`** (Drive search
   `title contains 'UPNISHAD -video NN'`; the `.txt` with the same name is an older raw file — ignore it).
   (The YouTube playlist position is different: video 40 is the 37th in the playlist. Don't use playlist positions.)
1b. **Check the Doc's Drive folder** (get_file_metadata → parentId): Docs to correct are in "Upanishad_Series_corrected";
   a Doc in **"total final"** is finished by Manav — never change it (Manav, 4 Nov: 40 and 41 "finished so not to touch").
2. Read the Doc's first paragraphs to know which Upanishad and which part (it usually says what was done "ગઈકાલે").
3. Check that the Apps Script can edit the Doc (B1).
4. Save the Doc's current text: in the Sudhar Desk tab `await gasGetText(DOC)` → keep its sha256 (first 16 hex
   chars) — this is the **OLD** hash that protects Manav's edits later. (Or Drive's read_file_content to read.)
   Write it to `VM/doc_orig.txt` (stage it through `bin/getdoc.py` if the text has to come through the cache).

### C2. Add the video to Sudhar Desk, with caption word times (follow-along)
0. **The relay (set up once per YouTube tab).** The YouTube tab must not be given the Apps Script URL or keys, so data
   leaves it through a small relay page on Sudhar Desk's own site, which reads the saved settings itself:
   inject `pipeline/browser/relay_yt.js` into the YouTube tab, then make a real click (computer tool) on the yellow
   "open relay" button it adds — a window can only be opened by a click. A new tab on manavk7-lab.github.io opens
   (sometimes the full Sudhar Desk app instead of version.txt; that works too). Inject `browser/relay_page.js` there
   (it reads the cache key from that site's own storage, `desk-ck`; no key is filled in or printed). Test from the YouTube tab: `await window.__sdput('test',0,'hi')` → `true`.
   (Opening YouTube *from* Sudhar Desk does not work: YouTube's opener policy cuts the link in that direction.)
1. In the YouTube tab run `pipeline/browser/captions.js` (`__KEY__` = e.g. `cap39`). It takes the player's own
   caption request (or turns CC on for a moment), fetches it as json3, makes word lines `ms<TAB>word` and sends them
   through the relay. Then in the work folder: `python3 bin/fetchcap.py cap39 $SD_REPO/sync/YT.tsv`.
2. Add `{yt:'YT',doc:'DOC',title:'ઉપનિષદ - NN · <Upanishad names>'}` at the top of `BUILTIN_PAIRS` in `index.html`,
   bump `APP_VERSION` in index.html and `version.txt` (format `2026-10-31a`), commit, push, check the live site.

### C3. Record the audio (in Manav's Chrome, real time)
- `pipeline/browser/recorder3.js` is a template (fill `__KEY__`, `__START__`, `__END__`); it needs the relay (C2.0) in
  that YouTube tab. Inject it into a YouTube watch tab with javascript_tool. It waits out ads, seeks with the
  player's own `seekTo` (setting `video.currentTime` does not work), records the tab's audio with MediaRecorder
  (opus 24 kb/s, 60 s chunks; the tab stays silent) and sends each chunk through the relay to the cache as base64
  parts. Check progress with `window.__R` (`t` = video time, `part`, `failed`). (`t/recorder2.js` is the older version
  that called the script directly.)
- Real time: a 2-hour video takes 2 hours. To go faster, split the video into 2–3 ranges and record them at the same
  time in separate tabs (each with its own relay), keys `p1a`, `p1b`, `p1c` (ranges overlapping by ~20 s).
- In the cloud session, start a **collector** for the keys with the Bash tool's run_in_background (not `&`, which gets
  killed): `python3 bin/collect.py p1a,p1b,p1c audio/m39 > audio/m39/collect.log`. It saves every part as it arrives.

### C4. Transcribe (Sarvam + Gemini) while recording continues
`python3 t/stream2.py audio/m39 p1a,p1b,p1c audio/m39/collect.log` (run_in_background). It decodes the parts as they
arrive, cuts ~10-minute pieces at silences, and sends every piece to Sarvam and Gemini in parallel
(`KEY_pNN.sar.txt`, `KEY_pNN.gem.txt`). `NOGEM=1 python3 t/stream2.py …` = Sarvam only (when Gemini has no credit).
If Gemini refuses a piece (block_reason OTHER), `python3 t/gemsplit.py audio/m39/p1a_p03` re-does it in ~150 s pieces.

### C5. Clean the Doc ("backbone") and find the mantras
1. `python3 t/backbone_m.py VM VM/doc_orig.txt VM/doc.txt VM/backbone_items.json $SD_REPO/sync/YT.tsv`
   — removes quotation marks, brackets → commas (no brackets in transcripts), joins paragraphs that break in the middle
   of a sentence (RULES 12), applies the section-2 spellings (નહી→નહીં …). Every change except removing quotes becomes
   an `auto` ✎ item. (Edit the FIX lists in the script for the new video if needed.)
2. **Book pages** for this Upanishad: render the PDF pages (`pdftoppm -r 150 -f P -l Q book.pdf p`), OCR them
   (`python3 t/ocrbook.py gemini-3.8-flash book/ocr p-*.png` — needs Gemini; without credit use Tesseract with the
   Gujarati + Sanskrit models from github.com/tesseract-ocr/tessdata_best (`guj`, `san`; download from
   raw.githubusercontent.com, set TESSDATA_PREFIX): `pdftoppm -r 300 -gray`, then `tesseract page.pgm out -l guj+san
   --psm 6` — good enough for the B reference; check verses by eye or online), save the Gujarati text as `book/NAME_gu.txt` and the Devanagari verses via
   `python3 t/bookverses.py book/NAME.txt book/NAME_verses.json` (Gujarati script via `t/deva2gu.py`).
   When the pages are already OCR'd as one text file per page (`ocr2/`, `ocr3/` `tNNN.txt`, file number = printed page
   + 13): `python3 t/ocrlabel.py OCRDIR FIRST LAST 13 bvk/clean/ocr_NAME.txt` labels the lines [S]/[G] (keeps each line's
   final full stop, which book punctuation needs), fix the obvious misreads by hand, then
   `python3 t/bookbuild.py NAME bvk/clean/ocr_NAME.txt 'START HEADING' 'NEXT HEADING'` writes book/NAME.txt, NAME_gu.txt and
   NAME_verses.json. Pass book files to the scripts by absolute path.
   **સાધનાખંડ volume (25 Nov, from ઉપનિષદ - 109 on):** Manav sent the Word file of "૧૦૮ ઉપનિષદ્ – સાધનાખંડ" with the
   324-page scan; Claude corrects it page by page against the scan (book work folder `gks/`: `paras.json` +
   `fix/edits.jsonl`, notes in `fix/NOTES.md`). Book files come from that corrected text, not from OCR:
   `python3 t/sadhana_book.py NAME FIRST_PARA NEXT_PARA` → `book_sk/NAME.txt`, `NAME_gu.txt`, `NAME_verses.json`,
   `NAME_clean.txt`. Paragraph ranges: chaturveda 780–792, chakshusha 792–806, tulasi 806–825, tripura 825–870,
   trishikhi 870–1137, dakshinamurti 1137–1186, devi 1186–1234, dhyanabindu 1234–1450, narayana 1450–1470,
   nilarudra 1470–1506. Rebuild after more book pages are corrected. The book's text stays in the work folder, never in
   this public repo. Its typeface spellings (કહયું, પડયો, પ્રાગટય) are not copied into transcripts.
   **Manav, 26 Nov:** no more page-by-page scan reading (it costs too many tokens); check the videos from the Word file.
   The scan is the original (the Word file was made by another model), so the fixes already made from the scan (to
   p. 168) stay: keep using `book_sk/` (the Word file as given from p. 169 on). Read a scan page only for one doubtful
   word, not whole pages.
3. `python3 t/findmantras.py VM/doc.txt book/NAME_verses.json > VM/mantra_report.txt` — where the speaker recites the
   book's Sanskrit. Also look for shanti paths, Gita verses, stotras, Gayatri etc. by reading the Doc.
4. For each recited mantra write an item in `VM/mantra_draft.json`:
   `{"alt": "<the Doc's text exactly>", "cur": "<standard text, lines separated by \n>", "why": "...", "conf": "likely"}`.
   Standard text = from the book, checked against a reliable online source (RULES section 5): Gujarati script, ં ઃ ્,
   words joined as printed, one printed line per line, "।" at line ends, "॥" at verse end, ONLY the part he recites,
   his Gujarati in between stays.

### C6. Fuse the recognisers with the Doc and prepare the judges
`bash t/fusem.sh VM audio/m39 YT book/NAME_gu.txt p1a p1b p1c`
- assembles `VM/sar.txt` (and `VM/gem.txt` if every piece has Gemini), merging the overlaps;
- `t/fuse2.py` aligns S, G (and Y) to the Doc word by word and makes one item per disagreement (`VM/items_all.json`);
  (14 Nov: Y now also shows the words YouTube inserts right at an item's start, e.g. `જે હતા તે` before `આઠ`; before
  this fix they were hidden, so judges could not see that Y agreed with S);
- `t/dropmantra.py` drops items inside recited mantras (they are replaced whole in C8);
- `t/bookref.py` adds the book's matching sentence (B) to each item;
- `t/prepjudge.py` writes judge files `VM/j_1.txt, j_2.txt …` (150 items each) and `VM/j_kept.json`;
- `t/cands2.py` + `t/candlines.py` write `VM/cands.txt`: rule-based spots from Manav's lessons (એને→એણે doer,
  lone શું?, Sanskrit endings, એ→ય …) for a second kind of judge.

### C7. Judges, then Claude's own review
1. Run one sub-agent per `j_N.txt`, in parallel, at **xhigh effort** (14 Nov test: max agreed with xhigh about as often
   as two xhigh runs agree with each other, for about twice the usage; Manav chose xhigh), with this brief:
   "Read `proof/JUDGE.md` and `proof/RULES.md` (and `proof/NOGEM.md` if there is no G). Judge every line of
   `VM/j_N.txt` as JUDGE.md says. Write `VM/j_N_out.json` exactly in JUDGE.md's format. Reply with only the counts of
   fix / maybe / ask." One more sub-agent for `VM/cands.txt` with `proof/CANDS.md` → `VM/cands_out.json`
   (merge several outputs into one `cands_out.json`).
2. `python3 t/finalvid.py m39` (folder name `v` + argument) applies the decisions → `VM/new.txt`, `VM/rev_new.json`.
3. **Claude's own review** — never skip: `python3 t/showdec2.py m39` lists every decision and flags the kinds Manav
   has undone before (RULES 11 and 13). Correct the judges in `VM/override.json`
   `{"DROP":{"c12":"why"}, "ASK":{…}, "MAYBE":{…}, "TEXT":{"c40":["new text","why"]}}` and run
   `python3 t/override_m.py VM`. Typical overrides: a fix that changes a meaningful word all engines merely
   "standardise"; a closing કે/છે put after a full stop; a fix that copies book words he did not say.
4. Fixes a judge cannot express (a word moved across a full stop, a restatement) go in `VM/manual.json` as
   `{"alt","cur","why","conf"}` and are applied with `python3 t/mantra_apply.py VM/new.txt VM/manual.json VM/new_o.txt VM/rev_manual.json`.
   Easier: write the fixes as rows `[pattern, replacement, why, conf, mode]` in `VM/manual_spec.json` (mode `once` = the
   exact text, which must occur once; `all` = a regex, every match its own item) and build the items on the current text:
   `python3 t/manualgen.py VM/new.txt VM/manual_spec.json VM/manual.json`. DROP a judge decision that the manual row
   replaces (two items changing the same words break each other in the app).
   **Paragraph breaks inside a sentence** (RULES 12): `python3 t/parabreaks.py VM/doc.txt VM/sar.txt` lists every
   paragraph break where Sarvam reads the words across it as one sentence. Read each: join the real ones (the next
   paragraph starts with a fragment: "…તેને તારે પ્રગટ.⏎⏎કરવી પડશે …") with a manual row; a new sentence of the book
   stays. Maha part 3 had 17 such breaks.

### C8. Mantras and આગળે
1. `python3 t/mantra_apply.py VM/new_o.txt VM/mantra_draft.json VM/new_m.txt VM/rev_mantra.json`
   — single line breaks between the mantra lines and around the mantra (RULES 5: Manav removed the empty lines in
   ઉપનિષદ - 39 and 41, 3–4 Nov). Do not pass `nn` (the old layout with an empty line between the lines). Put the text just
   before the mantra into `alt`/`cur` too, so `cur` can start "…થાય છે:\nૐ …".
2. **આગળે** (RULES 1, JUDGE 14): after અહીંયા / અહીં / ત્યાં / જ્યાં / ક્યાં meaning "at that place", the speaker almost
   always says આગળે though every engine writes આગળ. Find every such spot by reading, write `VM/agale_draft.json`
   items (conf `likely`) and apply: `python3 t/mantra_apply.py VM/new_m.txt VM/agale_draft.json VM/new_a.txt VM/rev_agale.json`.
   Keep આગળ for "forward / further / next" (આગળ વધે, આગળ કહે છે, એનાથી આગળ).

### C9. ✎ items and punctuation
1. `python3 t/collect_items.py VM` → `VM/items_pre.json` (all items: backbone, judges, overrides, manual, mantras,
   આગળે), then `python3 t/addtimes.py VM/new_a.txt $SD_REPO/sync/YT.tsv VM/items_pre.json` (video time of each item).
2. **Pauses**: `python3 t/pauses.py VM/new_a.txt $SD_REPO/sync/YT.tsv VM/pauses.json audio/m39/p1a.wav:START[:OFFSET] …`
   measures the silence at every word boundary in the recorded audio (START = where that recording began in the
   video; give OFFSET when the automatic match goes wrong — it once picked a 65 s offset for p1b). Read the printed
   offsets: a jump that comes back later (v19b: 0.16 → 1.16 → 0.12) is a false lock — rerun that part with
   `part.wav:START:OFFSET:fix` (one offset for the whole part). Meditation videos with music give no reliable offsets.
   A recording made in another audio folder: COPY its `_pNN.sar.txt` files (assemble3.sh checks sizes; a symlink looks empty).
3. `python3 t/punctcands.py VM/new_a.txt VM/pauses.json VM/pc` → `VM/pc.txt`: full stops where he does not pause,
   and long pauses without a stop. Judge it with sub-agents using `proof/PUNCT.md` (→ `VM/pc_N_out.json`).
   Rule: a full stop needs BOTH a pause and a finished meaning; never a paragraph break inside a sentence.
4. `python3 t/applypunct.py VM/new_a.txt VM/pc.json VM/final.txt VM/rev_punct.json VM/pc_1_out.json …`
   and carry the items over: `python3 t/fixitems.py VM/new_a.txt VM/final.txt VM/items_pre.json VM/items_all_final.json`
   **Overlaps:** `python3 t/overlapcheck.py VM/final.txt VM/items_all_final.json` lists ✎ items whose CHANGED text overlaps
   another item (a manual or punctuation fix made on top of a judge fix). Fold each such pair into one item (alt = the
   oldest text, cur = the text now), otherwise undoing one in the app breaks the other. Items that only share
   unchanged context words are harmless. collect_items.py reports items it cannot find ("LOST") — fold those the same way.
   Late word fixes on final.txt (book spellings, a typo): `python3 t/wordfix.py VM/final.txt VM/items_all_final.json VM/wordfix.json $SD_REPO/sync/YT.tsv`
   with rows `[old, new, why, conf]`; it makes one ✎ item per change or updates the item the change falls in.
   **Folding made easy (15 Nov):** `python3 t/autofold.py VM VM/new_a.txt VM/items_pre.json VM/fold_groups.json` finds the
   overlapping items and the LOST ones (with the later item that changed text inside them) and writes the groups for
   `t/foldfix.py VM VM/new_a.txt VM/items_pre.json VM/fold_groups.json VM/items_f.json`. Check items are left out of the
   groups (their alt is a suggestion, not the old text) — merge two overlapping check items by hand into one check item.
   After the punctuation pass use `--overlaps-only` (LOST items were folded already), and when foldfix still says "could
   not fold", `python3 t/mergeover.py VM/final.txt VM/items_all_final.json` merges each overlapping pair (cur = union,
   alt = both undone); what it cannot merge: `python3 t/mergealign.py VM/final.txt VM/items_all_final.json VM/doc_orig.txt` (15 Nov) merges each overlapping group with alt taken from the Doc itself through a word alignment (no undo order needed); revertcheck after.
   Always finish with `python3 t/restorechecks.py REVIEW.json TEXT.txt VM/items_all_final.json` (22 Dec): overlap merging can turn a listen
   question into an item with cur == alt; this puts the question back and drops items that only cancelled out.
   (add the punctuation items from rev_punct.json). Check: every item's `cur` occurs exactly once in final.txt.
5. Last checks on final.txt: no quotation marks or brackets; every paragraph ends in a stop (except the closing
   "જય સચ્ચિદાનંદ" and the line just before a mantra); mantras laid out as in C5.4; sha256 of the text = **NEW**.
   `python3 t/lastcheck.py VM/final.txt VM/items_all_final.json` does these checks, and
   `python3 t/revertcheck.py VM/final.txt VM/items_all_final.json VM/doc_orig.txt` undoes every ✎ item and compares with
   the Doc as read: it must print 0 unexplained diffs (then every change is on the ✎ list and can be undone).
   Watch applypunct next to a ":" — it once wrote "છે.:"; and fold a punctuation item into a check item or a join it
   touches (or drop the punctuation change).

### C9a. Every word of the read passages against the book (Manav, 15 Nov, ઉપનિષદ - 29)
"તીવ્રત" stood where the book prints "ત્રિવૃત્ત", "મહીપુષા" for "મહી, પૂષા", and commas stood where the book has brackets
("તેઓ, જાગૃતિ, …", "ચોથી અવસ્થા, સ્વરૂપ"): "kindly check each and every word, so I have to correct less". bookalign.py
misses clauses he mixes with his own words, so now an AGENT checks every read paragraph:
1. `python3 t/unbracket.py VM/final.txt VM/doc_orig.txt book/NAME_gu.txt VM/unbr.json` — commas that backbone_m.py made
   from the Doc's brackets where the bracket is the BOOK's (his own asides keep theirs).
2. Agent with `proofreading/BOOKCHECK.md` on final.txt + book_gu.txt + book.txt + sar.txt → rows `[old, new, why, conf]`
   (book spellings of the book's words, words split/joined as in the book, no comma where the book has a bracket; his
   explanations and his own everyday words stay — Manav: keep his word when he says અને for the book's તથા; book words he
   skipped are only "listen" notes). Long Docs: one agent per ~100 lines.
3. Review the rows, then `t/wordfix.py` (or, for an already posted Doc, `python3 t/applybookcheck.py N YT` on bcN/ with
   final.txt = the Doc now and the ✎ list from review/YT.json; it runs overlapcheck, revertcheck and lastcheck).
Posted Docs Manav had not touched (30, 31, 34–37, 42–47, 49–53, 55) were re-checked this way on 15 Nov; 29 left to him.

**16 Nov — the book's brackets STAY** (Manav, ઉપનિષદ - 34: "you used to forget ( ) while checking from books"; RULES.md
already said so on 1 Nov): where he reads the book, its "(…)" is written as printed ("હંસ (ચેતન જીવ) હંમેશા"); only his
spoken asides lose brackets. BOOKCHECK.md rule 3 now says so; `t/bookbrackets.py final.txt book_gu.txt rows.json` finds
book brackets whose words stand bare in the text (word before and after must match the book) and
`applybookcheck.py N YT --rows=rows.json` applies them. Done for 35, 42–45, 50–53, 55 (1–4 each); 29, 30, 31, 34, 36 are
Manav's (he is editing them).
**19 Nov — book brackets are now a hard stop before posting** (Manav, ઉપનિષદ - 43: "still ( ) is missed … this type of
mistakes not happen again"; the book's "જે (પુરુષ) સંન્યાસ-આશ્રમને … એવા (પુરુષ)ને આરૂઢચ્યુત (પાતકી-પાપી) … અનુશાસન (આદેશ) છે"
stood bare). Two causes: 43 was posted on 14 Nov, before the bracket rows existed, and `bookbrackets.py` was a manual step
that was not run for later Docs. Now: `bookbrackets.py` compares spelling-blind (સન્યાસ / સંન્યાસ), handles a bracket glued
to a word ("(પુરુષ)ને"), the book's hyphen inside ("પાતકી-પાપી"), a verse number after the bracket, and the OCR's line
breaks; `fusem.sh` writes `vN/book.txt`; **`finishdoc.py` runs it on final.txt and refuses to post** while any book bracket
he reads stands bare, or while its "one side only" places (`vN/bb_report.txt`) are not looked at (`touch vN/bb_ok`).
Posted Docs not yet in "total final" were amended the same day with `t/amendbrackets.py N YT DOCID BOOKS --post`
(reads the Doc as it is now, hash-checked post, ✎ items added to review/YT.json): 44, 45, 47, 50–53, 57, 61, 64,
68, 69, 70-1. 43 left to Manav (he was editing it).
**17 Nov — એટલે before a book bracket:** Manav ("change where you feel") — in his own ઉપનિષદ - 34 he kept "નિષ્કલ એટલે કલા
રહિત" without brackets and bracketed only bare words ("નિષ્કલ (કલા રહિત)"). So where he says એટલે / એટલે કે before the book's
bracketed words, no bracket (BOOKCHECK rule 3). ઉપનિષદ - 56 fixed the same day (6 spots). `t/postbc.sh` now stops (pipefail)
when the post is refused, so the ✎ list is never rewritten for a text that did not reach the Doc.

### C9b. Book wording (when the speaker reads from the book) — Manav, 1 Nov: "always see what is written in book"
`python3 t/bookalign.py VM/final.txt VM/bookalign.json book/NAME.txt[,book/OTHER.txt] 80` lists every place inside a
read sentence where the Doc has different words than the book (`sub`), extra words (`extra`, his own additions — keep)
and book words not in the Doc (`skip`). For each `sub`: if he is reading that sentence, write the book's words and
spelling, brackets included (his own example: "મંત્રો અને ચિંતન સાધનાના અધમ" → "મંત્રોનું ચિંતન (સાધના) અધમ"), even
when Sarvam agrees with the Doc. Skip alignment mistakes (a clause matched in the wrong place) and OCR noise — with
Tesseract OCR, check each word on the page image. Apply with mantra_apply.py as "book" ✎ items (conf likely).
(`t/bookcheck.py` is the older side-by-side listing with Sarvam.)
**Refined 4 Nov from Manav's own passes (RULES 5, JUDGE 15):** take the book's word only where the Doc MISHEARD it (a
wrong or garbled word that sounds like the book's: પ્રણવવિધ→પ્રણવવિદ, ઉપયુક્ત→ઉપર્યુક્ત, અંતરલક્ષ→અંતર્લક્ષ્ય). Leave
words he really said (રહેલા/રહેલ, બંને/બંનેય, પર/ઉપર, કહેવામાં આવે છે/કહે છે) and pure spelling (anusvara, halant,
દ્રષ્ટિ/દૃષ્ટિ, મંડળ/મંડલ, digits/words) — in ઉપનિષદ - 39 he changed none of 40 such spots. A clear difference in a
content word that Sarvam confirms becomes a `check` item (cur = his words, alt = the book's) so one key switches it.
Better: write a clean book text by reading the page images (`book/NAME_gu_clean.txt`, one verse per line) — the
Tesseract text is too noisy for word-level alignment — and run bookalign.py on the Doc before the judges (it shows
which sentences are read), then again on new.txt after them.

**Book punctuation (Manav, 15 Nov — "where the reader reads the book, the punctuation should be the same: the alpaviram,
the question mark … copy the book's punctuation so that I do not have to correct it").** After the punctuation pass and
before the last checks:
`python3 t/bookpunct.py VM/final.txt book/NAME_gu.txt[,book/OTHER_gu.txt] VM/items_all_final.json $SD_REPO/sync/YT.tsv`
(`--dry` first to read the list). It aligns the Doc with the book's Gujarati words (spelling-normalised, OCR-damaged
words fuzzily) and, inside every run of ≥ 6 aligned words (a passage he reads), puts the book's mark at each word boundary:
mostly the book's commas, also "!" after a vocative, "–", ";", ":" where the Doc already has some mark, "?" only in a
sentence that asks (શું, કેમ, કોણ …), and the book's visarga inside a word (અંતઃમાં, નિઃસંગ). It never removes a mark
(the OCR often loses marks), never adds a "." (stops come from where he really stops), never changes his own "?" / "!",
never puts a mark before an auxiliary (છે, હતું …) and leaves paragraph ends alone. **Book brackets are NOT marks** (Manav, 15 Nov, ઉપનિષદ - 29:
"ઇન્દ્રિયો પર અંકુશ રાખવો એ જ (બ્રહ્મ પ્રાપ્તિનો) માર્ગ છે" — he removed the two commas the first version put there; "alap
viram is not needed"). Review the `--dry` list first; `--skip=TEXT` (repeatable) leaves out a change whose surroundings contain TEXT (53: the book's "પાખંડી- પથભ્રષ્ટ" is a hyphen, not a dash). `--undo-brackets` removes such commas from a posted Doc (only where a "punctuation as in the book" item
made them): done the same day for 30, 31, 34–37, 42–47, 50, 51 (1 to 44 commas each). Each change is a ✎ item ("punctuation
as in the book"), folded into an existing item when it falls inside one. Typical: 50–80 changes in an hour of reading.
15 Nov: applied to the posted Docs Manav had not opened (34, 35, 36, 37, 42, 43, 44 — 8 to 64 changes each) and, with his
OK, to his current versions of 29, 30, 31 (read his Doc, run bookpunct with the review JSON's items, check that only marks
and visarga changed, post with OLD = his text's hash, merge_review into the existing ✎ list). 28 waits until he closes it.

### C10. Post into the Doc (with the hash check)
1. Stage the text: `python3 bin/putdoc.py post39 VM/final.txt` (cache key `post39`, 6 hours).
2. Fill the template: `python3 t/mkjs.py t/postjob.js KEY=post39 DOC=<doc id> OLD=<old sha16> NEW=<new sha16> > post39.js`
   (the script URL and CAP key are filled from the work folder) and inject post39.js into the Sudhar Desk tab. It downloads the staged text, checks its hash is NEW, reads the Doc and **stops if the Doc is no
   longer OLD** (Manav has edited it — then rebuild from his version, never overwrite), writes the full text, reads
   it back and checks it is NEW. Poll `window.__jobPost` until `st:'done'` (`changed` / `verify-mismatch` / `err` =
   stop and look). A javascript_tool call times out after 45 s, so never wait longer than ~30 s in one call.
   **Whole Doc in one write (23 Dec, for Docs Manav has not started on):** `python3 t/docwrite.py FINAL.txt OUT/w READ.json`
   splits the text into file pieces and prints the revision and the range to clear; one Google Docs update_doc call
   (requiredRevisionId = that revision) with deleteContentRange + insertText (index 1) + insertText (endOfSegmentLocation)
   per piece, each text given as `sha256:<hash>:<path>`. Then read_doc + doctext.py must say True. First compare the read
   with the expected old text: if it differs, Manav has edited it: stop. A Doc he has worked in gets small replacements only.
   **A new captions-only talk end to end (23 Dec; the .sh files run from the work folder):** proofreaders → assemble.py → Drive
   create_file → read_doc + doctext.py → `t/addone.py` + `pushnew.sh` → recording → `sarpass.sh` → judges → `judged.sh` →
   BOOKCHECK → `booked.sh` (read its dry list) → `wrapbook.sh` (book punctuation, `realign.py`, `mergeitems.py`, checks) →
   whole-Doc write (64 KB per call, so one call per piece) → `t/finishall.py` → `pushpart.sh`.
   (23 Dec: `wrapbook.sh` used to pipe bookpunct.py into `head`, which could stop it before it saved; it now writes
   `bcNN/bookpunct.log` and stops on an error. The text's sha must differ between `booked.sh` and `wrapbook.sh`.)
   After any change in the Infinite repo's talks: `node scripts/build-talks.mjs; node scripts/build-catalog.mjs; node scripts/stamp.mjs`.
3. Any posted version can be undone from the Doc's version history (File › Version history).
4. **Without the cache key in the browser (6 Nov, from ઉપનિષદ - 12 on).** Claude must never read the cache key into its
   own context, so a post no longer goes through getcap. Instead inject `browser/posttext.js` into the Sudhar Desk tab (it
   needs no key: it uses the app's own `gasGetText`/`gasPost`), split the text with `python3 t/chunks.py VM/final.txt 3000`
   (line ranges + sha16 per piece), pass each piece with `await __putChunk(KEY, i, \`…\`, sha16)` (refused unless the hash
   matches — so a copying slip can never reach the Doc), then `await __postText(KEY, n, DOC, OLD, NEW)`: the same hash
   check as above (stops with st 'changed' if the Doc is no longer OLD), write, read back, check = NEW.
5. **Reading a Doc without the key** (`__fwdDoc` in the Sudhar Desk tab): the text goes app tab → BroadcastChannel
   'sd-fwd' → a relay tab (bridge: forwards to its opener) → that YouTube tab (`__sdput`, the recorders' own upload path)
   → cache → `bin/getdoc.py KEY VM/doc_orig.txt`. The bridge and the YouTube-tab listener are small injections, no key.
6. The app reloads itself after every push that changes APP_VERSION — everything injected into the Sudhar Desk tab is
   gone then: inject posttext.js / __fwdDoc again (wait until `typeof gasGetText==='function'`).

### C11. The ✎ list and the report
1. `python3 t/merge_review.py $SD_REPO/review/YT.json VM/final.txt VM/items_all_final.json <tag>` — items have
   `id, cur (text now), alt (text before), kind (applied / check / auto), conf, why, heard, t (ms)`.
2. Commit `review/YT.json` (+ rule changes) with the attribution lines, push, and check the live site serves it.
3. Tell Manav per Doc: words fixed, mantras, આગળે (likely), how many spots to listen to, what was not possible,
   credit used. Then learn from his finished pass (C12).

### C12. After Manav finishes his own pass — learn
Compare his finished Doc with what Claude posted (word diff): which changes he undid, what he still had to fix. Turn
every repeated pattern into a rule in RULES.md (what) and JUDGE.md (how to decide), with his own examples, and note the
numbers in "Results so far". This is where all the rules came from (videos 9–13, ઉપનિષદ - 1).
`python3 t/learnedits.py VM/final.txt VM/manav_final.txt book/NAME_gu.txt VM/learn.json` does the comparison (read his
Doc with `bin/readdoc.py DOC VM/manav_final.txt`): punctuation he changed (with the book's mark where he reads), words he
changed (and whether his word is the book's). 15 Nov, Docs 5, 22, 24, 25, 27: 417 punctuation changes — 150 commas added,
about 40 "?" added, stops moved over trailing words, dashes and semicolons → `proofreading/MANAV_MARKS.md` (all examples)
and PUNCT.md (the old "never add a comma" rule was wrong).

---------------------------------------------------------------------------------------------------------------

## Part D — Problems already met (so you do not repeat them)
- Saving fails with "Failed to fetch" → the Doc is not editable by link (B1), or the Apps Script threw. Nothing is changed.
- Gemini 402 RESOURCE_EXHAUSTED → no credit: use `NOGEM=1` and `proof/NOGEM.md` (stricter: one engine alone was right
  only 2–4% of the time), tell Manav, offer a Gemini pass later. Its retries also clog the pool — restart stream2 with NOGEM.
- Recorder did not move to START → it must use `movie_player.seekTo`, then wait until the video plays near START.
- 31 Oct: YouTube **muted** the recording tabs after ~30 s, so the recordings were digital silence while the video
  kept playing — and the silent pieces were still sent to Sarvam (charged by duration, ~₹20 lost). Now recorder3.js
  unmutes on every volume change and every tick, and stream2.py refuses pieces that are more than 20% silence
  ("SILENT piece, not sent"). Still: one minute after starting, decode the first parts and check they are not silent.
- An automatic safety check refuses to put the Apps Script URL or keys into a YouTube tab → use the relay (C2.0).
- Background jobs started with `&` are killed after a few minutes → always the Bash tool's run_in_background.
  Its default time limit is 30 minutes: give the collector and stream2.py `timeout` 7200000 (2 h), or they are stopped
  in the middle of a long recording (5 Nov, Maha part 3). Both resume when restarted (saved parts and finished
  `.sar.txt` pieces are skipped), so restart them between Sarvam pieces.
- yt-dlp from the cloud is blocked by YouTube's bot check; do NOT try other player clients. Use the browser (C2, C3).
- `finalvid.py` ignores candidate decisions unless they are merged into `VM/cands_out.json`.
- A judge sometimes puts a word on the wrong side of a full stop (a closing કે/છે, or તો કે / અને that open the next
  sentence: "છે તો કે." instead of "છે. તો કે"), or "fixes" a restatement → DROP it and do it in manual.json.
- `dropmantra.py` hides every spot inside a mantra item's `alt` from the judges — keep mantra `alt`s tight, and check
  the dropped spots yourself (video 39: સાક્ષી ગોપાલ તો સુંદર → અંદર was hidden that way).
- When items are changed by later steps (mantra replaced around a fix, punctuation), re-check that every ✎ item still
  finds its text; fold lost ones into the item that replaced them.
- `pauses.py` can match the wrong offset when a recording starts in the middle → pass the known offset.
- RULES.md sections were once lost in an edit — after editing the rule files, `git diff` before committing.
- **Work folders from an earlier series** (6 Nov): `v9`, `v10`, `v12`, `v13` already held October files of the શાશ્વત
  સંવાદ videos 9–13 (old `j_*_out.json`, `decisions.json`). `finalvid.py` globs `VM/j_*_out.json`, so an old judge file would
  have been applied to the new video. Before starting video NN, check that `vNN/` is new or empty; move old files to
  `vNN_oct/` (`find vNN -newermt <today>` keeps today's).
- **stream2.py lost the last piece of a recording** (6 Nov, video 6): when a recording finished, the cuts were recomputed
  from zero, and the tail (597–778 s) was merged into the first piece that was already transcribed, so it was never sent.
  Fixed: the cuts already made are kept (`KEY_cuts.json`). Check `KEY_cuts.json` → `"final": true` and the last cut = the
  recording length; if a piece is missing, run stream2 again for that key and re-fuse (carry the judges' decisions over by
  matching items on pos/end/old text — new items only need judging).
- **The Doc's hash for the post** must come from the Apps Script's own text: read it with `browser/docget.js`
  (`window.__docGet(KEY, DOC)` in the Sudhar Desk tab) and `bin/getdoc.py KEY VM/doc_orig.txt`.
- **One set of YouTube tabs for many videos** (6 Nov): `browser/recorder_fn.js` defines `__loadVid(id)` (the player's
  `loadVideoById`, which keeps the relay), `__startRec(KEY,START,END)` and `__getCaps(KEY)`. Inject it once per tab. The
  recorder reuses the tab's audio graph (`createMediaElementSource` works only once per video element).
- **Silent tabs (18 Nov):** open each YouTube tab on a placeholder address (`https://www.youtube.com/watch?v=xxxxxxxxxx0`,
  no video), run `browser/silent_tab.js` (hooks every new `<video>` into a hidden audio graph, adds the relay button),
  click the button, fill the relay, inject `recorder_fn.js`, then `__loadVid(ID)` and `__startRec(KEY,START,END)`. Check
  `document.querySelector('video').__g` is set before starting. A tab can reload by itself (Chrome memory saver): `__R`
  is then gone — set the tab up again and record the rest under a new key (decode the partial key with a partial log).
  Book pages: `gyan/mkstrips.py` + typing agents (`gyan/clean/BRIEF.md`, `NOTES.md`: this font prints દૃ as દ).
- **One video in parts at once (Manav, 27 Nov: "i want to speed this work")**: recording is real time, so a long video
  is recorded in 4 parts in parallel (122: 82 min → ~21 min). From the set-up YouTube tab, inject a button that runs
  `(window.__kids=window.__kids||[]).push(window.open('https://www.youtube.com/watch?v=xxxxxxxxxx0','_blank'))` and
  make one real click per new tab. In each new tab run the silent_tab.js hook + `__sdput` part (no relay button), then
  `window.__rw=window.opener.__rw` — the opener's relay serves every tab, so no new relay and no key in the chat; test
  `__sdput('test',0,'hi')` → true. recorder_fn.js once in the first new tab; the others copy it with
  `(0,eval)('window.__startRec='+opener.__kids[0].__startRec.toString()+';window.__loadVid='+opener.__kids[0].__loadVid.toString())`.
  Parts overlap 20 s (v122a 0–1260, b 1240–2500, c 2480–3740, d 3720–end); one collect.py and one stream2.py per key
  (one background command each, `&` + `wait`); fusem/pauses take all keys as for 116 (a/b). Not 10 parts at once: ten
  streams from one browser invite YouTube's bot check (never work around it) and every part adds a seam.
- **Extra tabs, new way (23 Dec, part 32):** YouTube refuses eval now, so do not copy the recorder into the extra tabs: run
  `browser/recorder_win.js` once in the main tab and drive all tabs from there (`__silent(w)`, `__loadIn(w,ID)`, screenshot each
  extra tab once so its video loads, then `__recIn(w,KEY,START,END)`). A new upload can lack captions for an hour or more:
  record first, ask `__hascap(ID)` now and then, and load the video again before `__cap`.
- If Manav's computer sleeps, Chrome stops answering and the recordings stall: tell him, carry on with work that needs no
  browser (book pages, judging), and check the recorders (`window.__R`) when Chrome is back.

- **Old helper scripts write the repo** (6 Nov): `t/mkreview2.py` (October, શાશ્વત સંવાદ) rewrites `review/*.json` of the
  old videos 7–13 when run — it was run by mistake to print a list; the changes were set aside with `git stash`, nothing
  committed. Use `t/revlist.py VID` to list judge decisions with context (id, f/m/a, →[new], ⟪old⟫, S/Y/B, why).
  Always `git status` before `git add`, and add only the files of the video being posted.
- `pauses.py` found no offset for whole recordings (video 12 a/b): pass `part.wav:START:0.1` — the recorder seeks to START,
  so the offset is about 0.1 s (it was 0.1–0.14 everywhere it could be measured).

## Part E — Standing rules from Manav (summary; full text in RULES.md)
- Don't change the words the speaker said. Learn from his edits.
- Mantras: replace with the standard text (internet + the book), his layout, only the recited part.
- Sanskrit terms in the Gujarati get the visarga: ભૂઃ, ભુવઃ, સ્વઃ, જ્યોતિઃ.
- આગળે after અહીંયા/ત્યાં/જ્યાં/ક્યાં (place) → write આગળે, mark "likely".
- No paragraph break in the middle of a sentence. No quotation marks or brackets in transcripts.
- Ask before anything that cannot be undone. Doc changes only through the Apps Script with the hash check.
- Secrets (SECRET, CAP_KEY, API keys) never in chat, files in the repo, or commits.

## Part F — Done so far
| Doc | YouTube | Contents | State |
|---|---|---|---|
| શાશ્વત સંવાદ 6–13 | see index.html | | corrected, Manav checked 9–13 |
| ઉપનિષદ - 1 | sBXs4P2SE2U | અથર્વશિર ઉપનિષદ્ | corrected 29 Oct, Manav finished 30 Oct |
| ઉપનિષદ - 38-1 | fWU6DWzNHN0 | મણ્ડલબ્રાહ્મણોપનિષદ્ ૧ (89 s, the start of the introduction) | posted 4 Nov (Sarvam + book), 4 ✎ |
| ઉપનિષદ - 38-2 | dhb0yGKvDkI | મણ્ડલબ્રાહ્મણોપનિષદ્ ૨ (intro to બ્રાહ્મણ 2 ખંડ 1) | posted 4 Nov (Sarvam + book typed from the page images, no Gemini), 215 ✎ |
| ઉપનિષદ - 39 | 6AO_nSW_Rig | મણ્ડલબ્રાહ્મણોપનિષદ્ ૩ (2nd ખંડ to the end) | posted 31 Oct (Sarvam + book, no Gemini), 182 ✎; Manav listening (4 Nov) |
| ઉપનિષદ - 40 | 4Qr-R5LMUh0 | મહાવાક્યોપનિષદ્ & મૈત્રેય્યુપનિષદ્ ૧ | posted 30 Oct (Sarvam + book, no Gemini), 109 ✎; Manav FINISHED (in "total final", do not touch): of 99 applied changes he undid 1, changed 7 further |
| ઉપનિષદ - 41 | wHLe6v2nhNk | મૈત્રેય્યુપનિષદ્ ૨ & યાજ્ઞવલ્ક્યોપનિષદ્ | posted 30 Oct (Sarvam + book, no Gemini), 210 ✎; Manav FINISHED (in "total final", do not touch): of 186 applied changes he undid 4, changed 6 further; took out the empty lines around mantras (RULES 5) |
| ઉપનિષદ - 128 | Cnlxw_9qLnE | મહોપનિષદ્ ૧ | posted 5 Nov (Doc + Sarvam + book), 169 ✎ |
| ઉપનિષદ - 129 | 9pPrQQvohU0 | મહોપનિષદ્ ૨ | posted 5 Nov, 216 ✎ |
| ઉપનિષદ - 130 | c-ugolBSmdo | મહોપનિષદ્ ૩ | posted 5 Nov, 389 ✎; જોવે → જોઈએ fixed 6 Nov |
| ઉપનિષદ - 131 | 5mVrWO5YWXs | મહોપનિષદ્ ૪ | no Doc and no captions: new Doc from Sarvam alone (Part G), posted 6 Nov, 350 ✎ |
| ઉપનિષદ - 2 | Gdf-v5vCaxE | અધ્યાત્મોપનિષદ્ ૧ | posted 6 Nov (Doc + Sarvam + captions + book), 137 ✎ |
| ઉપનિષદ - 3 | 26BCmgXarnQ | અધ્યાત્મોપનિષદ્ ૨ | posted 6 Nov, 27 ✎ |
| ઉપનિષદ - 6 | dAcFljzoovI | અવધૂતોપનિષદ્ | posted 6 Nov, 100 ✎ |
| ઉપનિષદ - 7 | 8ezSSa_Fekc | આત્મપૂજોપનિષદ્ (Ganapati Atharvashirsha recited) | posted 6 Nov, 32 ✎ |
| ઉપનિષદ - 9 | n1jM69CmFzo | આત્મબોધોપનિષદ્ | posted 6 Nov, 75 ✎ |
| ઉપનિષદ - 10 | AFwySZGsBQo | આત્મોપનિષદ્ | posted 6 Nov, 131 ✎ |
| ઉપનિષદ - 12 | aN-h116qCHU | આરુણિકોપનિષદ્ | posted 6 Nov, 38 ✎ (first post without the cache key, posttext.js) |
| ઉપનિષદ - 13 | 4i2gQGDZIDQ | આશ્રમોપનિષદ્ + કઠરુદ્રોપનિષદ્ | posted 6 Nov, 49 ✎ |
| ઉપનિષદ - 14 | KDzXX0WYXhM | કુંડિકોપનિષદ્ ૧ | posted 6 Nov, 27 ✎ |
| ઉપનિષદ - 15 | qL7csyr5HEc | કુંડિકોપનિષદ્ ૨ | posted 6 Nov, 61 ✎ |
| ઉપનિષદ - 16 | QXl32jx-G2s | કૈવલ્યોપનિષદ્ ૧ | posted 6 Nov, 36 ✎ |
| ઉપનિષદ - 17 | F7TunKZ2_V8 | કૈવલ્યોપનિષદ્ ૨ | posted 6 Nov, 17 ✎ |
| ઉપનિષદ - 18 | lqmE7p2GCjw | કૌષીતકિબ્રાહ્મણોપનિષદ્ | posted 6 Nov, 143 ✎ |
| ઉપનિષદ - 19 | z3RMzwt2Cas | ક્ષુરિકોપનિષદ્ ૧ | posted 6 Nov, 78 ✎ (pauses: v19b needed a fixed offset, `:0.14:fix`) |
| ઉપનિષદ - 20 | JRrJR3wVyVA | ક્ષુરિકોપનિષદ્ ૨, guided meditation | posted 6 Nov, 37 ✎; Doc was the captions: اللہ on the silent part removed, 4th જય સચ્ચિદાનંદ added; no PUNCT pass (music: pause offsets unreliable) |
| ઉપનિષદ - 22 | p9l_rU1GgDk | જાબાલદર્શનોપનિષદ્ ૧ | posted 7 Nov (Doc + Sarvam + captions + book), 216 ✎; first direct post from the work folder (`bin/postdoc.py`) |
| ઉપનિષદ - 23 | CmC12T0YSeo | જાબાલદર્શનોપનિષદ્ ૨ (4 min) | posted 7 Nov, 8 ✎ (judged by hand) |
| ઉપનિષદ - 24 | SNFkEooCbPM | જાબાલદર્શનોપનિષદ્ ૩ (ખંડ 5–8) | posted 7 Nov, 136 ✎ (v24b pauses needed `:0.1:fix`) |
| ઉપનિષદ - 25 | nVxpSqF7rsA | જાબાલદર્શનોપનિષદ્ ૪ (ધારણા to the end) | posted 7 Nov, 16 ✎ |
| ઉપનિષદ - 26 | 0SNy2V7byT8 | જાબાલોપનિષદ્ | posted 14 Nov (Doc + Sarvam + captions + book), 122 ✎ (v26b pauses needed `:0.1:fix`; overlapping last-step rows folded into one item) |
| ઉપનિષદ - 27 | V9-CBLBEGPk | જાબાલ્યુપનિષદ્ + તુરીયાતીતોપનિષદ્ | posted 14 Nov, 85 ✎ (5 check); book names જાબાલિ, પિપ્પલાદિ, ષડાનન; mkchecks put a dropped છે/કે after the stop in 3 alts (fixed by hand) |
| ઉપનિષદ - 28 | MmU6HmzXdWI | દ્વયોપનિષદ્ · નારદપરિવ્રાજકોપનિષદ્ | posted 14 Nov, 167 ✎; 102 min, 3 recordings (0, 2030, 4060); v28c pauses needed `:4060:0.12:fix` (the automatic search found no lock); book p. 136–188 typed |
| ઉપનિષદ - 31 | xFf0WRNJA_s | પરમહંસ પરિવ્રાજકોપનિષદ્ | posted 14 Nov, 103 ✎; recorded in 3 tabs (0–1200, 1180–2380, 2360–3545); v31a pauses needed `:0:0.15:fix` (no lock in the shanti); the read Sanskrit passage (p. 205–206) laid out one line per sentence |
| ઉપનિષદ - 34 | 6zVFcJRjQfs | બ્રહ્મબિન્દૂપનિષદ્ · બ્રહ્મવિદ્યોપનિષદ્ part 1 | posted 14 Nov, 305 ✎; 2:57 long, recorded in 3 tabs (0–3560, 3540–7100, 7080–10652); pauses with fixed offsets (0.17/0.11/0.12; one window locked at 67 s, wrongly); opening Ganapati Atharvashirsha in the same standard text as ઉપનિષદ - 7; 3 સહ નાવવતુ and a પૂર્ણમદઃ in standard text; book OCR p. 225–242 (bbv34); 5 judge files + 3 punctuation parts |
| ઉપનિષદ - 35 | GqLUEvRXWy4 | બ્રહ્મવિદ્યોપનિષદ્ part 2 | posted 14 Nov, 107 ✎; one recording; book OCR p. 239–242 (bv35); opening સરસ્વતી prayer and closing સહ નાવવતુ in standard text; 5 paragraph joins; judges and punctuation at xhigh effort |
| ઉપનિષદ - 36 | 71oMOFW1UoQ | બ્રહ્મોપનિષદ્ | posted 14 Nov, 96 ✎; recorded in 2 tabs (0–1120, 1100–2218); pauses with fixed offsets (`:0:0.12:fix`, `:1100:0.16:fix`; the last minute locked at 6.3 s, wrongly); mantra 1 recited in Sanskrit, written from the book (Gita Press reading) checked against sanskritdocuments.org; book OCR (brahma36) |
| ઉપનિષદ - 37 | QBhk5VXzun0 | ભિક્ષુકોપનિષદ્ | posted 14 Nov, 51 ✎; one recording; pauses needed `:0:0.11:fix` (no lock in the first 5 minutes); book OCR (bhikshu37); પૂર્ણમદઃ in standard text at both ends |
| ઉપનિષદ - 42 | RQkypq_YOpM | યોગતત્ત્વોપનિષદ્ | posted 14 Nov, 206 ✎; recorded in 3 parts; book OCR p. 283–296 (yogatattva42); opening and closing સહ નાવવતુ in standard text; the Doc's brackets glued to a suffix ()ને, )થી) came out as a stop — joined by hand (વસ્તુને, આઘાતથી); કૈવલ્ય, સ્ફુરણ, સુષુમ્ણા spelled as in the book |
| ઉપનિષદ - 43 | 0_ybCUI1FSM | વજ્રસૂચિકોપનિષદ્ & શાટ્યાયનીયોપનિષદ્ | posted 14 Nov, 259 ✎; recorded in 4 tabs (0, 1710, 3420, 5130); pauses `:0:0.08:fix` and `:3420:0.07:fix` (windows locked at 106 s and 66 s, wrongly); a line left by an earlier AI cleaner (અહીં સુધારેલું લખાણ આપેલું છે:) removed and the orphan છીએ. joined back; ૐ આપ્યાયન્તુ, પૂર્ણમદઃ and મન એવ મનુષ્યાણાં … in standard text; book OCR (vajra43) |
| ઉપનિષદ - 44 | dm1CacOZiPE | શાણ્ડિલ્યોપનિષદ્ part 1 | posted 14 Nov, 154 ✎; recorded in 2 tabs; first 7 minutes of pauses unmatched (chant); judges' deletions left ",," ",." "!!" and "અને." — fixed by manual rows; book spellings (શાંડિલ્ય, ધૃતિ, હ્રી, પૂષા, કુહૂ, ઘુમાવ) with the new `t/wordfix.py`; ભદ્રં કર્ણેભિઃ and Gita 4.24 in standard text |
| ઉપનિષદ - 45 | MHyK49gBJPo | શાણ્ડિલ્યોપનિષદ્ part 2 | posted 15 Nov, 361 ✎ (21 check, 32 book punctuation); recorded in 4 tabs (0, 1770, 3540, 5310) over two days (Chrome was off at night); ગુરુઃ સાક્ષાત્ … and હિરણ્યગર્ભો યોગસ્ય વક્તા … in standard text; first PUNCT run with the new comma lessons (≈ 90 marks, mostly commas); book spellings સીત્કાર, વિનષ્ટ |
| ઉપનિષદ - 46 | BvRXB5AEyTU | શાણ્ડિલ્યોપનિષદ્ part 3 | posted 15 Nov, 69 ✎; ચૈતન્યં શાશ્વતં … in standard text; book: અવરુદ્ધ, ભુવઃ / સ્વઃ / મહઃ લોક, કૂર્મ નાડી (the loka list differs from the book where he explains — kept) |
| ઉપનિષદ - 47 | 6yF4QMABoWM | શાણ્ડિલ્યોપનિષદ્ part 4 | posted 15 Nov, 71 ✎; few book passages (he mostly explains) |
| ઉપનિષદ - 49 | D8PeLB03Ycs | શાણ્ડિલ્યોપનિષદ્ part 6 | posted 15 Nov, 40 ✎ (mostly his explanation; no book passages found) |
| ઉપનિષદ - 50 | gjNpSaWSIK8 | શાણ્ડિલ્યોપનિષદ્ part 7 (અધ્યાય 2–3) | posted 15 Nov, 52 ✎ (16 book punctuation); closing ભદ્રં કર્ણેભિઃ in standard text; names as in the book (શાંડિલ્ય, અથર્વા, અત્રિ); પીત રંગ (Doc: પિત્ત); an earlier AI rewrite (આ સાંભળીને શાંડીલ્ય ઋષિ … કરવા ગયા) replaced by what he said, as one ✎ item |
| ઉપનિષદ - 51 | 30FKx1zO9Nw | શારીરકોપનિષદ્ | posted 15 Nov, 149 ✎; book OCR p. 332–334 (shariraka); આવાહનં ન જાનામિ …, the opening and closing સહ નાવવતુ (the Doc had lost the first half of the closing one) and the first mantra ૐ અથાતઃ પૃથિવ્યાદિ … in standard text; જિહ્વા (Doc: જીવવા), ભોક્તા; brackets two in a row made backbone_m fail — fixed (lookahead) |
| ઉપનિષદ - 52 | AAkSInM5Lr0 | સંન્યાસોપનિષદ્ part 1 | posted 15 Nov, 194 ✎ (6 to listen); book OCR p. 322–337 (sannyasa); ૐ ભૂઃ સ્વાહા, સંન્યસ્તં મયા; book punctuation (10) and spellings યજ્ઞોપવીત, ઋત્વિજ, આવસથ્ય, આનુશ્રવિક, તુષાગ્નિ, આપ્તબંધુ, સમભાવયુક્ત, પાશ, ચિહ્ન; મળદું → મડદું; overlaps the old tools could not merge → new t/mergealign.py |
| ઉપનિષદ - 53 | N_Zh1SR6r58 | સંન્યાસોપનિષદ્ part 2 | posted 15 Nov, 120 ✎ (6 to listen); book OCR p. 322–337 (sannyasa); પૂર્ણમદઃ in standard text; book punctuation (4) and spellings માધુકરી, નશ્વર, શ્રોત્રિય, વિષ્ઠા, પ્રાયઃ; ભિક્ષાં દેહિ; કાલકૂટ / સ્મશાનવત asides without brackets |
| ઉપનિષદ - 54 | YdR4o3seGrg | સ્વસંવેદ્યોપનિષદ્ part 1 | posted 17 Nov, 46 ✎; book OCR p. 357–359 (svasam); opening પૂર્ણમદઃ in standard text; one paragraph break inside a sentence joined; book check agent (20 rows): the book's brackets (આત્મતત્વની નિષ્ઠા)ની, આગળ (આદિ), ગુરુ (મહાન), (જ્ઞાન હેતુ); ગોદાતા, ગોહંતા, સર્વપાપનિષ્ઠ, મૃત્તિકાપિંડમાં, પ્રામાણિકતા, ગુહામાં પ્રવિષ્ટ; 6 listen notes (book words he skipped) |
| ઉપનિષદ - 55 | 9qlVeufLJDw | સ્વસંવેદ્યોપનિષદ્ part 2 | posted 15 Nov, 34 ✎; book OCR p. 357–359 (svasam, ocrlabel.py); closing પૂર્ણમદઃ in standard text on its own lines; ન માતા, ન પિતા … commas from the book; તત્; અહીંયા ગાળે આસ સંવેદ્યો → અહીંયા આગળે આ સ્વસંવેદ્યોપનિષદ |
| ઉપનિષદ - 56 | fA8ld5EeUo8 | સુબાલોપનિષદ્ part 1 | posted 17 Nov, 80 ✎; book OCR (subala); opening પૂર્ણમદઃ in standard text; a clause the Doc had cut off by a full stop (… વિલીન થાય છે એમ કહેવામાં આવ્યું છે) and a paragraph break inside a sentence joined; book check agent (54 rows): 18 book brackets written as printed ((ભક્ષ), (મુક્તિ), હિરણ્ય (સ્વર્ણ)ની, આ આત્મા (પ્રત્યગાત્મા), …), રૈક્વ, ઘોરાંગિરસે, તુરીયમાં, તન્માત્રાઓ, સંવત્સર, પરશુ, જંઘા, શૂદ્ર, બ્રાહ્મણોઽસ્ય મુખમાસીત્, hyphens as in the book (આહાર-વિહાર, હાથ-પગ) |
| ઉપનિષદ - 57 | hrx-Jm8L2dw | સુબાલોપનિષદ્ part 2 | posted 17 Nov, 289 ✎; recorded in 2 tabs (0–2300, 2280–4581) — Chrome went offline with 80 s left; the recording finished when it came back and the last 2.5 minutes were transcribed separately (`v57d_p04`) and compared — one word back to what he said (પરમાત્મા શક્તિની); Ganapati Atharvashirsha, ૐ નમો નારાયણાય ×4 (the Doc had 3) and the closing પૂર્ણમદઃ in standard text; the 6th khand verses he recites (નૈવેહ કિંચનાગ્ર …) as the book prints them; 5 paragraph breaks inside sentences joined; book check by two agents (145 rows): ઘોરાંગિરસ, રૈક્વ, અપાન્તરતમ, the નાડી names (વિરાજા, જિતા, શુશિરા), મહર્લોક / જનોલોક / તપોલોક / સત્યલોક, પૂર્ણકામ, તુરીય, બોદ્ધવ્ય, book brackets where read bare; કોષ and જાગૃત kept (Manav's spelling); vena cava left as he says it |
| ઉપનિષદ - 58 | HnDjBlE0hiU | હંસોપનિષદ્ | posted 17 Nov, 101 ✎ (2 to listen: જય સ્વચ્છતા at the end — both recognisers hear it); recorded in 2 tabs (0–1330, 1310–2632) with the silent recorder; pauses needed fixed offsets (0.08 / 0.1: 15 minutes of silent meditation broke the lock); opening and closing પૂર્ણમદઃ in standard text; book check (61 rows): 8 book brackets, સનત્કુમાર, ષટ્ચક્રવેધન, ઇન્દ્રિયનિગ્રહયુક્ત, તુરીયાતીત, અજપોપસંહાર, ચિણી / ચિંચિણી, the Sanskrit lines in standard text; સોહમ kept (Manav writes સોહમ, 37× in his Docs); `t/wordfix1.py` applies rows one by one when the batch fails |
| ઉપનિષદ - 59 | faZ-jBiRwkA | અમૃતનાદોપનિષદ્ | posted 18 Nov, 335 ✎; recorded in 3 silent tabs; first Doc checked against the real જ્ઞાન ખંડ (typed from Manav's PDF, pages 29–35): 77 book rows (brackets read bare, વેધન, શમન, ઘુમાવીને, કૈવલ્ય (મોક્ષ)), 6 listen notes (બબી, ટ્રાન્ઝિટ/ટ્રાન્ઝિસ્ટર, સાધનાનો ક્રમ) |
| ઉપનિષદ - 60 | -iQVuAptg6U | ઈશાવાસ્યોપનિષદ્ | posted 18 Nov, 263 ✎; recorded in 2 tabs + 2 gap tabs (one tab reloaded itself: v60a 0–1866, v60b 1866–2166, v60d 2150–2285, v60c 2260–3751; pauses with fixed offsets for b and d); જળ-ચેતન → જડ-ચેતન throughout; 86 book rows (39 book brackets read bare, પૂષન્/પૂષન, પ્રાજાપત્ય, સંકલ્પકર્તા, આધિભૌતિક); તે પૂર્ણ હું (captions hear હું, Sarvam not) to listen |
| ઉપનિષદ - 29 | SVuerlTFeHI | નિર્વાણોપનિષદ્ · પંચબ્રહ્મોપનિષદ્ | posted 14 Nov, 76 ✎; opening prayer = સત્યનારાયણ કથા 1.8–9 (standard text found online), સહ નાવવતુ as in 48 |
| ઉપનિષદ - 30 | txdQ3939tmk | પરબ્રહ્મોપનિષદ્ | posted 14 Nov, 92 ✎ (3 check); book = Tesseract OCR of p. 197–203 (not typed); judges' moved-word pairs and the ? after a fix folded by hand |
| ઉપનિષદ - 5 | 8YbF5PwMMnU | અધ્યાત્મોપનિષદ્ ૩ | no Doc: new Doc from Sarvam + captions hint + book (PDF 24–29 typed), posted 7 Nov, 92 ✎ |
| ઉપનિષદ - 48 | Cv61CQOqbIw | શાણ્ડિલ્યોપનિષદ્ ૫ (guided meditation) | no Doc: new Doc from Sarvam (Part G), posted 7 Nov, 13 ✎; shared with manavk7 as editor |
| ઉપનિષદ - 142 | 5A0I2r8P50k | લાઙ્ગૂલોપનિષદ્ (Hanuman mantras) | no Doc: new Doc (Part G), posted 7 Nov, 90 ✎ (17 check items on mantra words); no book (not in બ્રહ્મ વિદ્યા ખંડ) |
| ઉપનિષદ - 62 | Akjw_KJEq2k | કઠોપનિષદ્ (ભાગ ૧) | posted 19 Nov, 274 ✎; 85 book rows (નચિકેતા spelling, વિશ્વજિત, અર્ઘ્ય, ઇષ્ટકા, નાચિકેત, 24 book brackets read bare), 3 listen notes |
| ઉપનિષદ - 61 | Fymt0eQSSmk | એકાક્ષરોપનિષદ્ + ઐતરેયોપનિષદ્ | posted 19 Nov, 519 ✎; 3 silent tabs; 199 book rows (એકાક્ષર + ઐતરેય: હિરણ્યગર્ભ, નાભિ, વષટ્કાર, આપઃ, અપ્, મરીચિ, અમ્ભ, શબ્દકલ્પદ્રુમ, ભ્રમબુદ્ધિ, ~45 book brackets read bare); 12 listen notes (ગજસુકુમાર, શાન્તાકારં, પ્રજ્ઞાનરૂપ, ત્રીજો જન્મ …) |
| ઉપનિષદ - 63 | ug3fkOawPIk | કઠોપનિષદ્ (ભાગ ૨) | posted 19 Nov, 196 ✎; 2 tabs; 69 book rows (નચિકેતા/નાચિકેત, વરણ, સાન્નિધ્ય, પ્રેય-પથ, મૂળિયાં સોતું, 28 book brackets); hyphen-only book spellings left out |
| ઉપનિષદ - 64 | ijfC_O_OHes | કઠોપનિષદ્ (ભાગ ૩) | posted 19 Nov, 467 ✎; 3 tabs; 160 book rows (નચિકેતા, સારથિ, એતદ્વૈ તત્, જડ યોનિઓ, ગાર્હપત્ય, ઓદન, શ્રદ્ધાસિક્ત, ~58 book brackets); bookpunct --keepstops |
| ઉપનિષદ - 65 | 6pC9GkXSq7Y | કેનોપનિષદ્ | posted 19 Nov, 117 ✎; book from the typed pages 73–78; 48 book rows (હૈમવતી, મઘવન, અંતર્ધાન, જાતવેદા, આધિદૈવિક, તદ્વન, 10 book brackets); he skips mantra 1.5 |
| ઉપનિષદ - 67 | tc0HXMSWc0o | છાંદોગ્ય ઉપનિષદ (ભાગ ૨) | posted 19 Nov, 219 ✎; book = Gemini docx (chandogya); 102 book rows (ઉદ્ગીથ, ઋક્, ઉત્, ઉદ્ગાતા, ઉષસ્તિ, કૌષીતકિ, પ્રવાહણ જૈવલિ, book commas and brackets); no apostrophes (ઓમ’માં) |
| ઉપનિષદ - 66 | 4qzSjrPtndY | ગાયત્ર્યુપનિષદ્ + છાંદોગ્ય ઉપનિષદ (ભાગ ૧) | posted 19 Nov, 474 ✎; book = Gemini docx (gayatri + chandogya); 244 book rows (મૌદ્ગલ્ય, વરણીય, તત્સવિતુર્વરેણ્યં, ઉદ્ગીથ, ઋક્, ઉત્, ઉદ્ગાતા, book commas and 8 book brackets restored) |
| ઉપનિષદ - 68 | 9Jd-exG25ZA | છાંદોગ્ય ઉપનિષદ (ભાગ ૩) | posted 19 Nov, 569 ✎; book = Gemini docx (chandogya); 4 mantras + ગીતા 4.24 in standard text; 256 book rows (ઉષસ્તિ, જ્યોતિષ્માન્, ઉપકોસલ, ગાર્હપત્ય, આહવનીય, સંવત્સર, જ્યેષ્ઠ, વસિષ્ઠ, આપઃ, book commas and brackets); t/widen.py widens repeated items |
| ઉપનિષદ - 70 | XZAtmqlJw3o | છાંદોગ્ય ઉપનિષદ (ભાગ ૫) | Doc 70-1; posted 19 Nov, 396 ✎; book = Gemini docx (chandogya 7–8: નારદ–સનત્કુમાર, ભૂમા, દહર, ઇન્દ્ર–વિરોચન); 188 book rows (સનત્કુમાર, વિજ્ઞાનવેત્તા, ભૂમા (મહાન્, નિરતિશય), અર–ણ્ય, ઐરમ્મદીય, સંપ્રસાદ, book commas and brackets). Doc 70-2 (ૐ શં નો મિત્રઃ…) is the next video |
| ઉપનિષદ - 69 | Y1PpzzkhGCE | છાંદોગ્ય ઉપનિષદ (ભાગ ૪) | posted 19 Nov, 509 ✎; book = Gemini docx (chandogya 5–6: પંચાગ્નિ, વૈશ્વાનર, ઉદ્દાલક–શ્વેતકેતુ); ગુરુ verse + ગીતા 4.24 in standard text; 209 book rows (અણિમા (સૂક્ષ્મવિદ્યા), વિદ્યુત (બાયોઇલેક્ટ્રીસિટી), ઉપદિષ્ટ, સ્રવિત, અપ્, ત્રિવૃત્, ૐ પ્રાણાય સ્વાહા, book commas); judge test high vs extra on j_4: same result on most lines |
| ઉપનિષદ - 70-2 | hjsaSNwsCzA | તૈત્તિરીયોપનિષદ્ (ભાગ ૧) | posted 19 Nov, 239 ✎; book = Gemini docx (taittiriya); opening ૐ શં નો મિત્રઃ in standard text; judges at high; two paragraph breaks inside sentences joined; book rows (વ્યાહૃતિ, ભૂઃ / ભુવઃ / સ્વઃ / મહઃ, પૂર્વરૂપ / ઉત્તરરૂપ / સંધિરૂપ, તપશ્ચર્યા, સહસ્રાર, ઇન્દ્રયોનિ, પૂંછડી, અહં વૃક્ષસ્ય રેરિવા in standard text, ~30 book brackets incl. ઋત (સનાતન સત્ય)); 5 listen notes; first Doc through the new book-bracket stop |
| ઉપનિષદ - 71 | qwZjZAziyhA | તૈત્તિરીયોપનિષદ્ (ભાગ ૨) | posted 19 Nov, 185 ✎; book = Gemini docx (taittiriya: બ્રહ્માનંદવલ્લી + ભૃગુવલ્લી); closing સહ નાવવતુ in standard text; judges at high; જળ→જડ, મળદા→મડદા; book rows (શ્રોત્રિય, આજાનજ, નિરાશ્રયરૂપ, અભયપદ, શ્લોકકૃત, ઉત્પત્તિકર્તા હિરણ્યગર્ભ, આશ્ચર્ય! આશ્ચર્ય!! આશ્ચર્ય!!!, ~25 book brackets); 1 listen note |
| ઉપનિષદ - 72-1 | FKe74eYwgpA | નાદબિન્દૂપનિષદ્ (ભાગ ૧) | posted 19 Nov, 160 ✎; book = Gemini docx (nadabindu, just before નિરાલમ્બ); opening ચૈતન્યં શાશ્વતં શાન્તં and બ્રહ્માર્પણં in standard text; judges at high; આગ્નેયી, મકાર, ઐન્દ્રી, શાંકરી, ગાંડીવ, ભાથું; book rows (પૂંછડી, નાદાનુસંધાન, જંઘા, ભૂઃ / ભુવઃ / મહઃ / જનઃ લોક, વાયુવેગિની, ધૃતિ, વિદ્યુન્માત્રા, ~20 book brackets incl. whole bracketed notes as printed); 5 listen notes |
| ઉપનિષદ - 72-2 | 2prgWqoLCZc | નાદબિન્દૂપનિષદ્ (ભાગ ૨) | posted 20 Nov, 299 ✎; Sarvam ran out of credits on 19 Nov (Manav recharged 20 Nov); the computer slept mid-recording, so 0–3661 s + a second recording 3590–4377 s; Doc made from YouTube captions (96% same), judges at high with NOGEM; closing ૐ શાન્તિઃ added; 16 book brackets by script + 15 more from the book check (આ મહાન્ નાદ (અનાહત ધ્વનિ), સૂક્ષ્મ (અતિમંદ), નિઃશબ્દ (શબ્દ રહિત), ક્ષીણ (લય) …); અંતર્લક્ષ, તુર્યાવસ્થા, ઉડ્ડીયાન, શંખ-દુંદુભિ, કાષ્ઠવત, સુષુપ્તિ; 12 listen notes for skipped book words |
| ઉપનિષદ - 73 | O1BQsXoXcAo | નિરાલમ્બોપનિષદ્ (ભાગ ૧) | posted 20 Nov, 140 ✎; the recording got mixed with a stopped one (key reused): the clean run cut from 995 s of v73a + the last 100 s recorded again (v73c); judges at high (NOGEM, Doc from captions); opening શાન્તિ પાઠ + ગુરુ વંદના verse (book v1) and બ્રહ્માર્પણં in standard text; verse 3 (કિં બ્રહ્મ । ક ઈશ્વરઃ …) on its own line; 7 book brackets by script + 9 from the book check (અરિષ્ટો (કષ્ટો)ની, સંપૂર્ણ (નામ, રૂપ વગેરે), કલ્પિત (એવી) …); પરમહંસ, કૈવલ્ય, મહત્ તત્વ, બૃહદ, અહં, આદ્યન્તહીન, સાન્નિધ્ય, કર્તાપન/ભોક્તાયન (book), દોરડામાં સાપની; 3 sentences rejoined across paragraph breaks |
| ઉપનિષદ - 74 | AyaymgdS11w | નિરાલમ્બોપનિષદ્ (ભાગ ૨) | posted 20 Nov, 121 ✎; judges at high (NOGEM, Doc from captions 94%); opening and closing શાન્તિ પાઠ in standard text (two items with context: the same cur twice); 5 judge rows overruled (2 sentence-final છે, ક્યાંય લખેલું છે?, pilgrimage ×2); 3 book brackets by script + 7 from the book check ((યથાર્થ) તપ, (એ) ગુરુકૃપાથી, ચિન્માત્ર સ્વરૂપ (જે કંઈ છે તે) …); સત્પુરુષ, અસત્, નિદિધ્યાસન, નિજ, ઇન્દ્રિયગમ્ય, સ વાયુપૂતો ભવતિ; કઈ→કંઈ, નહી→નહીં; 10 listen notes (verse 24 not in the video) |
| ઉપનિષદ - 75 | t72CZZ-fcms | પ્રણવોપનિષદ્ & પ્રશ્નોપનિષદ્ (ભાગ ૧) | posted 20 Nov, 348 ✎; judges at high (NOGEM, Doc from captions); ભદ્રં કર્ણેભિઃ શાન્તિ and the Gayatri in standard text; 9 sentence joins; bookpunct --keepstops with both books (57); 21 book brackets; BOOKCHECK in 2 parts (96 rows, 19 listen checks); his પીપલાદ kept (Sarvam hears it every time) |
| ઉપનિષદ - 76 | mDBsTmlt9hQ | પ્રશ્નોપનિષદ્ (ભાગ ૨) | posted 20 Nov, 56 ✎; judges at high (NOGEM); પૂર્ણમદ શાન્તિ in standard text; 12 book brackets (tanmatras etc.); BOOKCHECK 17 rows + 6 listen; one bookbrackets row was a false match (book prints પ્રકાશિત કરવા યોગ્ય પદાર્થ bare) — new vN/bb_skip.json lists rows looked at by hand and found wrong |
| ઉપનિષદ - 77 | XE97ZI8z_ow | પ્રશ્નોપનિષદ્ (ભાગ ૩) & મન્ત્રિકોપનિષદ્ | posted 20 Nov, 232 ✎; book: Gemini જ્ઞાનખંડ text (gyan/gem/gk_clean.txt) cut with bookbuild.py into book/mantrika (and mandukya, brihad for the next Docs); guru stotra, ભદ્રં (સ્વસ્તિ) and two પૂર્ણમદ શાન્તિ in standard text, verse 1 half as he reads it; c243 kept a sentence-final છે; 20 book brackets + BOOKCHECK 56 rows; new t/mergespan.py merges overlapping items over a span |
| ઉપનિષદ - 78 | gayoCFNt7ck | માણ્ડૂક્યોપનિષદ્ | posted 20 Nov, 85 ✎; book: જ્ઞાનખંડ pages 375–378 (book/mandukya); opening and closing સ્વસ્તિ શાન્તિ in standard text; book brackets (બ્રહ્મ), (વાસના)ના, (અથવા પરમાત્મા) — none after his એટલે કે (bb_skip.json); BOOKCHECK 31 rows + 8 listen |
| ઉપનિષદ - 79 | iNKY-Ca9Vds | બૃહદારણ્યકોપનિષદ્ (ભાગ ૧) | posted 20 Nov, 336 ✎; recorded in two keys (v79a 0–170 s, v79c 170 s–end: the player froze at 178 s and Chrome dropped out); book: જ્ઞાનખંડ (book/brihad); guru stotra, પૂર્ણમદ, અસતો મા (પવમાન) and the closing શાન્તિ in standard text; 21+1 book brackets (one false match skipped: the book prints જે વ્યક્તિ સામના ધનને bare); BOOKCHECK 106 rows + 35 listen checks (his અન્ય, અયાસ્ય, પ્રવાહમાં, તપ્તમાન kept where Sarvam agrees) |
| ઉપનિષદ - 80 | l1eBj9XM4M8 | બૃહદારણ્યકોપનિષદ્ (ભાગ ૨) | posted 21 Nov, 419 ✎; recorded in two keys (v80a 0–4600 s; the player stopped loading at 4603 s; v80b 4590 s–end recorded next morning) — the tail was first corrected from captions + book, then checked against Sarvam (25 fixes, 5 listen); pavamana mantra and closing પૂર્ણમદ in standard text; 41 book brackets; BOOKCHECK 85 rows + 56 listen |
| ઉપનિષદ - 82 | e0bfZ0KM_p4 | બૃહદારણ્યકોપનિષદ્ (ભાગ ૪) | posted 21 Nov, 18 ✎; a 4½-minute piece (end of the અંતર્યામી બ્રાહ્મણ, then the break); no mantra; he explains rather than reads the book here, so no book brackets |
| ઉપનિષદ - 81 | A888fA4BWVI | બૃહદારણ્યકોપનિષદ્ (ભાગ ૩) | posted 21 Nov, 599 ✎; one key (v81a; the collector stopped at its 100-min limit and was restarted — now COLLECT_MAX); book: જ્ઞાનખંડ (book/brihad); પૂર્ણમદ in standard text; 31 book brackets + word-by-word BOOKCHECK (175 fixes, 50 listen); the Doc's own note (અજાતશત્રુ) kept in brackets — Sarvam does not hear it |
| ઉપનિષદ - 83 | l-p8Bv6c4Xk | બૃહદારણ્યકોપનિષદ્ (ભાગ ૫) | posted 21 Nov, 634 ✎; recorded in two keys (v83a 0–3900 s, v83b 3880 s–end: one background job can't run 2 h); book: જ્ઞાનખંડ (book/brihad); closing પૂર્ણમદ + બ્રહ્માર્પણં in standard text; 33 book brackets + BOOKCHECK (171 fixes, 59 listen); Manav's bracketed speaker notes ((જનકે પૂછ્યું), (યાજ્ઞવલ્ક્ય)…) kept as brackets — backbone now keeps a short bracket after a full stop; ગાર્ગી વાચક્નવી (Sarvam: વાચક રવિ) |
| ઉપનિષદ - 84 | Y5gcmr0lktE | બૃહદારણ્યકોપનિષદ્ (ભાગ ૬) | posted 22 Nov, 264 ✎; one key v84a — Chrome went offline at 16 min and the player kept the rest; the collector resumed it later (piece 1 re-sent to Sarvam after the cuts changed); book: જ્ઞાનખંડ (book/brihad); અસતો મા + પૂર્ણમદ/ખં બ્રહ્મ in standard text; 19 book brackets + BOOKCHECK (63 fixes, 27 listen) |
| ઉપનિષદ - 85 | 8QAQQ7L4DiA | બૃહદારણ્યકોપનિષદ્ (ભાગ ૭) + મુણ્ડકોપનિષદ્ (ભાગ ૧) | posted 24 Nov, 692 ✎; 2:51 video in three keys (v85a/b/c; v85b parts had expired from the Apps Script cache and were re-sent from the browser store); book: જ્ઞાનખંડ brihad + mundaka (book_b/mundaka_gu.txt built with t/bookbuild.py); મુણ્ડક શાન્તિ, Gayatri with સ્વાહા, closing પૂર્ણમદ + બ્રહ્માર્પણં in standard text; 45 book brackets + BOOKCHECK (205 fixes, 83 listen); the Sanskrit verse ૐ બ્રહ્મા દેવાનાં પ્રથમઃ… (Sarvam heard it) is missing from the Doc — noted on its ✎ item |
| ઉપનિષદ - 86 | AtO34mbNsrQ | મુણ્ડકોપનિષદ્ (ભાગ ૨) + મુદ્ગલોપનિષદ્ (ભાગ ૧) | posted 24 Nov, 205 ✎; no YouTube captions: Sarvam with timestamps (SARTS=1, one key v86b) gave the word times (t/sarts.py → t/sarparas.py → sync tsv; the Doc kept); judges told Y = Sarvam again; book: જ્ઞાનખંડ mundaka + mudgala (book_b/mudgala_gu.txt built with t/bookbuild.py); અસતો મા, મુણ્ડક closing સ્વસ્તિ ન ઇન્દ્રો and મુદ્ગલ 1.1, 1.7, 1.8, 1.9 in standard text; 5 sentence joins; bookpunct --keepstops (42); 7 book brackets + BOOKCHECK (31 fixes, 35 listen) |
| ઉપનિષદ - 87 | 4w3GeeRPYVY | મુદ્ગલોપનિષદ્ (ભાગ ૨) + મૈત્રાયણ્યુપનિષદ્ (ભાગ ૧) | posted 24 Nov, 371 ✎; one key v87a (1:14:32); judges + CANDS at high; book: જ્ઞાનખંડ mudgala + maitrayani (book_b/maitrayani_gu.txt built with t/bookbuild.py); સહ નાવવતુ and the closing બ્રહ્માર્પણં in standard text; 6 sentence joins; bookpunct --keepstops (85); 36 book brackets + BOOKCHECK (68 fixes, 95 listen) |
| ઉપનિષદ - 88 | FY5kc7CUoqE | મૈત્રાયણ્યુપનિષદ્ (ભાગ ૨) | posted 24 Nov, 171 ✎; one key v88a; book: જ્ઞાનખંડ maitrayani; વિશ્વેશ્વર નમસ્તુભ્યં (મૈત્રાયણી 4), the Gayatri and the closing પૂર્ણમદઃ in standard text; 1 sentence join; જોવે → જોઈએ (listen); bookpunct --keepstops; 13 book brackets + BOOKCHECK (39 fixes, 20 listen); a PUNCT comma inside અત્ર-તત્ર-સર્વત્ર dropped (pc.txt hides hyphens) |
| ઉપનિષદ - 89 | hR0jCTAkxKM | શિવસંકલ્પોપનિષદ્ | posted 24 Nov, 35 ✎; one key v89a (10 min); book: જ્ઞાનખંડ shivsankalpa (book_b/shivsankalpa_gu.txt); all 6 મંત્રs in standard text (two lines each, single line breaks around); બી kept (Sarvam + captions); a phrase both engines lack at 1:35 (શિવસંકલ્પયુક્ત બનાવવાની…) left as a listen check; 2 book brackets + BOOKCHECK (8 fixes, 14 listen) |
| ઉપનિષદ - 90 | LtjOczN5NrQ | શુકરહસ્યોપનિષદ્ (ભાગ ૧) | posted 24 Nov, 105 ✎; one key v90a; book: જ્ઞાનખંડ shukarahasya (book_b/shukarahasya_gu.txt); the four મહાવાક્યs, સહ નાવવતુ + અથાતો રહસ્યોપનિષદં વ્યાખ્યાસ્યામઃ, વેદવ્યાસજી ઉવાચ and શ્રીશુક ઉવાચ… in standard text; 2 sentence joins; 1 book bracket + BOOKCHECK (15 fixes, 14 listen); judges resumed after a rate limit |
| ઉપનિષદ - 91 | m0GwgP0s1uM | શુકરહસ્યોપનિષદ્ (ભાગ ૨) | posted 24 Nov, 179 ✎; one key v91a; book: જ્ઞાનખંડ shukarahasya; the મહાવાક્ય ન્યાસ (શુકરહસ્ય 20) and તત્પદ ન્યાસ (23) in standard text as he reads them (his words kept where they differ from the book, noted), closing સહ નાવવતુ; the Doc's bracketed (એમ કહીને) notes kept, his spoken તો added; backbone fix: a repeated aside now gets one item per place (was 6 copies of the first); તત્વ spelling; 3 sentence joins; 15 book brackets + BOOKCHECK (50 fixes, 38 listen) |
| ઉપનિષદ - 92 | vTMkZ7JhgeM | શ્વેતાશ્વતરોપનિષદ્ (ભાગ ૧) | posted 24 Nov, 99 ✎; one key v92a; book: જ્ઞાનખંડ shvetashvatara (book_b/shvetashvatara_gu.txt); opening પૂર્ણમદઃ and શ્વેતાશ્વતર 1.1 (first half) in standard text; 1 sentence join; 4 book brackets + BOOKCHECK (14 fixes, 18 listen) |
| ઉપનિષદ - 93 | teV9CFGy5vg | શ્વેતાશ્વતરોપનિષદ્ (ભાગ ૨) | posted 24 Nov, 322 ✎; two keys v93a (0–3400 s) + v93b (3400 s–end); judges + CANDS at high (NOGEM); book: જ્ઞાનખંડ shvetashvatara (chapters 2–3); શ્વેતાશ્વતર 2.1 (યુઞ્જાનઃ), 3.14 (સહસ્રશીર્ષા) and ગીતા 15.14 (અહં વૈશ્વાનરો) in standard text, પચામ્યન્નં ચતુર્વિધમ્ inline; 8 sentence joins; 3 word moves as he says them (બની ગયું આહ્લાદક …); bookpunct --keepstops (38); 10 book brackets by bookbrackets + BOOKCHECK (45 fixes incl. brackets, 24 listen); સમવ્યાપ્ત → સંવ્યાપ્ત everywhere |
| ઉપનિષદ - 94 | t1_yxunEawQ | શ્વેતાશ્વતરોપનિષદ્ (ભાગ ૩) | posted 24 Nov, 78 ✎; one key v94a; judges + CANDS at high (NOGEM); book: જ્ઞાનખંડ shvetashvatara (chapter 4, meanings only, no Sanskrit recited); 1 sentence join; bookpunct --keepstops (21); 22 book brackets (11 by bookbrackets, 11 by BOOKCHECK) + BOOKCHECK (21 fixes, 13 listen); the video ends mid-word (પ્રકૃષ) |
| ઉપનિષદ - 95 | f10Tont8qU8 | શ્વેતાશ્વતરોપનિષદ્ (ભાગ ૪) | posted 24 Nov, 155 ✎; one key v95a; judges + CANDS at high (NOGEM); book: જ્ઞાનખંડ shvetashvatara (4.21 to the end); શ્વેતાશ્વતર 5.1 and 6.14 (first halves), 6.19 and the closing સહ નાવવતુ in standard text; 5 sentence joins; bookpunct --keepstops (25); about 45 book brackets (bookbrackets + BOOKCHECK) + BOOKCHECK (31 fixes, 22 listen); the book bracket (મારા જેવો) kept where he says પછી કૌંસમાં કહે છે |
| ઉપનિષદ - 96 | DWE4HokO5cs | સર્વસારોપનિષદ્ | posted 24 Nov, 123 ✎; one key v96a; judges + CANDS at high (NOGEM); book: જ્ઞાનખંડ sarvasara (book_b/sarvasara_gu.txt); the closing સહ નાવવતુ in standard text, ગીતા 2.23 (નૈનં છિન્દન્તિ) and ઈશ 15 (તત્વં પૂષન્નપાવૃણુ) inline; 3 sentence joins; bookpunct --keepstops (12); 7 book brackets by bookbrackets + BOOKCHECK (17 fixes incl. brackets, 21 listen: તુર્ય/તુરીય, કામના/કલ્પના …); કૂટસ્થ, જ્ઞાનઘન, ભાસિત, ઉપર્યુક્ત |
| ઉપનિષદ - 97 | Lzl3EgAZ4zc | સ્કન્દોપનિષદ્ | posted 24 Nov, 70 ✎; one key v97a; judges + CANDS at high (NOGEM); book: જ્ઞાનખંડ skanda (book_b/skanda_gu.txt); the closing સહ નાવવતુ in standard text; 2 sentence joins; bookpunct --keepstops (8); 4 book brackets by bookbrackets + BOOKCHECK (16 fixes incl. brackets, 17 listen: જ્ઞાન/ધ્યાન, નિર્માણ/નિર્વાણ, ઋષિદેવ/નૃસિંહ દેવ …); શૌચ, પાશ, સોહમ |
| ઉપનિષદ - 98 | XZofThVXgkE | અક્ષમાલિકોપનિષદ્ | posted 24 Nov, 51 ✎; one key v98a; judges + CANDS at high (NOGEM); no book here (Manav asked), so no book steps; the opening ગુરુ શ્લોક (ચૈતન્યં શાશ્વતં) and the ઋગ્વેદ શાંતિ (વાઙ્મે મનસિ, his નમો kept) in standard text; 3 sentence joins; letter names ઘકાર, એકાર, ટ/ત |
| ઉપનિષદ - 99 | VXT-Yc6Wjyg | અક્ષ્યુપનિષદ્ (ભાગ ૧) | posted 24 Nov, 26 ✎; one key v99a; judges + CANDS at high (NOGEM); no book here (Manav asked), so no book steps; the opening સહ નાવવતુ in standard text; 1 sentence join (ચાક્ષુસ્મતિ વિદ્યા) |
| ઉપનિષદ - 100 | QWhGetrBwJU | અક્ષ્યુપનિષદ્ (ભાગ ૨) | posted 24 Nov, 112 ✎; two keys v100a (0–3400 s) + v100b (3380 s–end); judges + CANDS at high (NOGEM); no book here (Manav asked), so no book steps; the ચાક્ષુષ્મતી વિદ્યા (અક્ષ્યુપનિષદ્ 1, the common Sanskrit edition, marked for Manav to check) and the closing સહ નાવવતુ in standard text; 4 sentence joins; લાહિરી મહાશય, પૂર્યાષ્ટક |
| ઉપનિષદ - 101 | etRuzzjd_es | અદ્વયતારકોપનિષદ્ | posted 24 Nov, 66 ✎; one key v101a; judges + CANDS at high (NOGEM); no book here (Manav asked), so no book steps; the opening and closing પૂર્ણમદઃ શાંતિ in standard text; 2 sentence joins; અદ્વયતારક, અંતરલક્ષ્ય, બ્રહ્મરંધ્ર, માણેકઠારી |
| ઉપનિષદ - 102 | LthljicH8h4 | કલિસંતરણોપનિષદ્ | posted 24 Nov, 22 ✎; one key v102a; judges + CANDS at high (NOGEM); no book here (Manav asked), so no book steps; the opening and closing સહ નાવવતુ and the 16-name મહામંત્ર (હરે રામ … હરે હરે, three times where he first chants it) in standard text; ષોડશ, દેવર્ષિ; listen: બ્રહ્મવિદ્યાના / બ્રહ્મહત્યાના |
| ઉપનિષદ - 103 | F3iiTvlSPiU | કાલાગ્નિરુદ્રોપનિષદ્ | posted 24 Nov, 27 ✎; one key v103a; judges + CANDS at high (NOGEM); no book here (Manav asked), so no book steps; the opening ગુરુ શ્લોક and both સહ નાવવતુ in standard text; 1 sentence join; his word order kept (આ અધ્યયન કરશે ઉપનિષદનું …); ગાર્હપત્ય, માધ્યંદિન, સદ્યોજાતાદિ પંચબ્રહ્મ |
| ઉપનિષદ - 104 | 8x66fq67pos | કૃષ્ણોપનિષદ્ | posted 24 Nov, 20 ✎; one key v104a; judges + CANDS at high (NOGEM); no book here (Manav asked), so no book steps; the opening ભદ્રં કર્ણેભિઃ (RULES layout, one line per part), the Upanishad's first sentence (common Sanskrit edition, likely) and the closing શાંતિ in standard text; a repeated fragment removed (બકાસુર … રૂપમાં અવતરિત થયો); શમ છે (Doc: સમ), ઘોષ, વૈજયંતી, ઋચાઓ |
| ઉપનિષદ - 105 | iIMQNoAPd0s | ગણપત્યુપનિષદ્ | posted 24 Nov, 36 ✎; one key v105a; judges + CANDS at high (NOGEM); no book here (Manav asked), so no book steps; the ગણપતિ અથર્વશીર્ષ passages in standard text and the layout of ઉપનિષદ - 7, 34 and 57, with his own readings kept (ગુણ, કાલ, દેહ ત્રયાતીત without અવસ્થા; અભયં વરદં; નમઃ નમો નમઃ; અથર્વશિરો) and marked likely where both engines hear otherwise (સ્વરોમ્, પરતરઃ); opening and closing ૐ શાંતિ; two sentence-final છે kept; અગ્નિ, સૂર્ય as he lists them; no quote marks (ગ નું) |
| ઉપનિષદ - 106 | 7if20VIBP3E | ગરુડોપનિષદ્ | posted 24 Nov, 81 ✎; one key v106a; judges + CANDS at high (NOGEM); no book here (Manav asked), so no book steps; standard text from the ગરુડોપનિષદ્ (sanskritdocuments via Wikisource, its misprints corrected): the અંગન્યાસ with the endings he reads (નમઃ), the ધ્યાન verses 1–8, the ગરુડ માલા મંત્ર (ઓમીમેહ્યેહિ, likely), ચન્દ્રમણ્ડલસંકાશ … and ૐ ક્ષિપ સ્વાહા; ૐ શાંતિ at the start and the closing પૂર્ણમદઃ with his ૐ; the mantra words he quotes in Sanskrit spelling (અઙ્ગુષ્ઠાભ્યાં, વષટ્, ફટ્, તત્કારી મત્કારી, હું ફટ્); the નાગ names (કર્કોટક, ગુલિક, પૌંડ્રકાલિક); સો બ્રાહ્મણો (Doc: આઠ, twice); 2 sentence joins; આગળે 5 |
| ઉપનિષદ - 107 | e1ywvIdAf0A | ગાયત્રીરહસ્યોપનિષદ્ | posted 24 Nov, 104 ✎; one key v107a; judges + CANDS at high (NOGEM); no book here (Manav asked), so no book steps; the opening (ૐ સ્વસ્તિ સિદ્ધમ્ … અથાતો વસિષ્ઠઃ સ્વયમ્ભુવં પરિપૃચ્છતિ, sanskritdocuments via Wikisource; the Doc had અર્થાત્), the ગાયત્રી મંત્ર (twice) and the closing શાંતિ in standard text; the Sanskrit words in his explanations spelt with visarga (ભૂઃ, ભુવઃ, સ્વઃ, મહઃ, જનઃ, તપઃ, વ્યાહૃતિ, વષટ્, ઉદાત્ત / અનુદાત્ત, ત્રિષ્ટુપ, આહવનીય, ગાર્હપત્ય); the 24 deities and ṛṣis as he names them (ત્વષ્ટા, ભારદ્વાજ, ભૃગુ, અગસ્ત્ય, નાભિકેતુ); his story-telling કે છે kept; 2 sentence joins; 10 to listen |
| ઉપનિષદ - 108 | JNvdcVIawFo | ગોપાલપૂર્વતાપિન્યુપનિષદ્ | posted 24 Nov, 90 ✎; one key v108a; judges + CANDS at high (NOGEM); no book here (Manav asked), so no book steps; standard text (sanskritdocuments via Wikisource): the ભદ્રં કર્ણેભિઃ as he says it (with ૐ before સ્વસ્તિ, no closing શાંતિ; the middle said fast, likely), સચ્ચિદાનન્દરૂપાય … (એમ કીધું kept), ૐ અનન્તાય નમઃ …, ૐ નમો વિશ્વરૂપાય … (his વિશ્વરૂપાય); the bīja ક્લીં (Doc: ક્લીમ / ક્લેમ), ગોપીજનવલ્લભાય, the કામ ગાયત્રી, અષ્ટાદશાક્ષર / અષ્ટાદશાર્ણ; no quote marks (ક્લીં નો, સ્વાહા માંથી); 3 restarts cleaned (ધારણ કરેલું છે, વાસુદેવ, સૂત્રાત્માની પેલી પાર છે પરમાત્મા); a sentence-final છે kept |
| ઉપનિષદ - 109 | Pn5EgxReI9U | ચતુર્વેદોપનિષદ્ | posted 25 Nov, 73 ✎; one key v109a; judges + CANDS + PUNCT + BOOKCHECK at xhigh (NOGEM); book = the corrected સાધનાખંડ Word file (book_sk/chaturveda_*.txt by t/sadhana_book.py); 6 + 11 book brackets ((વિરાટ્ પુરુષ) ×3, (ચતુર્વેદોપનિષદ), (બ્રહ્માજીએ), (તે દેવ), (લપકારા મારે), (સાધક), (પાઠ), (યજ્ઞોપવિતધારી થઈ જાય છે), (અગ્નિની જેમ), (વાયુની જેમ), (પ્રાપ્ત), (પવિત્ર), (તમે જ)); book spellings (વ્યાહૃતિ, ભૂઃ / ભુવઃ / સ્વઃ, ત્રિષ્ટુપ્, અનુષ્ટુપ્, સમુદ્રશાયી, વહ્નિશિખા, ગ્રાહથી, જેમને); his ભુવ for the book’s ભૂઃ kept; opening and closing ૐ શાન્તિઃ; the પૂતો ભવતિ phrases (સોઽગ્નિપૂતો as printed); the slip ચાક્ષુષ before ચતુર્વેદો dropped (listen); પુરશ્ચરણ; 1 sentence join; 1 to listen (c68) |
| ઉપનિષદ - 110 | aWx49qOSqTo | ચાક્ષુષોપનિષદ્ | posted 26 Nov, 32 ✎; one key v110a; judges + CANDS + PUNCT + BOOKCHECK at xhigh (NOGEM); book = corrected સાધનાખંડ (book_sk/chakshusha_*); recited mantras in standard layout one line each: શાંતિપાઠ (ૐ સહ નાવવતુ) at start and end with ૐ શાન્તિઃ (the Doc had stopped before it), the ચાક્ષુષી વિદ્યા as printed with his own variants (કુરુ કુરુ સ્વાહા, ચાક્ષુષ્મતીં વિદ્યાં … નિત્યમધીયતે), ૐ વિશ્વરૂપં…, ૐ નમો ભગવતે આદિત્યાય…, ૐ વયઃ સુપર્ણા…, પુણ્ડરીકાક્ષાય નમઃ…; 8 book brackets ((ગુરુ-શિષ્યનું), (બધામાં ક્રિયા ઉત્પન્ન કરનાર), (સૂર્ય)ને ×2, (સવિતાદેવ)ના, (બ્રહ્મનિષ્ઠા)ને, (પ્રાણી)ઓની, (ભાસ્કરદેવ)ની); book ! after હે …; શુચિ, કુળ; પુષ્કરેક્ષણ/અમલેક્ષણ/કમલેક્ષણ one word; 1 sentence join; one-side bracket places (book’s (સૂર્ય) where he says it bare in other sentences) checked: none apply |
| ઉપનિષદ - 111 | b2Hbl-PeWYk | તુલસ્યુપનિષદ્ | posted 26 Nov, 46 ✎; one key v111a; judges + CANDS + PUNCT + BOOKCHECK at xhigh (NOGEM); book = corrected સાધનાખંડ (book_sk/tulasi_*); 3 book brackets ((તુલસીને), (કલ્પો અને વેદાંગો … છે તે), વીર (ભાઈ)ની); book names and terms (ચિરપરિચિત, અથર્વાંગિરસ, કીલક, ઘ્રાણેન્દ્રિય, દારિદ્ર્ય, વિષ્ણુપ્રિયા, ક્ષીરસાગર, સનકાદિ, શુકદેવ, બ્રહ્મહત્યા); book ! after હે …; closing ૐ શાન્તિઃ; 1 sentence join; pauses run with the known start offset (pauses.py found none by itself) |
| ઉપનિષદ - 112 | 9efA7fCE5rc | ત્રિપુરોપનિષદ્ | posted 26 Nov, 109 ✎ (3 to listen + 6 listen notes inside items); one key v112a; judges + CANDS + PUNCT + BOOKCHECK at xhigh (NOGEM); book = સાધનાખંડ Word file with the scan fixes already made (book_sk/tripura_*; Manav 26 Nov: no more scan reading, check from the Word file); ~36 book brackets ((શ્રીચક્ર)માં, (એ ચૈતન્ય શક્તિ), સારથિ (ક- કામેશ-બીજ), મૂલત્રિક (હ, સ, ક)નો, (તે દેવી) પુર, રવિ રેખા (આદિત્ય મંડલ રૂપ) …); the Sanskrit names one word (સર્વસિદ્ધિપ્રદ … ત્રિપુરવાસિની, નવયોગિની, સર્વાકર્ષિણી); વજ્રપાણિ, માતરિશ્વા, વિષ્ટપ, સહસ્રાર, ભૂઃ ભુવઃ સ્વઃ; આ જ (not આજ) ×2; closing ૐ શાન્તિઃ; listen: the book says સકામ ઉપાસના કરવી જોઈએ નહીં |
| ઉપનિષદ - 113 | uW3pwhCqWDY | ત્રિશિખિબ્રાહ્મણોપનિષદ્ (ભાગ ૧) | posted 26 Nov, 177 ✎ (4 to listen + listen notes inside items); one key v113a; judges + CANDS + PUNCT + BOOKCHECK at xhigh (NOGEM); book = સાધનાખંડ Word file (book_sk/trishikhi_*; no scan fixes on these pages yet); opening and closing પૂર્ણમદઃ શાન્તિ in standard text; 6 paragraph breaks fixed (5 sentence joins, એવી રીતે moved); 16 book brackets by script + ~20 from BOOKCHECK ((આ) આત્મા, (પંચ) ભૂતો, (વાયુ) મન, (અગ્નિ) બુદ્ધિ, મૂર્ધા સ્થાનમાં (મસ્તિષ્ક)માં, વૃષણ (અંડકોશ)ની …); book spellings તન્માત્રા, કોશ, સ્વેદજ, ઉદ્ભિજ્જ, આધિભૌતિક / આધિદૈવિક, જિહ્વા, ઘ્રાણ, શ્રોત્ર, જાગ્રત, તુરીયાવસ્થા, કુક્કુટ, મયૂરાસન, મત્સ્યેન્દ્ર, સીવન, વશ, ચિન્માત્ર, અનૃત; Doc typos (duplicated endings ના / માં / થી) removed; his word order kept (જોડાયેલા છે ચાર, વ્યાપેલો છે આત્મા) |
| ઉપનિષદ - 114 | Ilbz_jt4oNw | ત્રિશિખિબ્રાહ્મણોપનિષદ્ (ભાગ ૨) | posted 26 Nov, 232 ✎ (14 to listen + listen notes inside items); one key v114a (71 min); judges ×3 + CANDS + PUNCT ×2 + BOOKCHECK ×2 at xhigh (NOGEM); book = સાધનાખંડ Word file (book_sk/trishikhi_*); the sung opening (ૐ ૐ ચૈતન્યં શાશ્વતં …, ૐ અસતો મા …, ૐ શાન્તિઃ ×3) and the closing પૂર્ણમદઃ in standard text; વન્દે વિષ્ણું ભવભયહરં સર્વલોકૈકનાથમ્ inline; 8 sentence joins across paragraph breaks; 8 book brackets by script + BOOKCHECK (65 rows: કૂર્મ, કૃકલ, પિંગળા, કુક્ષિ, નાભિ, સ્ફુરણ ×11, તુરીય / તુરીયાવસ્થા, સુષુપ્તિ, મર્મસ્થળ, મધ્યાહ્ન, આધિ-વ્યાધિ, લઘિમા, વાક્સિદ્ધિ, હે દ્વિજશ્રેષ્ઠ!, હે બ્રહ્મન્!); આગળે after ત્યાં / અહીંયા where both engines hear it; નિદ્રા, જિહ્વા, જાંઘ; his word order kept (કહી દે ઘરવાળાને); listen: દેશનો / દેહનો, ટોપ્સી-ટર્વી, આત્મામાં આવું કશું છે? |
| ઉપનિષદ - 115 | mzwWApY9xws | દક્ષિણામૂર્ત્યુપનિષદ્ | posted 26 Nov, 127 ✎ (2 to listen); one key v115a; judges + CANDS + PUNCT + BOOKCHECK at xhigh (NOGEM); book = સાધનાખંડ Word file (book_sk/dakshinamurti_*); the opening and closing સહ નાવવતુ (the closing in full, as YouTube hears it) and the five chanted mantras in standard text: the 24-syllable મેધા મંત્ર (sung twice with every word doubled), the નવાક્ષર as both engines hear it (ૐ ૐ દક્ષિણામૂર્તેશ્વર ૐ …, to listen), the 18-syllable (ૐ બ્લૂં નમો હ્રીં ઐં દક્ષિણામૂર્તયે જ્ઞાનં દેહિ સ્વાહા, doubled once, then ×3), the 12-syllable (ૐ હ્રીં શ્રીં સામ્બશિવાય તુભ્યં સ્વાહા ×3) and the અનુષ્ટુભ્ મંત્રરાજ ×3; 2 book brackets by script + BOOKCHECK 67 rows (શૌનક, માર્કંડેય, સમિત્પાણિ, બલિ, પાશ, વાગ્બીજ, બ્લૂં / હ્રીં / શ્રીં, પંચાર્ણ, વ્યાઘ્રચર્મધારી, કલ્મષ, અભીષ્ટ, (તે વખતે), (ભગવાન શિવ)ની …); his spoken asides and word order kept (એમના માટે … એવું કહેવાય છે માર્કંડેય ઋષિ વિશે); મહીં ચાંપીને |
| ઉપનિષદ - 116 | S35ux4Gy9Uw | દેવ્યુપનિષદ્ | posted 27 Nov, 139 ✎ (3 to listen + listen notes inside items); recorded in two keys (v116a 0–1200 s; Chrome dropped out when the computer slept, v116b 1180 s–end recorded next morning); judges + CANDS + PUNCT + BOOKCHECK at xhigh (NOGEM); book = સાધનાખંડ Word file (book_sk/devi_*); in standard text: ૐ ૐ ૐ, નમો દેવ્યૈ મહાદેવ્યૈ …, દુર્ગાં દેવીં શરણમહં પ્રપદ્યે …, the દેવી ગાયત્રી as the book prints it (મહાલક્ષ્મીશ્ચ વિદ્મહે …, with his ૐ), the નવાર્ણ ૐ ઐં હ્રીં ક્લીં ચામુણ્ડાયૈ વિચ્ચે (×5, with his નમઃ / નમઃ સ્વાહા), મન્ત્રાણાં માતૃકા દેવી … and the closing ભદ્રં કર્ણેભિઃ (middle said fast — listen); 5 book brackets by script + BOOKCHECK 77 rows (the bija letters in the book brackets: (ઐં), (હ્રીં), (ક્લીં), (ચ), (ઉ), (ડા), (ઐ)થી, (યૈ); નવાર્ણ, પાશ, યાતુધાન (અસુર), જગન્માતા, અદિતિ, પૂષા, ત્વષ્ટા, હવિ, શમન, અથર્વશીર્ષ, પુરશ્ચરણ); 2 sentence joins |
| ઉપનિષદ - 117 | 9oJe1o8-wd8 | ધ્યાનબિંદૂપનિષદ્ (ભાગ ૧) | posted 27 Nov, 244 ✎ (13 to listen + 2 listen notes inside items); one key v117a; judges + CANDS + PUNCT + BOOKCHECK at xhigh (NOGEM); book = સાધનાખંડ Word file (book_sk/dhyanabindu_*; this video is its first part); in standard text: the opening સહ નાવવતુ, યદિ શૈલસમં પાપં …, બીજાક્ષરં પરમબિન્દું …, બિન્દુનાદકલાતીતં તસ્મૈ શ્રીગુરવે નમઃ and the verse અસ્યાઃ સંકલ્પમાત્રેણ નરઃ પાપૈઃ પ્રમુચ્યતે / અનયા સદૃશી વિદ્યા …; book brackets where he reads them: (ઓમ)થી, (મેઘગર્જના જેવો અવાજ), (એક લાખ), (તો તે અતિસૂક્ષ્મ ભાગોને ઈશ્વર કહેવાય), (પરમાત્મા)નો; BOOKCHECK 79 rows, 62 applied (બીજાક્ષર, અકાર, પીતવર્ણ, વેધન, હ્રસ્વ, અજસ્ર, ભ્રમજાળ, સુષુમ્ણા, કુંડલિની, નાભિ, શંખિની, અજપા-જપ, વહ્નિ, જાગ્રત, the book's one-word compounds), and to listen where both engines differ from the book (ભૂલોક / ભુવઃ લોક, નિરંતર / નિરંજન, ચતુર્ભુજ મુખ / ચતુર્મુખ, કલાદી / કલાથી, પ્રનન / પ્રજનન); 21,600ની; 5 sentence joins across Doc paragraph breaks |
| ઉપનિષદ - 119 | PvTQSIlydow | નારાયણોપનિષદ્ | posted 27 Nov, 90 ✎ (3 to listen + 1 listen note inside an item); one key, recorded as v118a (in audio/m119: the first 118 recording was by mistake this video); judges + CANDS + PUNCT + BOOKCHECK at xhigh (NOGEM); book = સાધનાખંડ Word file (book_sk/narayana_*); in standard text: the opening and closing સહ નાવવતુ, the book's section 1 (અથ પુરુષો હ વૈ નારાયણોઽકામયત … નારાયણે પ્રલીયન્તે ॥, 11 lines), the સંકલ્પ words વિષ્ણુર્વિષ્ણુર્વિષ્ણુઃ, ૐ નમો નારાયણાય (×3 at the end), રાત્રિકૃતં પાપં; book brackets where he reads them: (ૐ નમો નારાયણાય)ની, (ઓમકાર); BOOKCHECK 59 rows, 37 applied (પ્રાદુર્ભાવ, અધઃ, વિદિશાઓ, શ્રીમન્નારાયણ, પુંડરીક, હૃદયકમળ, દેવકીનંદન, બ્રાહ્મણપ્રિય, કારણપુરુષ, કારણરહિત, મધ્યાહ્ન, સાયુજ્ય, the book's one-word compounds and commas), બ્રહ્મસ્ય / બ્રહ્મણ્ય to listen (both engines hear બ્રહ્મસ્ય); બ્રહ્મમય moved to the next read sentence; 1 sentence join across a Doc paragraph break |
| ઉપનિષદ - 118 | fw8Xd3xAHF8 | ધ્યાનબિંદૂપનિષદ્ (ભાગ ૨) | posted 27 Nov, 95 ✎ (3 to listen + 2 listen notes inside items); one key v118b (v118a turned out to be video 119, see 119); judges + CANDS + PUNCT + BOOKCHECK at xhigh (NOGEM); book = સાધનાખંડ Word file (book_sk/dhyanabindu_*; this video is its second part); in standard text: ૐ ૐ ૐ at the start (YouTube hears it, Sarvam does not) and the closing સહ નાવવતુ (with his ૐ after the શાન્તિઃ); the bija mantras યં, રં, લં, વં; book brackets where he reads them: (પ્રાણાયામના), (ઓમકાર)નું; BOOKCHECK 68 rows, 41 applied (કુંડલિની, મૂળબંધ, ઉડ્ડિયાન, નાભિ, અંતરિક્ષગામિની, ચંદ્રમા, સમરસતા, યોનિસ્થળને, સર્વપાપનાશિની, હૃદયકમળ, અષ્ટદળકમળ, વૈદૂર્ય, બંધૂક પુષ્પ (Doc: બંદૂક), દ્વંદ્વભાવ, જ્યોતિષ્માન, કૈવલ્ય, the book's compounds and hyphens); to listen: 24 / રજ અંતરિક્ષ (both engines write 24), દબાવવા જુઓ / દબાવો આ જો, ડંકો કપાલ કુહર (Sarvam only), મહારજ / મહારાજ; 2 sentence joins across Doc paragraph breaks |
| ઉપનિષદ - 120 | ORbZOUC403U | નીલરુદ્રોપનિષદ્ | posted 27 Nov, 67 ✎ (2 to listen: અસર, which Sarvam does not hear, and a sentence only Sarvam hears, ઇલેક્ટ્રિક એટલે પહેલા દિવસથી વીજળી); one key v120a; judges + CANDS + PUNCT + BOOKCHECK at xhigh (NOGEM); book = સાધનાખંડ Word file (book_sk/nilarudra_*); in standard text: the ૐ પૂર્ણમદઃ he chants after the introduction (the book's શાંતિપાઠ is ભદ્રં કર્ણેભિઃ, he chants પૂર્ણમદઃ) and again at the end (the Doc had lost its start; Sarvam hears it all); book brackets where he reads them: ભવ (શંકર), (શત્રુઓના નાશ પછી), (શંકાભાવ)નો; BOOKCHECK 81 rows, 54 applied (the book's ! after each address હે નીલકંઠ! હે રુદ્રદેવ! …, મૃડદેવ, રુદ્રદેવ, કૈલાસપતિ, સહસ્રાક્ષ, મહિષરૂપ (Doc: મહેશરૂપ), ગર્દભ, સંહાર, સંવ્યાપ્ત, વિરૂપાક્ષ, પૂંછડા, the book's compounds and list commas); રુદ્ર ભગવાન શિવ એમને and નમસ્કાર as both engines hear them; ભાથામાં kept (the book misprints માથામાં, which he reads); 1 sentence join across a Doc paragraph break |
| ઉપનિષદ - 121 | OpCNLRE_Aqo | નૃસિંહપૂર્વતાપિન્યુપનિષદ્ (ભાગ ૧) | posted 27 Nov, 192 ✎ (4 to listen + 1 listen note inside an item); one key v121a; judges (2) + CANDS + PUNCT (2) + BOOKCHECK (2) at xhigh (NOGEM); book = સાધનાખંડ Word file (book_sk/nrisimhapurva_*, paras 1506–1705; this video is its first part); both engines hear નૃસિંહ as ઋષિ / નૃષિ: about 30 spots written નૃસિંહ where the name is meant (the book has નૃસિંહ; real sages, કશ્યપ ઋષિ, ઋષિ દેવતા છંદ, stay); the Rig Veda words he quotes (ઋતં ચ સત્યં ચ … સૂર્યાચન્દ્રમસૌ ધાતા યથાપૂર્વમકલ્પયત્), ઉગ્રમ્ / જ્વલમ્ / ભદ્રં / મ્યહં / તં સ / હંભી / ષણં, આપો વા ઇદમાસન્ સલિલમેવ, શોચતીતિ શૂદ્રઃ and the grammar line (સ્થાસ્યતિ ગર્ભો યસ્યામિતિ …) in standard spelling; book brackets where he reads them: સવિશેષ (સાકાર), (સ્વેદજ, અંડજ, ઉદ્ભિજ્જ અને જરાયુજ), શ્રીબીજ (શ્રીં)થી, (ગમે તેને), (ચારેય પાદને), (નૃસિંહ), (તેમના કંઠમાં … નીલલોહિત નામથી કરે છે); BOOKCHECK 143 rows, 105 applied (પૂર્વતાપિની, મંત્રરાજ, અનધિકારી, શૂદ્ર, યજુષ, સ્વેદજ, ઉદ્ભિજ્જ, સામ (Doc: શામ), ઋક્, પિનાકિન્, નીલલોહિત, કૃષ્ણપિંગળ, દ્યુતિમાન, પુરશ્ચરણ, ક્ષીરસાગર, the book's compounds and the list commas in place of semicolons); સપ્તદ્વીપા and ભાથા-like right words kept where the book misprints (સપાદ્વીપા) |
| ઉપનિષદ - 123 | CplmZ7TuwPQ | નૃસિંહષટ્ચક્રોપનિષદ્ | posted 27 Nov, 59 ✎ (2 to listen); one key v123a; judge + CANDS + PUNCT + BOOKCHECK at xhigh (NOGEM); book = સાધનાખંડ Word file (book_sk/nrisimhashatchakra_*, paras 1707–1729); the engines hear નૃસિંહ as નૃષિય and નારસિંહ as નારસી: all written as the book has them (19 spots); in standard text: the opening ગુરુ વંદના (બ્રહ્માનન્દં પરમસુખદં …, its last words twice more as he says them), the closing ગીતા 4.24 (ૐ બ્રહ્માર્પણં …) with ૐ શાન્તિઃ, and the નૃસિંહ ગાયત્રી words where he names the six rings (વિદ્મહે, વજ્રનખાય, ધીમહિ, તન્નઃ, સિંહઃ પ્રચોદયાત્); book bracket where he reads it: પ્રજાપતિ (બ્રહ્માજી)ને; BOOKCHECK 20 rows, 9 applied (આચક્ર as the first ring's name, છની, ૐ, કર્મણ્ય, શાકિની), 10 notes where he says it differently from the book (kept); ધૂત ચક્ર as the book (he says ધૂત later); lesson: a manual row that changes text inside a mantra's alt makes that mantra silently not apply (the opening ગુરુ વંદના here, fixed after with wordfix1) — keep manual rows outside mantra alts |
| ઉપનિષદ - 122 | nIZn2XaYZ-g | નૃસિંહપૂર્વતાપિન્યુપનિષદ્ (ભાગ ૨) | posted 27 Nov, 434 ✎; recorded in 4 parts at once (v122a 0–1260, b 1240–2500, c 2480–3740, d 3720–end; ~21 min for 82 min of video, parts joined cleanly); judges (4) + CANDS + PUNCT (3) + BOOKCHECK (3) at xhigh (NOGEM); book = સાધનાખંડ Word file (book_sk/nrisimhapurva_*; this video is its second part); in standard text: ૐ at the start, the મંત્રરાજ (ૐ ઉગ્રં વીરં મહાવિષ્ણું …) three times and once more later, the મહાલક્ષ્મી યજુર્ગાયત્રી and ગાયત્રી વા ઇદં સર્વં …, the નૃસિંહ ગાયત્રી verse, ૐ યો હ વૈ નૃસિંહો દેવો …, the five અંગમંત્ર words (હૃદયાય નમઃ … અસ્ત્રાય ફટ્), ૐ હૃદયાય નમઃ ૐ, ગીતા 15.14 (અહં વૈશ્વાનરો ભૂત્વા …) and the closing ૐ પૂર્ણમદઃ with ૐ after the શાન્તિઃ; the engines hear નૃસિંહ as ઋષિ / નૃષિ and નારસિંહ as નારસી: written as the book has them where the name is meant (real sages kept); ઋચા for રૂચા throughout; visargas ભુવઃ, સ્વઃ, મહઃ, જનઃ, તપઃ; book brackets where he reads them (19 from bookbrackets + the book's notes he reads); BOOKCHECK 225 rows, 161 applied (સુષુપ્ત, હ્રસ્વ, પ્લુત, ભોક્તા, તૈજસ, ગાર્હપત્ય, અર્યમા, અવરુદ્ધ, અગ્નિષ્ટોમ, અશ્વમેધ, આંગિરસ, આવેષ્ટિત, અથર્વશિરસ્, the book's compounds), the book's unclosed bracket (આ રીતે આગળના મંત્રોમાં …) left out; 9 sentence joins across Doc paragraph breaks; the Doc's single quotes around mantra words dropped (no quotation marks) |
| ઉપનિષદ - 124 | 8M8v4Ul4Pms | પાશુપતબ્રહ્મોપનિષદ્ | posted 27 Nov, 619 ✎ (27 to listen + listen notes inside items); recorded in 8 parts at once (v124a–h, 1170 s apart, 20 s overlap; 2 h 36 min of video in ~20 min); judges (6) + CANDS + PUNCT (4) + BOOKCHECK (4) at xhigh (NOGEM); book = સાધનાખંડ Word file (book_sk/pashupata_*, paras 1731–1898); in standard text: the opening શાંતિપાઠ (ૐ સહ નાવવતુ), the closing ૐ પૂર્ણમદઃ, the verse તિથિવારશ્ચ નક્ષત્રં … ષણ્ણવમ્ and the ગુરુ stotra line અખણ્ડમણ્ડલાકારં વ્યાપ્તં યેન ચરાચરમ્ (the Gujarati bhajan lines kept as he sings them); his order restored where both engines agree (વૈશ્રવણ વાલખિલ્ય ઋષિએ … પ્રશ્ન કર્યો); લાહિરી મહાશય for લાડી (listen); અશ્વમેધ, ભૂઃ ભુવઃ સ્વઃ, શ્રોત્ર, નિઃસૃત, મત્સેન્દ્રનાથ (the Doc's spelling), અરેરાટી, ભૂલ ભાંગવી; 19 book brackets (10 by script + 9 from BOOKCHECK); BOOKCHECK 192 rows, 161 applied (book compounds બ્રહ્મસંપત્તિ, બ્રહ્મસંધ્યા, હંસસૂત્ર, જ્યોતિસ્વરૂપ, તુરીયા, ચિત્સ્વરૂપ, ભોક્તા, અધ્વર્યુ, અંતર્ધ્યાન, બાધ, વ્યાવહારિક, સ્વયંભૂ), guessed brackets inside his paraphrase left out; 6 sentence joins across Doc paragraph breaks; the spoken rhetorical શું? kept |
| ઉપનિષદ - 125 | 7bZAbQ_U9Xo | પ્રાણાગ્નિહોત્રોપનિષદ્ | posted 28 Nov, 130 ✎; recorded in 2 parts at once (v125a/b); judge + CANDS + PUNCT + BOOKCHECK (NOGEM); book = સાધનાખંડ Word file (book_sk/pranagnihotra_*, paras 1899–1959); the opening and closing શાંતિપાઠ (ૐ સહ નાવવતુ) in standard text; the 8 Vedic verses he recites (સ્વેન વિધિના…, યા ઓષધયઃ…, યાઃ ફલિનીર્યા…, જીવલા…, અન્નપતેઽન્નસ્ય…, અન્તશ્ચરસિ…, આપઃ પુનન્તુ…, વિશ્વોઽસિ…) set to the book's Sanskrit for the words he says (દેહ્યનમીવસ્ય and પૃથિવીં as the standard mantra; the book prints ધેહનમીવસ્ય / પૃથિવી); ritual terms as the book (સ્રુવા, ગાર્હપત્ય, આહવનીય, સૂક્તવાક્, શંયોર્વાક્, અધ્વર્યુ, ઉદ્ગાતા, બ્રાહ્મણાચ્છંસી, યૂપ, રશના, દ્રોણકલશ, અવભૃથ, ઋચા); his order restored (ઉદાનાય સ્વાહા … સમાનાય સ્વાહા); book brackets put back where he reads them; his મારી અસત્તાને kept (book differs) |
| ઉપનિષદ - 126 | vMSGjFp-ZVE | બહ્વૃચોપનિષદ્ | posted 28 Nov, 79 ✎; recorded in 1 part; judge + CANDS + PUNCT + BOOKCHECK (NOGEM); book = સાધનાખંડ Word file (book_sk/bahvricha_*, paras 1960–1986); the opening શાંતિપાઠ (ૐ આપ્યાયન્તુ) in standard text and the closing ૐ ૐ ॥; book spellings: બહ્વૃચોપનિષદ, શાંભવી, ઋચા, શુકશ્યામલા, અશ્વારૂઢા, સ્વેદજ, ઉદ્ભિજ્જ, કાદિ/હાદિ/સાદિ વિદ્યા, મહાત્રિપુરસુંદરી, ચિત્ શક્તિ (as for 116; listen: both engines hear ચિત્ત); the bija lists and 5 more book brackets; his જરાયુ kept (book જરાયુજ); સ્થાવર (જડ) — listen, Sarvam heard જળ |
| ઉપનિષદ - 127 | VpdrJVNzd40 | ભાવનોપનિષદ્ | posted 28 Nov, 136 ✎; recorded in 2 parts at once (v127a/b); judges (2) + CANDS + PUNCT + BOOKCHECK (NOGEM); book = સાધનાખંડ Word file (book_sk/bhavana_*, paras 1987–2008); the opening and closing ૐ પૂર્ણમદઃ in standard text; the શિવમાનસપૂજા words he recites and the offering formulas (તામ્બૂલં સમર્પયામિ, દીપં દર્શયામિ, પુષ્પં સમર્પયામિ) in standard text; book terms: શ્રીચક્ર, જીવન્મુક્ત, the nadi names (અલમ્બુષા, કુહૂ, વરુણા, હસ્તિજિહ્વા, પૂષા, શંખિની), કૂર્મ, કૃકલ, સર્વસંક્ષોભિણી, દાહક, જિહ્વા, ક્રિયા; doers એણે/તેણે as the book; the શ્રીયંત્ર note in the book's brackets; c99 left as a listen check (Sarvam heard સમાન for અપાન, the book has the same slip); 3 sentence joins across Doc paragraph breaks |
| ઉપનિષદ - 133 | Rj3F4GxNx-M | યોગચૂડામણ્યુપનિષદ્ (ભાગ ૧) | posted 28 Nov, 77 ✎; recorded in 1 part; judge + CANDS + PUNCT + BOOKCHECK (NOGEM); book = સાધનાખંડ Word file as given (book_sk/yogachudamani_*, paras 2875–3090); the શાંતિપાઠ (ૐ સહ નાવવતુ, as he says it; the book's is આપ્યાયન્તુ) in standard text; book terms: યોગચૂડામણિ, કુંડલિની, કૂર્મ, વજ્રોલી, ષણ્મુખી, ત્રિલક્ષ્ય, અલંબુસા, જાલંધર, ઉડ્ડિયાન, સહસ્રદલ, આધારચક્ર, મોક્ષદ્વાર; the book's order ચાવી વડે જેમ; his repeated ચાવી વડે left out (stutter); ઓમકારમાં kept as he says it (the book prints ઉંકાર, the Sanskrit is ઉદ્ગાર) — listen; 5 book brackets; 1 sentence join across a Doc paragraph break |
| ઉપનિષદ - 134 | c8O38Bmjqqc | યોગચૂડામણ્યુપનિષદ્ (ભાગ ૨) | posted 28 Nov, 32 ✎; recorded in 1 part; judge + CANDS + PUNCT + BOOKCHECK (NOGEM); book = સાધનાખંડ Word file as given (book_sk/yogachudamani_*); book terms: ઉડ્ડિયાન, નાભિ, પશ્ચિમોત્તાન, નભોમુદ્રા, મૂલબંધ, યોનિમુદ્રા, કપાલકુહર, ઉર્ધ્વગામિની, પરમપદ; 5 book brackets ((અડધું પેટ ભોજન, … પાણી અને), (ગીધ વગેરે), (આકાશમાં ખૂબ ઊંચે), (ગળાની વચ્ચે તાળુ), (બહાર)); the break remark in Gujarati script (વી ટેક અ બ્રેક ફોર 15 મિનિટ્સ.) as in 121; his શાંતિ for the book's શક્તિ kept (Sarvam hears it too) |
| ઉપનિષદ - 135-2 | MSsTeZMmQCU | યોગચૂડામણ્યુપનિષદ્ (ભાગ ૪) | posted 28 Nov, 53 ✎; its own video (part 4 of યોગચૂડામણિ; 135-1 is part 3); recorded in 2 parts at once (v1352a/b); judge + CANDS + PUNCT + BOOKCHECK (NOGEM); book = સાધનાખંડ Word file as given (book_sk/yogachudamani_*); the closing ૐ પૂર્ણમદઃ in standard text; book terms: ખેચરી, ઇંધણ, મેઢ્ર, શમન, કુંડલિની, ઉર્ધ્વગામી; 4 book brackets; his order restored where both engines agree (આખું કમ્પ્લીટ થવું જોઈએ સર્કલ; હવે નીકળી જશે શ્વાસ મારો); the repeated counts (પાંચ પાંચ પાંચ …) as Sarvam heard them — listen; his હિડકી kept (book હેડકી); ઉકાડો left as a listen check (ઉકરડો?) |
| ઉપનિષદ - 132 | kjYXDDc0-Xk | યોગકુંડલ્યુપનિષદ્ | posted 28 Nov, 379 ✎; recorded in 6 parts at once (v132a–f, 940 s apart, 20 s overlap); Chrome dropped at the end of parts c–f, so the 4 short gaps (2760–2820, 3700–3760, 4640–4700, 5580–end) were recorded the next morning as v132g–j; judges (3) + CANDS + PUNCT (2) + BOOKCHECK (2), NOGEM; book = સાધનાખંડ Word file as given (book_sk/yogakundali_*, paras 2627–2874); in standard text: the સરસ્વતી વંદના and the opening and closing શાંતિપાઠ (ૐ સહ નાવવતુ), the ખેચરી mantra ૐ હ્રીં ભં સં મં પં સં ક્ષં (as the book, with his ૐ; listen), the મેલન mantra, બિન્દુનાદકલાતીતં તસ્મૈ શ્રીગુરવે નમઃ and અથ દ્વિતીયોઽધ્યાયઃ; book terms: યોગકુંડલ્યુપનિષદ, કુંડલિની, ઉજ્જાયી, સૂર્યભેદન, મૂલબંધ, ઉડ્ડિયાન, જાલંધર, સહસ્રાર, આધિભૌતિક, આધિદૈવિક, નિઃસૃત, શલાકા, જિહ્વા, ખેચર, સોમાંશ, તૈજસ, કૂટસ્થ, જીવન્મુક્ત, મેલન; સુષુમ્ણા kept in the series' spelling (the book prints સુષુમ્ના); પ્રાણિક હીલિંગ (Pranic Healing); about 30 book brackets; 9 sentence joins across Doc paragraph breaks; a sentence-final છે and the rhetorical શું? kept; his શુક્ર વાયુ and મૂળાધાર kept |
| ઉપનિષદ - 136 | k7FBIMRO4Qk | યોગરાજોપનિષદ્ | posted 28 Nov, 43 ✎; recorded in 1 part; judge + CANDS + PUNCT + BOOKCHECK (NOGEM); book = સાધનાખંડ Word file as given (book_sk/yogaraja_*, paras 3091–3138); the closing ૐ ૐ ૐ ૐ on its own line; book terms: યોગરાજ, યોગપરક, લયયોગ, કુંડલિની, જીવરૂપિણી, ઉડ્ડીયાણ પીઠ, પિંગળા, ભ્રૂચક્ર, ધૂમ્ર, સૂતિકાગ્રામ, વ્યોમચક્ર, તાલુકાચક્ર; 3 book brackets; 12 થી 16 for the Doc's 12 થી શું? (Sarvam; listen); કહેવાયું છે for કે વાયુ છે (listen); his પૂર્ણ ગિરિપીઠ and આવૃત્ત kept |
| ઉપનિષદ - 137 | wUfslvUOV8s | રાધોપનિષદ્ | posted 28 Nov, 74 ✎; recorded in 2 parts at once (v137a/b); judge + CANDS + PUNCT + BOOKCHECK (NOGEM); book = સાધનાખંડ Word file as given (book_sk/radha_*, paras 3139–3156); the opening શાંતિપાઠ (ૐ સહ નાવવતુ) in standard text and the closing ૐ; the 28 names of રાધા in the book's form for the words he says; રાધ્નોતિ સાધયતિ કાર્યાણિ in standard text; his spoken બી, પૈણાવાની, પૈણી put back (both engines); doers એણે as the book; સનકાદિ, જીવન્મુક્ત, રાધોપનિષદ; his ગામ (for the book's ગાં) kept; 3 asks to listen (આરાધ, ત્યાં આડથી, બાકી) |
| ઉપનિષદ - 135-1 | h9TbLQ_Te70 | યોગચૂડામણ્યુપનિષદ્ (ભાગ ૩) | posted 2 Dec, 101 ✎; recorded in 2 parts at once (v1351a/b); judge + CANDS + PUNCT + BOOKCHECK (NOGEM); book = સાધનાખંડ Word file as given (book_sk/yogachudamani_*, verses 62–101); book brackets (ઓમકાર), (પરમાત્મા), (પ્રણવમાં નિહિત), (એ ચિંતનની સાથે); book terms joined as printed: શક્તિસ્વરૂપ, યોનિસ્થાન, કારણશરીર, હિરણ્યગર્ભ, બદ્ધપદ્માસન, નાડીશોધન, હૃદયકમળ, માત્રાયુક્ત; નાડી-સમૂહ, શુદ્ધ-બુદ્ધ-નિત્ય, કારણ-પ્રાજ્ઞ; તુરીય for તુર્ય; ૐ નિરંજન; his જાગ્રત અવસ્થા, ચંદ્રનાડી/સૂર્યનાડી and પદનું kept; 23 places where he reads the book differently left as he says them |
| ઉપનિષદ - 139 | Mv6dVmAuM0k | રુદ્રહૃદયોપનિષદ્ | posted 2 Dec, 265 ✎; 1:09 long, recorded in 5 parts at once (v139a–e); judge (2 parts) + CANDS + PUNCT + BOOKCHECK (NOGEM); book = સાધનાખંડ Word file as given (book_sk/rudrahridaya_*); the opening and closing શાંતિપાઠ (ૐ સહ નાવવતુ) in standard text; the opening verse (હૃદયં કુણ્ડલી …) and the રુદ્રો નર ઉમા નારી … block in the book's Sanskrit, with his readings kept where they differ (ગણદર્શનમ્, સર્વવેદેષુ, વિષ્ણુરુમા લક્ષ્મીઃ, નમસ્કૃત્ય, ભવેત્સાર્ધમ્ — listen); ઈશાવાસ્ય 1 and ભજ ગોવિન્દમ્ lines in standard text; his spoken તું, આયો, છે ને put back; book terms ઋક, યજુષ, ભોક્તા, પાશ, વેદ્ધા, શ્રોત્રિય, કલ્મષ; his સુખદેવ kept (book શુકદેવ; listen) and his ચિત્ત kept (book ચિત્); 7 asks to listen |
| ઉપનિષદ - 141 | -teLp426KKg | રુદ્રોપનિષદ્ | posted 2 Dec, 79 ✎; recorded in 2 parts at once (v141a/b); judge + CANDS + PUNCT + BOOKCHECK (NOGEM); book = સાધનાખંડ Word file as given (book_sk/rudra_*); the closing શાંતિપાઠ (ૐ સહ નાવવતુ) in standard text; verse 2 (ૐ અગ્નિરિતિ ભસ્મ …) in the book's Sanskrit with three misprints corrected and his readings kept where he differs (ઇત્યાદ્યુપનિષત્, અન્યત્ર, ભવતિ — listen); book brackets (પ્રસન્નતા), (શિવત્વ), (નિરાકરણ), (વિશ્વબંધુત્વની ભાવનાયુક્ત), (જળ, સ્થળ અને આકાશમાં ગમન કરનારા), the ભ્રમર-કીટક bracket; book terms joined as printed (શિવભક્તિ, પ્રાણતત્વ, લિંગસ્વરૂપ, ત્રિપુંડ્ર, અધમ-નીચ); his પ્રાણસિંગી (intro, both engines) and "શિવ અને" kept — listen; 4 asks to listen |
| ઉપનિષદ - 143 | KIwhP59UO0A | શરભોપનિષદ્ | posted 2 Dec, 116 ✎; recorded in 2 parts at once (v143a/b); judge + CANDS + PUNCT + BOOKCHECK (NOGEM); book = સાધનાખંડ Word file as given (book_sk/sharabha_*); the closing શાંતિપાઠ (ૐ પૂર્ણમદઃ) in standard text; બ્રહ્માર્પણં બ્રહ્મ હવિઃ … on its own lines as the book prints it; તસ્મૈ રુદ્રાય નમો અસ્તુ; names in the book's spelling (પિપ્પલાદ, પૈપ્પલાદ, વસિષ્ઠ, સનત્સુજાત, કૂર્મ, નાગપાશ, શૂળધારી); book brackets ((શિવ), (પાપ અને દોષોને દૂર કરનારા), (જે ભગવાન વિષ્ણુને) and 4 more); his સરભ/સરબ, દેહતા, બ્રહ્માંડના, આસનથી, અમૃત તત્ત્વ and પોતાના kept (both engines hear them) — listen |
| ઉપનિષદ - 140 | 0dDDwNJy_IE | રુદ્રાક્ષજાબાલોપનિષદ્ | posted 2 Dec, 138 ✎; recorded in 3 parts at once (v140a–c); judge + CANDS + PUNCT + BOOKCHECK (NOGEM); book = સાધનાખંડ Word file as given (book_sk/rudrakshajabala_*); the opening શાંતિપાઠ (ૐ આપ્યાયન્તુ) in standard text; the verses he recites in the book's Sanskrit (દિવ્યવર્ષસહસ્રાણિ …, શિરસીશાનમન્ત્રેણ …, the રુદ્ર ગાયત્રી); book terms and names (કાલાગ્નિ રુદ્ર, ભુશુંડ, નિદાઘ, અર્ધનારીશ્વર, વિડ્વરાહ, સનત્કુમાર, પિપ્પલાદ, સેર, શૂદ્ર, આરોગ્યપ્રદ, વર્જ્યનિયમ); book brackets ((પૃથ્વી પર), (માળામાં પરોવવા માટે), (ૐ નમઃ શિવાય), (જળબિંદુ) and more); his ભુશુંડીજી kept; listen: રભુ રાજાના (ઋભુ?), પેંડાળું (book પલાંડુ), કાળું (book કાણું) |
| ઉપનિષદ - 138 | GWsGHG-OHOE | રામપૂર્વતાપિન્યુપનિષદ્ | posted 2 Dec, 256 ✎; recorded in 3 parts at once (v138a–c); judge (2 parts) + CANDS + PUNCT + BOOKCHECK (NOGEM); book = સાધનાખંડ Word file as given (book_sk/ramapurva_*); the closing શાંતિપાઠ (ૐ પૂર્ણમદઃ) in standard text; the stuti verse (કામરૂપાય રામાય …) and the closing verse (એવંભૂતં જગદાધારભૂતં …) on their own lines in the book's Sanskrit, with the book's misprints left out; bijas in their Sanskrit spelling (રાં, ક્લીં, હ્રીં, શ્રીં); the letter-code passages (મેધા (ઘ), અમર (ઉ) …) with the book's brackets — listen there; names as the book spells them (શબરી, દુંદુભિ, મેઘનાદ, નિર્ઋતિ, સુષેણ, શરભ, વૃષાકપિ, ત્વષ્ટા, વિવસ્વાન); ભૂગૃહ for his ભ્રગુ (maybe); his દશાનંદ, દૃષ્ટિ and the Hanuman bija list kept — listen |
| ઉપનિષદ - 145 | LwVzoHsoGyY | સાવિત્ર્યુપનિષદ્ | posted 2 Dec, 80 ✎; recorded in 2 parts at once (v145a/b); judge + CANDS + PUNCT + BOOKCHECK (NOGEM); book = સાધનાખંડ Word file as given (book_sk/savitri_*); the opening શાંતિપાઠ (ૐ આપ્યાયન્તુ) in standard text; the verses, the વિનિયોગ/ન્યાસ, the dhyana verse (અમૃતકરતલાદ્રૌ …) and the બલા-અતિબલા mantra in the book's Sanskrit, with his own words kept where he differs (સર્વદયામૂર્તે …; listen to the mantra); ભૂઃ, ભુવઃ, આપઃ with visarga; ષડંગન્યાસ for the Doc's સળંગ ન્યાસ; the question સવિતા કોણ છે અને સાવિત્રી કોણ છે? put back (Sarvam, captions, book); book brackets (વિદ્યા), (જળ), (પ્રકાશસ્વરૂપ); his અમૃત તત્વ kept — listen |
| ઉપનિષદ - 146 | Sjgwc2wAyrk | સીતોપનિષદ્ | posted 2 Dec, 129 ✎; recorded in 2 parts at once (v146a/b); judge + CANDS + PUNCT + BOOKCHECK (NOGEM); book = સાધનાખંડ Word file as given (book_sk/sita_*); the opening શાંતિપાઠ (ૐ સહ નાવવતુ) and the closing શાંતિપાઠ (ૐ પૂર્ણમદઃ) in standard text, his closing ૐ kept; his word order of the વેદ શાખાઓ put back (Sarvam, captions, book); book spellings of the -રૂપિણી / -સ્વરૂપિણી words, યશસ્વિની, સાન્નિધ્ય, અથાતો બ્રહ્મજિજ્ઞાસા, નિમેષ/ઉન્મેષ, સિનીવાલી, હ્લાદિની, ઋક્, યજુષ્; book brackets (યોગમાયા), (હોવા છતાં), (મહાપદ્મ, મકર, કચ્છપ), (એ નામ છે); his તુમરુ (book તુમ્બુરુ) and તેમા એમાં જ kept; નિરાકરણ for નિરાસરણ (listen) |
| ઉપનિષદ - 150 | v4y44nOpQ7I | ૧૦૮ આત્મવંદના (સમાપન) | posted 2 Dec, 106 ✎; recorded in 1 part; judge + CANDS (NOGEM); no book for this video; the 108 names of the આત્મવંદના each as ૐ … નમઃ the way he chants them (Sarvam hears ૐ and નમઃ every time) in standard Sanskrit spelling, with ૐ કૂટસ્થાય નમઃ said twice as he says it; the opening verse (યોઽન્તઃ પ્રવિશ્ય મમ વાચમિમાં પ્રસુપ્તાં …) and the closing verse (પ્રાતર્નમામિ હૃદિ સ્થિતમાત્મતત્ત્વં … — his નમામિ kept) on their own lines; listen to the garbled names (સદ્ઘનાય, ચિદ્ઘનાય, પ્રથિતાય, ગુહ્યાત્મને, અનવદ્યાય, અદ્વયાય, અવિકલ્પાય, આશ્રયાય, નિરીહસ્વરૂપાય) |
| ઉપનિષદ - 144 | qYyqb6zQVuk | સરસ્વતીરહસ્યોપનિષદ્ | posted 2 Dec, 190 ✎; recorded in 4 parts at once (v144a–d); judge (2 parts) + CANDS + PUNCT + BOOKCHECK (2 parts, NOGEM); book = સાધનાખંડ Word file as given (book_sk/sarasvati_*); the opening શાંતિપાઠ (ૐ વાઙ્મે મનસિ) and the closing શાંતિપાઠ (ૐ પૂર્ણમદઃ) in standard text; the વિનિયોગ lines and the ten verses (ચતુર્મુખમુખામ્ભોજ …, નમસ્તે શારદે દેવિ …, અક્ષસૂત્રાઙ્કુશધરા … and the rest) on their own lines in the book's Sanskrit, book misprints left out (સુતામ્રોષ્ઠી, અક્ષસૂત્રાઙ્કુશધરા) and his નિરાતઙ્કં kept; bijas in their Sanskrit spelling (હ્રીં, શ્રીં, બ્લૂં, સૌઃ, ઐં, ક્લીં — listen); names and terms as the book prints them (આશ્વલાયન, મધુચ્છન્દા, ગૃત્સમદ, ઉચથ્યપુત્ર, કીલક, ત્રિષ્ટુપ, ન્યાસ, દશશ્લોકી); book brackets (દેવી), (આવરણ), (વૈખરી), (રહસ્ય) and more; the title સરસ્વતીરહસ્યોપનિષદ |
| ઉપનિષદ - 149 | cgbNtNK2kXc | સૌભાગ્યલક્ષ્મ્યુપનિષદ્ (ભાગ ૨) | posted 2 Dec, 109 ✎; recorded in 3 parts at once (v149a–c); judge + CANDS + PUNCT + BOOKCHECK (NOGEM); book = સાધનાખંડ Word file as given (book_sk/saubhagya_*); verse 11 (શ્રીલક્ષ્મીર્વરદા વિષ્ણુપત્ની …) and the names (રજતસ્રજા, સ્વર્ણપ્રભા …) in the book's Sanskrit with his own words kept where he differs (listen); the closing શાંતિપાઠ (ૐ પૂર્ણમદઃ) in standard text; bijas શ્રીં, હ્રીં, શ્રીં; book terms (ત્ર્યક્ષરી, કુંડલિની, પિંગળા (સૂર્યનાડી), સુષુમ્ણા, પૂર્ણગિરિ, ઉડ્યાણ પીઠ, પુરશ્ચરણ, સ્વાધિષ્ઠાન, કષાય, કલ્મષ); book brackets (વિધિ), (માયા), (યોગી), (મૂલાધાર), (નાદ), (ભ્રૂ) and more; his મૂળાધાર and "નિત્યમી હતી" kept (book: નિત્યમધીતે — listen); this video closes the 108-Upanishad series |
| ઉપનિષદ - 147 | gIemfz3yOj4 | સૂર્યોપનિષદ્ | posted 2 Dec, 67 ✎; recorded in 2 parts at once (v147a/b); judge + CANDS + PUNCT + BOOKCHECK (NOGEM); book = સાધનાખંડ Word file as given (book_sk/surya_*); the Gayatri (ૐ ભૂર્ભુવઃ સ્વઃ …), સૂર્ય આત્મા જગતસ્તસ્થુષશ્ચ, the ત્વમેવ પ્રત્યક્ષં … verse, નમો મિત્રાય ભાનવે … and ૐ ઇત્યેકાક્ષરં બ્રહ્મ on their own lines in the book's Sanskrit, his own words kept where he differs (સ્વઃ, નમસ્તે); ૐ ઘૃણિ સૂર્યાય; book terms (અથર્વાંગિરસ, કીલક, ચતુષ્ટય, ઉત્પાદનકર્તા, પંચમહાપાતક, મધ્યાહ્નકાળ); book brackets ((એ સવિતાદેવ), (શ્રેષ્ઠતાની દિશામાં), (ચતુષ્ટય), (ખોટા), (રહસ્યમય વિદ્યા) and the bracketed sentence આવું ધ્યાન …); his closing ૐ. ૐમ ૐમ. left as he says it — listen |
| ઉપનિષદ - 148 | HoxaWAtHndY | સૌભાગ્યલક્ષ્મ્યુપનિષદ્ (ભાગ ૧) | posted 2 Dec, 78 ✎; recorded in 2 parts at once (v148a/b); judge + CANDS + PUNCT + BOOKCHECK (NOGEM); book = સાધનાખંડ Word file as given (book_sk/saubhagya_*); the opening શાંતિપાઠ (ૐ વાઙ્મે મનસિ) in standard text; the opening question (અથ ભગવન્તં દેવા ઊચુઃ …), શ્રી સૂક્તનો પહેલો મંત્ર (હિરણ્યવર્ણાં હરિણીં …), the dhyana verse (અરુણકમલસંસ્થા …) and verse 8 (ભૂયાદ્ભૂયો …) on their own lines in Sanskrit — the book prints only part of them, so listen there; book terms (કર્દમ, ચિક્લીત, કાંસોસ્મિ, ત્રિષ્ટુપ, ઋચા, પુરશ્ચરણ, ભૂવૃત્ત, ષોડશાર, ક્ષીરશાયી, પ્રદ્યુમ્ન); book brackets (બીજકોષ), (શ્રીં), (પિંડી) and more; the book's bracket બાલાકી આદિ (…) runs on into part 2 (video 149) — not set |

**Playlist vs Docs (7 Nov).** The ઉપનિષદ playlist (Manav's channel, 150 videos) against the 147 "UPNISHAD -video N" Docs:
three videos have no Doc — video 5 = 8YbF5PwMMnU (અધ્યાત્મોપનિષદ્ ૩, 47 min), video 48 = Cv61CQOqbIw
(શાણ્ડિલ્યોપનિષદ્ ૫, 19 min), video 142 = 5A0I2r8P50k (લાઙ્ગૂલોપનિષદ્, 21 min). All three have Gujarati auto-captions.
The numbers 4, 8, 11, 21 are just skipped (no video). Docs moved to "total final" by 7 Nov: Atharvashir, 38-1, 38-2,
39, 40, 41, 128, 129, 130 — never write those.

## Part G. A video with no Doc and no YouTube captions (ઉપનિષદ - 131, 5–6 Nov)
YouTube said "captions unavailable", so there was no Doc. What worked:
1. Record as usual, but run the stream with `SARTS=1` (Sarvam with timestamps; same price). Add the R.map sampler in each
   tab (recording time vs video time) — for 131 the drift stayed under 0.1 s, so video time = START + recording time.
2. `t/sarts.py audio/mNNN VM key:START,…` → `VM/sarw.json` (tokens with times placed on the speech, pauses at word
   boundaries), `VM/sar.txt`, `VM/seams.txt` (check the joins between recordings). `t/sarparas.py` → `VM/doc_orig.txt`
   (paragraphs at long pauses after a sentence end, ~90 words) and the word-time file `sync/YT.tsv`.
3. `t/stageA.py` rows (fillers, words split by a stop, RULES 2 spellings, **જોવે → જોઈએ**, જાઓ → જાવ) → manualgen →
   `VM/doc.txt`; save the items as `VM/backbone_items.json` (kind auto). Run cands2 AFTER any hand edit of doc.txt
   (its positions; a one-character edit once shifted 312 candidates and corrupted the applied ones).
4. Proofreading agents (`proofreading/PROOF1.md`; `t/mkproof.py` splits, `t/proof2spec.py` turns answers into rows;
   my review goes in `VM/proof_override.json`: drop / d / alt). Then finalvid (j_kept.json = []), manualgen, mantras,
   આગળે, punctuation as in C9.
5. Book: type the pages from the images with agents (`gk/clean/BRIEF.md`, [S]/[G] lines), `t/bookalign.py` on the final
   text, `t/bookfilter.py` keeps real word differences, agents decide (`proofreading/BOOKJUDGE.md`), `t/bookapply.py`.
6. Check items from the agents' "ask" answers: `t/mkchecks.py` on the final text. revertcheck must give 0 diffs.
7. Make the Doc in the series folder with the Drive connector (account upnishad321) AND give it the same sharing as
   the other series Docs: **anyone with the link → Editor** (Manav set this for 131 on 6 Nov; manavk7 as editor also works) — the Apps Script runs as manavk7: without edit access reads work, an empty save
   "works", and every real save fails with "Failed to fetch". Brackets in a Doc now become commas automatically in backbone_m.py (7 Nov). Then post with the hash check (OLD = e3b0c44298fc1c14,
   the sha of an empty Doc).


### ક્લાસ (class talks: Tathastu, Prasadam, Amog — no book)

| key | YouTube | title | note |
|---|---|---|---|
| ક્લાસ - u1 | yL2G0zXI2hc | તથાસ્તુ ભાગ ૨ – ૧ | posted 2 Dec, 123 ✎; class talk, no book; recorded in 1 part; judge (2 parts) + CANDS + PUNCT (NOGEM); his spoken બી put back (Sarvam and captions); doers એણે; સ્થિરસુખમાસનમ્ (Yoga Sutra 2.46) and અર્ધોન્મીલિત; jay sachchidanand at the end; his remark to the video editor (આટલું ક્લિપિંગ કરી …) kept as he says it; 4 asks to listen |
| ક્લાસ - t4 | 1SaH8qLowS0 | તથાસ્તુ ક્લાસ – ભાગ ૪ | posted 2 Dec, 52 ✎; class talk with a guided meditation, no book; recorded in 1 part; judge + CANDS + PUNCT (NOGEM); ૐ પૂર્ણમદઃ (first verse) in standard text; ગુરુભ્યો નમઃ twice as he says it; દુર્વૃત્તવૃત્તશમનં તવ દેવિ શીલમ્ (Durga Saptashati 4.21); ડાબા નેત્રમાં put back 4 times (Sarvam and captions); 4 asks to listen (the અલ્લાહ lines in the long silence, the count of હું ધન્ય છું, વાલતો) |
| ક્લાસ - u5 | 6rE6u5FXemE | તથાસ્તુ ભાગ ૨ – ૫ | posted 2 Dec, 137 ✎; class talk, no book; recorded in 1 part; judges (3 parts) + CANDS + PUNCT (NOGEM); spoken ને/છે ને tags put back (Sarvam and captions); સાયુજ્ય, અર્ધોન્મીલિત, તત્ત્વમસિ; ઘવાય (ego hurt) for ગવાય; 6 asks to listen (ૐ ૐ ૐ chant, આજનો જમાનો) |
| ક્લાસ - u9 | hDuD1fOPagg | તથાસ્તુ ભાગ ૨ – ૯ | posted 2 Dec, 185 ✎; class talk, no book; recorded in 1 part; judges (3 parts) + CANDS + PUNCT (NOGEM); his spoken બી and ને/છે ને tags put back (Sarvam and captions); ગૂઢ જ્ઞાન-વિજ્ઞાન, વેધન/વેધ (piercing), મદ્રૂપ, સાયુજ્ય; doers એણે; his rhetorical શું? kept; 11 asks to listen |
| ક્લાસ - t2 | hs4yzg5T0H0 | તથાસ્તુ ક્લાસ – ભાગ ૨ | posted 2 Dec, 183 ✎; class talk, no book; recorded in 1 part (a silent meditation piece re-sent: the silent-piece check now takes SILENT_MAX); judges (3 parts) + CANDS + PUNCT (NOGEM); English glosses in brackets removed (not spoken); cleaner's rewrites taken back where Sarvam and captions agree; પૂર્ણમદઃ, Gita 2.23 and 18.66, સર્વે જનાઃ સુખિનો ભવન્તુ, ૐકારં બિન્દુસંયુક્તં in standard text; સારૂપ્ય/સાયુજ્ય, નિદિધ્યાસન; 11 asks to listen |
| ક્લાસ - t3 | HTmFJirMLvA | તથાસ્તુ ક્લાસ – ભાગ ૩ | posted 2 Dec, 246 ✎; class talk, no book; recorded in 1 part; judges (4 parts) + CANDS + PUNCT in 2 parts (NOGEM); cleaner's rewrites taken back where Sarvam and captions agree (કુરુ, પાંચાલ…); ચૈતન્યં શાશ્વતં, Gita 15.6, અહમ્ ઈશ્વરાત્ ભિન્નઃ in standard text; ઓમ ઇઝ ઇક્વલ ટુ એમસી સ્ક્વેર in Gujarati script; asks to listen (પરાભવ?, વાંધાતા/માંધાતા, શાસ્ત્રાર્થ) |
| ક્લાસ - t5 | Ei7uo1rG1Sw | તથાસ્તુ ક્લાસ – ભાગ ૫ | posted 2 Dec, 247 ✎; class talk, no book; recorded in 1 part; judges (4 parts) + CANDS + PUNCT in 2 parts (NOGEM); શં નો મિત્રઃ (opening) and પૂર્ણમદઃ with ૐ શાન્તિઃ (closing), Gita 15.1 in standard text; ધૃષ્ટકેતુ, ચિન્માત્ર, ઉપશમ, આધિ; doers એણે/એમણે; his rhetorical શું? kept; asks to listen |
| ક્લાસ - t1 | aWDg3-qxWXA | તથાસ્તુ ક્લાસ – ભાગ ૧ | posted 2 Dec, 148 ✎; class talk, no book; recorded in 1 part; judges (3 parts) + CANDS + PUNCT (NOGEM); Shiva Manasa Puja (with કરચરણકૃતં), Ganapati Atharvashirsha lines, ત્વમેવ માતા, ઈશાવાસ્ય 1, સર્વે જનાઃ સુખિનો ભવન્તુ in standard text (half-lines without danda are the verse layout); his own chants (ૐ … શોધયામિ નમઃ સ્વાહા, બ્રહ્મજ્યોતિ રૂપોહમ) kept as spoken; અવ્યાબાધ; 13 asks to listen (call-and-response repeats, અલ્લાહ, અલ્લાહ) |
| ક્લાસ - p1b | zk1ZHM4sgOM | પ્રસાદમ્ ક્લાસ ૧ – દિવસ ૨ | posted 2 Dec, 544 ✎ (453 changes, 91 to listen); class talk, no book; recorded in 2 parts (0–6200, 6180–12364); judges (12 parts) + CANDS + PUNCT (NOGEM); Shiva Manasa Puja line, સર્વં વિષ્ણુમયં જગત્, Bhartrhari's મનુષ્યરૂપેણ મૃગાશ્ચરન્તિ, Narsinh Mehta's ઘાટ ઘડિયા in standard text; English sentences in Gujarati script; કર્તા for the doer; 11 paragraph breaks inside a sentence joined; his rhetorical શું? kept |
| ક્લાસ - ub | -yg4x_XAWV8 | તથાસ્તુ ભાગ ૨ – ૧૧ | posted 2 Dec, 60 ✎ (57 changes, 3 to listen); class talk, no book; recorded again in full (the first recording was lost); judges + CANDS + PUNCT (NOGEM); મળદા → મડદા throughout; પાંચજન્ય, નિદિધ્યાસન; 2 paragraph breaks inside a sentence joined |
| ક્લાસ - u3 | Locs9MhpUf8 | તથાસ્તુ ભાગ ૨ – ૩ | posted 2 Dec, 36 ✎ (33 changes, 3 to listen); class talk, no book; recorded again in full (the first recording was lost); judges + CANDS + PUNCT (NOGEM); Mirabai's દૂસરો ન કોઈ; પર વૈરાગ્ય to listen; 1 paragraph break inside a sentence joined |
| ક્લાસ - u6 | yiBJm7kkjs0 | તથાસ્તુ ભાગ ૨ – ૬ | posted 2 Dec, 75 ✎ (72 changes, 3 to listen); class talk, no book; recorded again in full (the first recording was lost); judges + CANDS + PUNCT (NOGEM); પૂર્યાષ્ટક; તદ્ધામ પરમં મમ in standard text; spoken ઇઝ ઇક્વલ ટુ; ભ્રમણા to listen; 2 paragraph breaks inside a sentence joined |
| ક્લાસ - p1a | evaARsE9xx4 | પ્રસાદમ્ ક્લાસ ૧ – દિવસ ૧ | posted 2 Dec, 1237 ✎ (1072 changes, 165 to listen); class talk, no book; recorded in 3 parts (0–6000, 5980–11980, 11960–17601); judges (21 parts) + CANDS + PUNCT (NOGEM); Mahanarayana શુદ્ધ્યન્તાં series (with the સ્વાહા lines the Doc had dropped), શાન્તિ મંત્ર, Gayatri, ૐ પરમ તત્ત્વાય નારાયણાય ગુરુભ્યો નમઃ, Gita 4.40, અણોરણીયાન્ મહતો મહીયાન્ in standard text; Gurudev's ગુરુ મંત્ર, ભૈરવ મંત્ર and દુર્લભ ઉપનિષદ verses left as transcribed — listen; Nirvana Shatakam line and Ambaji stuti left as transcribed; many paragraph breaks inside a sentence joined |
| ક્લાસ - p41 | BxAo1anVh64 | પ્રસાદમ્ ક્લાસ ૪ – વિડિયો ૧ | posted 3 Dec, 514 ✎ (492 changes, 22 to listen); class talk, no book; recorded in 8 parts after two Mac sleeps (only audio recorded before each freeze used, the gaps re-recorded); judges (8 parts) + CANDS + PUNCT (NOGEM); પૂર્ણમદઃ, તચ્ચક્ષુર્દેવહિતં, સર્વદેવનમસ્કારઃ in standard text; unknown ગુરુ મંત્ર (ૐ પૂર્વા સતમ…) and મિશપારન નયાતી left as transcribed; English sentences in Gujarati script; English સો opening a Gujarati sentence removed (RULES 11, likely); પ્રાણિક હીલર (likely, listen); 7 paragraph breaks inside a sentence joined; his rhetorical શું? kept |
| ક્લાસ - p3b | GpvMsYPqm3E | પ્રસાદમ્ ક્લાસ ૩ – દિવસ ૨ (ભાગ ૧) | posted 3 Dec, 434 ✎ (390 changes, 44 to listen); class talk on Ashtavakra Gita 17-19 (no book); recorded in 3 parts after the Mac sleeps (gap re-recorded); judges (11 parts) + CANDS + PUNCT (NOGEM); verse words checked against the Gita (અભોક્તા, કુર્વન્નપિ … નથી, શો); અહં બ્રહ્માસ્મિ and the Nirvana Shatakam line in standard text; અષ્ટાવક્ર, કિંવદંતીઓ, કૂટસ્થ, પ્રાણિક હીલિંગ; doer forms એણે/એમણે; 7 paragraph breaks inside a sentence joined; his rhetorical શું? kept; breathing counts left as in the Doc |
| ક્લાસ - p2a | xL40fnmL5Jo | પ્રસાદમ્ ક્લાસ ૨ – દિવસ ૧ | posted 3 Dec, 755 ✎ (740 changes, 15 to listen); class talk, no book; recorded in 5 parts after the Mac sleeps (gaps re-recorded); judges (11 parts) + CANDS + PUNCT (NOGEM); his spoken forms put back where Sarvam and YouTube agree (કે, કે છે, એમ કે, word order the cleaner changed); પ્રાણિક હીલર/હીલિંગ throughout; પૂર્ણમદઃ, નીલાંજનસમાભાસં, તત્ત્વમસિ, પ્રજ્ઞાનં બ્રહ્મ in standard text; દત્ત બાવની and ભવાની અષ્ટકમ્ lines left as he said them (listen); doer forms એણે/એમણે; 10 paragraph breaks inside a sentence joined; his rhetorical શું? kept |
| ક્લાસ - p3a | RUIutt-8bH8 | પ્રસાદમ્ ક્લાસ ૩ – દિવસ ૧ | posted 3 Dec, 2658 ✎ (2206 changes, 452 to listen); 7-hour class talk (no book); recorded in 7 parts after the Mac slept (gaps re-recorded); judges (43 parts) + CANDS (NOGEM); NO separate punctuation pass (weekly limit) – your punctuation kept except where words changed; the AI cleaner's added/translated words taken back where S and Y agree; શાંતિ મંત્ર (પૂર્ણમદઃ), Nirvana Shatakam line, અહં બ્રહ્માસ્મિ, ગગનસદૃશં, ત્વમેકા ભવાનિ, ૐ નમો ભગવતે વાસુદેવાય, સત્યં વદ ધર્મં ચર in standard text; પૂર્યાષ્ટક, લાક્ષાગૃહ, મીમાંસા, ધૃતરાષ્ટ્ર, જનમેજય, પ્રાણિક સાયકોથેરાપી; doer forms એણે/એમણે; counts 1–25 as spoken; 19 paragraph breaks inside a sentence joined; no apostrophes; his rhetorical શું? kept; listen: the 70 s added at 3:45:54–3:47:04 and the chant repeat counts |
| ક્લાસ - p42 | 3xP0Zk4tFWc | પ્રસાદમ્ ક્લાસ ૪ – વિડિયો ૨ | posted 3 Dec, 308 ✎ (294 changes, 14 to listen); class talk (no book); judges (6 parts) + CANDS (NOGEM); NO separate punctuation pass (weekly limit) – your punctuation kept except where words changed; the AI cleaner's rewrites (તે→એ, word order, dropped કે/તો/અને) taken back where S and Y agree; શાંતિ પાઠ (શં નો મિત્રઃ…), સહ નાવવતુ, વન્દે માતરમ્, અયમાત્મા બ્રહ્મ, તત્ત્વમસિ in standard text; શૂરાનો (Pritam's line); the Sunny scooter; the English close written in Gujarati script; 8 paragraph breaks inside a sentence joined; ઇસ kept; listen: મા વિદ્વિષાવહૈ in his explanation, મહાવીર ×7 |
| ક્લાસ - p2b | uzS07vGdtRU | પ્રસાદમ્ ક્લાસ ૨ – દિવસ ૨ | posted 3 Dec, 913 ✎ (878 changes, 34 to listen); class talk (no book); judges (14 parts) + CANDS (NOGEM); NO separate punctuation pass (weekly limit) – your punctuation kept except where words changed; the Hindi guided reading (about 2:59:37–3:20:45) put back in Hindi (the AI cleaner had translated it into Gujarati); the cleaner's rewrites (તે→એ, word order, dropped કે/તો/એટલે) taken back where S and Y agree; શાંતિ પાઠ (શં નો મિત્રઃ…), સહ નાવવતુ, વન્દે માતરમ્, મહામૃત્યુંજય, ૐ સર્વદર્શનાય નમઃ, મહાવાક્યો in standard text; અક્રૂરજી, કૈલાસ, કલિ, સખ્ય, શુદ્ધાત્મા, પ્રાણિક હીલિંગ/હીલર, કર્તાપણાનો; doer forms એણે/તેણે/એમણે; 12 paragraph breaks inside a sentence joined; no apostrophes; his rhetorical શું? kept |
| ક્લાસ - p3c | cw1tB1HyWYE | પ્રસાદમ્ ક્લાસ ૩ – દિવસ ૨ (ભાગ ૨) | posted 3 Dec, 847 ✎ (705 changes, 142 to listen); class talk (no book); judges (23 parts) + CANDS (NOGEM); NO separate punctuation pass – your punctuation kept except where words changed; the AI cleaner's rewrites taken back where S and Y agree; અવ્યાબાધ, ટંકોત્કીર્ણ, અદીઠ તપ, અનાસક્ત, નિરુપાધિક, આધિભૌતિક/આધિદૈવિક, સાંત્વના, સત્યભામા, વક્તા put back; the chants with the repeats S and Y heard; શરણં ગચ્છામિ, સત્યં વદ ધર્મં ચર, અહં પરમં… in standard form; doer forms એણે/એમણે/કોણે; 21 paragraph breaks inside a sentence joined; his rhetorical શું? kept; listen: ચૂક્યા નહીં (16× – maybe ચૂક્યાની), the mic-check aside left in, Shiv Manas Puja lines not yet in standard text |
| ક્લાસ - p44 | GNFkhYYMxlM | પ્રસાદમ્ ક્લાસ ૪ – વિડિયો ૪ | posted 3 Dec, 196 ✎ (191 changes, 5 to listen); class talk (no book); judges (4 parts) + CANDS (NOGEM); no separate punctuation pass – your punctuation kept except where words changed; the AI cleaner's rewrites (dropped તો કે/કે, word order, પૂર્યાષ્ટક) taken back where S and Y agree; ગુરુ સ્તોત્રમ્ (12 verses), ગાયત્રી and the healing invocation, સા વિદ્યા યા વિમુક્તયે, મમ આત્મ શરણં ગચ્છામિ in standard text; શ્વેતાશ્વતર, શબ્દાનુવિદ્ધ, મત્સ્યગંધા, જડ-ચેતન; doer forms એણે/એમણે/જેણે; 8 paragraph breaks inside a sentence joined; his rhetorical શું? kept; listen: the exercise count (S hears about 11 rounds of 1–25, the Doc has 8), the હરે ગુરુ / હરે માસ્ટર chant, the word અલ્લા before the stotram |
| ક્લાસ - p43 | a03Ohyx25HI | પ્રસાદમ્ ક્લાસ ૪ – વિડિયો ૩ | posted 4 Dec, 380 ✎ (360 changes, 20 to listen); class talk (no book); judges (7 parts) + CANDS (NOGEM); no separate punctuation pass – your punctuation kept except where words changed; the Hindi video clips (Balwan Yog, about 1:33:50 on, and the nadi clip about 2:22–2:27) put back in Hindi – the AI cleaner had translated them into Gujarati; the cleaner's other rewrites taken back where S and Y agree; શક્રાદયઃ… (Chandi Path), સત્યં શિવં સુંદરમ્ in standard form; કષાય, અનાસક્ત, પ્રાણિક હીલર/હીલિંગ, ભાંગે; doer forms એણે/એમણે/તેણે/જેણે; 11 paragraph breaks inside a sentence joined; his rhetorical શું? kept; listen: the Bhavani Ashtakam lines (not yet in standard text), ભગવાન/બલવાન બનોગે, ગયાજી |
| ક્લાસ - p45 | hItfylq7Wjc | પ્રસાદમ્ ક્લાસ ૪ – વિડિયો ૫ | posted 4 Dec, 298 ✎ (262 changes, 36 to listen); class talk (no book); judges (7 parts) + CANDS (NOGEM); no separate punctuation pass – your punctuation kept except where words changed; the અજપા જાપ recitation's terms in standard form (નિષ્પ્રપંચ, અક્લેદ્ય, નિરુપાધિક, નિરુપમ, સચ્ચિદાનંદ, સ્ફુરણ, દ્વિ સંખ્યા); the fire ceremony reading's refrain (હું તે જ્યોતિ સાથે એકરૂપ થાઉં છું. સ્વાહા.) put back where S and Y heard it; English passages written in Gujarati script; તત્ત્વમસિ, અહં બ્રહ્માસ્મિ, શબ્દાનુવિદ્ધ, અવધૂત; the Devanagari line written in Gujarati script; જોઈએ for જોવે (your 6 Nov rule); doer forms એણે/એમણે/તેણે/જેણે; 13 paragraph breaks inside a sentence joined; his rhetorical શું? kept; NOT done: the recited shanti path and Atharvashira Upanishad (1:35–1:48) and the other recited mantras are left as your Doc has them – listen: the refrain's noun (અપેક્ષા or અભીપ્સા), the guest's talk at c540–c589 |
| ક્લાસ - p46 | vNORU165kJo | પ્રસાદમ્ ક્લાસ ૪ – વિડિયો ૬ | posted 4 Dec, 334 ✎ (266 changes, 68 to listen); class talk (no book); judges (8 parts) + CANDS (NOGEM); no separate punctuation pass – your punctuation kept except where words changed; the English closing words written in Gujarati script; ૐ પરમ તત્ત્વાય નારાયણાય ગુરુભ્યો નમઃ in standard text; મન્વંતર, આધિભૌતિક/આધિદૈવિક, પ્રમાતા, શૌચ, ઢાલ, ગિરિકંદરા, પંચકોશી, યથાયોગ્યં, પ્રાણિક હીલિંગ, તાઈ ચી, ચોઆ કોક સુઈ; doer forms એણે/તેણે; 4 paragraph breaks inside a sentence joined; his rhetorical શું? kept; listen: the names in the thank-you (only Sarvam heard them), સો ખર્ચે (સ્વખર્ચે?), દંડ, હેલ (ભેદ?), the Kabir doha and the closing ૐ સહ નાવવતુ left as your Doc has them |
| ક્લાસ - a2 | FnKg_w4Nk5U | અમોઘ ક્લાસ – ૧૧.૦૮.૨૦૧૨ | posted 4 Dec, 599 ✎ (557 changes, 42 to listen); class talk (no book); recorded in 2 parts; judges (12 parts) + CANDS (NOGEM); no separate punctuation pass – your punctuation kept except where words changed; the cleaner's rewrites and added Gujarati glosses taken back where Sarvam and YouTube agree; English he says once written once (the Latin copies and bracketed English removed); the played English clip (the heart field and the healing film) in Gujarati script as YouTube hears it (listen); sound labels ([ગાયન], [ઉધરસ], [નસકોરા બોલાવે છે]) and the cleaner's note in the middle of the Doc removed; ગાયત્રી in standard spelling; લિંગાષ્ટકમ્, કુંજિકા સ્તોત્ર and આદિત્ય હૃદયમ્ kept in standard text with the misprints fixed (યમઃ, સમુપસ્થિતમ્, સર્વદેવાત્મકો, તિમિરોન્મથનઃ, જયભદ્રાય, ઐં); શ્વેતાશ્વતર 6.10 in standard text; આગળે for the place sense (27, likely); no apostrophes; lone શું? removed (RULES 4) |
| ક્લાસ - a3 | vSvC5hvtrxw | અમોઘ ક્લાસ ૩ – ૧૦.૦૨.૨૦૧૩ | posted 4 Dec, 907 ✎ (844 changes, 63 to listen); class talk (no book); recorded in 3 parts; judges (15 parts) + CANDS (NOGEM); no separate punctuation pass – your punctuation kept except where words changed; the cleaner's rewrites taken back where Sarvam and YouTube agree; his English (about 6000 words the Doc had in Latin script) and the played English clips (Gayatri explanation, Gregg Braden, the 10,000 hours talk, the healing film) written in Gujarati script as Sarvam heard them; Devanagari, Telugu and other stray letters fixed; શાંતિ પાઠ (દ્યૌઃ શાન્તિઃ, સ્વસ્તિ ન ઇન્દ્રો), ગણપતિ અથર્વશીર્ષ (as in ઉપનિષદ - 57), ગાયત્રી ×3, શં નો મિત્રઃ with સહ નાવવતુ, ગુરુર્બ્રહ્મા in standard text; આગળે for the place sense (44, likely); his rhetorical શું? kept; listen: the શ્રી ૐ … ઈશ્વરાય નમઃ chant left as your Doc has it, the third-eye and affirmation clips, the meditation and ૐ chanting stretches (Sarvam hears almost nothing there) |
| ક્લાસ - a4 | 7IAhjbPdZrM | અમોઘ ક્લાસ ૪ | posted 4 Dec, 498 ✎ (438 changes, 60 to listen); class talk, no book; FULL word-for-word transcript replacing the short rewrite that was in the Doc (Manav 4 Dec); recorded in 2 parts; Sarvam with word times, then 8 proofreading agents with YouTube captions as a second hearing; his English and Hindi in Gujarati script as he says them; filler હે ને removed (RULES 7); જાવ; આગળે for the place sense; no quotation marks; the follow-along now uses Sarvam word times |
| ક્લાસ - a5 | xtoaeUtsDYk | અમોઘ ક્લાસ ૫ | posted 4 Dec, 946 ✎ (693 changes, 253 to listen); class talk, no book; FULL word-for-word transcript replacing the AI summary that was in the Doc (Manav 4 Dec); recorded in 3 parts (two music/meditation stretches where Sarvam hears almost nothing); Sarvam with word times, then 8 proofreading agents with YouTube captions as a second hearing; his English and Hindi in Gujarati script as he says them; filler હે ને removed (RULES 7); આગળે for the place sense; no quotation marks; many asks where the sound is unclear; the follow-along uses Sarvam word times |
| ક્લાસ - a6 | 59Wq-yQTNBY | અમોઘ ક્લાસ ૬ – સત્યનારાયણ | posted 4 Dec, 646 ✎ (562 changes, 84 to listen); class talk (સત્યનારાયણ), no book; FULL word-for-word transcript replacing the summary that was in the Doc (Manav 4 Dec); recorded in 3 parts; Sarvam with word times, then 8 proofreading agents with YouTube captions as a second hearing; his English and Hindi in Gujarati script as he says them; filler હે ને removed (RULES 7); આગળે for the place sense; no quotation marks; the follow-along uses Sarvam word times |
| ક્લાસ - a1 | _0z2S0ZfAWM | અમોઘ ક્લાસ – ૨૧.૦૭.૨૦૧૨ | posted 4 Dec into a NEW Doc (Class dated 21.07.2012, made in amogh class), 747 ✎ (671 changes, 76 to listen); class talk in Hindi, Gujarati and English, no book; the full word-for-word transcript from Sarvam (with word times), recorded in 3 parts; 10 proofreading agents with YouTube Hindi captions (letter by letter in Gujarati script) as a second hearing; his Hindi kept as Hindi and his English, in Gujarati script, as he says them; filler હે ને removed (RULES 7); આગળે for the place sense; no quotation marks |
| ક્લાસ - qa | hOkXLEikImw | તથાસ્તુ ક્લાસ – પ્રશ્નોત્તરી (Q & A) | posted 5 Dec into a NEW Doc (TATHASTU Q & A SESSION (hOkXLEikImw), made in Tathastu_Class_corrected), 101 ✎ (88 changes, 13 to listen); question-and-answer session, no book; the full word-for-word transcript from Sarvam (with word times), recorded in 3 parts (the Mac slept at 1:29:56, the last 9 minutes re-recorded); 4 proofreading agents with YouTube captions as a second hearing; પ્રાણિક હીલિંગ, ઉન્મની, તુર્યાતીત, ઋતંભરા, નિદિધ્યાસન, સાલોકતા, લાહિરી મહાશય, મહાવતાર બાબાજી, અડગડાનંદજી; his English in Gujarati script; filler હે ને removed (RULES 7); આગળે for the place sense; no quotation marks; the follow-along uses Sarvam word times |

### યોગ વશિષ્ઠ (Manav's own recordings, C00xx; captions only, no Sarvam — Manav, 14 Dec)
New Docs in Drive folder vigyan_sankul_transcripts/Yog_Vashisth_corrected, made from YouTube's Gujarati auto-captions
alone: captions read in Manav's Chrome (watch page, json3), paragraphs by pauses, then Claude agents
(proofreading/YTPROOF.md, ~2,800 words each) punctuate by pause + meaning and apply the RULES fixes (fillers હેને/હને/હે ને,
lone શું?, RULES 2 spellings, જોવે→જોઈએ, એણે/એમણે, આગળે, ય, stutters, clear mishearings, mantra/mahavakya standard text).
Every word change is on the ✎ list (conf likely); punctuation is not. Scripts: pipeline/yt/ (prep.py, assemble.py, reg.py).
Check of 14 Dec on ઉપનિષદ 35–69 (31 finished Docs): of the audio-based word fixes Manav kept 3,130 and undid 68; about 1,100
of them only Sarvam heard (20 undone) — the captions-only route misses those (~35 per video).

| key | YouTube | title | note |
|---|---|---|---|
| યોગ વશિષ્ઠ - 1 | TkFrIBv87Ek | camera file C0062, 1 h 52 m; the book's introduction (paras 18–37) | captions first, 18 Dec (YouTube processed it for ~4 hours before it played), 330 ✎, 11,531 words; opens with invocations + the Hanuman Chalisa dohas and Yog Vashisth shlokas in standard text; + 18 Dec: Sarvam pass (3 silent parts in Manav's Chrome), judges with the book as B lines, Claude's review; Doc written through the Google Docs API with requiredRevisionId and checked equal, 433 ✎ in all; then the book check (BOOKCHECK agents, book brackets, book punctuation; the book extract has only the introduction, so his later readings could not be checked; Doc written and checked equal), 466 ✎ in all |
| યોગ વશિષ્ઠ - 2 | EdqW_TSSCNo | વૈરાગ્ય પ્રકરણ (camera file C0063) | captions only, 14 Dec, 146 ✎, 11,128 words | + 15 Dec: Sarvam pass (recorded silently in Manav's Chrome, 2 parts; judges + Claude's review; Doc posted with the hash check), 92 new ✎, 226 in all; + 17 Dec: book check against the speaker's own book (YogVasistha_PUBLISHING_BOOK_FULL_v3.docx, Manav 17 Dec; text kept in the work folder only) — book wording where he reads it, book brackets, book punctuation; Doc written through the Google Docs API with requiredRevisionId and checked equal, 258 ✎ in all |
| યોગ વશિષ્ઠ - 3 | 7JeJcqJB9Qk | (camera file C0065) | captions only, 14 Dec, 102 ✎, 8,650 words | + Sarvam pass, 63 new ✎, 161 in all; Doc written 16 Dec through the Google Docs API (replaceAllText edits sent with requiredRevisionId, after checking the Doc's text hash; the Apps Script bridge could not write because the Doc is view-only by link), then checked equal to final.txt; + 17 Dec: book check against the speaker's own book (YogVasistha_PUBLISHING_BOOK_FULL_v3.docx, Manav 17 Dec; text kept in the work folder only) — book wording where he reads it, book brackets, book punctuation; Doc written through the Google Docs API with requiredRevisionId and checked equal, 178 ✎ in all |
| યોગ વશિષ્ઠ - 4 | uyoBU14TMd0 | ઉત્પત્તિ પ્રકરણ (camera file C0066) | captions only (YouTube gave no punctuation at all), 14 Dec, 307 ✎, 9,589 words; mahavakyas in standard text | + Sarvam pass, 113 new ✎, 399 in all; Doc written 16 Dec through the Google Docs API (replaceAllText edits sent with requiredRevisionId, after checking the Doc's text hash; the Apps Script bridge could not write because the Doc is view-only by link), then checked equal to final.txt; + 17 Dec: book check against the speaker's own book (YogVasistha_PUBLISHING_BOOK_FULL_v3.docx, Manav 17 Dec; text kept in the work folder only) — book wording where he reads it, book brackets, book punctuation; Doc written through the Google Docs API with requiredRevisionId and checked equal, 430 ✎ in all |
| યોગ વશિષ્ઠ - 5 | ISoi0IVmI_A | camera file C0067, 1 h 57 m | captions first, 16 Dec, 386 ✎, 12,926 words; opens with the two Hanuman Chalisa dohas in standard text; + Sarvam pass (3 silent parts), 181 changes + 19 to listen, 549 ✎ in all; Doc written 16 Dec through the Google Docs API (replaceAllText edits sent with requiredRevisionId, after checking the Doc's text hash; the Apps Script bridge could not write because the Doc is view-only by link), then checked equal to final.txt; + 17 Dec: book check against the speaker's own book (YogVasistha_PUBLISHING_BOOK_FULL_v3.docx, Manav 17 Dec; text kept in the work folder only) — book wording where he reads it, book brackets, book punctuation; Doc written through the Google Docs API with requiredRevisionId and checked equal, 585 ✎ in all |
| યોગ વશિષ્ઠ - 6 | LSMq5NIKfGI | camera file C0068, 1 h 33 m | captions first, 16 Dec (YouTube was still processing it for about an hour; the silent player trick only works once it plays), 284 ✎, 8,456 words | + Sarvam pass (3 silent parts), 244 changes + 55 to listen, 534 ✎ in all; Doc written through the Google Docs API (replaceAllText sent in two batches, each with requiredRevisionId, after checking the Doc's text hash), then checked equal to final.txt; + 17 Dec: book check against the speaker's own book (YogVasistha_PUBLISHING_BOOK_FULL_v3.docx, Manav 17 Dec; text kept in the work folder only) — book wording where he reads it, book brackets, book punctuation; Doc written through the Google Docs API with requiredRevisionId and checked equal, 574 ✎ in all |
| યોગ વશિષ્ઠ - 7 | Tsm3EVUhX4c | camera file C0069, 2 h 3 m | captions first, 17 Dec, 365 ✎, 12,409 words; + 17 Dec: Sarvam pass (3 silent parts in Manav's Chrome), judges with the speaker's book as B lines, Claude's review; Doc written through the Google Docs API with requiredRevisionId and checked equal, 516 ✎ in all; then the book check (BOOKCHECK agents, book brackets, book punctuation; Doc written and checked equal), 595 ✎ in all |
| યોગ વશિષ્ઠ - 8 | u7s2O87H560 | camera file C0070, 1 h 43 m | captions first, 17 Dec, 275 ✎, 10,749 words; + 17 Dec: Sarvam pass (3 silent parts in Manav's Chrome), judges with the speaker's book as B lines, Claude's review; Doc written through the Google Docs API with requiredRevisionId and checked equal, 379 ✎ in all; then the book check (BOOKCHECK agents, book brackets, book punctuation; Doc written and checked equal), 428 ✎ in all |
| યોગ વશિષ્ઠ - 9 | twIFO3ZPoN0 | camera file C0071, 1 h 23 m; book paras ~240–266 | captions first, 18 Dec, 224 ✎, 8,213 words; + 18 Dec: Sarvam pass (3 silent parts in Manav's Chrome), judges with the book as B lines, Claude's review; Doc written through the Google Docs API with requiredRevisionId and checked equal, 295 ✎ in all; then the book check (BOOKCHECK agent, book punctuation: બાધ, સર્ગ vs સ્વર્ગ, અહંભાવ, તુરીયાવસ્થા; Doc written and checked equal), 318 ✎ in all |
| યોગ વશિષ્ઠ - 10 | s6ojtW92l9M | camera file C0073, 1 h 36 m; book paras ~267–318 | captions first, 19 Dec, 235 ✎, 9,364 words; + 19 Dec: Sarvam pass (3 silent parts in Manav's Chrome), judges with the book as B lines, Claude's review; Doc written through the Google Docs API with requiredRevisionId and checked equal, 312 ✎ in all; same day: checked against the speaker's book (2 BOOKCHECK agents, 100 rows + 19 listen-only, + book punctuation), Doc written with requiredRevisionId and checked equal, 404 ✎ |
| યોગ વશિષ્ઠ - 11 | 5zt3mEWTxdM | camera file C0074, 1 h 42 m; book paras ~318–375 | captions first, 20 Dec, 282 ✎, 10,436 words; 21 Dec: Sarvam pass (3 silent parts, desktop Chrome), judges with the book as B lines, Claude's review; Doc written with requiredRevisionId and checked equal, 415 ✎; same day: checked against the speaker's book (2 BOOKCHECK agents, 109 rows + 20 listen-only, + book punctuation), Doc written and checked equal, 518 ✎ |
| યોગ વશિષ્ઠ - 12 | WacTfgUaVyc | camera file C0076, 1 h 56 m; book paras ~363–428 | captions first, 20 Dec, 310 ✎, 11,792 words; 21 Dec: Sarvam pass (3 silent parts, desktop Chrome), judges, Claude's review (1 drop), Doc written and checked equal, 441 ✎; same day: checked against the speaker's book (2 BOOKCHECK agents, 142 rows + 14 listen-only, + book punctuation), Doc written and checked equal, 566 ✎ |
| યોગ વશિષ્ઠ - 13 | bcnL7nFAWQA | camera file C0077, 2 h 19 m; book paras ~431–565 | captions first, 21 Dec, 420 ✎, 13,951 words; same day: Sarvam pass (3 silent parts, desktop Chrome), judges (88 fix, 106 maybe, 13 ask left for Manav), Claude's review (1 double comma fixed), Doc written and checked equal, 578 ✎; same day: checked against the speaker's book (2 BOOKCHECK agents, 252 rows + 18 listen-only, the name વિષુચિકા as printed, + book punctuation), Doc written and checked equal, 761 ✎ |
| યોગ વશિષ્ઠ - 14 | pKrxHEIgL_w | camera file C0078, 56 m; book paras ~566–626 | captions first, 21 Dec, 104 ✎, 5,440 words; same day: Sarvam pass (3 silent parts, desktop Chrome), judges (35 fix, 21 maybe, 11 ask left for Manav), Doc written and checked equal, 158 ✎; same day: checked against the speaker's book (BOOKCHECK agent 97 rows + 12 listen-only, 2 book brackets, + book punctuation), Doc written and checked equal, 251 ✎ |
| યોગ વશિષ્ઠ - 15 | 5i3iXH9U0us | camera file C0084, 1 h 22 m; book paras ~626–662 (the talk that was missing) | captions first, 21 Dec, 265 ✎, 8,167 words; same day: Sarvam pass (2 silent halves, desktop Chrome), judges (51 fix, 58 maybe, 10 ask left for Manav), Doc written and checked equal, 359 ✎; same day: checked against the speaker's book (BOOKCHECK agent 111 rows + 7 listen-only, 1 book bracket, + book punctuation), Doc written and checked equal, 444 ✎ |
| યોગ વશિષ્ઠ - 16 | (C0086, uploading) | camera file C0086 | — |
| યોગ વશિષ્ઠ - 17 | VuMLZNlX190 | camera file C0087, 1 h 57 m; book paras ~683–727 (renumbered 21 Dec from 15: C0084 is part 15, C0086 part 16) | captions first, 21 Dec, 342 ✎, 11,200 words; same day: Sarvam pass (3 silent parts, desktop Chrome), judges (52 fix, 83 maybe, 8 ask left for Manav), Doc written and checked equal, 447 ✎; same day: checked against the speaker's book (2 BOOKCHECK agents, 115 rows + 14 listen-only, 2 book brackets, + book punctuation), Doc written and checked equal, 533 ✎ |
| યોગ વશિષ્ઠ - 18 | AE8jgvtJsEo | camera file C0088, 1 h 20 m; book paras ~730–740 | captions first, 21 Dec, 221 ✎, 7,863 words; same day: Sarvam pass (3 silent parts, desktop Chrome), judges (46 fix, 95 maybe, 8 ask left for Manav), Doc written and checked equal, 346 ✎; same day: checked against the speaker's book (BOOKCHECK agent 46 rows + 8 listen-only, + book punctuation), Doc written and checked equal, 383 ✎ |
| યોગ વશિષ્ઠ - 19 | 2Q1mMBH42wE | camera file C0089, 1 h 33 m; book paras ~740–762 | captions first, 21 Dec, 277 ✎, 9,348 words; same day: Sarvam pass (3 silent parts, desktop Chrome), judges (66 fix, 104 maybe, 10 ask left for Manav), Doc written and checked equal, 417 ✎; same day: checked against the speaker's book (BOOKCHECK agent 99 rows + 6 listen-only, + book punctuation), Doc written and checked equal, 494 ✎ |
| યોગ વશિષ્ઠ - 20 | z_EFtR-QkhU | camera file C0090, 1 h 21 m; book paras ~765–803 | captions first, 21 Dec, 212 ✎, 8,016 words; same day: Sarvam pass (4 silent recordings, desktop Chrome; a broken middle recording re-done as yv90x/yv90y), judges (55 fix, 55 maybe, 6 ask left for Manav), Doc written and checked equal, 301 ✎; same day: checked against the speaker's book (BOOKCHECK agent 132 rows + 11 listen-only, + book punctuation), Doc written and checked equal, 415 ✎ |
| યોગ વશિષ્ઠ - 21 | KJl7Jp-G8qo | camera file C0091, 1 h 30 m; book paras ~799–828 | captions first, 21 Dec, 308 ✎, 10,301 words; opens with the two Hanuman Chalisa dohas in standard text; same day: Sarvam pass (2 silent halves, desktop Chrome), judges (50 fix, 77 maybe, 12 ask left for Manav), Doc written and checked equal, 413 ✎; same day: checked against the speaker's book (BOOKCHECK agent 66 rows + 8 listen-only, + book punctuation), Doc written and checked equal, 458 ✎ |
| યોગ વશિષ્ઠ - 22 | kfyfJC_u6DM | camera file C0092, 1 h 45 m; book paras ~816–863 | captions first, 22 Dec, 328 ✎, 11,010 words; same day: Sarvam pass (2 silent halves, desktop Chrome), judges (62 fix, 72 maybe, 9 ask left for Manav), Doc written and checked equal, 433 ✎; same day: checked against the speaker's book (BOOKCHECK agent 91 rows + 10 listen-only, + book punctuation), Doc written and checked equal, 511 ✎ |
| યોગ વશિષ્ઠ - 23 | 35gi8FTP_oU | camera file C0093, 1 h 15 m; book paras ~861–894 | captions first, 22 Dec, 249 ✎, 7,911 words; same day: Sarvam pass (2 silent halves, desktop Chrome), judges (86 fix, 70 maybe, 10 ask left for Manav), Doc written and checked equal, 371 ✎; same day: checked against the speaker's book (BOOKCHECK agent 85 rows + 9 listen-only, + book punctuation), Doc written and checked equal, 439 ✎ |
| યોગ વશિષ્ઠ - 24 | wc0e69MA0lA | camera file C0094, 1 h 47 m; book paras ~894–927 | captions first, 23 Dec, 504 ✎, 11,869 words; 23 Dec: Sarvam pass (2 silent halves, desktop Chrome), judges (65 fix, 73 maybe, 12 ask left for Manav) and the speaker's book (BOOKCHECK agent 107 rows + 14 listen-only, + book punctuation) in one Doc write from files, checked equal, 690 ✎ |
| યોગ વશિષ્ઠ - 25 | U6uFxi2uo1k | camera file C0095, 1 h 31 m; book paras ~926–940 | captions first, 23 Dec, 458 ✎, 10,892 words; 23 Dec: Sarvam pass (2 silent halves, desktop Chrome), judges (44 fix, 63 maybe, 11 ask left for Manav) and the speaker's book (BOOKCHECK agent 48 rows + 13 listen-only, + book punctuation) in one Doc write from files, checked equal, 567 ✎ |
| યોગ વશિષ્ઠ - 27 | NSfwUwcWB3g | camera file C0098, 0 h 47 m; book paras ~955–962 | captions first, 23 Dec, 205 ✎, 5,084 words; 23 Dec: Sarvam pass (2 silent halves, desktop Chrome), judges (27 fix, 38 maybe, 7 ask left for Manav) and the speaker's book (BOOKCHECK agent 50 rows + 5 listen-only, + book punctuation) in one Doc write from files, checked equal, 287 ✎ |
| યોગ વશિષ્ઠ - 28 | Oar9nH1RjsU | camera file C0099, 1 h 15 m; book paras ~962–1004 | captions first, 23 Dec, 302 ✎, 7,881 words; 23 Dec: Sarvam pass (3 silent parts, desktop Chrome), judges (33 fix, 24 maybe, 8 ask left for Manav) and the speaker's book (BOOKCHECK agent 119 rows + 8 listen-only, + book punctuation) in one Doc write from files, checked equal, 418 ✎ |
| યોગ વશિષ્ઠ - 29 | 0VoZLV6RT28 | camera file C0100, 1 h 21 m; book paras ~1004–1048 | captions first, 23 Dec, 317 ✎, 8,230 words; 23 Dec: Sarvam pass (2 silent halves, desktop Chrome), judges (31 fix, 46 maybe, 3 ask left for Manav) and the speaker's book (BOOKCHECK agent 101 rows + 7 listen-only, + book punctuation) in one Doc write from files, checked equal, 454 ✎ |
| યોગ વશિષ્ઠ - 30 | 1oKhKQBQ_r8 | camera file C0102, 1 h 19 m; book paras ~1048–1078 | captions first, 23 Dec, 213 ✎, 6,745 words; 23 Dec: Sarvam pass (2 silent halves, desktop Chrome), judges (23 fix, 21 maybe, 0 ask left for Manav) and the speaker's book (BOOKCHECK agent 95 rows + 11 listen-only, + book punctuation) in one Doc write from files, checked equal, 306 ✎ |
| યોગ વશિષ્ઠ - 31 | VEYfA-z9WDo | camera file C0103, 1 h 29 m; book paras ~1078–1193 | captions first, 23 Dec, 241 ✎, 7,978 words; 23 Dec: Sarvam pass (2 silent halves, desktop Chrome), judges (32 fix, 5 maybe, 4 ask left for Manav) and the speaker's book (BOOKCHECK agent 228 rows + 20 listen-only, + book punctuation) in one Doc write from files, checked equal, 423 ✎ |
| યોગ વશિષ્ઠ - 32 | fgsH2-JKQXo | camera file C0104, 1 h 58 m; book paras ~1193–1245 | captions first, 23 Dec, 442 ✎, 12,570 words; 23 Dec: Sarvam pass (4 silent parts, desktop Chrome), judges (62 fix, 53 maybe, 5 ask left for Manav) and the speaker's book (BOOKCHECK agent 177 rows + 23 listen-only, + book punctuation) in one Doc write from files, checked equal, 631 ✎ |
| યોગ વશિષ્ઠ - 33 | vTY5Yc-bOBc | camera file C0105, 1 h 20 m; book paras ~1245–1309 | captions first, 23 Dec, 280 ✎, 7,604 words; 23 Dec: Sarvam pass (2 silent halves, desktop Chrome), judges (36 fix, 36 maybe, 4 ask left for Manav) and the speaker's book (BOOKCHECK agent 105 rows + 10 listen-only, + book punctuation) in one Doc write from files, checked equal, 389 ✎ |
| યોગ વશિષ્ઠ - 34 | JlbyQftUUQo | camera file C0106, 1 h 17 m; book paras ~1308–1330 | captions first, 23 Dec, 256 ✎, 8,015 words; 23 Dec: Sarvam pass (2 silent halves, desktop Chrome), judges (27 fix, 46 maybe, 8 ask left for Manav) and the speaker's book (BOOKCHECK agent 65 rows + 11 listen-only, + book punctuation) in one Doc write from files, checked equal, 344 ✎ |
| યોગ વશિષ્ઠ - 35 | q65kI8YypUU | camera file C0107, 1 h 8 m; book paras ~1326–1352 | captions first, 23 Dec, 272 ✎, 6,774 words; 23 Dec: Sarvam pass (2 silent halves, desktop Chrome), judges (37 fix, 32 maybe, 4 ask left for Manav) and the speaker's book (BOOKCHECK agent 122 rows + 9 listen-only, + book punctuation) in one Doc write from files, checked equal, 393 ✎ |
| યોગ વશિષ્ઠ - 36 | FGsMj2TUTlk | camera file C0108, 0 h 42 m; book paras ~1352–1384 | captions first, 23 Dec, 169 ✎, 4,202 words; Sarvam pass + book check to follow |
