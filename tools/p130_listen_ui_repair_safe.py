from pathlib import Path
import sys
root=Path(sys.argv[1])
src=root/'app/src/main/java/com/ab/khatma'
def edit(rel,pairs):
    p=root/rel
    t=p.read_text()
    for a,b in pairs:
        assert t.count(a)==1,(rel,a[:100],t.count(a))
        t=t.replace(a,b,1)
    p.write_text(t)
edit('app/build.gradle.kts',[('versionCode = 156','versionCode = 157'),('0.19.129-p129-listen-hub-safe','0.19.130-p130-listen-ui-repair-safe')])
ui='app/src/main/java/com/ab/khatma/ui/screens/'
q='app/src/main/java/com/ab/khatma/quran/'
edit(ui+'P108MushafUi.kt',[
('heightIn(min=90.dp)','heightIn(min=78.dp)'),
('''        Column(Modifier.fillMaxWidth().padding(5.dp), horizontalAlignment=Alignment.CenterHorizontally) {
            Image(painterResource(item.photo), contentDescription=null,
                modifier=Modifier.fillMaxWidth().height(47.dp).clip(RoundedCornerShape(11.dp)),
                contentScale=ContentScale.Crop)
            Spacer(Modifier.height(2.dp))
            Text(item.title,color=p108Ink,fontWeight=FontWeight.ExtraBold,fontSize=13.sp,maxLines=1,textAlign=TextAlign.Center)
            Text(item.detail,color=Color(0xFF70685E),fontSize=10.sp,maxLines=1,overflow=TextOverflow.Ellipsis,textAlign=TextAlign.Center)
            Row(verticalAlignment=Alignment.CenterVertically, modifier=Modifier.fillMaxWidth().padding(horizontal=8.dp).padding(top=4.dp)) {
                HorizontalDivider(modifier=Modifier.weight(1f),color=p108Line,thickness=.7.dp)
                Text("❖",color=p108Gold,fontSize=9.sp,modifier=Modifier.padding(horizontal=5.dp))
                HorizontalDivider(modifier=Modifier.weight(1f),color=p108Line,thickness=.7.dp)
            }
        }''','''        Row(Modifier.fillMaxWidth().padding(6.dp),verticalAlignment=Alignment.CenterVertically) {
            Image(painterResource(item.photo),contentDescription=null,
                modifier=Modifier.size(58.dp).clip(RoundedCornerShape(12.dp)),contentScale=ContentScale.Fit)
            Spacer(Modifier.width(7.dp))
            Column(Modifier.weight(1f)) {
                Text(item.title,color=p108Ink,fontWeight=FontWeight.ExtraBold,fontSize=14.sp,maxLines=2,lineHeight=17.sp)
                Text(item.detail,color=Color(0xFF70685E),fontSize=10.sp,maxLines=2,lineHeight=13.sp,overflow=TextOverflow.Ellipsis)
            }
        }'''),
('Column(Modifier.weight(1f).verticalScroll(rememberScrollState()),\n            verticalArrangement=Arrangement.spacedBy(8.dp))','Column(Modifier.weight(1f).verticalScroll(rememberScrollState()),\n            verticalArrangement=Arrangement.spacedBy(4.dp))')
])
edit(ui+'QuranScreen.kt',[
('surahs = repo.surahs().map { s -> P55SurahInfo(s.index, s.name, s.ayahs, repo.surahPageRange(s.index).let { it.last-it.first+1 }) },','surahs = remember(repo) { repo.surahs().map { s -> P55SurahInfo(s.index,s.name,s.ayahs,0) } },'),
('        onFollow = { list, resume ->','''        onPlanFollow = { codes, offset ->
            if(codes.isNotEmpty() && P52SurahAudio.savedReciter.ayahFolder != null) {
                P52SurahAudio.play(listenContext,codes,cacheFirst=true,planStart=offset)
                P52SurahAudio.followReader=true
                p129ListenHub=false
                val code=codes.first()-P52SurahAudio.AYAH_BASE
                onOpenSurah(code/1000)
            }
        },
        onFollow = { list, resume ->''')
])
edit(q+'P129ListenState.kt',[
('    fun schedule(c:Context,id:String,s:Int,h:Int,m:Int,weekly:Boolean){','''    // P130: exact sequential verse progress; P129 records remain untouched.
    fun verseDays(c:Context,id:String)=p(c).getInt("v130_days_"+id,0)
    fun verseProgress(c:Context,id:String)=p(c).getInt("v130_next_"+id,0).coerceIn(0,6236)
    fun startVersePlan(c:Context,id:String,days:Int) {
        p(c).edit().putInt("v130_days_"+id,days.coerceIn(1,365)).putInt("v130_next_"+id,0).apply()
    }
    fun verseCompleted(c:Context,id:String,ordinal:Int) {
        if(verseDays(c,id)>0 && ordinal==verseProgress(c,id) && ordinal in 0 until 6236)
            p(c).edit().putInt("v130_next_"+id,ordinal+1).apply()
    }
    fun verseEnd(days:Int,progress:Int,total:Int):Int {
        if(total<=0 || progress>=total)return total.coerceAtLeast(0)
        val d=days.coerceIn(1,total)
        val p=progress.coerceAtLeast(0)
        return (1..d).asSequence().map{((it.toLong()*total)/d).toInt()}.firstOrNull{it>p}?:total
    }
    fun schedule(c:Context,id:String,s:Int,h:Int,m:Int,weekly:Boolean){''')
])
edit(q+'P52SurahAudio.kt',[
('    private var p129CacheFirst = false','''    private var p130PlanStart = -1
    private fun p130CompletedVerse() {
        val ctx=app ?: return
        val item=currentSurah ?: return
        if(p130PlanStart>=0 && item>=AYAH_BASE && sampleReciterId==null)
            P129ListenState.verseCompleted(ctx,reciter.id,p130PlanStart+index)
    }
    private var p129CacheFirst = false'''),
('if (teachingGapMs > 0) return\n        val p = player ?: return','if (teachingGapMs > 0 || p130PlanStart>=0) return\n        val p = player ?: return'),
('        val cur = queue.getOrNull(index) ?: return\n        val nxt = queue.getOrNull(index + 1)','        val cur = queue.getOrNull(index) ?: return\n        p130CompletedVerse()\n        val nxt = queue.getOrNull(index + 1)'),
('                    segSurah = -1\n                    main.removeCallbacks(segRunnable)','                    p130CompletedVerse()\n                    segSurah = -1\n                    main.removeCallbacks(segRunnable)'),
('resume: Boolean = false, gapAfterAyahMs: Int = 0, cacheFirst: Boolean = false) {','resume: Boolean = false, gapAfterAyahMs: Int = 0, cacheFirst: Boolean = false, planStart: Int = -1) {'),
('        p129CacheFirst = cacheFirst\n        p129AttemptedUrl = null','        p129CacheFirst = cacheFirst\n        p130PlanStart = -1\n        p129AttemptedUrl = null'),
('        beforePlay?.invoke()\n        sampleReciterId = sampleId','        beforePlay?.invoke()\n        p130PlanStart = if(planStart>=0 && sampleId==null && chosen.ayahFolder!=null && clean.all{it>=AYAH_BASE}) planStart else -1\n        sampleReciterId = sampleId'),
('                    if (scheduleStudentRepeat()) return@setOnCompletionListener\n                    if (surah < AYAH_BASE)','                    if (scheduleStudentRepeat()) return@setOnCompletionListener\n                    p130CompletedVerse()\n                    if (surah < AYAH_BASE)'),
('                if (scheduleStudentRepeat()) return@setOnCompletionListener\n                if (index + 1 < queue.size)','                if (scheduleStudentRepeat()) return@setOnCompletionListener\n                p130CompletedVerse()\n                if (index + 1 < queue.size)'),
('        queue = emptyList()\n        index = -1','        p130PlanStart = -1\n        queue = emptyList()\n        index = -1'),
('        if (isLoading || currentSurah?.let { it >= AYAH_BASE } != false) return','        if (isLoading || p130PlanStart>=0 || currentSurah?.let { it >= AYAH_BASE } != false) return'),
('        val p = player ?: run { if (isActive) prepareCurrent(); return }','        if(isLoading) return\n        val p = player ?: run { if (isActive) prepareCurrent(); return }')
])
# Preserve existing approved audio cache. Do not initiate a second download on the new listening path.
edit(q+'P52SurahAudio.kt',[
('        P64AyahCache.prefetch(url)\n        val localVerse','        if(!p129CacheFirst) P64AyahCache.prefetch(url)\n        val localVerse'),
('        prefetchAhead()\n        releaseNext()','        if(!p129CacheFirst) prefetchAhead()\n        releaseNext()')
])
p=src/'ui/screens/P129ListenHub.kt'
t=p.read_text()
def replace(a,b):
    global t
    assert t.count(a)==1,(a[:120],t.count(a))
    t=t.replace(a,b,1)
