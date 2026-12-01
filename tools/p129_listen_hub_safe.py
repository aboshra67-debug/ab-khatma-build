from pathlib import Path
import sys
root=Path(sys.argv[1])
src=root/'app/src/main/java/com/ab/khatma'
def edit(path,changes):
    p=root/path
    s=p.read_text()
    for old,new in changes:
        assert s.count(old)==1, (path,old[:120],s.count(old))
        s=s.replace(old,new,1)
    p.write_text(s)
edit('app/build.gradle.kts',[('versionCode = 155','versionCode = 156'),('0.19.128-p128-mushaf-smart-reading-safe','0.19.129-p129-listen-hub-safe')])
hub='app/src/main/java/com/ab/khatma/ui/screens/P108MushafUi.kt'
edit(hub,[
('onReciter={pickReciter=true})','onReciter=null)'),
('heightIn(min=145.dp)','heightIn(min=90.dp)'),
('height(88.dp).clip(RoundedCornerShape(15.dp))','height(47.dp).clip(RoundedCornerShape(11.dp))'),
('Spacer(Modifier.height(5.dp))','Spacer(Modifier.height(2.dp))'),
('fontSize=15.sp,maxLines=2,textAlign=TextAlign.Center','fontSize=13.sp,maxLines=1,textAlign=TextAlign.Center'),
('fontSize=11.sp,maxLines=2,overflow=TextOverflow.Ellipsis,textAlign=TextAlign.Center','fontSize=10.sp,maxLines=1,overflow=TextOverflow.Ellipsis,textAlign=TextAlign.Center'),
('heightIn(min=100.dp)','heightIn(min=52.dp)'),
('width=116.dp,height=88.dp','width=70.dp,height=43.dp'),
('height(86.dp).padding','height(59.dp).padding'),
('size(width=61.dp,height=76.dp)','size(width=44.dp,height=48.dp)'),
('height(48.dp)) {','height(30.dp)) {'),
('Spacer(Modifier.height(13.dp))','Spacer(Modifier.height(5.dp))'),
('verticalArrangement=Arrangement.spacedBy(10.dp)) {','verticalArrangement=Arrangement.spacedBy(5.dp)) {'),
('horizontalArrangement=Arrangement.spacedBy(10.dp)) {','horizontalArrangement=Arrangement.spacedBy(6.dp)) {')
])
q='app/src/main/java/com/ab/khatma/ui/screens/QuranScreen.kt'
edit(q,[
('var p55Picker by remember { mutableStateOf(false) }','var p55Picker by remember { mutableStateOf(false) }\n    var p129ListenHub by remember { mutableStateOf(false) }'),
('    if (p55Picker) P55SurahPicker(','''    if (p129ListenHub) P129ListenHub(
        surahs = repo.surahs().map { s -> P55SurahInfo(s.index, s.name, s.ayahs, repo.surahPageRange(s.index).let { it.last-it.first+1 }) },
        onClose = { p129ListenHub = false },
        onHome = { p129ListenHub = false; onHome() },
        onAdvanced = { p129ListenHub = false; p55Picker = true },
        onFollow = { list, resume ->
            val r = P52SurahAudio.savedReciter
            val codes = list.flatMap { s ->
                val n = repo.surahs().firstOrNull { it.index == s }?.ayahs ?: 0
                (1..n).map { a -> P52SurahAudio.ayahCode(s,a) }
            }
            if (codes.isNotEmpty() && r.ayahFolder != null) {
                val last = if (resume) P129ListenState.lastItem(listenContext, r.id) else 0
                val at = codes.indexOf(last).coerceAtLeast(0)
                P52SurahAudio.play(listenContext, codes, start=at, cacheFirst=true)
                P52SurahAudio.followReader = true
                p129ListenHub = false
                val s = (codes[at]-P52SurahAudio.AYAH_BASE)/1000
                onOpenSurah(s)
            }
        }
    )
    if (p55Picker) P55SurahPicker('''),
('onDismiss = { p55Picker = false },\n        onPlay = { list -> P52SurahAudio.play(listenContext, list); p55Picker = false },','onDismiss = { p55Picker = false; p129ListenHub = true },\n        onPlay = { list -> P52SurahAudio.play(listenContext, list, cacheFirst=true); p55Picker = false; p129ListenHub = true },'),
('onListen = { p55Picker = true },','onListen = { p129ListenHub = true },')
])
audio='app/src/main/java/com/ab/khatma/quran/P52SurahAudio.kt'
edit(audio,[
('    private var resumeFirst = false','''    private var resumeFirst = false
    private var p129CacheFirst = false
    private var p129AttemptedUrl: String? = null
    private var p129Download: kotlinx.coroutines.Job? = null
    var p129Position by mutableIntStateOf(0)
        private set
    var p129Duration by mutableIntStateOf(0)
        private set
    var p129DownloadProgress by mutableIntStateOf(-1)
        private set
    fun p129Seek(ms: Int) {
        if (isLoading || currentSurah?.let { it >= AYAH_BASE } != false) return
        player?.let { runCatching { it.seekTo(ms.coerceIn(0,p129Duration.coerceAtLeast(0))) } }
        publishState()
    }
    fun p129SavedPosition(item: Int): Int = savedPos(item)
    fun p129Sleep(minutes: Int) {
        main.removeCallbacks(sleepRunnable)
        sleepMinutes = minutes.coerceIn(0,720)
        if (sleepMinutes > 0) main.postDelayed(sleepRunnable,sleepMinutes*60_000L)
        refreshNotification()
    }
    private fun p129CancelDownload() {
        p129Download?.cancel()
        p129Download = null
        p129DownloadProgress = -1
    }'''),
('resume: Boolean = false, gapAfterAyahMs: Int = 0) {','resume: Boolean = false, gapAfterAyahMs: Int = 0, cacheFirst: Boolean = false) {\n        p129CancelDownload()\n        p129CacheFirst = cacheFirst\n        p129AttemptedUrl = null'),
('            // Do not delay the foreground MediaPlayer on its first play.','            if (p129CacheFirst) return url\n            // Do not delay the foreground MediaPlayer on its first play.'),
('        prepToken += 1\n        if (trySegment(ctx, surah)) return','''        prepToken += 1
        p129CancelDownload()
        if (p129CacheFirst && surah in 1..114) {
            val url = reciter.surahUrl(surah)
            if (P91OfflineAudio.saved(ctx,url) == null && p129AttemptedUrl != url) {
                p129AttemptedUrl = url
                releasePlayer()
                isPlaying = false
                isLoading = true
                p129DownloadProgress = 0
                ensureSession(ctx)
                publishState()
                refreshNotification()
                val token = prepToken
                p129Download = offlineScope.launch {
                    val file = runCatching { P91OfflineAudio.acquire(ctx,url) { p129DownloadProgress = it } }.getOrNull()
                    main.post {
                        if (token == prepToken && currentSurah == surah) {
                            p129Download = null
                            p129DownloadProgress = -1
                            if (file == null) message = "تعذّر الحفظ المحلي؛ سيتم محاولة الاستماع عبر الإنترنت."
                            prepareCurrent()
                        }
                    }
                }
                return
            }
        }
        if (trySegment(ctx, surah)) return'''),
('    fun stop() {\n        cancelTeachingWait()','    fun stop() {\n        prepToken += 1\n        p129CancelDownload()\n        p129AttemptedUrl = null\n        cancelTeachingWait()'),
('        val pos = runCatching { p.currentPosition }.getOrDefault(0)\n        if (pos < 2000) return','''        val pos = runCatching { p.currentPosition }.getOrDefault(0)
        if (p129CacheFirst) P129ListenState.record(app ?: return,reciter.id,item,pos)
        if (pos < 2000) return'''),
('        if (item >= AYAH_BASE || sampleReciterId != null || isLoading) return','''        if (sampleReciterId != null || isLoading) return
        if (item >= AYAH_BASE) {
            if (p129CacheFirst && isPlaying) app?.let { P129ListenState.record(it,reciter.id,item,0) }
            return
        }'''),
('    private fun publishState() {\n        savePos()','''    private fun publishState() {
        p129Position = if (!isLoading) runCatching { player?.currentPosition ?: 0 }.getOrDefault(0) else 0
        p129Duration = if (!isLoading) runCatching { player?.duration ?: 0 }.getOrDefault(0).coerceAtLeast(0) else 0
        savePos()'''),
('                    if (surah < AYAH_BASE) clearPos(surah)','                    if (surah < AYAH_BASE) {\n                        if (p129CacheFirst) P129ListenState.completed(ctx,r.id,surah)\n                        clearPos(surah)\n                    }')
])
# avoid accidentally offering a different voice when verse-level playback is unavailable in the new module.
new=src/'quran/P129ListenState.kt'
new.write_text('''package com.ab.khatma.quran

import android.content.Context
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Intent
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.work.Worker
import androidx.work.WorkerParameters
import androidx.work.WorkManager
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.workDataOf
import com.ab.khatma.MainActivity
import java.util.Calendar
import java.util.concurrent.TimeUnit

object P129ListenState {
    private fun p(c:Context)=c.getSharedPreferences("p129_listen",Context.MODE_PRIVATE)
    fun confirmed(c:Context,id:String)=p(c).getBoolean("consent_"+id,false)
    fun confirm(c:Context,id:String){ p(c).edit().putBoolean("consent_"+id,true).apply() }
    fun record(c:Context,id:String,item:Int,pos:Int){
        if(item<=0) return
        val old=p(c)
        if(old.getInt("last_"+id,0)==item && kotlin.math.abs(old.getInt("ms_"+id,0)-pos)<5000) return
        old.edit().putInt("last_"+id,item).putInt("ms_"+id,pos).apply()
    }
    fun lastItem(c:Context,id:String)=p(c).getInt("last_"+id,0)
    fun lastMs(c:Context,id:String)=p(c).getInt("ms_"+id,0)
    fun favorites(c:Context,id:String)=p(c).getStringSet("f_"+id,emptySet())!!.mapNotNull{it.toIntOrNull()}.toSet()
    fun favorite(c:Context,id:String,s:Int){
        val old=favorites(c,id)
        val next=if(s in old) old-s else old+s
        p(c).edit().putStringSet("f_"+id,next.map{it.toString()}.toSet()).apply()
    }
    fun planDays(c:Context,id:String)=p(c).getInt("days_"+id,0)
    fun planDone(c:Context,id:String)=p(c).getStringSet("done_"+id,emptySet())!!.mapNotNull{it.toIntOrNull()}.toSet()
    fun startPlan(c:Context,id:String,days:Int){
        p(c).edit().putInt("days_"+id,days).putLong("started_"+id,System.currentTimeMillis()).putStringSet("done_"+id,emptySet()).apply()
    }
    fun completed(c:Context,id:String,s:Int){
        if(planDays(c,id)<=0 || s !in 1..114)return
        p(c).edit().putStringSet("done_"+id,(planDone(c,id)+s).map{it.toString()}.toSet()).apply()
    }
    fun daily(c:Context,id:String):List<Int>{
        val days=planDays(c,id).coerceAtLeast(1)
        val count=(114+days-1)/days
        return (1..114).filter{it !in planDone(c,id)}.take(count)
    }
    fun schedule(c:Context,id:String,s:Int,h:Int,m:Int,weekly:Boolean){
        val now=Calendar.getInstance()
        val next=(now.clone() as Calendar).apply{
            set(Calendar.HOUR_OF_DAY,h);set(Calendar.MINUTE,m);set(Calendar.SECOND,0);set(Calendar.MILLISECOND,0)
            if(weekly){while(get(Calendar.DAY_OF_WEEK)!=Calendar.FRIDAY || timeInMillis<=now.timeInMillis) add(Calendar.DATE,1)}
            else if(timeInMillis<=now.timeInMillis)add(Calendar.DATE,1)
        }
        val req=PeriodicWorkRequestBuilder<P129ListenReminder>(if(weekly) 7L else 1L,TimeUnit.DAYS)
            .setInitialDelay((next.timeInMillis-now.timeInMillis).coerceAtLeast(0),TimeUnit.MILLISECONDS)
            .setInputData(workDataOf("reciter" to id,"surah" to s)).build()
        WorkManager.getInstance(c).enqueueUniquePeriodicWork("p129_listen_reminder",ExistingPeriodicWorkPolicy.UPDATE,req)
        p(c).edit().putString("schedule",P52Reciters.byId(id).name+" - "+h.toString().padStart(2,'0')+":"+m.toString().padStart(2,'0')+(if(weekly)" الجمعة" else " يوميًا")).apply()
    }
    fun scheduleText(c:Context)=p(c).getString("schedule","")?: ""
    fun cancel(c:Context){
        WorkManager.getInstance(c).cancelUniqueWork("p129_listen_reminder")
        p(c).edit().remove("schedule").apply()
    }
}

class P129ListenReminder(c:Context,params:WorkerParameters):Worker(c,params){
    override fun doWork():Result{
        val c=applicationContext
        val nm=c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        val channel="p129_listen_reminders"
        if(Build.VERSION.SDK_INT>=26)nm.createNotificationChannel(NotificationChannel(channel,"جدولة الاستماع",NotificationManager.IMPORTANCE_DEFAULT))
        val pi=PendingIntent.getActivity(c,12955,Intent(c,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP),PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        val r=P52Reciters.byId(inputData.getString("reciter"))
        val s=inputData.getInt("surah",1)
        val n=NotificationCompat.Builder(c,channel).setSmallIcon(android.R.drawable.ic_media_play)
            .setContentTitle("حان موعد الاستماع للقرآن").setContentText("السورة "+s+" بصوت "+r.name)
            .setContentIntent(pi).setAutoCancel(true).build()
        if(NotificationManagerCompat.from(c).areNotificationsEnabled()) runCatching{nm.notify(12955,n)}
        return Result.success()
    }
}
''')
# correct cross-file import (QuranScreen currently imports quran classes explicitly).
p=src/'ui/screens/QuranScreen.kt'
t=p.read_text()
assert 'import com.ab.khatma.quran.P52SurahAudio' in t
t=t.replace('import com.ab.khatma.quran.P52SurahAudio','import com.ab.khatma.quran.P129ListenState\nimport com.ab.khatma.quran.P52SurahAudio',1)
p.write_text(t)
# Numeric search accepts Arabic and Persian digits in the existing advanced picker.
edit('app/src/main/java/com/ab/khatma/ui/screens/P56SurahPicker.kt',[
('val q = p55Normalize(query)','val q = p55Normalize(query).map { c -> c.digitToIntOrNull()?.let { (48+it).toChar() } ?: c }.joinToString("")')
])
new=src/'ui/screens/P129ListenHub.kt'
new.write_text('''package com.ab.khatma.ui.screens

import android.content.Context
import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.horizontalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import com.ab.khatma.R
import com.ab.khatma.quran.P52SurahAudio
import com.ab.khatma.quran.P129ListenState
import com.ab.khatma.media.P91OfflineAudio

private val Green=Color(0xFF064D3B)
private val Deep=Color(0xFF003C2F)
private val Gold=Color(0xFFE4B65C)
private val Paper=Color(0xFFFCF8EF)
private val Edge=Color(0xFFE4D5B7)
private fun clock(ms:Int):String{
    val s=ms.coerceAtLeast(0)/1000
    return "%02d:%02d".format(s/60,s%60)
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
internal fun P129ListenHub(surahs:List<P55SurahInfo>,onClose:()->Unit,onHome:()->Unit,onAdvanced:()->Unit,onFollow:(List<Int>,Boolean)->Unit){
    val c=LocalContext.current
    LaunchedEffect(Unit){P52SurahAudio.init(c)}
    val r=P52SurahAudio.savedReciter
    var query by remember{mutableStateOf("")}
    var follow by remember{mutableStateOf(false)}
    var picker by remember{mutableStateOf(false)}
    var all by remember{mutableStateOf(false)}
    var favoritesOnly by remember{mutableStateOf(false)}
    var downloadedOnly by remember{mutableStateOf(false)}
    var revision by remember{mutableIntStateOf(0)}
    var sheet by remember{mutableStateOf("")}
    var error by remember{mutableStateOf("")}
    var pending by remember{mutableStateOf<(() -> Unit)?>(null)}
    var days by remember{mutableStateOf("30")}
    var hours by remember{mutableStateOf("20")}
    var minutes by remember{mutableStateOf("00")}
    var weekly by remember{mutableStateOf(false)}
    var scheduleSurah by remember{mutableStateOf("18")}
    val available=remember(r.id,surahs){surahs.filter{r.canRead(it.number)}}
    val normalized=p55Normalize(query).map{it.digitToIntOrNull()?.let{n->(48+n).toChar()}?:it}.joinToString("")
    val favs=remember(r.id,revision){P129ListenState.favorites(c,r.id)}
    val saved=remember(r.id,revision){available.filter{P91OfflineAudio.saved(c,r.surahUrl(it.number))!=null}.map{it.number}.toSet()}
    val shown=available.filter{(normalized.isBlank()||p55Normalize(it.name).contains(normalized)||it.number.toString()==normalized)&&(!favoritesOnly||it.number in favs)&&(!downloadedOnly||it.number in saved)}
    val last=remember(r.id,revision,P52SurahAudio.currentSurah,P52SurahAudio.isActive){P129ListenState.lastItem(c,r.id)}
    val lastSurah=if(last>=P52SurahAudio.AYAH_BASE)(last-P52SurahAudio.AYAH_BASE)/1000 else last
    fun withConsent(action:()->Unit){
        if(P129ListenState.confirmed(c,r.id))action() else pending=action
    }
    fun start(list:List<Int>,resume:Boolean=false){
        val valid=list.filter(r::canRead)
        if(valid.isEmpty()){error="لا تتوفر السور المختارة بصوت هذا القارئ.";return}
        if(follow && r.ayahFolder==null){error="التظليل غير متاح بدقة لهذا القارئ. اختر الاستماع العادي أو قارئًا يدعم الآيات.";return}
        withConsent{
            if(follow)onFollow(valid,resume)
            else P52SurahAudio.play(c,valid,resume=resume,cacheFirst=true)
            revision++
        }
    }
    fun external(url:String){
        runCatching{c.startActivity(Intent(Intent.ACTION_VIEW,Uri.parse(url)))}.onFailure{error="لا يمكن فتح المصدر على هذا الهاتف."}
    }
    if(picker)P55ReciterPicker({picker=false}){P52SurahAudio.stop();P52SurahAudio.selectReciter(c,it.id);picker=false;revision++}
    pending?.let{action->AlertDialog(onDismissRequest={pending=null},title={Text("الاستماع لأول مرة")},text={Text("سيتم حفظ التلاوة بصوت "+r.name+" على هاتفك عند أول تشغيل إن أمكن، قبل بدء الصوت لتجنب تنزيلها مرتين. التحميل الأول يحتاج إنترنت ومساحة. عند تعذّر الحفظ سيحاول التطبيق التشغيل عبر الإنترنت.")},confirmButton={TextButton(onClick={P129ListenState.confirm(c,r.id);pending=null;action()}){Text("متابعة")}},dismissButton={TextButton(onClick={pending=null}){Text("إلغاء")}})}
    if(error.isNotBlank())AlertDialog(onDismissRequest={error=""},title={Text("تنبيه")},text={Text(error)},confirmButton={TextButton(onClick={error=""}){Text("حسنًا")}})
    if(sheet=="plan")AlertDialog(onDismissRequest={sheet=""},title={Text("الختمة الصوتية")},text={
        Column(verticalArrangement=Arrangement.spacedBy(7.dp)){
            val done=P129ListenState.planDone(c,r.id).size
            val old=P129ListenState.planDays(c,r.id)
            Text(if(old>0)"الخطة الحالية: "+old+" يومًا • "+done+" / 114 سورة مكتملة" else "أنشئ خطة مستقلة للاستماع اليومي.")
            if(old>0)LinearProgressIndicator(progress={done/114f},modifier=Modifier.fillMaxWidth())
            Text("التوزيع حسب عدد السور؛ مدة السور متفاوتة.",fontSize=12.sp)
            OutlinedTextField(days,{days=it.filter(Char::isDigit).take(3)},label={Text("مدة الختمة بالأيام")},singleLine=true)
            Row(horizontalArrangement=Arrangement.spacedBy(5.dp)){listOf(7,15,30).forEach{n->FilterChip(selected=days==n.toString(),onClick={days=n.toString()},label={Text(n.toString())})}}
            if(old>0&&done<114)Button(onClick={sheet="";start(P129ListenState.daily(c,r.id),true)}){Text("استمع للورد التالي")}
        }
    },confirmButton={TextButton(enabled=(days.toIntOrNull()?:0) in 1..365 && r.availableSurahs==null,onClick={P129ListenState.startPlan(c,r.id,days.toInt());sheet="";start(P129ListenState.daily(c,r.id),true)}){Text("بدء خطة جديدة")}},dismissButton={TextButton(onClick={sheet=""}){Text("إغلاق")}})
    if(sheet=="schedule")AlertDialog(onDismissRequest={sheet=""},title={Text("جدولة الاستماع")},text={
        Column(verticalArrangement=Arrangement.spacedBy(5.dp)){
            val old=P129ListenState.scheduleText(c)
            if(old.isNotBlank())Text("التذكير الحالي: "+old)
            Text("تذكير محلي • قد يتأخر حسب توفير البطارية. لا يُشغّل الصوت تلقائيًا.")
            OutlinedTextField(scheduleSurah,{scheduleSurah=it.filter(Char::isDigit).take(3)},label={Text("رقم السورة")},singleLine=true)
            Row(horizontalArrangement=Arrangement.spacedBy(5.dp)){
                OutlinedTextField(hours,{hours=it.filter(Char::isDigit).take(2)},label={Text("الساعة 0–23")},modifier=Modifier.weight(1f),singleLine=true)
                OutlinedTextField(minutes,{minutes=it.filter(Char::isDigit).take(2)},label={Text("الدقيقة")},modifier=Modifier.weight(1f),singleLine=true)
            }
            Row{FilterChip(selected=!weekly,onClick={weekly=false},label={Text("يوميًا")});Spacer(Modifier.width(6.dp));FilterChip(selected=weekly,onClick={weekly=true},label={Text("الجمعة")})}
            if(old.isNotBlank())TextButton(onClick={P129ListenState.cancel(c);sheet=""}){Text("إلغاء التذكير")}
        }
    },confirmButton={TextButton(enabled=(hours.toIntOrNull()?:-1) in 0..23 && (minutes.toIntOrNull()?:-1) in 0..59 && (scheduleSurah.toIntOrNull()?:0) in 1..114 && r.canRead(scheduleSurah.toIntOrNull()?:0),onClick={P129ListenState.schedule(c,r.id,scheduleSurah.toInt(),hours.toInt(),minutes.toInt(),weekly);sheet=""}){Text("حفظ")}},dismissButton={TextButton(onClick={sheet=""}){Text("إغلاق")}})
    if(sheet=="sleep")AlertDialog(onDismissRequest={sheet=""},title={Text("مؤقت النوم")},text={Column{
        listOf(0,15,30,45,60,90,120).forEach{n->TextButton(onClick={P52SurahAudio.p129Sleep(n);sheet=""}){Text(if(n==0)"إلغاء المؤقت" else n.toString()+" دقيقة")}}
    }},confirmButton={TextButton(onClick={sheet=""}){Text("إغلاق")}})
    if(sheet=="heritage")AlertDialog(onDismissRequest={sheet=""},title={Text("نوادر التلاوات والسهرات")},text={Column{
        Text("استمع من المصادر الأصلية. التلاوات الخارجية لا تدعم تظليل الآيات تلقائيًا.")
        TextButton(onClick={external("https://www.sheikhleithy.com/")}){Text("محمد الليثي — موقع الشيخ")}
        TextButton(onClick={external("https://tilawah.net/authors/mhmd-allythy")}){Text("محمد الليثي — شبكة تلاوة")}
        TextButton(onClick={P52SurahAudio.stop();P52SurahAudio.selectReciter(c,"refaat_archive");sheet="";all=true;revision++}){Text("محمد رفعت — التلاوات التراثية المتاحة")}
        Text("باقي تسجيلات السهرات تُضاف عند التحقق من المصدر وحق الاستخدام.",fontSize=12.sp)
    }},confirmButton={TextButton(onClick={sheet=""}){Text("إغلاق")}})
    if(sheet=="radio")AlertDialog(onDismissRequest={sheet=""},title={Text("إذاعة القرآن الكريم")},text={Text("البث المباشر عبر التطبيق الرسمي من القاهرة. يحتاج اتصالًا بالإنترنت؛ لا نخزّن البث الحي.")},confirmButton={TextButton(onClick={external("https://play.google.com/store/apps/details?id=com.mcit.holyquranradio");sheet=""}){Text("فتح التطبيق الرسمي")}},dismissButton={TextButton(onClick={sheet=""}){Text("إغلاق")}})
    if(sheet=="saved")P91SavedAudioDialog(c){sheet="";revision++}
    Dialog(onDismissRequest=onClose,properties=DialogProperties(usePlatformDefaultWidth=false)){
        CompositionLocalProvider(LocalLayoutDirection provides LayoutDirection.Rtl){
            Surface(Modifier.fillMaxSize(),color=Paper){
                Column(Modifier.fillMaxSize().statusBarsPadding()){
                    Column(Modifier.fillMaxWidth().background(Deep)){
                        Box(Modifier.fillMaxWidth().height(28.dp)){
                            Image(painterResource(R.drawable.p108_header_ornament),null,Modifier.fillMaxSize(),contentScale=ContentScale.FillBounds)
                        }
                        Row(Modifier.fillMaxWidth().padding(horizontal=12.dp),verticalAlignment=Alignment.CenterVertically){
                            IconButton(onClick=onClose){Icon(Icons.Rounded.ChevronRight,"رجوع",tint=Color.White)}
                            Text("الاستماع للقرآن الكريم",Modifier.weight(1f),fontSize=21.sp,fontWeight=FontWeight.Bold,color=Color.White,maxLines=1)
                            IconButton(onClick={all=true;query=""}){Icon(Icons.Rounded.Search,"بحث",tint=Gold)}
                        }
                        Surface(onClick={picker=true},modifier=Modifier.fillMaxWidth().padding(horizontal=12.dp,vertical=5.dp),color=Green,shape=RoundedCornerShape(16.dp),border=BorderStroke(1.dp,Gold)){
                            Row(Modifier.padding(10.dp),verticalAlignment=Alignment.CenterVertically){
                                Icon(Icons.Rounded.Headphones,null,tint=Gold,modifier=Modifier.size(21.dp))
                                Spacer(Modifier.width(7.dp))
                                Text("القارئ: "+r.name,Modifier.weight(1f),color=Color.White,fontWeight=FontWeight.Bold,maxLines=1,overflow=TextOverflow.Ellipsis)
                                Text("تغيير ▾",color=Gold,fontSize=12.sp)
                            }
                        }
                    }
                    LazyColumn(Modifier.weight(1f).fillMaxWidth(),contentPadding=PaddingValues(9.dp),verticalArrangement=Arrangement.spacedBy(7.dp)){
                        item{
                            OutlinedTextField(query,{query=it.take(45);all=true},placeholder={Text("ابحث باسم السورة أو رقمها")},leadingIcon={Icon(Icons.Rounded.Search,null)},singleLine=true,modifier=Modifier.fillMaxWidth(),shape=RoundedCornerShape(22.dp))
                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(5.dp)){
                                FilterChip(selected=!follow,onClick={follow=false},label={Text("استماع عادي")},modifier=Modifier.weight(1f),leadingIcon={Icon(Icons.Rounded.Headphones,null,Modifier.size(18.dp))})
                                FilterChip(selected=follow,onClick={if(r.ayahFolder!=null)follow=true else error="هذا القارئ لا يدعم التظليل بدقة."},label={Text("مع تظليل الآيات",fontSize=12.sp)},modifier=Modifier.weight(1f),leadingIcon={Icon(Icons.Rounded.MenuBook,null,Modifier.size(17.dp))})
                            }
                        }
                        item{
                            P129PhotoCard("استمع للمصحف كاملًا","جميع السور المتاحة بصوت القارئ",R.drawable.p128_listen,Modifier.fillMaxWidth(),88){start(available.map{it.number})}
                        }
                        if(lastSurah in 1..114)item{
                            P129PhotoCard("تابع من حيث توقفت",P52SurahAudio.surahName(lastSurah)+" • "+clock(P129ListenState.lastMs(c,r.id)),R.drawable.p128_continue,Modifier.fillMaxWidth(),66){
                                start(available.filter{it.number>=lastSurah}.map{it.number},true)
                            }
                        }
                        item{
                            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
                                Text("السور",Modifier.weight(1f),fontWeight=FontWeight.Bold,color=Green,fontSize=18.sp)
                                TextButton(onClick={all=!all}){Text(if(all)"عرض مختصر" else "عرض الكل")}
                                TextButton(onClick={withConsent(onAdvanced)}){Text("اختيار متعدد")}
                            }
                            Row(Modifier.horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(5.dp)){
                                FilterChip(selected=favoritesOnly,onClick={favoritesOnly=!favoritesOnly;all=true},label={Text("المفضلة")})
                                FilterChip(selected=downloadedOnly,onClick={downloadedOnly=!downloadedOnly;all=true;revision++},label={Text("المحفوظة")})
                                P55Presets.take(3).forEach{preset->AssistChip(onClick={start(preset.surahs)},label={Text(preset.title)})}
                            }
                        }
                        val rows=(if(all||query.isNotBlank()||favoritesOnly||downloadedOnly)shown else shown.take(6)).chunked(2)
                        items(rows){pair->
                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(5.dp)){
                                pair.forEach{s->
                                    Surface(modifier=Modifier.weight(1f),color=Color.White,border=BorderStroke(1.dp,Edge),shape=RoundedCornerShape(13.dp)){
                                        Row(Modifier.padding(4.dp),verticalAlignment=Alignment.CenterVertically){
                                            IconButton(onClick={start(listOf(s.number),true)},modifier=Modifier.size(34.dp)){Icon(Icons.Rounded.PlayCircle,"تشغيل",tint=Green)}
                                            Column(Modifier.weight(1f).clickable{start(listOf(s.number),true)}){
                                                Text(s.name,color=Green,fontWeight=FontWeight.Bold,fontSize=13.sp,maxLines=1,overflow=TextOverflow.Ellipsis)
                                                Text(s.number.toString()+" • "+s.ayahs+" آية",fontSize=10.sp,color=Color.DarkGray,maxLines=1)
                                            }
                                            IconButton(onClick={P129ListenState.favorite(c,r.id,s.number);revision++},modifier=Modifier.size(29.dp)){Icon(if(s.number in favs)Icons.Rounded.Star else Icons.Rounded.StarBorder,"المفضلة",tint=Gold,modifier=Modifier.size(18.dp))}
                                        }
                                    }
                                }
                                if(pair.size==1)Spacer(Modifier.weight(1f))
                            }
                        }
                        if(shown.isEmpty())item{Text("لا توجد سور مطابقة",color=Color.DarkGray)}
                        item{
                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(5.dp)){
                                P129PhotoCard("الختمة الصوتية","ورد الاستماع",R.drawable.p128_read,Modifier.weight(1f),100){if(r.availableSurahs!=null)error="اختر قارئًا لديه المصحف كاملًا." else if(follow)error="الختمة الصوتية تسجل اكتمال السور في وضع الاستماع العادي." else sheet="plan"}
                                P129PhotoCard("جدولة الاستماع","تذكير محلي",R.drawable.p128_continue,Modifier.weight(1f),100){sheet="schedule"}
                                P129PhotoCard("نوادر التلاوات","السهرات الخارجية",R.drawable.p128_recite,Modifier.weight(1f),100){sheet="heritage"}
                            }
                        }
                        item{
                            Row(horizontalArrangement=Arrangement.spacedBy(5.dp)){
                                P129PhotoCard("إذاعة القرآن","البث الرسمي",R.drawable.p128_listen,Modifier.weight(1f),76){sheet="radio"}
                                P129PhotoCard("المحفوظات","الاستماع دون نت",R.drawable.p128_words,Modifier.weight(1f),76){sheet="saved"}
                            }
                        }
                        item{Text("ⓘ الحفظ عند أول تشغيل يقلّل إعادة تنزيل التلاوة. يحتاج مساحة وإنترنت أول مرة.",fontSize=11.sp,color=Green,modifier=Modifier.padding(5.dp))}
                    }
                    if(P52SurahAudio.isActive){
                        Column(Modifier.fillMaxWidth().background(Deep).padding(horizontal=9.dp,vertical=4.dp)){
                            Row(verticalAlignment=Alignment.CenterVertically){
                                IconButton(onClick={P52SurahAudio.previous()},modifier=Modifier.size(35.dp)){Icon(Icons.Rounded.SkipPrevious,"السابق",tint=Color.White)}
                                IconButton(onClick={P52SurahAudio.togglePause()},modifier=Modifier.size(43.dp)){Icon(if(P52SurahAudio.isPlaying)Icons.Rounded.PauseCircle else Icons.Rounded.PlayCircle,"تشغيل أو إيقاف",tint=Gold,modifier=Modifier.size(34.dp))}
                                IconButton(onClick={P52SurahAudio.next()},modifier=Modifier.size(35.dp)){Icon(Icons.Rounded.SkipNext,"التالي",tint=Color.White)}
                                Column(Modifier.weight(1f)){
                                    Text(P52SurahAudio.currentSurah?.let{P52SurahAudio.itemTitle(it)}?: "",color=Color.White,maxLines=1,overflow=TextOverflow.Ellipsis,fontWeight=FontWeight.Bold,fontSize=13.sp)
                                    Text(P52SurahAudio.reciter.name,color=Gold,fontSize=11.sp,maxLines=1)
                                }
                                IconButton(onClick={sheet="sleep"},modifier=Modifier.size(36.dp)){Icon(Icons.Rounded.Timer,"مؤقت النوم",tint=Gold)}
                                IconButton(onClick={P52SurahAudio.stop();revision++},modifier=Modifier.size(31.dp)){Icon(Icons.Rounded.Close,"إيقاف",tint=Color.White)}
                            }
                            val dur=P52SurahAudio.p129Duration
                            val progress=P52SurahAudio.p129DownloadProgress
                            if(progress>=0){LinearProgressIndicator(progress={progress/100f},modifier=Modifier.fillMaxWidth());Text("تحميل "+progress+"%",color=Gold,fontSize=11.sp)}
                            else if(dur>0 && (P52SurahAudio.currentSurah?:0)<P52SurahAudio.AYAH_BASE){
                                Slider(value=P52SurahAudio.p129Position.toFloat().coerceIn(0f,dur.toFloat()),onValueChange={P52SurahAudio.p129Seek(it.toInt())},valueRange=0f..dur.toFloat(),modifier=Modifier.height(28.dp),colors=SliderDefaults.colors(thumbColor=Gold,activeTrackColor=Gold))
                                Text(clock(P52SurahAudio.p129Position)+" / "+clock(dur),color=Color.White,fontSize=11.sp)
                            }
                            if(P52SurahAudio.sleepMinutes>0)Text("مؤقت النوم: "+P52SurahAudio.sleepMinutes+" دقيقة",color=Gold,fontSize=11.sp)
                            P52SurahAudio.message?.let{Text(it,color=Gold,fontSize=11.sp)}
                        }
                    }
                    P53BottomNav(onBack=onClose,onHome=onHome,compact=true)
                }
            }
        }
    }
}

@Composable
private fun P129PhotoCard(title:String,subtitle:String,photo:Int,modifier:Modifier,height:Int,action:()->Unit){
    Surface(onClick=action,modifier=modifier.height(height.dp),color=Deep,shape=RoundedCornerShape(15.dp),border=BorderStroke(1.dp,Gold)){
        Box(Modifier.fillMaxSize()){
            Image(painterResource(photo),null,Modifier.fillMaxSize(),contentScale=ContentScale.Crop)
            Box(Modifier.fillMaxSize().background(Deep.copy(alpha=.67f)))
            Column(Modifier.fillMaxSize().padding(7.dp),verticalArrangement=Arrangement.Center){
                Text(title,color=Color.White,fontWeight=FontWeight.ExtraBold,fontSize=if(height>=90)13.sp else 16.sp,maxLines=2)
                Text(subtitle,color=Color(0xFFFFE2A3),fontSize=10.sp,maxLines=2)
            }
        }
    }
}
''')
# Additional consent and correct reciter guards on the preserved advanced selection.
p=src/'ui/screens/P56SurahPicker.kt'
t=p.read_text()
old='    val picked = P56PickerState.picked'
assert t.count(old)==1
t=t.replace(old,'''    var p129Pending by remember { mutableStateOf<(() -> Unit)?>(null) }
    var p129Error by remember { mutableStateOf(false) }
    if(p129Error) AlertDialog(onDismissRequest={p129Error=false},title={Text("التظليل")},text={Text("هذا القارئ لا يملك تسجيلات آية بآية مناسبة. اختر الاستماع العادي أو قارئًا آخر.")},confirmButton={TextButton(onClick={p129Error=false}){Text("حسنًا")}})
    p129Pending?.let { action ->
        val voice = P52SurahAudio.savedReciter
        AlertDialog(onDismissRequest={p129Pending=null},title={Text("الاستماع لأول مرة")},text={Text("سيتم حفظ التلاوة بصوت "+voice.name+" على هاتفك إن أمكن. يحتاج التحميل الأول إلى إنترنت ومساحة.")},confirmButton={TextButton(onClick={com.ab.khatma.quran.P129ListenState.confirm(context,voice.id);p129Pending=null;action()}){Text("متابعة")}},dismissButton={TextButton(onClick={p129Pending=null}){Text("إلغاء")}})
    }
    fun p129Start(action:()->Unit){
        if(com.ab.khatma.quran.P129ListenState.confirmed(context,P52SurahAudio.savedReciter.id)) action() else p129Pending=action
    }
''' +old,1)
old='if (withMushaf && onPlayFollow != null) onPlayFollow(all) else onPlay(all)'
assert t.count(old)==1
t=t.replace(old,'''if (withMushaf && onPlayFollow != null && P52SurahAudio.savedReciter.ayahFolder == null) p129Error=true
                                        else p129Start { if (withMushaf && onPlayFollow != null) onPlayFollow(all) else onPlay(all) }''',1)
