"""P145 additive patch applied only to exact P144 / VC171 source.
Run from checked-out build repo: python tools/p145_hifz_circles.py <source-root>.
"""
from pathlib import Path
import sys
import shutil
root=Path(sys.argv[1])
base=root/"app/src/main/java/com/ab/khatma"
screens=base/"ui/screens"
overlay=Path(__file__).resolve().parent/"p145"
def change(path, edits):
    s=path.read_text()
    for old,new in edits:
        assert s.count(old)==1, (str(path),repr(old),s.count(old))
        s=s.replace(old,new,1)
    path.write_text(s)
gradle=root/"app/build.gradle.kts"
change(gradle,[
('versionCode = 171','versionCode = 172'),
('versionName = "0.19.144-p144-simple-hifz-scope-safe"','versionName = "0.19.145-p145-hifz-circles-candidate"'),
('buildConfigField("String", "KHATMA_GOOGLE_WEB_CLIENT_ID", firebaseBuildValue(googleWebClientId))',
 'buildConfigField("String", "KHATMA_GOOGLE_WEB_CLIENT_ID", firebaseBuildValue(googleWebClientId))\n        buildConfigField("String", "HIFZ_INVITE_DOWNLOAD_URL", firebaseBuildValue((project.findProperty("KHATMA_PUBLIC_DOWNLOAD_URL") ?: "https://play.google.com/store/apps/details?id=com.ab.khatma.preview").toString()))')
])
assert not (screens/"P145CircleScreen.kt").exists()
shutil.copy2(overlay/"P145CircleScreen.kt",screens/"P145CircleScreen.kt")
change(base/"secure/SecureV2Api.kt",[
('    // P109: one fully authenticated HTTPS API family,',
'''    // P145 uses the existing verified session lifecycle and TLS path.
    fun hifzCircleRequest(token:String,path:String="",method:String="GET",data:JSONObject?=null):JSONObject {
        require(path.isEmpty() || Regex("^(/[a-zA-Z0-9-]+)*$").matches(path))
        require(method in setOf("GET","POST"))
        return JSONObject(request("/hifz-circles"+path,token,method,data,"v2"))
    }

    // P109: one fully authenticated HTTPS API family,''')
])
change(screens/"P108MushafUi.kt",[
('    onMeanings: () -> Unit, onQuiz: () -> Unit,','    onMeanings: () -> Unit, onQuiz: () -> Unit, onCircles: () -> Unit,'),
('''                    R.drawable.p128_quiz,onQuiz,Color(0xFFF3E8FA),Color(0xFFC7A5DD))
''','''                    R.drawable.p128_quiz,onQuiz,Color(0xFFF3E8FA),Color(0xFFC7A5DD))
                P114P108HubTile(Modifier.fillMaxWidth().height(cardHeight),"حلقات التحفيظ","المعلمة والطلاب والواجبات",
                    R.drawable.p128_learn,onCircles,Color(0xFFE5F4E9),Color(0xFF88B69A))
''')
])
change(screens/"QuranScreen.kt",[
('    var p107QuizVisible by remember { mutableStateOf(false) }','    var p107QuizVisible by remember { mutableStateOf(false) }\n    var p145Circles by remember { mutableStateOf(false) }'),
('    if (p107QuizVisible) androidx.compose.ui.window.Dialog(','''    if (p145Circles) androidx.compose.ui.window.Dialog(
        onDismissRequest = { },
        properties = androidx.compose.ui.window.DialogProperties(usePlatformDefaultWidth=false,dismissOnBackPress=false,dismissOnClickOutside=false),
    ) {
        Surface(Modifier.fillMaxSize(),color=P61Paper){
            P145CircleScreen(repo,onBack={p145Circles=false},onHome={p145Circles=false;onHome()})
        }
    }
    if (p107QuizVisible) androidx.compose.ui.window.Dialog('''),
('            onQuiz = { p107QuizVisible = true },','            onQuiz = { p107QuizVisible = true },\n            onCircles = { p145Circles = true },')
])
change(screens/"P62Hifz.kt",[
('    onTasmee: (surah: Int, from: Int, to: Int) -> Unit,','    onTasmee: (surah: Int, from: Int, to: Int) -> Unit,\n    assignmentScope: P145Scope? = null,'),
('    val resumed = remember(context) { P140HifzProgress.read(context) ?: P117MuallimProgress.read(context) }','    val resumed = remember(context) { if(assignmentScope==null) P140HifzProgress.read(context) ?: P117MuallimProgress.read(context) else null }'),
('    val resumedSurah = resumed?.first?.takeIf { it in 1..114 } ?: 1','    val resumedSurah = assignmentScope?.takeIf{it.kind=="ayahs"}?.value ?: resumed?.first?.takeIf { it in 1..114 } ?: 1'),
('    val resumedVerse = resumed?.second?.coerceIn(1,resumedCount) ?: 1','    val resumedVerse = assignmentScope?.takeIf{it.kind=="ayahs"}?.first ?: resumed?.second?.coerceIn(1,resumedCount) ?: 1'),
('    var to by remember { mutableIntStateOf((resumedVerse + 6).coerceAtMost(resumedCount)) }','    var to by remember { mutableIntStateOf(assignmentScope?.takeIf{it.kind=="ayahs"}?.last ?: (resumedVerse + 6).coerceAtMost(resumedCount)) }'),
('    var scopeKind by remember { mutableIntStateOf(0) }','    var scopeKind by remember { mutableIntStateOf(when(assignmentScope?.kind){"hizb"->1;"page"->2;else->0}) }'),
('    var hizbNumber by remember { mutableIntStateOf(1) }','    var hizbNumber by remember { mutableIntStateOf(assignmentScope?.takeIf{it.kind=="hizb"}?.value ?: 1) }'),
('    var pageNumber by remember { mutableIntStateOf(1) }','    var pageNumber by remember { mutableIntStateOf(assignmentScope?.takeIf{it.kind=="page"}?.value ?: 1) }'),
('    var resumeSession by remember { mutableStateOf(P140HifzProgress.readSession(context)) }','    var resumeSession by remember { mutableStateOf(if(assignmentScope==null)P140HifzProgress.readSession(context) else null) }'),
('    fun scopeVerses():List<QuranAyah> = when(scopeKind){','    fun scopeVerses():List<QuranAyah> = assignmentScope?.verses(context,repo) ?: when(scopeKind){'),
('    val scopeLabel=when(scopeKind){','    val scopeLabel=assignmentScope?.label(repo) ?: when(scopeKind){'),
('        if(inSession && !finished) {','        if(assignmentScope==null && inSession && !finished) {'),
('stopOwn();finished=true;P140HifzProgress.clearSession(context);resumeSession=null','stopOwn();finished=true;if(assignmentScope==null)P140HifzProgress.clearSession(context);resumeSession=null'),
('text={Text("هيتم حفظ مكانك وتقدر تكمل بعدين.")}','text={Text(if(assignmentScope==null)"هيتم حفظ مكانك وتقدر تكمل بعدين." else "الواجب سيظل محفوظًا في الحلقة.")}'),
('exactVerses=range,onClose={tasmee=null})','exactVerses=range,onClose={tasmee=null},allowRecording=assignmentScope==null)'),
('if (P52SurahAudio.reciter.id == "husary_muallim") P117MuallimProgress.save(context,s,a)','if (assignmentScope==null && P52SurahAudio.reciter.id == "husary_muallim") P117MuallimProgress.save(context,s,a)'),
('            P140HifzProgress.save(context,s,a)','            if(assignmentScope==null)P140HifzProgress.save(context,s,a)'),
('                P141SearchBar(inlineQuery,{inlineQuery=it},{message=it})','                if(assignmentScope==null)P141SearchBar(inlineQuery,{inlineQuery=it},{message=it})'),
('                        P143SetupCard("ماذا تريد أن تحفظ؟"){','                        if(assignmentScope!=null)P143SetupCard("مقرر المعلمة"){Text(assignmentScope.label(repo),fontSize=18.sp,color=P61Green)}\n                        else P143SetupCard("ماذا تريد أن تحفظ؟"){'),
('                        if(resumeSession!=null||P140HifzProgress.read(context)!=null||resumed!=null)','                        if(assignmentScope==null && (resumeSession!=null||P140HifzProgress.read(context)!=null||resumed!=null))')
])
change(screens/"P61Tasmee.kt",[
('    exactVerses: List<QuranAyah>? = null,\n    onClose: () -> Unit,','    exactVerses: List<QuranAyah>? = null,\n    onClose: () -> Unit,\n    allowRecording: Boolean = true,'),
('        if (keepAudio && !recorder.start())','        if (allowRecording && keepAudio && !recorder.start())'),
('''                        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                            Text("🎙 سجّل صوتي لأسمعه بعد المراجعة"''','''                        if(allowRecording)Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                            Text("🎙 سجّل صوتي لأسمعه بعد المراجعة"''')
])
assert len(list((root/"app/src/main/assets/quran_pages").glob("*.webp")))==604
assert len(list((root/"app/src/main/assets/quran_pages_colored").glob("*.webp")))==604
print("P145 candidate patch applied; original readers and scope assets retained.")
