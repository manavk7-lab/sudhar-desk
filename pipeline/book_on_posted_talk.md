# The book against a posted talk of પ્રણવ યોગ સિદ્ધ ગીતા

Talk NN, folder /home/claude/sv/work/bcNN. The text `final.txt` was made without the book: from YouTube's captions, Sarvam's transcript and a reading pass. Now the
book he reads is here: `book_gu.txt`, typed exactly from the printed pages. Do the BOOKCHECK for the whole text.
Read first: /home/claude/sudhar-desk/proofreading/RULES.md, /home/claude/sudhar-desk/proofreading/BOOKCHECK.md (what to change, what not, the row format), and
the video note /home/claude/sv/work/yvNN_note.txt. Second hearing: `sar.txt` (Sarvam), `y.txt` (YouTube captions).

What to look for above all, since nobody has compared this text with the book yet:
- words he READS that were written by ear: Sanskrit terms, names, compounds, endings (રૂપે / રૂપી, વડે / વિષે, એકવચન / બહુવચન), a word the reading pass guessed.
  Where the book's word sounds like what S or Y heard, write the book's word. Where he clearly says another everyday word, his word stays.
- a sentence of the book that the text cut or joined wrongly: stops and commas inside a read sentence as printed. The printed `॥` = a full stop, `;` = a comma or full stop
  by sense, ` - ` = as RULES.md says (no dashes). Verse and prayer numbers he does not say stay out.
- the book's brackets, one by one (BOOKCHECK rule 3). `bb.json` holds bracket rows a script found; they are applied by themselves, do not repeat them.
- in his explanations, the same book term spelled the book's way.
The book's font quirks are not spellings to copy: જયોતિ = જ્યોતિ, ભકત = ભક્ત, શાસ્ર = શાસ્ત્ર. The Doc's own conventions stay (તત્વ, સહસ્ત્રાર, ભ્રાંતિ, પરબ્રહ્મ in one word).
A word that is plain misprint in the book: write the right word.
Never insert book words he skipped. Leave no questions: decide, and mark "likely" where you are not certain. "listen" only when you truly cannot tell.

Output: /home/claude/sv/work/bcNN/bookcheck_out_a.json, rows `[old, new, why, conf]`; every `old` occurs EXACTLY ONCE in final.txt, rows do not overlap each other or
the rows of bb.json. Before finishing, apply your rows to a copy in memory and read the read-aloud passages once more beside the book.
Do not use the web. Do the work yourself, do not start other agents. Change nothing else.
Reply with only: number of rows (sure / likely / listen), and at most three places worth a listen (with the words).