p.write_text(t)
p=src/'ui/screens/QuranScreen.kt'
t=p.read_text()
old='                P52SurahAudio.play(listenContext, codes)'
assert t.count(old)==1
t=t.replace(old,'                P52SurahAudio.play(listenContext, codes,cacheFirst=true)',1)
p.write_text(t)
# Allow explicit per-surah removal, without deleting legacy saved audio or the active item.
p=src/'media/P91OfflineAudio.kt'
t=p.read_text()
old='    fun count(context: Context): Int ='
assert t.count(old)==1
t=t.replace(old,'''    fun removeSaved(context: Context, url: String): Boolean {
        if (!validUrl(url)) return false
        val file = saved(context,url) ?: return false
        return runCatching { file.delete() }.getOrDefault(false)
    }
'''+old,1)
p.write_text(t)
p=src/'ui/screens/P129ListenHub.kt'
t=p.read_text()
old='    if(sheet=="saved")P91SavedAudioDialog(c){sheet="";revision++}'
assert t.count(old)==1
t=t.replace(old,'''    var removeItem by remember { mutableIntStateOf(0) }
    if(removeItem>0) AlertDialog(onDismissRequest={removeItem=0},title={Text("حذف التسجيل المحفوظ؟")},text={Text("سيحتاج تشغيل هذه السورة مجددًا إلى الإنترنت.")},confirmButton={TextButton(onClick={
        if (!(P52SurahAudio.isActive && P52SurahAudio.reciter.id==r.id)) P91OfflineAudio.removeSaved(c,r.surahUrl(removeItem))
        removeItem=0;revision++
    }){Text("حذف")}},dismissButton={TextButton(onClick={removeItem=0}){Text("إلغاء")}})
    if(sheet=="saved")AlertDialog(onDismissRequest={sheet=""},title={Text("المحفوظات • "+r.name)},text={
        Column{
            Text("إجمالي التسجيلات المحفوظة: "+P91OfflineAudio.count(c)+" • "+(P91OfflineAudio.usedBytes(c)/1048576)+" MB")
            if(saved.isEmpty())Text("لا توجد سور محفوظة لهذا القارئ.")
            LazyColumn(Modifier.heightIn(max=270.dp)){
                items(available.filter{it.number in saved}){s->
                    Row(verticalAlignment=Alignment.CenterVertically){
                        Text(s.name,Modifier.weight(1f))
                        TextButton(onClick={sheet="";start(listOf(s.number),true)}){Text("تشغيل")}
                        TextButton(enabled=!(P52SurahAudio.isActive && P52SurahAudio.reciter.id==r.id),onClick={removeItem=s.number}){Text("حذف")}
                    }
                }
            }
        }
    },confirmButton={TextButton(onClick={sheet="";revision++}){Text("إغلاق")}})''',1)
# Selecting a reciter is the supported comparison route without a second player.
old='                                IconButton(onClick={sheet="sleep"},modifier=Modifier.size(36.dp))'
assert t.count(old)==1
t=t.replace(old,'''                                IconButton(onClick={picker=true},modifier=Modifier.size(34.dp)){Icon(Icons.Rounded.SwapHoriz,"مقارنة القراء / تغيير القارئ",tint=Gold)}
'''+old,1)
p.write_text(t)
print('P129 source changes applied')
