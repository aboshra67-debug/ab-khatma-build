"""P148 additive UI and homework event reporting on P147-patched P146 source."""
from pathlib import Path
import shutil,sys,hashlib
root=Path(sys.argv[1])
base=root/"app/src/main"
screens=base/"java/com/ab/khatma/ui/screens"
overlay=Path(__file__).resolve().parent/"p148"
def patch(path,edits):
    s=path.read_text()
    for old,new in edits:
        assert s.count(old)==1,(str(path),old,s.count(old))
        s=s.replace(old,new,1)
    path.write_text(s)
protected=[screens/"P146LiveScreen.kt",base/"assets/p146/live.js",base/"assets/p146/live.html"]
original={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
patch(root/"app/build.gradle.kts",[
    ("versionCode = 174","versionCode = 175"),
    ('versionName = "0.19.147-p147-unified-tasmee-safe"','versionName = "0.19.148-p148-teacher-reports-candidate"'),
])
shutil.copy2(overlay/"P148DashboardScreen.kt",screens/"P148DashboardScreen.kt")
patch(screens/"P61Tasmee.kt",[
    ('    onHome: () -> Unit = onClose,','    onHome: () -> Unit = onClose,\n    onPracticeReport: ((JSONObject)->Unit)? = null,'),
    ('                                    P61TasmeeLog.add(context, label, percent)\n                                    onClose()',
     '                                    P61TasmeeLog.add(context, label, percent)\n                                    if(onPracticeReport!=null && exactVerses!=null && r.words.isNotEmpty())onPracticeReport(p148TasmeeReport(verses,r,extraOk))\n                                    onClose()'),
    ('Text("حفظ النتيجة والخروج", fontWeight = FontWeight.Bold)',
     'Text(if(onPracticeReport!=null)"حفظ وإرسال التقرير للمعلم" else "حفظ النتيجة والخروج", fontWeight = FontWeight.Bold)'),
])
patch(screens/"P62Hifz.kt",[
    ('    assignmentScope: P145Scope? = null,','    assignmentScope: P145Scope? = null,\n    onPracticeReport: ((org.json.JSONObject)->Unit)? = null,'),
    ('        checkpoint();stopOwn();inSession=false;finished=false;full=false;inlineQuery="";selected=null;message=null',
     '        if(assignmentScope!=null && !finished && (confirmed.isNotEmpty()||review.isNotEmpty()))onPracticeReport?.invoke(p148HifzReport(verses,confirmed,review))\n        checkpoint();stopOwn();inSession=false;finished=false;full=false;inlineQuery="";selected=null;message=null'),
    ('        stopOwn();finished=true;if(assignmentScope==null)P140HifzProgress.clearSession(context);resumeSession=null',
     '        if(!finished && assignmentScope!=null)onPracticeReport?.invoke(p148HifzReport(verses,confirmed,review))\n        stopOwn();finished=true;if(assignmentScope==null)P140HifzProgress.clearSession(context);resumeSession=null'),
    ('exactVerses=range,onClose={tasmee=null},allowRecording=assignmentScope==null)',
     'exactVerses=range,onClose={tasmee=null},allowRecording=assignmentScope==null,onPracticeReport=onPracticeReport)'),
])
patch(screens/"P145CircleScreen.kt",[
    ('    var practiceMode by remember{mutableStateOf("")}',
     '''    var practiceMode by remember{mutableStateOf("")}
    var practiceWork by remember{mutableStateOf("")}
    var practiceCircle by remember{mutableStateOf("")}
    var dashboardOpened by remember{mutableStateOf(false)}
    var pendingReports by remember{mutableStateOf(emptyList<P148Pending>())}
    var reportError by remember{mutableStateOf("")}
    var reportRetry by remember{mutableIntStateOf(0)}
    fun queueReport(body:JSONObject){
        if(practiceCircle.isNotBlank() && practiceWork.isNotBlank()){
            if(pendingReports.size>=100){reportError="تقارير كثيرة لم تُرسل. اتصل بالإنترنت وأعد المحاولة.";return}
            pendingReports=pendingReports+P148Pending(practiceCircle,practiceWork,body)
            reportError=""
        }
    }'''),
    ('    LaunchedEffect(session?.userId){if(session!=null)act{list()}}',
     '''    LaunchedEffect(session?.userId){if(session!=null)act{list()}}
    val nextReport=pendingReports.firstOrNull()
    LaunchedEffect(nextReport?.body?.optString("event_id"),reportRetry){
        if(nextReport!=null){
            try{
                api("/"+nextReport.circle+"/work/"+nextReport.work+"/practice","POST",nextReport.body)
                pendingReports=pendingReports.filterNot{it.body.optString("event_id")==nextReport.body.optString("event_id")}
                reportError=""
            }catch(e:CancellationException){throw e}
            catch(e:Exception){reportError="تقرير لم يصل للمعلم. أعد الإرسال عند توفر الاتصال."}
        }
    }
    val dashboardDetail=detail
    if(dashboardOpened && dashboardDetail!=null){
        P148DashboardScreen(repo,dashboardDetail,request={p,m,b->api(p,m,b)},onBack={dashboardOpened=false},onHome={dashboardOpened=false;onHome()})
        return
    }'''),
    ('P62HifzScreen(repo,onClose={practice=null},onTasmee={_,_,_->practiceMode="tasmee"},assignmentScope=p)',
     'P62HifzScreen(repo,onClose={practice=null},onTasmee={_,_,_->practiceMode="tasmee"},assignmentScope=p,onPracticeReport={queueReport(it)})'),
    ('P61TasmeeScreen(repo,exactVerses=exact,onClose={practice=null},allowRecording=false)',
     'P61TasmeeScreen(repo,exactVerses=exact,onClose={practice=null},allowRecording=false,onPracticeReport={queueReport(it)})'),
    ('            if(message.isNotBlank())Text(message,color=MaterialTheme.colorScheme.error)',
     '''            if(message.isNotBlank())Text(message,color=MaterialTheme.colorScheme.error)
            if(pendingReports.isNotEmpty()){
                Text("تقارير بانتظار الإرسال: "+pendingReports.size,color=P61Green)
                if(reportError.isNotBlank()){
                    Text(reportError,color=MaterialTheme.colorScheme.error)
                    OutlinedButton(onClick={reportRetry++},modifier=Modifier.fillMaxWidth()){Text("إعادة إرسال التقارير")}
                }
                Text("ابق داخل الحلقة حتى يكتمل الإرسال؛ التقارير المعلقة لا تُحفظ بعد إغلاق التطبيق.",fontSize=12.sp)
            }'''),
    ('                Text(d.optString("title"),fontSize=23.sp,fontWeight=FontWeight.Bold)',
     '''                Text(d.optString("title"),fontSize=23.sp,fontWeight=FontWeight.Bold)
                Button(onClick={dashboardOpened=true},enabled=!busy,modifier=Modifier.fillMaxWidth(),colors=ButtonDefaults.buttonColors(containerColor=P61Green)){
                    Text(if(teacher)"لوحة المعلم • التقارير والمواعيد" else "تقاريري • المواعيد والإعلانات")
                }'''),
    ('Button(onClick={practice=range;practiceMode="hifz"}',
     'Button(onClick={practiceWork=w.getString("id");practiceCircle=cid;practice=range;practiceMode="hifz"}'),
    ('OutlinedButton(onClick={practice=range;practiceMode="tasmee"}',
     'OutlinedButton(onClick={practiceWork=w.getString("id");practiceCircle=cid;practice=range;practiceMode="tasmee"}'),
])
for p,want in original.items():assert hashlib.sha256(p.read_bytes()).hexdigest()==want,p
print("P148: reporting hooks and dashboard added; P146 audio code untouched.")
