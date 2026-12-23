"""docwrite.py FILE.txt OUTPREFIX [DOCREAD.json] — write a whole corrected text into a Doc from files (23 Dec), instead of
hundreds of small replacements typed out. Splits the text into even pieces of at most 60 KB at paragraph ends. With the saved
read_doc result it also prints the revision and the range to clear. First call (requiredRevisionId = that revision):
deleteContentRange 1..END + insertText location index 1 with piece 1; then one call per piece: insertText
endOfSegmentLocation {} (each with the returned revision). Then read_doc + doctext.py must say True."""
import sys,hashlib,os,json,math
t=open(sys.argv[1],encoding='utf-8').read().rstrip('\n'); n=len(t.encode()); k=math.ceil(n/56000); goal=n/k; out=[]; c=''
for l in t.split('\n'):
    x=l+'\n'
    if c and len(out)<k-1 and len(c.encode())+len(x.encode())/2>goal: out.append(c); c=''
    c+=x
out.append(c[:-1]); assert ''.join(out)==t
for i,c in enumerate(out,1):
    f=os.path.abspath(f'{sys.argv[2]}_{i}.txt'); open(f,'w',encoding='utf-8').write(c); b=len(c.encode()); assert b<64000 and len(c)>2000,(b,len(c))
    print(f'sha256:{hashlib.sha256(c.encode()).hexdigest()}:{f}',b,'bytes')
if len(sys.argv)>3:
    d=json.load(open(sys.argv[3]))['content']; print(d['title'],d['revisionId'],'clear 1 ..',d['tabs'][0]['documentTab']['body']['content'][-1]['endIndex']-1)
