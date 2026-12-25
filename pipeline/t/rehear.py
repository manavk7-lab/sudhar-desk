"""rehear.py KEY A B [A B …] — Sarvam hears short clips of a recording again (seconds in the video; audio/mKEY/KEY.wav), two spans per place
(the clip, and the clip 3 s wider on both sides), and prints what it wrote. For a judge's question, before settling it."""
import sys,subprocess,os,wave
from concurrent.futures import ThreadPoolExecutor
K=sys.argv[1]; T=[float(x) for x in sys.argv[2:]]; OFF=float(os.environ.get('OFF','0')); W=f'audio/m{K}/{K}.wav'; os.makedirs('scratch/clip',exist_ok=True)
def one(a,b):
    o=f'scratch/clip/{K}_{int(a*10)}_{int(b*10)}'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a-OFF),'-to',str(b-OFF),'-i',W,'-ac','1','-ar','16000',o+'.wav'],check=True)
    if not os.path.exists(o+'.txt'): subprocess.run([sys.executable,'t/run_sarvam.py','sarvam.key','saaras:v4',o+'.wav',o+'.txt'],capture_output=True,text=True)
    return a,b,open(o+'.txt').read() if os.path.exists(o+'.txt') else 'FAILED'
J=[]
for a,b in zip(T[::2],T[1::2]): J+=[(a,b),(max(OFF,a-3),b+3)]
with ThreadPoolExecutor(4) as ex:
    for a,b,s in ex.map(lambda x:one(*x),J): print(f'{a:.1f}-{b:.1f}: {s}')
