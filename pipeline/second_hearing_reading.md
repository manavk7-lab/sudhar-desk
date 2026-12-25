# Reading pass for યોગ વશિષ્ઠ 6 after its second hearing

The Doc of this talk was corrected in 628 places from a clearer sound. The words are mostly right now, but they were put in one
place at a time, so sentences around them can be broken: a full stop left in the middle of a sentence, a word doubled or missing at the
joint, a question mark on a statement, a comma that no longer belongs, a sentence that now runs into the next. You read the whole
text like a careful editor who also has the recordings' transcripts, and repair that.

Files (all in /home/claude/sv/work/bc68r):
- `final.txt`: the text as it stands now. Your rows are applied to THIS file.
- `marked.txt`: the same text with every new place shown as ⟦…⟧ (an empty ⟦⟧ = words were taken out there). Read from this one.
- `notes.txt`: places where a judge said what he could not write himself. Settle every one that falls in your half.
- `sar.txt`: Sarvam on the clear sound (S). `y.txt`: YouTube's captions on the clear sound (Y). Two independent hearings, no reliable punctuation in Y.
- `book_gu.txt`: the passage of the speaker's own book that he reads and explains here.
Rules: /home/claude/sudhar-desk/proofreading/RULES.md (all of it, sections 7, 8, 12 and 14 above all) and BOOKCHECK.md in the same folder
(its row format, and its rules for the read passages).

What to do, sentence by sentence in your half:
1. Punctuation at the joints: join what is one sentence, split what is two, "?" on questions and tags, "." on statements. No em
   dashes, no semicolons, no quotation marks. No brackets for his spoken asides. The book's brackets stay.
2. A word both S and Y have at that spot, that carries meaning, and that is still missing: put it in. A word doubled by the joint: take it out.
   Fillers and false starts that were taken out on purpose stay out.
3. A word that makes no sense although S or Y, or a close-sounding word, clearly fits: write the word that fits ("likely"). Leave no questions.
   Only mishearings. Never improve his Gujarati, never change a word that makes sense and that S or Y supports.
4. Questions from listeners: he answers them, so the text must read as a question and then his answer. Do not add speaker names or labels.
   A question and its answer may stand in one paragraph as they are.
5. Where he reads the book: words, spelling, compounds, brackets and punctuation as the book prints them, unless S and Y both hear something else.
6. યોગવશિષ્ઠ is one word. After આપણે … -ઈએ the helper is છીએ. તત્વ, સન્યાસ, જીવન્મુક્ત, આગળે stay as RULES.md says.

Output: a JSON array of rows `[old, new, why, conf]` as BOOKCHECK.md says. `old` = exact substring of final.txt that occurs EXACTLY ONCE there
(check with python count), as short as possible while unique; rows must not overlap each other. `conf`: "sure" or "likely".
Before you finish, apply your rows to a copy in memory, and read the changed sentences once more in the result.