def section(a,b,c):
    global t
    i=t.index(a);j=t.index(b,i)
    t=t[:i]+c+t[j:]
replace('import androidx.compose.foundation.horizontalScroll','import androidx.compose.foundation.horizontalScroll\nimport androidx.compose.foundation.verticalScroll\nimport androidx.compose.ui.graphics.Brush\nimport androidx.compose.ui.text.style.TextAlign\nimport androidx.compose.ui.focus.FocusRequester\nimport androidx.compose.ui.focus.focusRequester\nimport kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.withContext\nimport com.ab.khatma.quran.P52Reciters')
replace('onAdvanced:()->Unit,onFollow:(List<Int>,Boolean)->Unit','onAdvanced:()->Unit,onPlanFollow:(List<Int>,Int)->Unit,onFollow:(List<Int>,Boolean)->Unit')
replace('    val saved=remember(r.id,revision){available.filter{P91OfflineAudio.saved(c,r.surahUrl(it.number))!=null}.map{it.number}.toSet()}','''    val saved by produceState<Map<Int,Long>>(emptyMap(),r.id,revision,P52SurahAudio.p129DownloadProgress<0) {
        value=withContext(Dispatchers.IO){available.mapNotNull{s->P91OfflineAudio.saved(c,r.surahUrl(s.number))?.let{s.number to it.length()}}.toMap()}
    }
    val totalSaved by produceState(0L,revision,P52SurahAudio.p129DownloadProgress<0){
        value=withContext(Dispatchers.IO){P91OfflineAudio.usedBytes(c)}
    }
    val searchFocus=remember{FocusRequester()}
    val verseCodes=remember(surahs){surahs.flatMap{s->(1..s.ayahs).map{P52SurahAudio.ayahCode(s.number,it)}}}
    var savedReciterFilter by remember{mutableStateOf(r.id)}
    val storageReciter=P52Reciters.byId(savedReciterFilter)
    val storageFiles by produceState<List<Pair<P55SurahInfo,Long>>>(emptyList(),sheet,savedReciterFilter,revision,P52SurahAudio.p129DownloadProgress<0){
        if(sheet=="saved") value=withContext(Dispatchers.IO){surahs.filter{storageReciter.canRead(it.number)}.mapNotNull{s->P91OfflineAudio.saved(c,storageReciter.surahUrl(s.number))?.let{s to it.length()}}}
        else value=emptyList()
    }''')
