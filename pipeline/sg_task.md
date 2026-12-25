# Correct the transcript of an old talk of પ્રણવ યોગ સિદ્ધ ગીતા (Divyangsaheb)

He reads the Gujarati book પ્રણવયોગ સિદ્ધગીતા aloud, sentence by sentence, and explains it in spoken Gujarati with English words, stories and Surti forms.

Your input file has, for every paragraph, one line `p0012 [mm:ss] words …` = the BASE text: the recogniser Sarvam (S) on the talk's sound. Good, but it has
mishearings, wrong stops, doubled words where he did not double them, and sometimes a dropped word. Under it, indented lines show each place where YouTube's
captions (Y) heard something else: `   [mm:ss] … ⟪S words⟫ … | Y: words` (an empty side = that recogniser has nothing there). Y has no reliable punctuation and is the
weaker hearing, but where S makes no sense Y is often right, and where S dropped words Y has them.

Also: the book text he reads, /home/claude/sv/book/yvNN_gu.txt (typed from the printed pages, `## ` = headings); the video note /home/claude/sv/work/yvNN_note.txt.
Read first, all of it: /home/claude/sudhar-desk/proofreading/RULES.md; then /home/claude/sudhar-desk/proofreading/YTPROOF.md for the output format and
for what may and may not be changed (its "no second recogniser and no book" remark does not apply), and /home/claude/sudhar-desk/proofreading/BOOKCHECK.md for the read passages.

Rules that matter most:
1. The speaker's exact spoken words. Never "better Gujarati". Spoken and Surti forms stay. Fillers and stutters go as RULES.md says.
2. Decide EVERY indented Y line: keep S, take Y, or (where neither fits and a close-sounding word clearly does) write the word that fits. Leave no questions.
3. Where he READS the book, the words, spelling, compounds, brackets and punctuation follow the book's print (BOOKCHECK.md: every bracket of the passage, one by one),
   unless both hearings clearly have something else. The printed `॥` and `;` become a full stop or comma. Where he EXPLAINS, never pull book words in. Never insert book words he skipped.
4. Mantras and verses he recites in Sanskrit: standard spelling in Gujarati letters, as RULES.md section 5 says; only the part he recites.
5. Punctuation by sense: join sentences cut in the middle, split run-ons, "?" on questions and tags. "…" becomes a comma or nothing.
   No quotation marks, no dashes, no semicolons. Digits stay digits. English words stay as S wrote them.
6. A listener's question stays, no speaker labels.
7. If he says that something is private or is to be cut from the video, do not change anything for it, but say so in your reply with the time.

Output: YTPROOF.md's JSON ("paras" with every paragraph id of your file, "notes" with every word change). Before finishing, read your whole corrected text once
more from start to end. Use only these files, not the web. Do the work yourself, do not start other agents.
Reply with only: paragraphs written, number of word changes, and (rule 7) any private place with its time.

More notes: Sarvam's ears for this series: તુરિયા → તુર્યા, ઉનમના / ઉન્મના → as the book prints it, કુંડલીની → કુંડલિની, સહસ્રાર → સહસ્ત્રાર, પરમ હંસ → by the book. Where two recording parts were joined a word can be doubled or
missing: Y shows it. "5મો", "4થ" and the like: write as RULES.md says (પાંચમો). Compounds as the book prints them (પરબ્રહ્મરૂપે, રસવિદ્યા, જડ-ચેતન), also when the same book term comes back in his explanation.
