"use strict";
const $=id=>document.getElementById(id);
let config=null, running=false, starting=false, timer=null, watchdog=null, lastPoll=0, session=null, generation=0;
let mic=null, maySpeak=false, raised=false, changingTurn=false, audioContext=null, teacherOut=null, groupOut=null;
let mixedSource=null, teacherMicSource=null, active=null, mixEpoch=0, shownScope=null, renderedRoster="", peers=new Map();
const pending=new Map(); let seq=0;
function rpc(action,body={}){
  return new Promise((resolve,reject)=>{
    const id=++seq;
    const deadline=setTimeout(()=>{pending.delete(id);reject(new Error("انتهت مهلة الاتصال"))},14000);
    pending.set(id,{resolve,reject,deadline});
    try{P146Native.call(action,JSON.stringify(body),id)}catch(e){clearTimeout(deadline);pending.delete(id);reject(new Error("الاتصال غير متاح"))}
  });
}
window.P146Result=(id,raw)=>{
  const p=pending.get(id);if(!p)return;
  pending.delete(id);clearTimeout(p.deadline);
  try{const r=JSON.parse(raw);if(r.ok)p.resolve(r.data);else p.reject(new Error(r.error||"تعذر الاتصال"))}catch(e){p.reject(new Error("استجابة غير صالحة"))}
};
function status(t){$("status").textContent=t}
function error(t){$("error").textContent=t;$("error").hidden=!t}
function scopeLabel(s){
  if(!s)return "";
  if(s.scope==="page")return "صفحة "+s.value;
  if(s.scope==="hizb")return "الحزب "+s.value;
  return (config.surahs[String(s.value)]||("سورة "+s.value))+" — الآيات "+s.first+" إلى "+s.last;
}
function showScope(s){
  const key=s?JSON.stringify(s):"";
  if(key===shownScope)return;
  shownScope=key;$("scope").hidden=!s;$("scopeText").textContent=scopeLabel(s);
  $("verses").hidden=true;$("verses").textContent="";
}
function option(select,value,text){const o=document.createElement("option");o.value=value;o.textContent=text;select.append(o)}
function workOptions(select,sid,chosen=""){
  select.replaceChildren();option(select,"","بدون واجب محدد");
  for(const w of config.work.filter(w=>w.seat_id===sid))option(select,w.id,scopeLabel(w));
  if([...select.options].some(o=>o.value===chosen))select.value=chosen;
}
function setup(){
  $("setup").hidden=false;$("teacherSetup").hidden=!config.teacher;$("studentSetup").hidden=config.teacher;
  $("controls").hidden=true;$("studentCard").hidden=true;
  $("target").replaceChildren();option($("target"),"","اختر الطالب");
  for(const m of config.members)option($("target"),m.id,m.name);
  $("target").value=config.target||"";workOptions($("work"),$("target").value,config.initialWork||"");
  $("individual").disabled=!$("target").value;
}
window.P146Init=raw=>{
  if(config)return;
  config=JSON.parse(raw);$("title").textContent=config.title;
  setup();status(config.teacher?"اختر نوع التسميع":"انتظر بدء المعلمة للجلسة");
};
$("target").onchange=()=>{workOptions($("work"),$("target").value);$("individual").disabled=!$("target").value};
async function audioSetup(){
  if(!config.teacher)return;
  audioContext=new (window.AudioContext||window.webkitAudioContext)();
  teacherOut=audioContext.createMediaStreamDestination();
  groupOut=audioContext.createMediaStreamDestination();
  await audioContext.resume();
}
function detachMix(){
  mixEpoch++;
  if(mixedSource){try{mixedSource.disconnect()}catch(e){}mixedSource=null}
  $("remoteAudio").srcObject=null;
}
function localMicOff(){
  if(mic){mic.getTracks().forEach(t=>t.stop());mic=null}
  if(teacherMicSource){try{teacherMicSource.disconnect()}catch(e){}teacherMicSource=null}
  if(!config?.teacher)for(const p of peers.values())if(p.sender)p.sender.replaceTrack(null).catch(()=>{});
  micUI();
}
function micUI(){
  $("mic").disabled=!running||(!config?.teacher&&!maySpeak);
  $("mic").textContent=mic?"إغلاق الميكروفون":"تشغيل الميكروفون";
  $("micNote").textContent=config?.teacher?"الميكروفون مغلق افتراضيًا، اضغط لتشغيله.":(maySpeak?"المعلمة سمحت لك بالتسميع. اضغط لتشغيل الميكروفون.":"استمع للمعلمة وانتظر دورك.");
}
$("mic").onclick=async()=>{
  if(!running||(!config.teacher&&!maySpeak))return;
  if(mic){localMicOff();return}
  if(!navigator.mediaDevices?.getUserMedia){error("هذا الجهاز لا يدعم الاتصال الصوتي المباشر");return}
  const g=generation;
  try{
    const s=await navigator.mediaDevices.getUserMedia({video:false,audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:true}});
    if(!running||g!==generation||(!config.teacher&&!maySpeak)){s.getTracks().forEach(t=>t.stop());return}
    mic=s;
    if(config.teacher){
      teacherMicSource=audioContext.createMediaStreamSource(s);
      teacherMicSource.connect(teacherOut);teacherMicSource.connect(groupOut);
    }else for(const p of peers.values())if(p.sender)await p.sender.replaceTrack(s.getAudioTracks()[0]);
    micUI();error("");
  }catch(e){error("لم يتم تشغيل الميكروفون. تأكد من إذن الميكروفون ثم حاول مرة أخرى.");localMicOff()}
};
function closePeer(key){const p=peers.get(key);if(!p)return;peers.delete(key);p.pc.ontrack=null;p.pc.onconnectionstatechange=null;try{p.pc.close()}catch(e){}}
function stopMedia(){
  running=false;generation++;clearTimeout(timer);clearInterval(watchdog);timer=watchdog=null;
  maySpeak=false;changingTurn=false;localMicOff();detachMix();for(const k of [...peers.keys()])closePeer(k);
  if(audioContext){audioContext.close().catch(()=>{});audioContext=null}
  teacherOut=groupOut=null;session=null;active=null;renderedRoster="";shownScope=null;showScope(null);
}
function shutdown(notify=true,message="تم إنهاء الاتصال"){
  const wasRunning=running||starting;
  stopMedia();starting=false;
  if(wasRunning&&notify)rpc("leave").catch(()=>{});
  setup();status(message);
}
window.P146Close=()=>{if(config)shutdown(false)};
async function begin(mode){
  if(starting||running)return;
  starting=true;error("");status("جارٍ الاتصال…");const g=++generation;
  $("group").disabled=$("individual").disabled=$("join").disabled=true;
  try{
    await audioSetup();
    if(config.teacher){
      const body={mode};
      if(mode==="individual"){body.target=$("target").value;if($("work").value)body.work=$("work").value}
      await rpc("start",body);
    }
    if(g!==generation)return;
    running=true;starting=false;lastPoll=Date.now();$("setup").hidden=true;$("controls").hidden=false;
    $("raise").hidden=config.teacher;$("muteStudent").hidden=!config.teacher;$("studentCard").hidden=!config.teacher;
    raised=false;micUI();
    watchdog=setInterval(()=>{if(running&&Date.now()-lastPoll>9000){shutdown(true,"انقطع الاتصال — تم إغلاق الميكروفون.");error("أعد الدخول بعد التأكد من الإنترنت.")}},1000);
    await poll();
  }catch(e){if(g===generation){shutdown(true,"تعذر البدء");error(e.message)}}
  finally{$("group").disabled=$("join").disabled=false;$("individual").disabled=!$("target").value}
}
$("group").onclick=()=>begin("group");$("individual").onclick=()=>begin("individual");$("join").onclick=()=>begin("student");
$("stop").onclick=()=>shutdown(true);
function pcFor(key,link){
  const pc=new RTCPeerConnection({iceServers:[{urls:"stun:stun.l.google.com:19302"}],bundlePolicy:"max-bundle",iceCandidatePoolSize:0});
  const p={pc,link,sender:null,remote:null,answerSet:false,offerStarted:false};
  peers.set(key,p);
  pc.ontrack=e=>{
    if(!running||peers.get(key)!==p||e.track.kind!=="audio")return;
    p.remote=new MediaStream([e.track]);
    if(config.teacher){if(active===key)applyMix().catch(()=>{detachMix()})}
    else{$("remoteAudio").srcObject=p.remote;$("remoteAudio").play().catch(()=>{error("اضغط على الشاشة لتفعيل الاستماع")})}
  };
  pc.onconnectionstatechange=()=>{
    if(!running||peers.get(key)!==p)return;
    if(pc.connectionState==="failed"){
      if(!config.teacher){shutdown(true,"تعذر إنشاء اتصال صوتي مباشر");error("قد تمنع الشبكة الاتصال المباشر. جرّب شبكة مختلفة.")}
      else{error("تعذر الاتصال بأحد الطلاب؛ يمكنه المغادرة وإعادة الدخول.")}
    }
  };
  return p;
}
function iceReady(pc){
  return new Promise(resolve=>{
    if(pc.iceGatheringState==="complete"){resolve();return}
    const finish=()=>{clearTimeout(t);pc.removeEventListener("icegatheringstatechange",check);resolve()};
    const check=()=>{if(pc.iceGatheringState==="complete")finish()};
    const t=setTimeout(finish,6500);pc.addEventListener("icegatheringstatechange",check);
  })
}
function current(key,p,g){return running&&generation===g&&peers.get(key)===p}
function teacherTrack(key){return (key===active||changingTurn?teacherOut:groupOut).stream.getAudioTracks()[0]}
async function offer(key,p,g){
  try{
    const stream=key===active||changingTurn?teacherOut.stream:groupOut.stream;
    p.sender=p.pc.addTransceiver(stream.getAudioTracks()[0],{direction:"sendrecv",streams:[stream]}).sender;
    await p.pc.setLocalDescription(await p.pc.createOffer());
    await iceReady(p.pc);
    if(current(key,p,g))await rpc("signal",{link:p.link,kind:"offer",sdp:p.pc.localDescription.sdp});
  }catch(e){if(current(key,p,g)){closePeer(key);error("تعذر تجهيز اتصال أحد الطلاب.")}}
}
async function answer(p,sdp,g){
  try{
    await p.pc.setRemoteDescription({type:"offer",sdp});
    p.sender=p.pc.getTransceivers().find(t=>t.receiver.track.kind==="audio")?.sender;
    if(!p.sender)throw new Error("audio required");
    if(maySpeak&&mic)await p.sender.replaceTrack(mic.getAudioTracks()[0]);
    await p.pc.setLocalDescription(await p.pc.createAnswer());await iceReady(p.pc);
    if(current("teacher",p,g))await rpc("signal",{link:p.link,kind:"answer",sdp:p.pc.localDescription.sdp});
  }catch(e){if(current("teacher",p,g)){shutdown(true,"تعذر الاتصال بالمعلمة");error("أعد الدخول مرة أخرى.")}}
}
async function applyMix(){
  if(!config.teacher||!running||!audioContext)return;
  detachMix();const epoch=mixEpoch;
  await Promise.all([...peers].map(async([key,p])=>{if(p.sender)await p.sender.replaceTrack(teacherTrack(key))}));
  if(!running||epoch!==mixEpoch||changingTurn||!active)return;
  const p=peers.get(active);if(!p?.remote)return;
  mixedSource=audioContext.createMediaStreamSource(p.remote);mixedSource.connect(groupOut);
  $("remoteAudio").srcObject=p.remote;$("remoteAudio").play().catch(()=>{});
}
async function selectTurn(id,work){
  if(changingTurn||!running)return;
  changingTurn=true;detachMix();
  try{
    await rpc("turn",{seat:id||null,work:work||null});active=id||null;
  }catch(e){error(e.message)}
  finally{changingTurn=false;await applyMix().catch(()=>detachMix())}
}
$("muteStudent").onclick=()=>selectTurn(null,null);
$("raise").onclick=async()=>{try{await rpc("raise",{raised:!raised});raised=!raised;$("raise").textContent=raised?"إلغاء رفع اليد":"رفع اليد"}catch(e){error(e.message)}};
function roster(items){
  const key=JSON.stringify(items.map(m=>[m.id,m.name,m.online,m.raised,active===m.id,peers.get(m.id)?.pc.connectionState]));
  if(key===renderedRoster)return;renderedRoster=key;
  const old=new Map([...$("students").querySelectorAll("select")].map(x=>[x.dataset.seat,x.value]));
  $("students").replaceChildren();
  for(const m of items){
    const block=document.createElement("div");block.className="student";
    const name=document.createElement("strong");name.textContent=m.name;block.append(name);
    const sub=document.createElement("small");
    sub.textContent=(m.online?"داخل الجلسة":"غير متصل")+(m.raised?" • رفع اليد":"")+(active===m.id?" • دوره الآن":"");
    block.append(sub);
    if(m.online){
      const sel=document.createElement("select");sel.dataset.seat=m.id;sel.setAttribute("aria-label","واجب "+m.name);workOptions(sel,m.id,old.get(m.id)||"");block.append(sel);
      const b=document.createElement("button");b.textContent=active===m.id?"اختيار واجب التسميع":"السماح بالتسميع";
      b.onclick=()=>selectTurn(m.id,sel.value);block.append(b);
    }
    $("students").append(block);
  }
}
function teacherState(s,g){
  const ids=new Set(s.students.filter(m=>m.online).map(m=>m.id));
  let mixChanged=false;
  for(const [k,p] of peers)if(!ids.has(k)||s.students.find(m=>m.id===k)?.link!==p.link){closePeer(k);mixChanged=true}
  if(!changingTurn&&active!==s.active){active=s.active;mixChanged=true}
  if(mixChanged)applyMix().catch(()=>detachMix());
  for(const m of s.students){
    if(!m.online)continue;
    let p=peers.get(m.id);
    if(!p){p=pcFor(m.id,m.link);offer(m.id,p,g)}
    if(m.answer&&!p.answerSet&&p.pc.signalingState==="have-local-offer"){
      p.answerSet=true;p.pc.setRemoteDescription({type:"answer",sdp:m.answer}).catch(()=>{closePeer(m.id);error("تعذر إكمال اتصال الطالب")});
    }
  }
  roster(s.students);
  const connected=[...peers.values()].filter(p=>p.pc.connectionState==="connected").length;
  status((s.mode==="individual"?"تسميع فردي":"حلقة جماعية")+"\nمتصل صوتيًا: "+connected+" / "+ids.size+" داخل الجلسة");
  showScope(s.scope);
}
function studentState(s,g){
  maySpeak=!!s.may_speak;if(!maySpeak&&mic)localMicOff();micUI();
  raised=!!s.raised;$("raise").textContent=raised?"إلغاء رفع اليد":"رفع اليد";
  if(s.offer){
    let p=peers.get("teacher");
    if(p&&p.link!==s.link){closePeer("teacher");p=null}
    if(!p){p=pcFor("teacher",s.link);answer(p,s.offer,g)}
  }
  const linked=peers.get("teacher")?.pc.connectionState==="connected";
  status(linked?(maySpeak?"دورك في التسميع":"متصل — استمع وانتظر دورك"):"جارٍ إنشاء الاتصال الصوتي المباشر…");
  showScope(s.scope);
}
async function poll(){
  if(!running)return;const g=generation;
  try{
    const s=await rpc("poll");
    if(!running||g!==generation)return;
    lastPoll=Date.now();
    if(s.state==="other_device"){shutdown(false,"الجلسة مفتوحة على جهاز آخر");return}
    if(s.state==="idle"){
      if(config.teacher||session){shutdown(false,"انتهت الجلسة أو انقطع الاتصال");return}
      status("لا توجد جلسة مفتوحة الآن — في انتظار المعلمة");
    }else{
      if(session&&session!==s.session){shutdown(false,"انتهت الجلسة السابقة؛ أعد الدخول");return}
      session=s.session;
      if(config.teacher)teacherState(s,g);else studentState(s,g);
    }
  }catch(e){if(running&&g===generation){shutdown(true,"تعذر متابعة الجلسة — تم إغلاق الميكروفون");error(e.message);return}}
  if(running&&g===generation)timer=setTimeout(poll,1400);
}
$("versesButton").onclick=async()=>{
  if(!shownScope)return;
  if(!$("verses").hidden){$("verses").hidden=true;return}
  try{const key=shownScope;const r=await rpc("scope",JSON.parse(key));if(key!==shownScope)return;
    $("verses").textContent=r.text;$("verses").hidden=false;
  }catch(e){error("تعذر عرض الآيات")}
};
document.addEventListener("visibilitychange",()=>{if(document.hidden&&running)shutdown(true,"أُغلق الاتصال عند مغادرة الشاشة")});