replace('    if(picker)P55ReciterPicker','    if(picker)P55ReciterPicker') # assert
section('    if(sheet=="plan")AlertDialog','    if(sheet=="sleep")AlertDialog','''    fun startWard(){
        val offset=P129ListenState.verseProgress(c,r.id)
        val end=P129ListenState.verseEnd(P129ListenState.verseDays(c,r.id),offset,verseCodes.size)
        if(offset>=end || r.ayahFolder==null || r.availableSurahs!=null){error="اختر قارئًا يدعم تلاوة الآيات كاملة.";return}
        val codes=verseCodes.subList(offset,end).toList()
        withConsent {
            sheet=""
            if(follow) onPlanFollow(codes,offset)
            else P52SurahAudio.play(c,codes,cacheFirst=true,planStart=offset)
            revision++
        }
    }
    if(sheet=="plan")P130Panel("الختمة الصوتية","ورد يومي مستقل بالآيات",R.drawable.p128_read,{sheet=""}){
        val done=P129ListenState.verseProgress(c,r.id)
        val old=P129ListenState.verseDays(c,r.id)
        P130Section {
            Text("تقدم الختمة • "+r.name,color=Green,fontWeight=FontWeight.Bold,fontSize=18.sp)
            Text(done.toString()+" / "+verseCodes.size+" آية",fontSize=25.sp,color=Green,fontWeight=FontWeight.ExtraBold)
            LinearProgressIndicator(progress={done/6236f},modifier=Modifier.fillMaxWidth(),color=Green,trackColor=Edge)
            if(old>0)Text("مدة الختمة: "+old+" يومًا • ورد اليوم: حتى الآية "+P129ListenState.verseEnd(old,done,verseCodes.size))
            if(old>0&&done<verseCodes.size)Button(onClick={startWard()},modifier=Modifier.fillMaxWidth().height(48.dp),colors=ButtonDefaults.buttonColors(containerColor=Green)){Text("متابعة الورد")}
        }
        P130Section {
            Text("خطة جديدة",fontWeight=FontWeight.Bold,color=Green,fontSize=18.sp)
            Text("يُقسّم المصحف إلى أوراد متتابعة بعدد الآيات، ويُسجل اكتمال الآية عند انتهاء تلاوتها. لا تُحسب الآيات المتخطاة.")
            Row(horizontalArrangement=Arrangement.spacedBy(7.dp)){listOf(7,15,30).forEach{n->FilterChip(selected=days==n.toString(),onClick={days=n.toString()},label={Text(n.toString()+" يوم")})}}
            OutlinedTextField(days,{days=it.filter(Char::isDigit).take(3)},label={Text("عدد الأيام")},singleLine=true,modifier=Modifier.fillMaxWidth())
            if(r.ayahFolder==null || r.availableSurahs!=null)Text("هذا القارئ لا يدعم ورد الآيات؛ اختر قارئًا آخر.",color=Color(0xFF9C4F16))
            Button(enabled=(days.toIntOrNull()?:0) in 1..365 && r.ayahFolder!=null && r.availableSurahs==null,onClick={P129ListenState.startVersePlan(c,r.id,days.toInt());startWard()},modifier=Modifier.fillMaxWidth().height(48.dp),colors=ButtonDefaults.buttonColors(containerColor=Green)){Text("ابدأ الختمة الصوتية")}
        }
        Text("خطط P129 القديمة محفوظة؛ الخطة الجديدة تعتمد عدّ الآيات.",fontSize=12.sp,color=Color.DarkGray)
    }
    if(sheet=="schedule")P130Panel("جدولة الاستماع","اضبط وقت التذكير بالسورة والقارئ",R.drawable.p128_continue,{sheet=""}){
        P130Section {
            val old=P129ListenState.scheduleText(c)
            Text("التذكير الحالي",color=Green,fontWeight=FontWeight.Bold,fontSize=18.sp)
            Text(if(old.isBlank())"لا يوجد تذكير مسجل" else old)
            if(old.isNotBlank())OutlinedButton(onClick={P129ListenState.cancel(c);revision++;sheet=""},modifier=Modifier.fillMaxWidth()){Text("إلغاء التذكير")}
        }
        P130Section {
            Text("إعداد برنامج الاستماع",color=Green,fontWeight=FontWeight.Bold,fontSize=18.sp)
            Text("القارئ: "+r.name,color=Green)
            OutlinedTextField(scheduleSurah,{scheduleSurah=it.filter(Char::isDigit).take(3)},label={Text("رقم السورة")},supportingText={Text(surahs.firstOrNull{it.number==scheduleSurah.toIntOrNull()}?.name.orEmpty())},singleLine=true,modifier=Modifier.fillMaxWidth())
            Row(horizontalArrangement=Arrangement.spacedBy(8.dp)){
                OutlinedTextField(hours,{hours=it.filter(Char::isDigit).take(2)},label={Text("الساعة 0–23")},modifier=Modifier.weight(1f),singleLine=true)
                OutlinedTextField(minutes,{minutes=it.filter(Char::isDigit).take(2)},label={Text("الدقيقة")},modifier=Modifier.weight(1f),singleLine=true)
            }
            Row(horizontalArrangement=Arrangement.spacedBy(8.dp)){
                FilterChip(selected=!weekly,onClick={weekly=false},label={Text("يوميًا")})
                FilterChip(selected=weekly,onClick={weekly=true},label={Text("الجمعة")})
            }
            Button(enabled=(hours.toIntOrNull()?:-1) in 0..23 && (minutes.toIntOrNull()?:-1) in 0..59 && (scheduleSurah.toIntOrNull()?:0) in 1..114 && r.canRead(scheduleSurah.toIntOrNull()?:0),
                onClick={P129ListenState.schedule(c,r.id,scheduleSurah.toInt(),hours.toInt(),minutes.toInt(),weekly);sheet=""},modifier=Modifier.fillMaxWidth().height(48.dp),colors=ButtonDefaults.buttonColors(containerColor=Green)){Text("حفظ التذكير")}
            Text("التذكير محلي؛ قد يتأخر مع توفير البطارية أو لا يظهر إذا كانت الإشعارات مغلقة. لا يشغل التلاوة دون طلبك.",fontSize=12.sp)
        }
    }
''')
section('    if(sheet=="heritage")AlertDialog','    var removeItem','''    if(sheet=="heritage")P130Panel("نوادر التلاوات والسهرات","التسجيلات التراثية والمصادر الأصلية",R.drawable.p128_recite,{sheet=""}){
        P130Section{
            Text("الشيخ محمد رفعت",fontSize=19.sp,color=Green,fontWeight=FontWeight.Bold)
            Text("التلاوات التراثية المتوفرة بالفعل في مكتبة التطبيق.")
            Button(onClick={P52SurahAudio.stop();P52SurahAudio.selectReciter(c,"refaat_archive");sheet="";all=true;revision++},modifier=Modifier.fillMaxWidth(),colors=ButtonDefaults.buttonColors(containerColor=Green)){Text("استمع إلى التسجيلات المتاحة")}
        }
        P130Section{
            Text("الشيخ محمد الليثي",fontSize=19.sp,color=Green,fontWeight=FontWeight.Bold)
            Text("تلاوات خارجية من المصادر الأصلية • فتح خارجي")
            OutlinedButton(onClick={external("https://www.sheikhleithy.com/")},modifier=Modifier.fillMaxWidth()){Text("موقع الشيخ")}
            OutlinedButton(onClick={external("https://tilawah.net/authors/mhmd-allythy")},modifier=Modifier.fillMaxWidth()){Text("شبكة تلاوة")}
            Text("التشغيل داخل التطبيق لمصادر إضافية يتطلب التحقق من الترخيص والرابط الصوتي. لا توجد وعود بتظليل التلاوات الخارجية.",fontSize=12.sp)
        }
    }
    if(sheet=="radio")P130Panel("إذاعة القرآن الكريم","البث الحي يحتاج إلى الإنترنت",R.drawable.p128_listen,{sheet=""}){
        P130Section{
            Text("إذاعة القرآن الكريم من القاهرة",fontSize=20.sp,color=Green,fontWeight=FontWeight.Bold)
            Text("الاستماع من المصدر الرسمي خارج التطبيق حتى يتوفر رابط بث مصرح بدمجه.")
            Button(onClick={external("https://play.google.com/store/apps/details?id=com.mcit.holyquranradio")},modifier=Modifier.fillMaxWidth(),colors=ButtonDefaults.buttonColors(containerColor=Green)){Text("فتح المصدر الرسمي")}
        }
    }
''')
section('    if(removeItem>0) AlertDialog','    Dialog(onDismissRequest=onClose','''    if(removeItem>0) AlertDialog(onDismissRequest={removeItem=0},title={Text("حذف التسجيل المحفوظ؟")},text={Text("سيحتاج تشغيل هذه السورة مجددًا إلى الإنترنت.")},confirmButton={TextButton(onClick={
        if (!(P52SurahAudio.isActive && P52SurahAudio.reciter.id==storageReciter.id)) P91OfflineAudio.removeSaved(c,storageReciter.surahUrl(removeItem))
        removeItem=0;revision++
    }){Text("حذف")}},dismissButton={TextButton(onClick={removeItem=0}){Text("إلغاء")}})
    if(sheet=="saved")P130Panel("التسجيلات المحفوظة","استمع دون إنترنت وأدر مساحة هاتفك",R.drawable.p128_words,{sheet="";revision++}){
        P130Section {
            Text("المساحة المستخدمة على الهاتف",color=Green,fontWeight=FontWeight.Bold)
            Text("%.1f MB".format(totalSaved/1048576.0),color=Green,fontSize=26.sp,fontWeight=FontWeight.ExtraBold)
            Text("اختر القارئ لعرض تسجيلاته.")
            var storagePicker by remember{mutableStateOf(false)}
            if(storagePicker)P55ReciterPicker({storagePicker=false}){savedReciterFilter=it.id;storagePicker=false}
            OutlinedButton(onClick={storagePicker=true},modifier=Modifier.fillMaxWidth()){Text(storageReciter.name+" ▾")}
        }
        if(storageFiles.isEmpty())P130Section{Text("لا توجد سور محفوظة لهذا القارئ.")}
        storageFiles.forEach{(s,bytes)->
            P130Section{
                Text(s.name,color=Green,fontWeight=FontWeight.Bold,fontSize=18.sp)
                Text("%.1f MB".format(bytes/1048576.0)+" • محفوظة محليًا",fontSize=13.sp)
                Row(horizontalArrangement=Arrangement.spacedBy(8.dp)){
                    Button(onClick={
                        P52SurahAudio.stop();P52SurahAudio.selectReciter(c,storageReciter.id)
                        P52SurahAudio.play(c,listOf(s.number),resume=true,cacheFirst=true)
                        sheet="";revision++
                    },modifier=Modifier.weight(1f),colors=ButtonDefaults.buttonColors(containerColor=Green)){Text("استماع")}
                    OutlinedButton(enabled=!(P52SurahAudio.isActive && P52SurahAudio.reciter.id==storageReciter.id),onClick={removeItem=s.number},modifier=Modifier.weight(1f)){Text("حذف")}
                }
            }
        }
    }
''')
replace('Column(Modifier.fillMaxSize().statusBarsPadding()){','Column(Modifier.fillMaxSize().statusBarsPadding()){')
replace('height(28.dp)){','height(23.dp)){')
replace('IconButton(onClick={all=true;query=""})','IconButton(onClick={searchFocus.requestFocus()})')
replace('fontSize=21.sp,fontWeight=FontWeight.Bold,color=Color.White','fontSize=19.sp,fontWeight=FontWeight.Bold,color=Color.White')
replace('modifier=Modifier.fillMaxWidth(),shape=RoundedCornerShape(22.dp))','modifier=Modifier.fillMaxWidth().focusRequester(searchFocus),shape=RoundedCornerShape(22.dp))')
replace('P129PhotoCard("استمع للمصحف كاملًا","جميع السور المتاحة بصوت القارئ",R.drawable.p128_listen,Modifier.fillMaxWidth(),88){start(available.map{it.number})}','P129PhotoCard(if(r.availableSurahs==null)"استمع للمصحف كاملًا" else "استمع للتسجيلات المتاحة","بصوت القارئ المختار",R.drawable.p128_listen,Modifier.fillMaxWidth(),92){start(available.map{it.number})}')
replace('TextButton(onClick={withConsent(onAdvanced)})','TextButton(onClick={onAdvanced()})')
replace('IconButton(onClick={start(listOf(s.number),true)},modifier=Modifier.size(34.dp))','IconButton(onClick={start(listOf(s.number),true)},modifier=Modifier.size(40.dp))')
replace('Text(s.name,color=Green,fontWeight=FontWeight.Bold,fontSize=13.sp,maxLines=1','Text(s.name,color=Green,fontWeight=FontWeight.Bold,fontSize=14.sp,maxLines=1')
replace('Text(s.number.toString()+" • "+s.ayahs+" آية",fontSize=10.sp','Text(s.number.toString()+" • "+s.ayahs+" آية",fontSize=11.sp')
replace('IconButton(onClick={P129ListenState.favorite(c,r.id,s.number);revision++},modifier=Modifier.size(29.dp))','IconButton(onClick={P129ListenState.favorite(c,r.id,s.number);revision++},modifier=Modifier.size(37.dp))')
replace('''P129PhotoCard("الختمة الصوتية","ورد الاستماع",R.drawable.p128_read,Modifier.weight(1f),100){if(r.availableSurahs!=null)error="اختر قارئًا لديه المصحف كاملًا." else if(follow)error="الختمة الصوتية تسجل اكتمال السور في وضع الاستماع العادي." else sheet="plan"}''','''P129PhotoCard("الختمة الصوتية","ورد يومي",R.drawable.p128_read,Modifier.weight(1f),116){sheet="plan"}''')
replace('R.drawable.p128_continue,Modifier.weight(1f),100','R.drawable.p128_continue,Modifier.weight(1f),116')
replace('R.drawable.p128_recite,Modifier.weight(1f),100','R.drawable.p128_recite,Modifier.weight(1f),116')
replace('R.drawable.p128_words,Modifier.weight(1f),76){sheet="saved"}','R.drawable.p128_words,Modifier.weight(1f),76){savedReciterFilter=r.id;sheet="saved"}')
section('                    if(P52SurahAudio.isActive){','                    P53BottomNav','''                    if(P52SurahAudio.isActive){
                        Surface(color=Deep,shape=RoundedCornerShape(topStart=20.dp,topEnd=20.dp),border=BorderStroke(1.dp,Gold),modifier=Modifier.fillMaxWidth()){
                            Column(Modifier.padding(horizontal=12.dp,vertical=6.dp)){
                                Row(verticalAlignment=Alignment.CenterVertically){
                                    Image(painterResource(R.drawable.p128_continue),null,Modifier.size(43.dp).clip(RoundedCornerShape(9.dp)),contentScale=ContentScale.Crop)
                                    Spacer(Modifier.width(8.dp))
                                    Column(Modifier.weight(1f)){
                                        Text(P52SurahAudio.currentSurah?.let{P52SurahAudio.itemTitle(it)}?: "",color=Color.White,fontWeight=FontWeight.Bold,fontSize=16.sp,maxLines=1,overflow=TextOverflow.Ellipsis)
                                        Text(P52SurahAudio.reciter.name,color=Gold,fontSize=12.sp,maxLines=1,overflow=TextOverflow.Ellipsis)
                                    }
                                    IconButton(onClick={sheet="sleep"}){Icon(Icons.Rounded.Timer,"مؤقت النوم",tint=Gold)}
                                    IconButton(onClick={P52SurahAudio.stop();revision++}){Icon(Icons.Rounded.Close,"إيقاف",tint=Color.White)}
                                }
                                val dur=P52SurahAudio.p129Duration
                                val progress=P52SurahAudio.p129DownloadProgress
                                if(progress>=0){
                                    LinearProgressIndicator(progress={progress/100f},modifier=Modifier.fillMaxWidth(),color=Gold,trackColor=Green)
                                    Text("حفظ التلاوة: "+progress+"% • أول مرة فقط",color=Gold,fontSize=12.sp)
                                } else if(dur>0 && (P52SurahAudio.currentSurah?:0)<P52SurahAudio.AYAH_BASE){
                                    var drag by remember{mutableStateOf<Float?>(null)}
                                    val position=P52SurahAudio.p129Position.toFloat().coerceIn(0f,dur.toFloat())
                                    Slider(value=(drag?:position).coerceIn(0f,dur.toFloat()),onValueChange={drag=it},onValueChangeFinished={drag?.let{P52SurahAudio.p129Seek(it.toInt())};drag=null},valueRange=0f..dur.toFloat(),modifier=Modifier.height(30.dp),colors=SliderDefaults.colors(thumbColor=Gold,activeTrackColor=Gold))
                                    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween){Text(clock(P52SurahAudio.p129Position),color=Color.White,fontSize=12.sp);Text(clock(dur),color=Color.White,fontSize=12.sp)}
                                }
                                Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.Center,verticalAlignment=Alignment.CenterVertically){
                                    IconButton(onClick={picker=true}){Icon(Icons.Rounded.SwapHoriz,"تغيير القارئ",tint=Gold)}
                                    IconButton(onClick={P52SurahAudio.previous()}){Icon(Icons.Rounded.SkipPrevious,"السابق",tint=Color.White,modifier=Modifier.size(27.dp))}
                                    Surface(onClick={P52SurahAudio.togglePause()},modifier=Modifier.size(49.dp),color=Gold,shape=RoundedCornerShape(50)){
                                        Box(contentAlignment=Alignment.Center){if(P52SurahAudio.isLoading)CircularProgressIndicator(Modifier.size(25.dp),color=Green,strokeWidth=2.dp) else Icon(if(P52SurahAudio.isPlaying)Icons.Rounded.Pause else Icons.Rounded.PlayArrow,"تشغيل أو إيقاف",tint=Green,modifier=Modifier.size(33.dp))}
                                    }
                                    IconButton(onClick={P52SurahAudio.next()}){Icon(Icons.Rounded.SkipNext,"التالي",tint=Color.White,modifier=Modifier.size(27.dp))}
                                }
                                if(P52SurahAudio.sleepMinutes>0)Text("مؤقت النوم: "+P52SurahAudio.sleepMinutes+" دقيقة",color=Gold,fontSize=12.sp)
                                P52SurahAudio.message?.let{Text(it,color=Gold,fontSize=12.sp)}
                            }
                        }
                    }
''')
section('@Composable\nprivate fun P129PhotoCard','', '') if False else None
i=t.index('@Composable\nprivate fun P129PhotoCard')
t=t[:i]+'''@Composable
private fun P129PhotoCard(title:String,subtitle:String,photo:Int,modifier:Modifier,height:Int,action:()->Unit){
    Surface(onClick=action,modifier=modifier.height(height.dp),color=Color(0xFFFFFCF5),shape=RoundedCornerShape(15.dp),border=BorderStroke(1.dp,Edge),shadowElevation=1.dp){
        if(height>=110){
            Column(Modifier.fillMaxSize().padding(5.dp),horizontalAlignment=Alignment.CenterHorizontally){
                Image(painterResource(photo),null,Modifier.fillMaxWidth().weight(1f).clip(RoundedCornerShape(10.dp)),contentScale=ContentScale.Fit)
                Spacer(Modifier.height(4.dp))
                Text(title,color=Green,fontWeight=FontWeight.ExtraBold,fontSize=13.sp,lineHeight=16.sp,maxLines=2,textAlign=TextAlign.Center)
                Text(subtitle,color=Color.DarkGray,fontSize=11.sp,maxLines=1)
            }
        } else {
            Row(Modifier.fillMaxSize().padding(6.dp),verticalAlignment=Alignment.CenterVertically){
                Image(painterResource(photo),null,Modifier.width(if(height>=90)102.dp else 57.dp).fillMaxHeight().clip(RoundedCornerShape(10.dp)),contentScale=ContentScale.Fit)
                Spacer(Modifier.width(8.dp))
                Column(Modifier.weight(1f)){
                    Text(title,color=Green,fontWeight=FontWeight.ExtraBold,fontSize=if(height>=90)20.sp else 14.sp,lineHeight=23.sp,maxLines=2)
                    Text(subtitle,color=Color.DarkGray,fontSize=12.sp,maxLines=2,lineHeight=15.sp)
                }
                Icon(Icons.Rounded.PlayCircle,null,tint=Green,modifier=Modifier.size(if(height>=90)34.dp else 20.dp))
            }
        }
    }
}

@Composable
private fun P130Section(content:@Composable ColumnScope.()->Unit){
    Surface(shape=RoundedCornerShape(17.dp),color=Color.White,border=BorderStroke(1.dp,Edge),modifier=Modifier.fillMaxWidth()){
        Column(Modifier.padding(14.dp),verticalArrangement=Arrangement.spacedBy(9.dp),content=content)
    }
}
@Composable
private fun P130Panel(title:String,subtitle:String,photo:Int,onBack:()->Unit,content:@Composable ColumnScope.()->Unit){
    Dialog(onDismissRequest=onBack,properties=DialogProperties(usePlatformDefaultWidth=false)){
        CompositionLocalProvider(LocalLayoutDirection provides LayoutDirection.Rtl){
            Surface(Modifier.fillMaxSize(),color=Paper){
                Column(Modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding()){
                    Row(Modifier.fillMaxWidth().background(Deep).padding(10.dp),verticalAlignment=Alignment.CenterVertically){
                        IconButton(onClick=onBack){Icon(Icons.Rounded.ChevronRight,"رجوع",tint=Color.White)}
                        Text(title,Modifier.weight(1f),color=Color.White,fontWeight=FontWeight.Bold,fontSize=21.sp)
                    }
                    Column(Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(13.dp),verticalArrangement=Arrangement.spacedBy(12.dp)){
                        Row(Modifier.fillMaxWidth().background(Color(0xFFEDE6D3),RoundedCornerShape(16.dp)).padding(9.dp),verticalAlignment=Alignment.CenterVertically){
                            Image(painterResource(photo),null,Modifier.size(76.dp).clip(RoundedCornerShape(12.dp)),contentScale=ContentScale.Fit)
                            Spacer(Modifier.width(10.dp))
                            Text(subtitle,Modifier.weight(1f),color=Green,fontSize=18.sp,fontWeight=FontWeight.Bold)
                        }
                        content()
                    }
                    OutlinedButton(onClick=onBack,modifier=Modifier.fillMaxWidth().padding(12.dp).height(46.dp)){Text("رجوع إلى الاستماع",color=Green)}
                }
            }
        }
    }
}
'''
p.write_text(t)

