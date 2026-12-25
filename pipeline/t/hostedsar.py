"""hostedsar.py KEY WAV16K — a talk whose clean sound is already hosted (audio.anantniyatra.com, 24 Dec): no recording in Chrome.
Cuts WAV (16 kHz mono) into ~10-minute pieces at silences, exactly as stream2.py names them (audio/mKEY/KEY_pNN.wav/.ogg/.sar.txt,
KEY_cuts.json, collect.log with ALLDONE), and runs Sarvam (with times) on every piece. Safe to run again: done pieces are kept."""
import os,sys,re,json,subprocess,time,concurrent.futures as cf
K,W=sys.argv[1:3]; B=f'audio/m{K}'; os.makedirs(B,exist_ok=True); TG=int(sys.argv[3]) if len(sys.argv)>3 else 600
dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',W],capture_output=True,text=True).stdout)
cfile=f'{B}/{K}_cuts.json'
if os.path.exists(cfile): cuts=json.load(open(cfile))['cuts']
else:
    log=subprocess.run(['ffmpeg','-i',W,'-af','silencedetect=n=-40dB:d=0.4','-f','null','-'],capture_output=True,text=True).stderr
    S=[(float(a)+float(b))/2 for a,b in re.findall(r'silence_start: ([\d.]+).*?silence_end: ([\d.]+)',log,re.S)]
    cuts=[0.0]
    while dur-cuts[-1]>=TG*1.3:
        want=cuts[-1]+TG; near=[s for s in S if want-90<s<want+60]
        cuts.append(min(near,key=lambda s:abs(s-want)) if near else want)
    cuts.append(dur); json.dump({'cuts':cuts,'final':True},open(cfile,'w'))
P=[]
for i in range(len(cuts)-1):
    p=f'{B}/{K}_p{i:02d}'; P.append(p)
    if not os.path.exists(p+'.ogg'):
        subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{cuts[i]:.2f}','-to',f'{cuts[i+1]:.2f}','-i',W,'-ac','1','-ar','16000',p+'.wav'],check=True)
        subprocess.run(['ffmpeg','-v','error','-y','-i',p+'.wav','-c:a','libopus','-b:a','32k',p+'.ogg'],check=True)
print(K,'pieces',len(P),[round(c) for c in cuts],flush=True)
open(f'{B}/collect.log','w').write('hosted sound\nALLDONE\n')
ok=lambda p:os.path.exists(p+'.sar.txt') and os.path.getsize(p+'.sar.txt')>300
def sar(p):
    for a in range(4):
        if ok(p): return p,'ok'
        r=subprocess.run([sys.executable,'t/run_sarvam.py','sarvam.key','saaras:v4',p+'.wav',p+'.sar.txt'],capture_output=True,text=True,env={**os.environ,'SARTS':'1'})
        if ok(p): return p,'ok'
        print('retry',p,(r.stderr or r.stdout)[-300:],flush=True); time.sleep(30)
    return p,'fail'
with cf.ThreadPoolExecutor(4) as ex:
    for p,s in ex.map(sar,P): print(time.strftime('%H:%M:%S'),p,s,flush=True)
print(K,'finished',flush=True)
