"""P147 presentation-only patch. Apply to exact P146/VC173 source.
Existing APIs, P146 audio engine, Quran corpus, scoring and homework flows retained.
"""
from pathlib import Path
import sys,shutil,hashlib
root=Path(sys.argv[1])
overlay=Path(__file__).resolve().parent/"p147"
base=root/"app/src/main"
screens=base/"java/com/ab/khatma/ui/screens"
def patch(path,edits):
    s=path.read_text()
    for old,new in edits:
        assert s.count(old)==1,(str(path),old,s.count(old))
        s=s.replace(old,new,1)
    path.write_text(s)

protected=[screens/"P146LiveScreen.kt",screens/"P62Hifz.kt",
           base/"assets/p146/live.js",base/"assets/p146/live.html",
           base/"java/com/ab/khatma/secure/SecureV2Api.kt"]
original={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
patch(root/"app/build.gradle.kts",[
    ("versionCode = 173","versionCode = 174"),
    ('versionName = "0.19.146-p146-live-tasmee-p2p-candidate"','versionName = "0.19.147-p147-unified-tasmee-safe"'),
])
assert not (screens/"P147TasmeeScreen.kt").exists()
shutil.copy2(overlay/"P147TasmeeScreen.kt",screens/"P147TasmeeScreen.kt")
patch(screens/"QuranScreen.kt",[
    ('''    if (p61Tasmee) androidx.compose.ui.window.Dialog(
        onDismissRequest = { p61Tasmee = false },
        properties = androidx.compose.ui.window.DialogProperties(usePlatformDefaultWidth = false),
    ) {
        Surface(Modifier.fillMaxSize(), color = P61Paper) {
            P61TasmeeScreen(
                repo = repo,
                initialSurah = p61TasmeeArgs?.first ?: 1,
                initialFrom = p61TasmeeArgs?.second ?: 1,
                initialTo = p61TasmeeArgs?.third,
                onClose = { p61Tasmee = false },
            )
        }
    }''',
    '''    // P147: both the Tasmee tile and the existing circle shortcut use one destination.
    if (p61Tasmee || p145Circles) androidx.compose.ui.window.Dialog(
        onDismissRequest = { },
        properties = androidx.compose.ui.window.DialogProperties(usePlatformDefaultWidth=false,dismissOnBackPress=false,dismissOnClickOutside=false),
    ) {
        Surface(Modifier.fillMaxSize(), color = P61Paper) {
            P147TasmeeScreen(
                repo = repo,
                initialSurah = if(p145Circles) 1 else p61TasmeeArgs?.first ?: 1,
                initialFrom = if(p145Circles) 1 else p61TasmeeArgs?.second ?: 1,
                initialTo = if(p145Circles) null else p61TasmeeArgs?.third,
                initialOnline = p145Circles,
                onClose = { p61Tasmee = false; p145Circles = false },
                onHome = { p61Tasmee = false; p145Circles = false; onHome() },
            )
        }
    }'''),
    ('''    if (p145Circles) androidx.compose.ui.window.Dialog(
        onDismissRequest = { },
        properties = androidx.compose.ui.window.DialogProperties(usePlatformDefaultWidth=false,dismissOnBackPress=false,dismissOnClickOutside=false),
    ) {
        Surface(Modifier.fillMaxSize(),color=P61Paper){
            P145CircleScreen(repo,onBack={p145Circles=false},onHome={p145Circles=false;onHome()})
        }
    }
''',''),
])
patch(screens/"P108MushafUi.kt",[
    ('P108Feature("التسميع","اسمع واختبر حفظك",R.drawable.p128_recite,onTasmee)',
     'P108Feature("التسميع","ذاتي · أون لاين",R.drawable.p128_recite,onTasmee)'),
])
patch(screens/"P61Tasmee.kt",[
    ('import androidx.compose.runtime.rememberCoroutineScope',
     'import androidx.compose.runtime.rememberCoroutineScope\nimport androidx.compose.runtime.saveable.rememberSaveable'),
    ('    allowRecording: Boolean = true,\n)',
     '    allowRecording: Boolean = true,\n    onOnline: (() -> Unit)? = null,\n    onHome: () -> Unit = onClose,\n)'),
    ('var scopeMode by remember { mutableStateOf(P61Scope.AYAT) }','var scopeMode by rememberSaveable { mutableStateOf(P61Scope.AYAT) }'),
    ('var surah by remember { mutableIntStateOf(initialSurah.coerceIn(1, 114)) }','var surah by rememberSaveable { mutableIntStateOf(initialSurah.coerceIn(1, 114)) }'),
    ('var from by remember { mutableIntStateOf(initialFrom.coerceIn(1, count)) }','var from by rememberSaveable { mutableIntStateOf(initialFrom.coerceIn(1, count)) }'),
    ('var to by remember { mutableIntStateOf((initialTo ?: count.coerceAtMost(7)).coerceIn(1, count)) }',
     'var to by rememberSaveable { mutableIntStateOf((initialTo ?: count.coerceAtMost(7)).coerceIn(from, count)) }'),
    ('var pageFrom by remember { mutableIntStateOf(repo.firstPageOfSurah(initialSurah.coerceIn(1, 114))) }','var pageFrom by rememberSaveable { mutableIntStateOf(repo.firstPageOfSurah(initialSurah.coerceIn(1, 114))) }'),
    ('var pageTo by remember { mutableIntStateOf(pageFrom) }','var pageTo by rememberSaveable { mutableIntStateOf(pageFrom) }'),
    ('var juz by remember { mutableIntStateOf(30) }','var juz by rememberSaveable { mutableIntStateOf(30) }'),
    ('var hizb by remember { mutableIntStateOf(60) }','var hizb by rememberSaveable { mutableIntStateOf(60) }'),
    ('var quarter by remember { mutableIntStateOf(0) }','var quarter by rememberSaveable { mutableIntStateOf(0) }'),
    ('''                Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState()).padding(16.dp),
                verticalArrangement = Arrangement.spacedBy(14.dp),
            ) {
                Text("🎙 التسميع", fontSize = 26.sp, fontWeight = FontWeight.ExtraBold, color = P61Green)''',
     '''                Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState()).padding(if(onOnline!=null && stage==P61Stage.SETUP)12.dp else 16.dp),
                verticalArrangement = Arrangement.spacedBy(if(onOnline!=null && stage==P61Stage.SETUP)9.dp else 14.dp),
            ) {
                if(onOnline!=null && stage==P61Stage.SETUP){
                    P147TasmeeHeader(online=false,onSelf={},onOnline=onOnline)
                }else{
                    Text("🎙 التسميع", fontSize = 26.sp, fontWeight = FontWeight.ExtraBold, color = P61Green)
                }'''),
    ('"اختر المقطع، وسمّع من حفظك. التطبيق يكتب ما يسمعه، وبعدها يراجع كل كلمة: صح أو خطأ.",',
     'if(onOnline!=null) "اختر المقطع وسمّع من حفظك، ثم راجع الكلمات مع التطبيق." else "اختر المقطع، وسمّع من حفظك. التطبيق يكتب ما يسمعه، وبعدها يراجع كل كلمة: صح أو خطأ.",'),
    ('''                        Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            listOf(P61Scope.AYAT to "آيات من سورة", P61Scope.PAGES to "صفحات", P61Scope.JUZ to "جزء كامل", P61Scope.HIZB to "حزب").forEach { (m, name) ->
                                FilterChip(selected = scopeMode == m, onClick = { scopeMode = m }, label = { Text(name) })
                            }
                        }''',
     '''                        val scopeOptions=listOf(P61Scope.AYAT to "آيات من سورة",P61Scope.PAGES to "صفحات",P61Scope.JUZ to "جزء كامل",P61Scope.HIZB to "حزب")
                        if(onOnline!=null){
                            Column(verticalArrangement=Arrangement.spacedBy(6.dp)){
                                scopeOptions.chunked(2).forEach{pair->
                                    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)){
                                        pair.forEach{(m,name)->P147ScopeChoice(name,scopeMode==m,{scopeMode=m},Modifier.weight(1f))}
                                    }
                                }
                            }
                        }else{
                            Row(Modifier.horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(6.dp)){
                                scopeOptions.forEach{(m,name)->FilterChip(selected=scopeMode==m,onClick={scopeMode=m},label={Text(name)})}
                            }
                        }'''),
    ('''                                Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                                    listOf(0 to "الحزب كامل", 1 to "الربع الأول", 2 to "الربع الثاني", 3 to "الربع الثالث", 4 to "الربع الرابع").forEach { (q, name) ->
                                        FilterChip(selected = quarter == q, onClick = { quarter = q }, label = { Text(name) })
                                    }
                                }''',
     '''                                val quarters=listOf(0 to "الحزب كامل",1 to "الربع الأول",2 to "الربع الثاني",3 to "الربع الثالث",4 to "الربع الرابع")
                                if(onOnline!=null){
                                    Column(verticalArrangement=Arrangement.spacedBy(6.dp)){
                                        quarters.chunked(2).forEach{pair->
                                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)){
                                                pair.forEach{(q,name)->P147ScopeChoice(name,quarter==q,{quarter=q},Modifier.weight(1f))}
                                            }
                                        }
                                    }
                                }else{
                                    Row(Modifier.horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(6.dp)){
                                        quarters.forEach{(q,name)->FilterChip(selected=quarter==q,onClick={quarter=q},label={Text(name)})}
                                    }
                                }'''),
    ('P53BottomNav(onBack = onClose, onHome = onClose)','P53BottomNav(onBack = onClose, onHome = onHome)'),
])
patch(screens/"P145CircleScreen.kt",[
    ('import androidx.compose.foundation.layout.*','import androidx.compose.foundation.layout.*\nimport androidx.compose.foundation.BorderStroke\nimport androidx.compose.foundation.background\nimport androidx.compose.foundation.shape.RoundedCornerShape\nimport androidx.compose.ui.graphics.Color'),
    ('"\\nافتح التطبيق ← القرآن ← حلقات التحفيظ ← انضمام، ثم اكتب الكود."','"\\nافتح التطبيق ← القرآن ← التسميع ← التسميع أون لاين ← انضمام، ثم اكتب الكود."'),
    ('internal fun P145CircleScreen(repo:QuranRepository,onBack:()->Unit,onHome:()->Unit){',
     'internal fun P145CircleScreen(repo:QuranRepository,onBack:()->Unit,onHome:()->Unit,onSelf:(()->Unit)?=null){'),
    ('    Column(Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.safeDrawing)){\n        Row(Modifier.fillMaxWidth().padding(8.dp),horizontalArrangement=Arrangement.SpaceBetween){',
     '    val unifiedList=onSelf!=null && d==null\n    Column(Modifier.fillMaxSize().background(P61Paper).windowInsetsPadding(WindowInsets.safeDrawing)){\n        if(!unifiedList) Row(Modifier.fillMaxWidth().padding(8.dp),horizontalArrangement=Arrangement.SpaceBetween){'),
    ('            if(busy)LinearProgressIndicator(Modifier.fillMaxWidth())',
     '            if(unifiedList) P147TasmeeHeader(online=true,onSelf={if(!busy)onSelf?.invoke()},onOnline={})\n            if(busy)LinearProgressIndicator(Modifier.fillMaxWidth())'),
    ('''            if(session==null){Text("سجل الدخول بحسابك أولًا من الرئيسية، ثم ارجع إلى حلقات التحفيظ.")}
            else if(d==null){
                Text("حلقاتي",fontSize=22.sp,fontWeight=FontWeight.Bold)
                OutlinedTextField(title,{title=it.take(100)},label={Text("اسم الحلقة")},singleLine=true,modifier=Modifier.fillMaxWidth())
                Button(onClick={act{val r=api("", "POST",JSONObject().put("title",title.trim()));title="";refresh(r.getString("id"))}},enabled=!busy&&title.isNotBlank(),modifier=Modifier.fillMaxWidth()){Text("إنشاء حلقة")}
                HorizontalDivider()
                OutlinedTextField(code,{code=it.mapNotNull{ch->ch.digitToIntOrNull()}.joinToString("").take(6)},label={Text("كود الانضمام")},singleLine=true,modifier=Modifier.fillMaxWidth())
                Button(onClick={act{val r=api("/join","POST",JSONObject().put("code",code));code="";list();if(r.optString("state")=="active")refresh(r.getString("id")) else message="تم إرسال طلب الانضمام. انتظر موافقة المعلمة."}},enabled=!busy&&code.length==6,modifier=Modifier.fillMaxWidth()){Text("انضمام")}
                OutlinedButton(onClick={act{list()}},enabled=!busy){Text("تحديث الحلقات")}
                circles.forEach{r->''',
     '''            if(session==null){
                Surface(shape=RoundedCornerShape(14.dp),color=Color.White,border=BorderStroke(1.dp,Color(0xFFCFD9CC))){
                    Column(Modifier.fillMaxWidth().padding(12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
                        Text("حلقات التحفيظ",fontSize=19.sp,fontWeight=FontWeight.Bold,color=P61Green)
                        Text("سجل الدخول بحسابك أولًا من الرئيسية، ثم ارجع إلى التسميع أون لاين.",color=P61Ink)
                        Button(onClick=onHome,modifier=Modifier.fillMaxWidth(),colors=ButtonDefaults.buttonColors(containerColor=P61Green)){Text("الذهاب إلى الرئيسية")}
                    }
                }
            }
            else if(d==null){
                Text("تسميع مباشر مع المعلمة • صوت فقط دون تسجيل",fontSize=13.sp,color=P61Ink)
                Surface(shape=RoundedCornerShape(14.dp),color=Color.White,border=BorderStroke(1.dp,Color(0xFFCFD9CC))){
                    Column(Modifier.fillMaxWidth().padding(12.dp),verticalArrangement=Arrangement.spacedBy(7.dp)){
                        Text("إنشاء حلقة تحفيظ",fontSize=18.sp,fontWeight=FontWeight.Bold,color=P61Green)
                        Text("للمعلمة: أنشئي حلقة وشاركي كودها مع الطلاب.",fontSize=12.sp,color=P61Ink)
                        OutlinedTextField(title,{title=it.take(100)},label={Text("اسم الحلقة")},singleLine=true,modifier=Modifier.fillMaxWidth())
                        Button(onClick={act{val r=api("", "POST",JSONObject().put("title",title.trim()));title="";refresh(r.getString("id"))}},enabled=!busy&&title.isNotBlank(),modifier=Modifier.fillMaxWidth(),colors=ButtonDefaults.buttonColors(containerColor=P61Green)){Text("إنشاء حلقة")}
                    }
                }
                Surface(shape=RoundedCornerShape(14.dp),color=Color.White,border=BorderStroke(1.dp,Color(0xFFCFD9CC))){
                    Column(Modifier.fillMaxWidth().padding(12.dp),verticalArrangement=Arrangement.spacedBy(7.dp)){
                        Text("الانضمام لحلقة",fontSize=18.sp,fontWeight=FontWeight.Bold,color=P61Green)
                        Text("للطالب: أدخل الكود الذي أرسلته المعلمة.",fontSize=12.sp,color=P61Ink)
                        OutlinedTextField(code,{code=it.mapNotNull{ch->ch.digitToIntOrNull()}.joinToString("").take(6)},label={Text("كود الانضمام (6 أرقام)")},singleLine=true,modifier=Modifier.fillMaxWidth(),keyboardOptions=androidx.compose.foundation.text.KeyboardOptions(keyboardType=androidx.compose.ui.text.input.KeyboardType.Number))
                        Button(onClick={act{val r=api("/join","POST",JSONObject().put("code",code));code="";list();if(r.optString("state")=="active")refresh(r.getString("id")) else message="تم إرسال طلب الانضمام. انتظر موافقة المعلمة."}},enabled=!busy&&code.length==6,modifier=Modifier.fillMaxWidth(),colors=ButtonDefaults.buttonColors(containerColor=P61Green)){Text("انضمام")}
                    }
                }
                Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween,verticalAlignment=androidx.compose.ui.Alignment.CenterVertically){
                    Text("حلقاتي",fontSize=20.sp,fontWeight=FontWeight.Bold,color=P61Green)
                    TextButton(onClick={act{list()}},enabled=!busy){Text("تحديث")}
                }
                if(circles.isEmpty()&&!busy&&message.isBlank())Text("لا توجد حلقات حتى الآن.",color=P61Ink,fontSize=13.sp)
                circles.forEach{r->'''),
    ('''        }
    }
    evaluating?.let{w->''',
     '''        }
        if(unifiedList)P53BottomNav(onBack={if(!busy)onBack()},onHome={if(!busy)onHome()})
    }
    evaluating?.let{w->'''),
])
for p,want in original.items():assert hashlib.sha256(p.read_bytes()).hexdigest()==want,p
for d in ("quran_pages","quran_pages_colored"):assert len(list((base/"assets"/d).glob("*.webp")))==604
print("P147: unified self/online Tasmee and compact scope controls. P146 engine, API and Quran assets unchanged.")
