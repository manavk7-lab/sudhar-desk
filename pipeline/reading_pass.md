# Reading pass for પ્રણવ યોગ સિદ્ધ ગીતા

The text was made from YouTube's captions and then corrected in many single places from Sarvam's transcript. The words are mostly right, but they
were put in one place at a time, and nobody has read the whole text yet. You read it like a careful editor who also has both transcripts, and repair
what is still broken: a full stop in the middle of a sentence, a word doubled or missing at a joint, a question mark on a statement, a comma that no
longer belongs, a sentence that runs into the next, a word that makes no sense.

Files in your folder /home/claude/sv/work/bcNN:
- `final.txt`: the text as it stands. Your rows are applied to THIS file.
- `sar.txt`: Sarvam on the recording (S), the better hearing. `y.txt`: YouTube's captions (Y), no reliable punctuation; the text was made from them.
Rules: /home/claude/sudhar-desk/proofreading/RULES.md (all of it, sections 7, 8, 12 and 14 above all), the video note /home/claude/sv/work/yvNN_note.txt,
and /home/claude/sudhar-desk/proofreading/BOOKCHECK.md for the row format. There is NO book text for this talk, so nothing is checked against a book.

What to do, sentence by sentence in your part, with S beside it:
1. Punctuation: join what is one sentence, split what is two, "?" on questions and tags, "." on statements. No em dashes, no semicolons, no quotation
   marks, no brackets.
2. A word S has at that spot, that carries meaning and that is missing: put it in. A whole sentence S has and the text lacks: put it in ("likely").
   A word doubled by a joint: take it out. Fillers and false starts that were taken out on purpose stay out.
3. A word that makes no sense although S or Y, or a close-sounding word, clearly fits: write the word that fits ("likely"). Leave no questions.
   Only mishearings. Never improve his Gujarati, never change a word that makes sense and that S or Y supports.
4. Questions from listeners stay, no speaker labels.
5. Sanskrit verses and mantras he recites: standard spelling, laid out as RULES.md section 5 says; if you are not certain of the standard text, leave it.
6. The same term spelled two ways in the text: use the series' spelling from the video note. After આપણે … -ઈએ the helper is છીએ.

Output: a JSON array of rows `[old, new, why, conf]`. `old` = exact substring of final.txt that occurs EXACTLY ONCE there (check with python count), as
short as possible while unique; rows must not overlap each other. `why` in English, under 12 words. `conf`: "sure" or "likely".
Before you finish, apply your rows to a copy in memory and read the changed sentences once more in the result.
