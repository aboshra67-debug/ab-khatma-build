"""P149 additive patch applied to verified P148/VC175 safe source."""
from pathlib import Path
import sys,shutil,hashlib
root=Path(sys.argv[1])
base=root/"app/src/main/java/com/ab/khatma"
screens=base/"ui/screens";secure=base/"secure"
overlay=Path(__file__).resolve().parent/"p149"
def patch(path,edits):
    s=path.read_text()
    for old,new in edits:
        assert s.count(old)==1,(str(path),old,s.count(old))
        s=s.replace(old,new,1)
    path.write_text(s)
protected=[screens/"P146LiveScreen.kt",screens/"P61Tasmee.kt",screens/"P62Hifz.kt",screens/"P147TasmeeScreen.kt",secure/"SecureV2Api.kt"]
original={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
patch(root/"app/build.gradle.kts",[
    ("versionCode = 175","versionCode = 176"),
    ('versionName = "0.19.148-p148-teacher-reports-candidate"','versionName = "0.19.149-p149-circle-chat-sync-safe"'),
])
shutil.copy2(overlay/"P149CircleSync.kt",secure/"P149CircleSync.kt")
shutil.copy2(overlay/"P149ChatScreen.kt",screens/"P149ChatScreen.kt")
patch(screens/"P145CircleScreen.kt",[
    ('import com.ab.khatma.secure.SecureV2Api','import com.ab.khatma.secure.SecureV2Api\nimport com.ab.khatma.secure.P149Outbox\nimport com.ab.khatma.secure.P149SyncWorker\nimport com.ab.khatma.secure.P149InboxWorker'),
    ('''    var pendingReports by remember{mutableStateOf(emptyList<P148Pending>())}
    var reportError by remember{mutableStateOf("")}
    var reportRetry by remember{mutableIntStateOf(0)}
    fun queueReport(body:JSONObject){
        if(practiceCircle.isNotBlank() && practiceWork.isNotBlank()){
            if(pendingReports.size>=100){reportError="تقارير كثيرة لم تُرسل. اتصل بالإنترنت وأعد المحاولة.";return}
            pendingReports=pendingReports+P148Pending(practiceCircle,practiceWork,body)
            reportError=""
        }
    }''',
    '''    var chatOpened by remember{mutableStateOf(false)}
    val queueChange by P149Outbox.changes.collectAsState()
    val queueRead=remember(session?.userId,queueChange){runCatching{session?.let{P149Outbox.snapshot(c,it.userId)}?:emptyList()}}
    val pendingReports=queueRead.getOrDefault(emptyList())
    var reportError by remember{mutableStateOf("")}
    fun queueReport(body:JSONObject){
        val active=session?:return
        if(practiceCircle.isNotBlank() && practiceWork.isNotBlank()){
            try{
                check(SecureSessionStore(c).load()?.localId==active.localId)
                P149Outbox.add(c,active.userId,practiceCircle,practiceWork,body)
                reportError=""
                P149SyncWorker.enqueue(c)
            }catch(e:Exception){reportError="تعذر حفظ التقرير على الجهاز؛ أعد التدريب بعد معالجة المشكلة."}
        }
    }'''),
    ('''    LaunchedEffect(session?.userId){if(session!=null)act{list()}}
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
    }''',
    '''    LaunchedEffect(session?.userId){if(session!=null){
        P149SyncWorker.schedule(c);P149SyncWorker.enqueue(c)
        P149InboxWorker.schedule(c);P149InboxWorker.enqueue(c)
        act{list()}
    }}
    val chatDetail=detail
    if(chatOpened && chatDetail!=null){
        P149ChatScreen(chatDetail,request={p,m,b->api(p,m,b)},onBack={chatOpened=false},onHome={chatOpened=false;onHome()})
        return
    }'''),
    ('''            if(pendingReports.isNotEmpty()){
                Text("تقارير بانتظار الإرسال: "+pendingReports.size,color=P61Green)
                if(reportError.isNotBlank()){
                    Text(reportError,color=MaterialTheme.colorScheme.error)
                    OutlinedButton(onClick={reportRetry++},modifier=Modifier.fillMaxWidth()){Text("إعادة إرسال التقارير")}
                }
                Text("ابق داخل الحلقة حتى يكتمل الإرسال؛ التقارير المعلقة لا تُحفظ بعد إغلاق التطبيق.",fontSize=12.sp)
            }''',
    '''            if(queueRead.isFailure)Text("تعذر قراءة التقارير المشفرة. لم تُحذف البيانات.",color=MaterialTheme.colorScheme.error)
            if(reportError.isNotBlank())Text(reportError,color=MaterialTheme.colorScheme.error)
            if(pendingReports.isNotEmpty()){
                Text("تقارير محفوظة على الهاتف بانتظار الإرسال: "+pendingReports.size,color=P61Green)
                Text("تُرسل تلقائيًا عند عودة الإنترنت بنفس الحساب، حتى بعد إغلاق التطبيق.",fontSize=12.sp)
                val paused=pendingReports.count{it.paused}
                if(paused>0)Text("تقارير تحتاج إعادة المحاولة بعد مراجعة الواجب والعضوية: "+paused,color=MaterialTheme.colorScheme.error)
                OutlinedButton(onClick={session?.let{active->
                    try{P149Outbox.retry(c,active.userId);P149SyncWorker.enqueue(c);reportError=""}
                    catch(e:Exception){reportError="تعذر بدء المزامنة؛ لم تُحذف التقارير."}
                }},modifier=Modifier.fillMaxWidth()){Text("مزامنة التقارير الآن")}
            }'''),
    ('''                Button(onClick={liveWork=null;liveOpened=true},enabled=!busy,modifier=Modifier.fillMaxWidth()){''',
    '''                OutlinedButton(onClick={chatOpened=true},enabled=!busy,modifier=Modifier.fillMaxWidth()){
                    Text("محادثات الحلقة • المعلم والطلاب")
                }
                Button(onClick={liveWork=null;liveOpened=true},enabled=!busy,modifier=Modifier.fillMaxWidth()){'''),
])
patch(screens/"P148DashboardScreen.kt",[
    ('تظهر الإعلانات داخل الحلقة عند فتحها أو تحديثها؛ لا توجد إشعارات خارج التطبيق في هذه النسخة.',
     'تصل التنبيهات عند المزامنة التلقائية إذا سمحت بإشعارات التطبيق. قد يتأخر وصولها حسب نظام الهاتف.'),
])
patch(base/"KhatmaApplication.kt",[
    ("        runCatching { com.ab.khatma.secure.P79Push.initialize(this) }",
     "        runCatching { com.ab.khatma.secure.P79Push.initialize(this) }\n        runCatching { com.ab.khatma.secure.P149SyncWorker.schedule(this) }\n        runCatching { com.ab.khatma.secure.P149InboxWorker.schedule(this) }"),
])
patch(secure/"P83Sessions.kt",[
    ('setOf("khatma_v2_reminders", "ab_khatma_private_chat")','setOf("khatma_v2_reminders", "ab_khatma_private_chat", P149InboxWorker.CHANNEL)'),
])
for p,want in original.items():assert hashlib.sha256(p.read_bytes()).hexdigest()==want,p
print("P149 safe patch: durable encrypted report queue, text chat, Android notifications; Quran, Hifz/Tasmee and P146 media engine unchanged.")
