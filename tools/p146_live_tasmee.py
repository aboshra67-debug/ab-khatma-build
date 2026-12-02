"""Safe P146 patch applied only to P145 VC172. Existing reader and homework behavior preserved."""
from pathlib import Path
import sys, shutil
root=Path(sys.argv[1])
overlay=Path(__file__).resolve().parent/"p146"
base=root/"app/src/main"
screens=base/"java/com/ab/khatma/ui/screens"
def patch(path,edits):
    s=path.read_text()
    for old,new in edits:
        assert s.count(old)==1,(str(path),old,s.count(old))
        s=s.replace(old,new,1)
    path.write_text(s)
patch(root/"app/build.gradle.kts",[
    ("versionCode = 172","versionCode = 173"),
    ('versionName = "0.19.145-p145-hifz-circles-candidate"','versionName = "0.19.146-p146-live-tasmee-p2p-candidate"'),
])
patch(base/"AndroidManifest.xml",[
    ('    <uses-permission android:name="android.permission.RECORD_AUDIO" />',
     '    <uses-permission android:name="android.permission.RECORD_AUDIO" />\n    <uses-permission android:name="android.permission.MODIFY_AUDIO_SETTINGS" />'),
])
patch(screens/"P145CircleScreen.kt",[
    ('    var practiceMode by remember{mutableStateOf("")}',
     '    var practiceMode by remember{mutableStateOf("")}\n    var liveOpened by remember{mutableStateOf(false)}\n    var liveWork by remember{mutableStateOf<JSONObject?>(null)}'),
    ('    val p=practice\n','''    val liveDetail=detail
    if(liveOpened && liveDetail!=null && session!=null){
        P146LiveScreen(repo,session.token,liveDetail,liveWork,onBack={
            liveOpened=false;liveWork=null
            act{refresh(liveDetail.getString("id"))}
        })
        return
    }
    val p=practice
'''),
    ('                Text(d.optString("title"),fontSize=23.sp,fontWeight=FontWeight.Bold)',
     '''                Text(d.optString("title"),fontSize=23.sp,fontWeight=FontWeight.Bold)
                Button(onClick={liveWork=null;liveOpened=true},enabled=!busy,modifier=Modifier.fillMaxWidth()){
                    Text(if(teacher)"إدارة التسميع المباشر" else "دخول التسميع المباشر")
                }'''),
    ('                                if(teacher && w.optString("state") in listOf("submitted","evaluated","repeat")){',
     '''                                OutlinedButton(onClick={liveWork=item;liveOpened=true},enabled=!busy,modifier=Modifier.fillMaxWidth()){
                                    Text(if(teacher)"تسميع هذا الواجب مباشرة" else "التسميع المباشر مع المعلمة")
                                }
                                if(teacher && w.optString("state") in listOf("submitted","evaluated","repeat")){'''),
    ('                Text("التسميع الصوتي المباشر غير مفعّل في هذه المرحلة.",fontSize=13.sp)',
     '                Text("التسميع المباشر صوت فقط، دون تسجيل. قد لا تعمل بعض الشبكات مع الاتصال المباشر.",fontSize=13.sp)'),
])
assert not (screens/"P146LiveScreen.kt").exists()
shutil.copy2(overlay/"P146LiveScreen.kt",screens/"P146LiveScreen.kt")
assets=base/"assets/p146"
assert not assets.exists()
assets.mkdir()
for f in ("live.html","live.js"):shutil.copy2(overlay/f,assets/f)
assert len(list((base/"assets/quran_pages").glob("*.webp")))==604
assert len(list((base/"assets/quran_pages_colored").glob("*.webp")))==604
print("P146 patched: local voice-only screen and signaling bridge; Quran assets preserved.")
