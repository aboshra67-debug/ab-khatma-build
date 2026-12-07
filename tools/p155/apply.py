from pathlib import Path
import sys,shutil,hashlib
root=Path(sys.argv[1]); tools=Path(__file__).parent
def edit(path,pairs):
    p=root/path; s=p.read_text()
    for a,b in pairs:
        assert s.count(a)==1,(path,a,s.count(a))
        s=s.replace(a,b,1)
    p.write_text(s)
base=Path("app/src/main/assets/p146")
kt=Path("app/src/main/java/com/ab/khatma/ui/screens")
edit(Path("app/build.gradle.kts"),[("versionCode = 181","versionCode = 182"),('versionName = "0.19.154-p154-live-classroom-safe"','versionName = "0.19.155-p155-live-lesson-safe"')])
edit(base/"live.js",[
    ("const body={mode};","const body={mode,lesson:true};"),
    ("classroom_rev:window.P154Revision?.()??-1","classroom_rev:window.P154Revision?.()??-1,lesson:true"),
    ("session=s.session;","if(!s.classroom?.phase){shutdown(true,\"تحديث الحصة غير متاح على السيرفر؛ لا تبدأ التسميع قبل اكتمال التحديث.\");return}\n      session=s.session;"),
    ('"بدء حلقة جماعية"','"بدء حصة جماعية"') if False else ('$("group").onclick=()=>begin("group");','$("group").onclick=()=>begin("group");')
])
edit(base/"classroom.js",[
    ('const page=n=>','window.P155Call=call;\nconst page=n=>'),
    ('row.append(button("منح القلم",()=>call("grant",{seat:m.id})),','const grant=button("منح القلم",()=>call("grant",{seat:m.id}));grant.classList.add("grant155");row.append(grant,'),
    ('$("sessionReport").scrollIntoView({block:"start"})}', 'window.P155Report?.(r);$("sessionReport").scrollIntoView({block:"start"})}') if False else ('$("reportRows").append(el)}$("sessionReport").scrollIntoView({block:"start"})}', '$("reportRows").append(el)}window.P155Report?.(r);$("sessionReport").scrollIntoView({block:"start"})}')
])
edit(base/"live.html",[
    ("<script src=\"live.js\" defer></script><script src=\"classroom.js\" defer></script>",(tools/"lesson.css.html").read_text()+"\n<script src=\"live.js\" defer></script><script src=\"classroom.js\" defer></script><script src=\"lesson.js\" defer></script>"),
    ('<section id="classroom" class="card" hidden>',(tools/"stage.html").read_text()+'\n<section id="classroom" class="card" hidden>'),
    ('<audio id="remoteAudio" autoplay></audio>',(tools/"lesson.html").read_text()+'\n<audio id="remoteAudio" autoplay></audio>'),
    ("بدء حلقة جماعية","بدء حصة تحفيظ جماعية"),
    ("الفصل التفاعلي • صوت فقط","حصة التحفيظ • صوت فقط")
])
edit(kt/"P146LiveScreen.kt",[
    ('"$P146_ORIGIN/p146/classroom.js"->"p146/classroom.js"','"$P146_ORIGIN/p146/classroom.js"->"p146/classroom.js"\n                    "$P146_ORIGIN/p146/lesson.js"->"p146/lesson.js"'),
    ('if(action=="scope"){','if(action=="scope"){\n                                    require(circle.optBoolean("teacher"))')
])
edit(kt/"P145CircleScreen.kt",[
    ('val unifiedList=onSelf!=null && d==null','val unifiedList=onSelf!=null && d==null\n    val circleScroll=rememberScrollState()\n    LaunchedEffect(cid,section){circleScroll.scrollTo(0)}'),
    ('verticalScroll(rememberScrollState()).padding(12.dp)','verticalScroll(circleScroll).padding(12.dp)'),
    ('Text("كود الدعوة: "+d.optString("code"),color=Color.White,fontSize=20.sp)','Text("كود الدعوة",color=Color.White,fontSize=14.sp)\n                                Text(d.optString("code"),color=Color.White,fontSize=24.sp,fontWeight=FontWeight.Bold)')
])
shutil.copyfile(tools/"lesson.js",root/base/"lesson.js")
(root/"VERSION.txt").write_text("AB Khatma P155 / VC182 — staged live lesson candidate; build and server validation required.\n")
(root/"P155_CANDIDATE_NOTES.txt").write_text("Seven stages; private recitation corrections; shared Quran only in explanation/practice; existing exam generator and assignment API; audio-only transport unchanged. Server protocol required. No Quran assets modified. Physical device verification required.\n")