# P130 second audit: cache exactly one audio file on the explicit listening path,
# including isolated ayah recordings, while retaining legacy Hifz behavior.
edit(q+'P52SurahAudio.kt',[
('    private fun p129CancelDownload() {','''    private fun p130Acquire(ctx:Context,item:Int,url:String):Boolean {
        if(P91OfflineAudio.saved(ctx,url)!=null || p129AttemptedUrl==url) return false
        p129AttemptedUrl=url
        releasePlayer()
        isPlaying=false
        isLoading=true
        p129DownloadProgress=0
        ensureSession(ctx)
        publishState()
        refreshNotification()
        val token=prepToken
        p129Download=offlineScope.launch {
            val file=runCatching { P91OfflineAudio.acquire(ctx,url) { p129DownloadProgress=it } }.getOrNull()
            main.post {
                if(token==prepToken && currentSurah==item) {
                    p129Download=null
                    p129DownloadProgress=-1
                    if(file==null)message="تعذّر الحفظ المحلي؛ سيتم محاولة التشغيل عبر الإنترنت."
                    prepareCurrent()
                }
            }
        }
        return true
    }
    private fun p129CancelDownload() {'''),
('        if (P91OfflineAudio.saved(ctx, segUrl) == null && segWaitUrls.add(segUrl)) {','''        if(p129CacheFirst && p130Acquire(ctx,item,segUrl)) return true
        if (!p129CacheFirst && P91OfflineAudio.saved(ctx, segUrl) == null && segWaitUrls.add(segUrl)) {'''),
('        if(!p129CacheFirst) P64AyahCache.prefetch(url)\n        val localVerse','''        if(p129CacheFirst) app?.let { P91OfflineAudio.saved(it,url) }?.let { return it.absolutePath }
        if(!p129CacheFirst) P64AyahCache.prefetch(url)
        val localVerse'''),
('        if (trySegment(ctx, surah)) return\n        prefetchAhead()\n        releasePlayer()','''        if (trySegment(ctx, surah)) return
        if(p129CacheFirst && surah>=AYAH_BASE) {
            val url=urlFor(reciter,surah)
            if(P64AyahCache.cached(url)==null && p130Acquire(ctx,surah,url))return
        }
        if(!p129CacheFirst) prefetchAhead()
        releasePlayer()'''),
('        if(!p129CacheFirst) prefetchAhead()\n        releaseNext()\n        val item','        if(p129CacheFirst){releaseNext();return}\n        prefetchAhead()\n        releaseNext()\n        val item'),
('override fun onSeekTo(pos: Long) { runCatching { player?.seekTo(pos.toInt()) }; publishState() }','override fun onSeekTo(pos: Long) { if(p130PlanStart<0 && !isLoading){ runCatching { player?.seekTo(pos.toInt()) }; publishState() } }')
])
# Give the full-Mushaf hero a distinct dark, gold-trimmed look instead of all cards looking alike.
edit(ui+'P129ListenHub.kt',[
('Surface(onClick=action,modifier=modifier.height(height.dp),color=Color(0xFFFFFCF5),shape=RoundedCornerShape(15.dp),border=BorderStroke(1.dp,Edge),shadowElevation=1.dp){','''val hero=height in 90..109
    Surface(onClick=action,modifier=modifier.height(height.dp),color=if(hero)Deep else Color(0xFFFFFCF5),shape=RoundedCornerShape(15.dp),border=BorderStroke(1.dp,if(hero)Gold else Edge),shadowElevation=1.dp){'''),
('Text(title,color=Green,fontWeight=FontWeight.ExtraBold,fontSize=if(height>=90)20.sp else 14.sp,lineHeight=23.sp,maxLines=2)','Text(title,color=if(hero)Color.White else Green,fontWeight=FontWeight.ExtraBold,fontSize=if(hero)19.sp else 14.sp,lineHeight=22.sp,maxLines=2)'),
('Text(subtitle,color=Color.DarkGray,fontSize=12.sp,maxLines=2,lineHeight=15.sp)','Text(subtitle,color=if(hero)Gold else Color.DarkGray,fontSize=12.sp,maxLines=2,lineHeight=15.sp)'),
('Icon(Icons.Rounded.PlayCircle,null,tint=Green,modifier=Modifier.size(if(height>=90)34.dp else 20.dp))','Icon(Icons.Rounded.PlayCircle,null,tint=if(hero)Gold else Green,modifier=Modifier.size(if(hero)34.dp else 20.dp))'),
('IconButton(onClick={searchFocus.requestFocus()})','IconButton(onClick={runCatching{searchFocus.requestFocus()};all=true})')
])


