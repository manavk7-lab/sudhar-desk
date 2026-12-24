// recorder_win.js — run once in the MAIN YouTube tab (after silent_tab.js, the relay and the extra tabs). It drives every tab from
// here, so nothing is copied into the extra tabs (23 Dec: YouTube now refuses eval in its pages, so the old copy step fails).
//   __silent(w)                 hook every <video> of window w into the hidden audio graph (no sound on the speakers)
//   __loadIn(w,ID)              load the video there, paused
//   __recIn(w,KEY,START,END)    record START..END of window w under KEY
//   __st()                      state of all tabs        __hascap(ID)  are the captions there yet?
// w = window (main tab) or window.__kids[i]. An extra tab loads its video only after it has been in front once: take a
// screenshot of each one and check video.readyState is 4 BEFORE __recIn, or its recording starts with silence.
window.__silent=w=>{
if(!w.__AUD){const ctx=new w.AudioContext();const dst=ctx.createMediaStreamDestination();w.__AUD={ctx,dst}}
const A=w.__AUD; const hook=v=>{if(v.__g)return;try{const s=A.ctx.createMediaElementSource(v);s.connect(A.dst);v.__g=1}catch(e){w.__hookErr=String(e)}}; w.__hook=hook;
w.document.querySelectorAll('video').forEach(hook);
if(!w.__playHooked){const op=w.HTMLMediaElement.prototype.play;w.HTMLMediaElement.prototype.play=function(){hook(this);return op.apply(this,arguments)};new w.MutationObserver(ms=>{for(const m of ms)for(const n of m.addedNodes){if(n.tagName==='VIDEO')hook(n);else if(n.querySelectorAll)n.querySelectorAll('video').forEach(hook)}}).observe(w.document.documentElement,{childList:true,subtree:true});w.__playHooked=1}
return [w.__hookErr||null,[...w.document.querySelectorAll('video')].map(v=>!!v.__g),!!w.document.querySelector('#movie_player')]};
window.__loadIn=async(w,id)=>{const mp=w.document.querySelector('#movie_player');mp.loadVideoById(id);await new Promise(s=>setTimeout(s,5000));try{mp.pauseVideo()}catch(e){}return mp.getVideoData().video_id+' '+mp.getDuration()};
window.__recIn=async(w,KEY,START,END)=>{
if(w.__R&&!w.__R.done&&!w.__R.err)return 'already running';
const v0=w.document.querySelector('video'); if(!v0||v0.readyState<3)return 'video not loaded in this tab yet: bring it to the front once';
const R=w.__R={key:KEY,part:0,bytes:0,chunks:0,done:false,err:null,store:{},failed:[],started:Date.now()};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const post=async(part,data)=>{for(let a=0;a<4;a++){try{if(await window.__sdput(KEY,part,data)){R.failed=R.failed.filter(x=>x!==part);return true}}catch(e){R.lastErr=String(e)}await sleep(4000*(a+1))}if(!R.failed.includes(part))R.failed.push(part);return false};
let q=Promise.resolve();
const send=blob=>{q=q.then(async()=>{const buf=new Uint8Array(await blob.arrayBuffer());R.bytes+=buf.length;let bin='';for(let i=0;i<buf.length;i+=32768)bin+=String.fromCharCode.apply(null,buf.subarray(i,i+32768));const b64=btoa(bin);const P=[];for(let i=0;i<b64.length;i+=90000)P.push(b64.slice(i,i+90000));P[P.length-1]='|'+P[P.length-1];for(const p of P){const idx=R.part++;R.store[idx]=p;await post(idx,p)}R.chunks++;}).catch(e=>{R.err=String(e)})};
R.resend=async list=>{for(const i of list)if(R.store[i]!=null)await post(i,R.store[i]);return 'resent '+list.length};
try{
const mp=w.document.querySelector('#movie_player'); try{mp.setPlaybackQualityRange('tiny','tiny')}catch(e){}
const v=v0; if(!v.__g)throw new Error('video not in the silent graph');
const {ctx,dst}=w.__AUD;
const unm=()=>{try{if(mp.isMuted&&mp.isMuted()){mp.unMute();R.unmuted=(R.unmuted||0)+1}}catch(e){}if(v.muted){v.muted=false;R.unmuted=(R.unmuted||0)+1}if(v.volume<1)v.volume=1};
unm();v.addEventListener('volumechange',unm);
const ad=()=>mp&&mp.classList.contains('ad-showing');
const skip=()=>{const sk=w.document.querySelector('.ytp-skip-ad-button,.ytp-ad-skip-button-modern,.ytp-ad-skip-button');if(sk)try{sk.click()}catch(e){}};
for(let i=0;i<90&&ad();i++){skip();await sleep(1000)}
try{mp.seekTo(START,true)}catch(e){v.currentTime=START}
try{await v.play()}catch(e){R.playErr=String(e)}
for(let i=0;i<60;i++){if(Math.abs(v.currentTime-START)<4&&!v.paused&&v.readyState>=3)break;await sleep(250)}
R.t0=Math.round(v.currentTime*10)/10; ctx.resume().catch(()=>{});await sleep(300);R.ctxState=ctx.state;
const rec=new w.MediaRecorder(dst.stream,{mimeType:'audio/webm;codecs=opus',audioBitsPerSecond:24000});
R.rec=rec;R.ctx=ctx;R.map=[];R.mapIv=setInterval(()=>{try{if(!R.done)R.map.push([Math.round(ctx.currentTime*10)/10,Math.round(v.currentTime*10)/10,ad()?1:0])}catch(e){}},5000);
rec.ondataavailable=e=>{if(e.data&&e.data.size)send(e.data)};
rec.onstop=()=>{q=q.then(async()=>{await post('n',String(R.part));R.done=true;try{v.pause()}catch(e){}})};
rec.start(60000);
const stop=()=>{if(rec.state==='recording')rec.stop()};
const tick=()=>{if(R.done||rec.state!=='recording')return;skip();unm();if(!ad()){if(v.currentTime>=END)stop();else if(v.ended)stop();else if(v.paused)v.play().catch(()=>{})}R.t=Math.round(v.currentTime);R.ad=ad();R.ctxState=ctx.state};
v.addEventListener('timeupdate',tick);v.addEventListener('ended',()=>{if(!ad())stop()});R.iv=setInterval(tick,4000);
}catch(e){R.err=String(e)}
return 'started '+KEY+' '+R.err;
};
window.__st=()=>JSON.stringify([window,...(window.__kids||[])].map(w=>{try{const r=w.__R;const v=w.document.querySelector('video');return r?[r.key,'t',r.t,'parts',r.part,'done',r.done,'err',r.err,'failed',r.failed.length,r.ctxState,'g',!!(v&&v.__g)]:'idle'}catch(e){return String(e)}}));
window.__hascap=async id=>{const h=await fetch('/watch?v='+id).then(r=>r.text());const m=h.match(/"captionTracks":(\[.*?\])/);return m?JSON.parse(m[1]).map(x=>x.languageCode+'/'+(x.kind||'manual')):'none yet'};
// captions of the video open in window w (same as captions.js, for any tab driven from the main one)
window.__capIn=async(w,KEY)=>{const sleep=ms=>new Promise(r=>setTimeout(r,ms));const d=w.document,mp=d.querySelector('#movie_player');
const pr=(mp&&mp.getPlayerResponse&&mp.getPlayerResponse())||w.ytInitialPlayerResponse;const vid=pr&&pr.videoDetails&&pr.videoDetails.videoId;
const fromPerf=()=>w.performance.getEntriesByType('resource').map(e=>e.name).filter(n=>n.includes('/api/timedtext')&&n.includes('v='+vid)).pop();
let url=fromPerf();if(!url){const b=d.querySelector('.ytp-subtitles-button');if(b&&b.getAttribute('aria-pressed')!=='true'){b.click();await sleep(4000);url=fromPerf();b.click()}}
if(!url){const T=(((pr||{}).captions||{}).playerCaptionsTracklistRenderer||{}).captionTracks||[];const t=T.find(x=>x.languageCode==='gu'&&x.kind==='asr')||T.find(x=>x.languageCode==='gu')||T[0];url=t&&t.baseUrl}
if(!url)return 'no caption track';const u=new URL(url,location.href);u.searchParams.set('fmt','json3');u.searchParams.delete('tlang');const j=await fetch(u.toString()).then(r=>r.json());
const L=['# Sudhar Desk sync — YouTube auto-caption word times for '+vid+' (ms<TAB>word)'];
for(const ev of (j.events||[])){if(!ev.segs)continue;for(const s of ev.segs){const x0=(s.utf8||'').trim();if(!x0)continue;const ms=(ev.tStartMs||0)+(s.tOffsetMs||0);for(const x of x0.split(/\s+/))L.push(ms+'\t'+x)}}
const text=L.join('\n')+'\n',P=[];for(let i=0;i<text.length;i+=90000)P.push(text.slice(i,i+90000));
for(let i=0;i<P.length;i++)if(!await window.__sdput(KEY,i,P[i]))return 'put failed at part '+i;await window.__sdput(KEY,'n',String(P.length));
return JSON.stringify({video:vid,words:L.length-1,parts:P.length,first:L[1],last:L[L.length-1]})};
'defined'
