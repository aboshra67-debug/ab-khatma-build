"""P151: dedicated homework editor and exact range compatibility. No change to audio,
Quran assets, offline report queue, or existing circle/chat/authentication logic."""
from pathlib import Path
import sys,shutil,hashlib
root=Path(sys.argv[1])
base=root/"app/src/main"
screens=base/"java/com/ab/khatma/ui/screens"
overlay=Path(__file__).resolve().parent/"p151"
def patch(path,edits):
    s=path.read_text()
    for old,new in edits:
        assert s.count(old)==1,(str(path),old[:160],s.count(old))
        s=s.replace(old,new,1)
    path.write_text(s)
changed={screens/"P145CircleScreen.kt",screens/"P62Hifz.kt"}
protected={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in base.rglob("*") if p.is_file() and p not in changed}
patch(root/"app/build.gradle.kts",[
    ("versionCode = 177","versionCode = 178"),
    ('versionName = "0.19.150-p150-single-tasmee-entry-safe"','versionName = "0.19.151-p151-homework-editor-safe"'),
])
shutil.copy2(overlay/"P151AssignmentScreen.kt",screens/"P151AssignmentScreen.kt")
path=screens/"P145CircleScreen.kt"
patch(path,[
    ('        "page"->"صفحة "+value','        "page"->"صفحة "+value\n        "pages"->"الصفحات "+first+"–"+last'),
    ('        "page"->if(value in 1..604)repo.loadPage(value) else emptyList()','        "page"->if(value in 1..604)repo.loadPage(value) else emptyList()\n        "pages"->if(value==first && first in 1..604 && last in first..604 && last-first<20)(first..last).flatMap{repo.loadPage(it)} else emptyList()'),
    ('        return items.isNotEmpty() && (kind!="ayahs" || items.size==last-first+1)','        return items.isNotEmpty() && (kind!="ayahs" || items.size==last-first+1) && (kind!="pages" || items.size<=286)'),
    ('''    var kind by remember{mutableStateOf("hifz")}
    var selectedScope by remember{mutableStateOf("ayahs")}
    var number by remember{mutableIntStateOf(1)}
    var first by remember{mutableIntStateOf(1)}
    var last by remember{mutableIntStateOf(1)}
    var target by remember{mutableStateOf<String?>(null)}
    var deadline by remember{mutableStateOf("")}''','''    var target by remember{mutableStateOf<String?>(null)}'''),
    ('    val chatDetail=detail','''    val assignmentDetail=detail
    if(mode=="assign" && assignmentDetail?.optBoolean("teacher")==true){
        P151AssignmentScreen(repo,assignmentDetail,target,request={p,m,b->api(p,m,b)},
            onBack={mode="";act{refresh(assignmentDetail.getString("id"))}},
            onHome={mode="";onHome()},
            onSent={n->mode="";act{refresh(assignmentDetail.getString("id"));message="تم إرسال الواجب إلى "+n+" طالب."}})
        return
    }
    val chatDetail=detail'''),
    ('                    Text("الطلاب وطلبات الانضمام",fontWeight=FontWeight.Bold)','''                    Button(onClick={target=null;mode="assign"},enabled=!busy,modifier=Modifier.fillMaxWidth(),colors=ButtonDefaults.buttonColors(containerColor=P61Green)){Text("إنشاء واجب")}
                    Text("الطلاب وطلبات الانضمام",fontWeight=FontWeight.Bold)'''),
    ('Text("إرسال واجب لهذا الطالب")','Text("واجب فردي لهذا الطالب")'),
    ('if(!item.isNull("due"))Text("التسليم: "+item.optString("due").take(10))','if(!item.isNull("due"))Text("التسليم: "+runCatching{java.time.OffsetDateTime.parse(item.optString("due")).atZoneSameInstant(java.time.ZoneId.of("Africa/Cairo")).toLocalDate().toString()}.getOrDefault(item.optString("due").take(10)))'),
    ('Button(onClick={practiceWork=w.getString("id");practiceCircle=cid;practice=range;practiceMode="hifz"},enabled=!busy,modifier=Modifier.fillMaxWidth()){Text("ابدأ الحفظ والمراجعة")}','Button(onClick={practiceWork=w.getString("id");practiceCircle=cid;practice=range;practiceMode=if(item.optString("kind")=="tasmee")"tasmee" else "hifz"},enabled=!busy&&range.kind in setOf("ayahs","hizb","page","pages"),modifier=Modifier.fillMaxWidth()){Text(when(item.optString("kind")){"review"->"ابدأ مراجعة الواجب";"tasmee"->"ابدأ تسميع الواجب";else->"ابدأ حفظ الواجب"})}'),
    ('OutlinedButton(onClick={practiceWork=w.getString("id");practiceCircle=cid;practice=range;practiceMode="tasmee"},enabled=!busy,modifier=Modifier.fillMaxWidth()){Text("تدرّب على التسميع")}','if(item.optString("kind")=="tasmee"){OutlinedButton(onClick={practiceWork=w.getString("id");practiceCircle=cid;practice=range;practiceMode="hifz"},enabled=!busy,modifier=Modifier.fillMaxWidth()){Text("راجع مقرر التسميع في الحفظ")}}else{OutlinedButton(onClick={practiceWork=w.getString("id");practiceCircle=cid;practice=range;practiceMode="tasmee"},enabled=!busy,modifier=Modifier.fillMaxWidth()){Text("تدرّب على تسميع الواجب")}}'),
])
# Remove ONLY the former inline form, now replaced by the dedicated screen.
s=path.read_text()
a=s.index('                    Button(onClick={target=null;mode="assign"},enabled=!busy,modifier=Modifier.fillMaxWidth()){Text("واجب لجميع الطلاب")}')
b=s.index('                }\n                Text("الواجبات"',a)
assert 'if(mode=="assign")' in s[a:b] and 'موعد التسليم (اختياري) YYYY-MM-DD' in s[a:b]
path.write_text(s[:a]+s[b:])
patch(screens/"P62Hifz.kt",[
    ('when(assignmentScope?.kind){"hizb"->1;"page"->2;else->0}','when(assignmentScope?.kind){"hizb"->1;"page","pages"->2;else->0}'),
    ('assignmentScope?.takeIf{it.kind=="page"}?.value ?: 1','assignmentScope?.takeIf{it.kind=="page"||it.kind=="pages"}?.value ?: 1'),
])
assert all(hashlib.sha256(p.read_bytes()).hexdigest()==digest for p,digest in protected.items())
assert "P151AssignmentScreen(" in path.read_text()
assert len(list((base/"assets/quran_pages").glob("*.webp")))==604
assert len(list((base/"assets/quran_pages_colored").glob("*.webp")))==604
print(f"P151 verified: dedicated assignment form, exact page ranges, {len(protected)} existing files unchanged.")
