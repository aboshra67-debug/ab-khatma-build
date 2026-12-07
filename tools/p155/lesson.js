"use strict";
(()=>{
const phases=[["attendance","الحضور"],["recite","التسميع"],["explain","الشرح"],["practice","التدريب"],["questions","اختبر حفظك"],["homework","الواجب"],["report","التقرير"]];
const stage=$("lessonStage"),quizPanel=$("lessonQuiz"),correctionPanel=$("lessonCorrection"),homeworkPanel=$("lessonHomework");
let state=null,quizKey="",quizIndex=0,quizIdentity="",correctionKey="",assignmentEvent=null,assignmentPayload="",lastPhase="";
function el(tag,text,cls){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n}
function btn(text,fn,cls="alt"){const b=el("button",text,cls);b.onclick=fn;return b}
function setOptions(id,items,empty){const s=$(id);s.replaceChildren();if(empty!==undefined)option(s,"",empty);for(const [v,n] of items)option(s,v,n)}
function choosePhase(n){if(n>=0&&n<phases.length)window.P155Call("phase",{phase:phases[n][0]})}
function configure(){
 const surahs=Object.entries(config.surahs),members=config.members.map(x=>[x.id,x.name]);
 setOptions("correctionSurah",surahs);
 setOptions("quizSurah",surahs);setOptions("homeSurah",surahs);
 setOptions("quizTarget",members,"كل الطلاب المتصلين");
 setOptions("homeTarget",members,"كل طلاب الحلقة");
 for(const prefix of ["quiz","home"]){
  $(prefix+"Scope").onchange=()=>scopeUI(prefix);
  scopeUI(prefix)
 }
}
function scopeUI(p){
 const scope=$(p+"Scope").value;
 $(p+"Surah").hidden=!["ayahs","surah"].includes(scope);
 $(p+"Value").hidden=["ayahs","surah"].includes(scope);
 $(p+"Range").hidden=scope!=="ayahs";
 $(p+"Value").max=scope==="hizb"?60:scope==="juz"?30:604;
 $(p+"Value").placeholder=scope==="hizb"?"رقم الحزب":scope==="juz"?"رقم الجزء":"رقم الصفحة";
}
function scopeData(p){
 const s=$(p+"Scope").value;
 const v=Number(["ayahs","surah"].includes(s)?$(p+"Surah").value:$(p+"Value").value);
 const first=s==="ayahs"?Number($(p+"First").value):1,last=s==="ayahs"?Number($(p+"Last").value):1;
 const max=s==="hizb"?60:s==="juz"?30:s==="page"?604:114;
 if(!Number.isInteger(v)||v<1||v>max||first<1||last<first||last>286){error("حدد نطاقًا صحيحًا");return null}
 return {scope_type:s,value:v,first,last}
}
function uuid(){
 if(crypto.randomUUID)return crypto.randomUUID();
 const a=crypto.getRandomValues(new Uint8Array(16));a[6]=a[6]&15|64;a[8]=a[8]&63|128;
 const h=Array.from(a,x=>x.toString(16).padStart(2,"0")).join("");
 return h.slice(0,8)+"-"+h.slice(8,12)+"-"+h.slice(12,16)+"-"+h.slice(16,20)+"-"+h.slice(20)
}
$("stagePrev").onclick=()=>choosePhase(phases.findIndex(p=>p[0]===state?.phase)-1);
$("stageNext").onclick=()=>choosePhase(phases.findIndex(p=>p[0]===state?.phase)+1);
$("correctionLoad").onclick=async()=>{
 const surah=Number($("correctionSurah").value),ayah=Number($("correctionAyah").value);
 if(!Number.isInteger(ayah)||ayah<1||ayah>286){error("حدد رقم الآية");return}
 const target=state?.active;
 if(!target){error("اختر الطالب الذي يسمّع أولًا");return}
 try{
  const r=await rpc("scope",{scope:"ayahs",value:surah,first:ayah,last:ayah});
  if(state?.phase!=="recite"||state.active!==target)return;
  const words=r.text.replace(/\s*﴿[^﴾]*﴾\s*$/u,"").trim().split(/\s+/u);
  const box=$("correctionWords");box.replaceChildren();
  words.forEach((w,i)=>box.append(btn(w,async()=>{if(state?.phase!=="recite"||state.active!==target){error("تغيّر دور الطالب؛ أعد اختيار الآية");return}
   if(await window.P155Call("correction",{surah,ayah,word:i+1,note:$("correctionNote").value,seat:target})){error("");$("correctionNote").value=""}
  })));
 }catch(e){error(e.message)}
};
$("quizStart").onclick=async()=>{
 const s=scopeData("quiz");if(!s)return;
 const minutes=Number($("quizMinutes").value);
 if(!Number.isInteger(minutes)||minutes<0||minutes>60){error("الوقت من 0 إلى 60 دقيقة");return}
 await window.P155Call("quiz_start",{...s,quiz_id:uuid(),quiz_mode:$("quizMode").value,count:Number($("quizCount").value),level:$("quizLevel").value,seat:$("quizTarget").value||null,seconds:minutes*60});
};
$("homeSend").onclick=async()=>{
 const s=scopeData("home");if(!s)return;
 const a={scope:s.scope_type,value:s.value,first:s.first,last:s.last,kind:$("homeKind").value,seat_id:$("homeTarget").value||null};
 if($("homeDue").value){const due=new Date($("homeDue").value);if(!Number.isFinite(due.getTime())||due<=new Date()){error("اختر موعدًا مستقبليًا");return}a.due=due.toISOString()}
 const key=JSON.stringify(a);
 if(assignmentPayload!==key||!assignmentEvent){assignmentPayload=key;assignmentEvent=uuid()}
 if(await window.P155Call("assignment",{assignment:{...a,event_id:assignmentEvent}})){$("homeSent").textContent="تم إرسال الواجب — يظهر في واجبات الطلاب";assignmentEvent=null;assignmentPayload=""}
};
function showQuiz(q){
 $("quizSetup").hidden=!config.teacher||!!q&&!q.closed;
 const host=$("quizContent");
 if(!q){host.replaceChildren();quizKey="";return}
 if(quizIdentity!==q.id){quizIdentity=q.id;quizIndex=0;quizKey=""}
 if(q.mode==="quick")quizIndex=q.shown;
 const key=JSON.stringify([q,quizIndex]);if(key===quizKey)return;quizKey=key;host.replaceChildren();
 const teacher=config.teacher,index=Math.min(quizIndex,q.questions.length-1),question=q.questions[index];if(!question)return;
 host.append(el("h3","السؤال "+(index+1)+" من "+q.total),el("p",question.prompt,"quranQuestion"));
 if(q.deadline)host.append(el("small","نهاية الوقت: "+new Date(q.deadline).toLocaleTimeString("ar")));
 for(const [i,t] of question.options.entries()){
  const b=btn(t,()=>window.P155Call("quiz_answer",{quiz_id:q.id,question_index:index,answer:i}));
  b.className="quiz-option"+(q.answers?.[String(index)]===i?" selected":"")+(question.correct===i&&(q.closed||q.revealed)?" correct":"");
  b.disabled=teacher||q.closed||q.submitted||(q.mode==="quick"&&q.revealed);
  host.append(b)
 }
 if(q.mode==="exam"&&(q.closed||!teacher)){
  const nav=el("div",undefined,"tools");let b=btn("السابق",()=>{quizIndex--;quizKey="";showQuiz(q)});b.disabled=index<=0;nav.append(b);
  b=btn("التالي",()=>{quizIndex++;quizKey="";showQuiz(q)});b.disabled=index>=q.total-1;nav.append(b);host.append(nav)
 }
 if(teacher){
  const nav=el("div",undefined,"tools");
  if(q.mode==="quick"&&!q.closed){
   if(!q.revealed)nav.append(btn("إظهار الإجابة",()=>window.P155Call("quiz_reveal",{quiz_id:q.id})));
   else if(q.shown+1<q.total)nav.append(btn("السؤال التالي",()=>window.P155Call("quiz_next",{quiz_id:q.id})))
  }
  if(!q.closed)nav.append(btn("إنهاء الاختبار وعرض النتائج",()=>window.P155Call("quiz_close",{quiz_id:q.id}),"stop"));
  host.append(nav);
  for(const r of q.results||[]){
   const n=config.members.find(m=>m.id===r.seat)?.name||"طالب";
   host.append(el("div",n+" • أجاب "+r.answered+" / "+r.total+(q.closed?" • الدرجة "+r.score+" / "+r.total:""),"report-row"))
  }
 }else if(q.mode==="exam"&&!q.closed&&!q.submitted)host.append(btn("تسليم الاختبار",()=>window.P155Call("quiz_submit",{quiz_id:q.id})));
 else if(q.submitted&&!q.closed)host.append(el("small","تم التسليم — الدرجة: "+(q.score??"—")+"، انتظر إغلاق المعلمة للاختبار"));
 if(!teacher&&q.closed)host.append(el("strong","النتيجة: "+(q.score??"—")+" / "+q.total));
}
function renderCorrections(s){
 const target=config.teacher?s.active:null;
 const data=config.teacher?(s.corrections?.[target]||[]):(s.corrections||[]);
 const key=JSON.stringify([target,data]);if(key===correctionKey)return;correctionKey=key;
 const list=$("correctionHistory");list.replaceChildren();
 for(const x of data){const row=el("div",undefined,"report-row");row.append(el("strong",x.text),el("small",(config.surahs[String(x.surah)]||"")+" • الآية "+x.ayah+(x.note?" • "+x.note:"")));list.append(row)}
}
const oldState=window.P154State,oldReset=window.P154Reset,oldReport=window.P155OldReport;
window.P154State=s=>{
 const c=s.classroom;
 if(!c?.phase)return;
 if(!state)configure();
 const changed=lastPhase!==c.phase,changedTarget=state?.active!==c.active;
 state=c;lastPhase=c.phase;
 oldState(s);
 stage.hidden=false;$("stageNav").hidden=!config.teacher;
 const index=phases.findIndex(p=>p[0]===c.phase);
 $("stageLabel").textContent="المرحلة "+(index+1)+" من "+phases.length+" • "+phases[index][1];
 $("stagePrev").disabled=index<=0;$("stageNext").disabled=index>=phases.length-1||c.phase==="questions"&&c.quiz&&!c.quiz.closed;
 const tabs=$("stageTabs");if(changed||!tabs.childElementCount){tabs.replaceChildren();phases.forEach((p,i)=>{const b=btn(p[1],()=>choosePhase(i),i===index?"selected":"alt");b.disabled=!config.teacher;tabs.append(b)})}
 const shared=["explain","practice"].includes(c.phase),recite=c.phase==="recite",pageAllowed=shared||recite&&config.teacher;
 $("teacherTools").hidden=!config.teacher||!pageAllowed;
 $("sharedPage").hidden=!pageAllowed||!c.page;
 $("scope").hidden=!config.teacher||!recite||!s.scope;
 $("studentCard").hidden=!config.teacher||!["attendance","recite","explain","practice","questions"].includes(c.phase);
 $("queueText").hidden=!recite;$("raise").hidden=config.teacher||!["recite","questions","practice"].includes(c.phase);
 $("nextTurn").hidden=!recite;$("revoke").hidden=!shared;
 document.querySelectorAll(".grant155").forEach(n=>n.hidden=!shared);
 $("penStatus").textContent=recite?"المصحف خاص بالمعلمة؛ أرسل الكلمة الصحيحة من أداة التصحيح":$("penStatus").textContent;
 correctionPanel.hidden=!recite;$("correctionSetup").hidden=!config.teacher;
 if(changed||changedTarget)$("correctionWords").replaceChildren();
 if(recite){$("correctionTarget").textContent=config.teacher?("الطالب: "+(config.members.find(m=>m.id===c.active)?.name||"اختر طالبًا")):"تصحيحاتك الخاصة";renderCorrections(c)}
 quizPanel.hidden=c.phase!=="questions";if(!quizPanel.hidden)showQuiz(c.quiz);
 homeworkPanel.hidden=c.phase!=="homework";$("homeSetup").hidden=!config.teacher;
 if(c.phase==="homework"&&config.teacher)$("homeCount").textContent="الواجبات المرسلة في الحصة: "+(c.assignments?.length||0);
 $("lessonReport").hidden=c.phase!=="report";$("lessonReportButton").hidden=!config.teacher;
 $("reportSummary").textContent=config.teacher?"راجع التقرير ثم اضغط إنهاء الحصة لحفظه.":"الحصة في مرحلة الختام";
};
$("lessonReportButton").onclick=()=>$("reportButton").click();
window.P155Report=r=>{
 const l=r.lesson;if(!l)return;const host=$("reportRows");host.append(el("h3","تصحيحات الحصة والاختبارات"));
 const names=Object.fromEntries((r.attendance||[]).map(a=>[a.id,a.name]));
 for(const [id,records] of Object.entries(l.corrections||{}))for(const x of records)host.append(el("div",(names[id]||"طالب")+" • "+x.text+" • الآية "+x.ayah+" "+(x.note||""),"report-row"));
 for(const q of l.quizzes||[])for(const x of q.results||[])host.append(el("div",(names[x.seat]||"طالب")+" • "+x.score+" / "+x.total,"report-row"));
 host.append(el("p","الواجبات المرسلة: "+(l.assignments?.length||0)));
};
window.P154Reset=()=>{oldReset();state=null;lastPhase="";quizKey="";quizIdentity="";correctionKey="";assignmentEvent=null;assignmentPayload="";stage.hidden=true;quizPanel.hidden=true;correctionPanel.hidden=true;homeworkPanel.hidden=true;$("lessonReport").hidden=true;$("homeSent").textContent=""};
})();