# A dedicated JVM policy test covers every supported plan length, including 365 days.
test=root/'app/src/test/java/com/ab/khatma/quran/P130ListenPlanTest.kt'
assert not test.exists()
test.write_text('''package com.ab.khatma.quran

import org.junit.Assert.*
import org.junit.Test

class P130ListenPlanTest {
    @Test fun everySupportedDurationHasExactCoverageAndBalancedWards() {
        for(days in 1..365) {
            var p=0
            val lengths=mutableListOf<Int>()
            while(p<6236){
                val end=P129ListenState.verseEnd(days,p,6236)
                assertTrue("strictly advancing",end>p && end<=6236)
                lengths.add(end-p)
                p=end
            }
            assertEquals(days,lengths.size)
            assertEquals(6236,lengths.sum())
            assertTrue(lengths.maxOrNull()!!-lengths.minOrNull()!!<=1)
        }
    }
    @Test fun resumeWithinWardDoesNotStartAnotherWard() {
        val end=P129ListenState.verseEnd(30,0,6236)
        assertEquals(end,P129ListenState.verseEnd(30,end-1,6236))
        assertTrue(P129ListenState.verseEnd(30,end,6236)>end)
        assertEquals(6236,P129ListenState.verseEnd(30,6236,6236))
    }
}
''')
edit(ui+'P129ListenHub.kt',[
('Button(onClick={external("https://play.google.com/store/apps/details?id=com.mcit.holyquranradio")},modifier=Modifier.fillMaxWidth(),colors=ButtonDefaults.buttonColors(containerColor=Green)){Text("فتح المصدر الرسمي")}','''Button(onClick={external("https://misrquran.gov.eg")},modifier=Modifier.fillMaxWidth(),colors=ButtonDefaults.buttonColors(containerColor=Green)){Text("فتح موقع البث الرسمي")}
            OutlinedButton(onClick={external("https://play.google.com/store/apps/details?id=com.mcit.holyquranradio")},modifier=Modifier.fillMaxWidth()){Text("التطبيق الرسمي")}''')
])

print("P130 focused patch applied; original Mushaf files not edited")
