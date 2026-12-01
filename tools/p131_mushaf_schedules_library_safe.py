from pathlib import Path
import sys
root=Path(sys.argv[1]); src=root/'app/src/main/java/com/ab/khatma'
def edit(rel,pairs):
    p=root/rel;t=p.read_text()
    for a,b in pairs:
        assert t.count(a)==1,(rel,a[:100],t.count(a))
        t=t.replace(a,b,1)
    p.write_text(t)
ui='app/src/main/java/com/ab/khatma/ui/screens/'
edit('app/build.gradle.kts',[('versionCode = 157','versionCode = 158'),('0.19.130-p130-listen-ui-repair-safe','0.19.131-p131-mushaf-schedules-library-safe')])
p=src/'ui/screens/P108MushafUi.kt'
t=p.read_text()
t=t.replace('modifier:Modifier=Modifier) {\n    Surface(onClick=item.action,modifier=modifier.heightIn(min=78.dp),','modifier:Modifier=Modifier,cardHeight:androidx.compose.ui.unit.Dp=78.dp) {\n    Surface(onClick=item.action,modifier=modifier.height(cardHeight),',1)
t=t.replace('Modifier.size(58.dp).clip(RoundedCornerShape(12.dp))','Modifier.size((cardHeight-14.dp).coerceIn(58.dp,100.dp)).clip(RoundedCornerShape(12.dp))',1)
a=t.index('        Column(Modifier.weight(1f).verticalScroll(rememberScrollState()),')
b=t.index('        P53BottomNav(onBack=onBack,onHome=onHome)',a)
t=t[:a]+'''        P108DecorHeader(onSearch=onSearch,onReciter=null)
        BoxWithConstraints(Modifier.weight(1f).fillMaxWidth().padding(horizontal=12.dp,vertical=6.dp)) {
            val gap=8.dp
            val cardHeight=((maxHeight-59.dp-gap*4)/4).coerceAtLeast(78.dp)
            Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()),
                verticalArrangement=Arrangement.spacedBy(gap)) {
                P108ContinueCard(surahName,lastJuz,lastPage,onContinue)
                val cards = listOf(
                    P108Feature("قراءة المصحف","السور والأجزاء",R.drawable.p128_read,onRead),
                    P108Feature("الاستماع","القراء والتلاوات",R.drawable.p128_listen,onListen),
                    P108Feature("المصحف المعلّم","الحصري · ترديد وتسميع",R.drawable.p128_learn,onHifz),
                    P108Feature("التسميع","اسمع واختبر حفظك",R.drawable.p128_recite,onTasmee),
                    P108Feature("المتشابهات","الآيات المتشابهة",R.drawable.p128_similar,onSimilar),
                    P108Feature("المفردات","معاني كلمات القرآن",R.drawable.p128_words,onMeanings)
                )
                cards.chunked(2).forEach { pair ->
                    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)) {
                        pair.forEach { P108Card(it,Modifier.weight(1f),cardHeight) }
                    }
                }
                P114P108HubTile(Modifier.fillMaxWidth().height(cardHeight),"اختبر حفظك","فردي وجماعي",
                    R.drawable.p128_quiz,onQuiz,Color(0xFFF3E8FA),Color(0xFFC7A5DD))
            }
        }
'''+t[b:]
t=t.replace('Row(Modifier.fillMaxWidth().padding(8.dp),verticalAlignment=Alignment.CenterVertically) {','Row(Modifier.fillMaxSize().padding(8.dp),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.Center) {',1)
t=t.replace('Modifier.size(width=70.dp,height=43.dp).clip(RoundedCornerShape(12.dp)),\n                contentScale=ContentScale.Crop','Modifier.size(66.dp).clip(RoundedCornerShape(12.dp)),\n                contentScale=ContentScale.Fit',1)
t=t.replace('Column(Modifier.weight(1f)) {\n                Text(title,color=p108Ink','Column(horizontalAlignment=Alignment.CenterHorizontally) {\n                Text(title,color=p108Ink',1)
p.write_text(t)
# P131 multi-reminder persistence. Keep the old single reminder and its worker intact.
p=src/'quran/P131ListenSchedules.kt'
assert not p.exists()
p.write_text('''package com.ab.khatma.quran

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.Worker
import androidx.work.WorkerParameters
import androidx.work.workDataOf
import com.ab.khatma.MainActivity
import org.json.JSONArray
import org.json.JSONObject
import java.util.Calendar
import java.util.UUID
import java.util.concurrent.TimeUnit

data class P131ListenSchedule(val id:String,val reciterId:String,val surahs:List<Int>,
    val hour:Int,val minute:Int,val days:Set<Int>,val follow:Boolean,val enabled:Boolean=true)

object P131ListenSchedules {
    const val EXTRA="ab.khatma.listen.schedule"
    private fun prefs(c:Context)=c.getSharedPreferences("p131_listen_schedules",Context.MODE_PRIVATE)
    fun id()=UUID.randomUUID().toString()
    fun all(c:Context):List<P131ListenSchedule> {
        val a=runCatching{JSONArray(prefs(c).getString("items","[]"))}.getOrElse{JSONArray()}
        return (0 until a.length()).mapNotNull{i->
            runCatching{
                val j=a.getJSONObject(i)
                val s=j.getJSONArray("surahs")
                val d=j.getJSONArray("days")
                P131ListenSchedule(j.getString("id"),j.getString("reciter"),
                    (0 until s.length()).map{s.getInt(it)}.distinct(),j.getInt("hour"),j.getInt("minute"),
                    (0 until d.length()).map{d.getInt(it)}.toSet(),j.getBoolean("follow"),j.optBoolean("enabled",true))
            }.getOrNull()
        }.filter(::valid).sortedWith(compareBy({it.hour},{it.minute},{it.id}))
    }
    fun find(c:Context,id:String?)=if(id==null)null else all(c).firstOrNull{it.id==id}
    fun valid(s:P131ListenSchedule):Boolean {
        if(!runCatching{UUID.fromString(s.id).toString()==s.id}.getOrDefault(false))return false
        if(s.hour !in 0..23 || s.minute !in 0..59 || s.days.isEmpty() || s.days.any{it !in 1..7} || s.surahs.isEmpty() || s.surahs.size>114)return false
        val r=P52Reciters.all.firstOrNull{it.id==s.reciterId}?:return false
        return (!s.follow || r.ayahFolder!=null) && s.surahs.all{it in 1..114 && r.canRead(it)}
    }
    private fun persist(c:Context,list:List<P131ListenSchedule>){
        val a=JSONArray()
        list.forEach{s->a.put(JSONObject().put("id",s.id).put("reciter",s.reciterId)
            .put("surahs",JSONArray(s.surahs)).put("hour",s.hour).put("minute",s.minute)
            .put("days",JSONArray(s.days.sorted())).put("follow",s.follow).put("enabled",s.enabled))}
        prefs(c).edit().putString("items",a.toString()).apply()
    }
    fun delayToDay(now:Calendar,day:Int,h:Int,m:Int):Long {
        val next=(now.clone() as Calendar).apply {
            set(Calendar.HOUR_OF_DAY,h);set(Calendar.MINUTE,m);set(Calendar.SECOND,0);set(Calendar.MILLISECOND,0)
            while(get(Calendar.DAY_OF_WEEK)!=day || timeInMillis<=now.timeInMillis)add(Calendar.DATE,1)
        }
        return (next.timeInMillis-now.timeInMillis).coerceAtLeast(0)
    }
    private fun key(id:String,day:Int)="p131_schedule_"+id+"_"+day
    fun save(c:Context,s:P131ListenSchedule):Boolean {
        if(!valid(s))return false
        val old=all(c)
        if(old.none{it.id==s.id} && old.size>=40)return false
        persist(c,old.filterNot{it.id==s.id}+s)
        val wm=WorkManager.getInstance(c)
        val now=Calendar.getInstance()
        for(day in 1..7){
            if(!s.enabled || day !in s.days)wm.cancelUniqueWork(key(s.id,day))
            else {
                val req=PeriodicWorkRequestBuilder<P131ListenScheduleWorker>(7L,TimeUnit.DAYS)
                    .setInitialDelay(delayToDay(now,day,s.hour,s.minute),TimeUnit.MILLISECONDS)
                    .setInputData(workDataOf("id" to s.id,"day" to day)).build()
                wm.enqueueUniquePeriodicWork(key(s.id,day),ExistingPeriodicWorkPolicy.CANCEL_AND_REENQUEUE,req)
            }
        }
        return true
    }
    fun delete(c:Context,id:String){
        persist(c,all(c).filterNot{it.id==id})
        val wm=WorkManager.getInstance(c)
        for(day in 1..7)wm.cancelUniqueWork(key(id,day))
        (c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager).cancel(id.hashCode())
    }
    fun time(s:P131ListenSchedule)="%02d:%02d %s".format(if(s.hour%12==0)12 else s.hour%12,s.minute,if(s.hour<12)"صباحًا" else "مساءً")
    val dayNames=listOf("الأحد","الاثنين","الثلاثاء","الأربعاء","الخميس","الجمعة","السبت")
    fun days(s:P131ListenSchedule)=if(s.days.size==7)"يوميًا" else s.days.sorted().joinToString("، "){dayNames[it-1]}
}

class P131ListenScheduleWorker(c:Context,params:WorkerParameters):Worker(c,params){
    override fun doWork():Result {
        val c=applicationContext
        val s=P131ListenSchedules.find(c,inputData.getString("id"))?:return Result.success()
        if(!s.enabled || inputData.getInt("day",0) !in s.days)return Result.success()
        val nm=c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        val channel="p129_listen_reminders"
        if(Build.VERSION.SDK_INT>=26)nm.createNotificationChannel(NotificationChannel(channel,"جدولة الاستماع",NotificationManager.IMPORTANCE_DEFAULT))
        val intent=Intent(c,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP).putExtra(P131ListenSchedules.EXTRA,s.id)
        val pi=PendingIntent.getActivity(c,s.id.hashCode(),intent,PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        val reciter=P52Reciters.byId(s.reciterId)
        val n=NotificationCompat.Builder(c,channel).setSmallIcon(android.R.drawable.ic_media_play)
            .setContentTitle("حان موعد الاستماع للقرآن").setContentText(reciter.name+" • "+s.surahs.size+" سورة")
            .setContentIntent(pi).setAutoCancel(true).build()
        if(NotificationManagerCompat.from(c).areNotificationsEnabled())runCatching{nm.notify(s.id.hashCode(),n)}
        return Result.success()
    }
}
''')
# Connect notification to the selected listening plan, without autoplay or bypassing account checks.
edit('app/src/main/java/com/ab/khatma/MainActivity.kt',[
('    private var p79Intent by mutableStateOf<Intent?>(null)','    private var p79Intent by mutableStateOf<Intent?>(null)\n    private var p131ListenId by mutableStateOf<String?>(null)'),
('        p79Intent = intent\n    }','        p79Intent = intent\n        p131ListenId = intent.getStringExtra(com.ab.khatma.quran.P131ListenSchedules.EXTRA)\n    }'),
('        p79Intent = intent\n        // VC97','        p79Intent = intent\n        p131ListenId = intent.getStringExtra(com.ab.khatma.quran.P131ListenSchedules.EXTRA)\n        // VC97'),
('                                themeStyle = themeStyle,','                                listenReminderId = p131ListenId,\n                                onListenReminderConsumed = { p131ListenId = null; intent.removeExtra(com.ab.khatma.quran.P131ListenSchedules.EXTRA) },\n                                themeStyle = themeStyle,')
])
edit(ui+'AppRoot.kt',[
('    data class SecureQuran(val juz: Int?) : Screen','    data class SecureQuran(val juz: Int?) : Screen\n    data class ScheduledListen(val id:String) : Screen'),
('pushTarget: P79PrivateTarget? = null, onPushTargetConsumed: () -> Unit = {}) {','pushTarget: P79PrivateTarget? = null, onPushTargetConsumed: () -> Unit = {},\n    listenReminderId:String?=null,onListenReminderConsumed:()->Unit={}) {'),
('    LaunchedEffect(pushTarget?.messageId) {','''    val listenContext=androidx.compose.ui.platform.LocalContext.current
    LaunchedEffect(listenReminderId) {
        if(listenReminderId!=null) {
            val schedule=com.ab.khatma.quran.P131ListenSchedules.find(listenContext,listenReminderId)
            if(schedule?.enabled==true)screen=Screen.ScheduledListen(schedule.id)
            onListenReminderConsumed()
        }
    }
    LaunchedEffect(pushTarget?.messageId) {'''),
('is Screen.Quran, is Screen.SecureQuran, is Screen.SecureQuranPages -> "reader"','is Screen.Quran, is Screen.SecureQuran, is Screen.SecureQuranPages, is Screen.ScheduledListen -> "reader"'),
('        is Screen.SecureQuran -> QuranScreen','''        is Screen.ScheduledListen -> key(current.id) {
            QuranScreen(initialJuz=null,initialListenReminderId=current.id,
                onBack={screen=Screen.SecureV2},onHome={screen=Screen.SecureV2})
        }
        is Screen.SecureQuran -> QuranScreen''')
])
edit(ui+'QuranScreen.kt',[
('    onHome: () -> Unit = onBack,\n) {','    onHome: () -> Unit = onBack,\n    initialListenReminderId:String?=null,\n) {'),
('    var p129ListenHub by remember { mutableStateOf(false) }','    var p129ListenHub by remember(initialListenReminderId) { mutableStateOf(initialListenReminderId!=null) }\n    var p131ReminderId by remember(initialListenReminderId){mutableStateOf(initialListenReminderId)}'),
('    if (p129ListenHub) P129ListenHub(','    if (p129ListenHub) P129ListenHub(\n        reminderId=p131ReminderId,onReminderConsumed={p131ReminderId=null},')
])
p=src/'ui/screens/P129ListenHub.kt'
t=p.read_text()
t=t.replace('import com.ab.khatma.quran.P129ListenState','import com.ab.khatma.quran.P129ListenState\nimport com.ab.khatma.quran.P131ListenSchedules\nimport com.ab.khatma.quran.P131ListenSchedule',1)
t=t.replace('onFollow:(List<Int>,Boolean)->Unit){','onFollow:(List<Int>,Boolean)->Unit,reminderId:String?=null,onReminderConsumed:()->Unit={}){',1)
t=t.replace('    var scheduleSurah by remember{mutableStateOf("18")}', '''    var scheduleSurah by remember{mutableStateOf("18")}
    var scheduledStart by remember{mutableStateOf<P131ListenSchedule?>(null)}
    LaunchedEffect(reminderId){
        if(reminderId!=null){scheduledStart=P131ListenSchedules.find(c,reminderId);onReminderConsumed()}
    }''',1)
a=t.index('    if(sheet=="schedule")P130Panel')
b=t.index('    if(sheet=="sleep")AlertDialog',a)
t=t[:a]+'''    if(sheet=="schedule")P131ScheduleScreen(surahs,r.id,{sheet=""},{s->sheet="";scheduledStart=s})
    scheduledStart?.let{s->
        val voice=P52Reciters.byId(s.reciterId)
        val valid=s.surahs.filter{voice.canRead(it)}
        AlertDialog(onDismissRequest={scheduledStart=null},title={Text("موعد الاستماع")},
            text={Column{
                Text(voice.name)
                Text(surahs.filter{it.number in valid}.joinToString("، "){it.name})
                Text(if(s.follow)"استماع مع تظليل الآيات" else "استماع عادي")
                if(!P129ListenState.confirmed(c,voice.id))Text("الاستماع الأول قد يحفظ الصوت على الهاتف ويستهلك الإنترنت والمساحة.")
            }},confirmButton={TextButton(enabled=valid.isNotEmpty(),onClick={
                scheduledStart=null
                P129ListenState.confirm(c,voice.id)
                P52SurahAudio.stop();P52SurahAudio.selectReciter(c,voice.id)
                follow=s.follow
                if(s.follow && voice.ayahFolder!=null)onFollow(valid,false)
                else P52SurahAudio.play(c,valid,cacheFirst=true)
                revision++
            }){Text("ابدأ الاستماع")}},dismissButton={TextButton(onClick={scheduledStart=null}){Text("لاحقًا")}})
    }
'''+t[b:]
a=t.index('    if(sheet=="heritage")P130Panel')
b=t.index('    if(sheet=="radio")P130Panel',a)
t=t[:a]+'''    if(sheet=="heritage")P131HeritageScreen({sheet=""},{id->
        P52SurahAudio.stop();P52SurahAudio.selectReciter(c,id)
        follow=false;favoritesOnly=false;downloadedOnly=false;query="";all=true;sheet="";revision++
    })
'''+t[b:]
p.write_text(t)
# Dedicated real schedule editor and searchable library. Do not label full-surah files as rare live recordings.
p=src/'ui/screens/P131ListenPages.kt'
assert not p.exists()
p.write_text('''package com.ab.khatma.ui.screens

import android.app.TimePickerDialog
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
import androidx.compose.foundation.verticalScroll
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
import com.ab.khatma.quran.P129ListenState
import com.ab.khatma.quran.P131ListenSchedule
import com.ab.khatma.quran.P131ListenSchedules
import com.ab.khatma.quran.P52Reciters
import com.ab.khatma.quran.P52Reciter

private val G=Color(0xFF064D3B)
private val D=Color(0xFF003C2F)
private val A=Color(0xFFE4B65C)
private val P=Color(0xFFFCF8EF)
private val E=Color(0xFFE4D5B7)
private val names=P131ListenSchedules.dayNames

@Composable
private fun P131Frame(title:String,back:()->Unit,content:@Composable ColumnScope.()->Unit){
    Dialog(onDismissRequest=back,properties=DialogProperties(usePlatformDefaultWidth=false)){
        CompositionLocalProvider(LocalLayoutDirection provides LayoutDirection.Rtl){
            Surface(Modifier.fillMaxSize(),color=P){
                Column(Modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding()){
                    Row(Modifier.fillMaxWidth().background(D).padding(horizontal=8.dp,vertical=5.dp),verticalAlignment=Alignment.CenterVertically){
                        IconButton(onClick=back){Icon(Icons.Rounded.ChevronRight,"رجوع",tint=Color.White)}
                        Text(title,Modifier.weight(1f),color=Color.White,fontWeight=FontWeight.Bold,fontSize=20.sp)
                    }
                    content()
                }
            }
        }
    }
}
@Composable
private fun P131Card(content:@Composable ColumnScope.()->Unit){
    Surface(modifier=Modifier.fillMaxWidth(),color=Color.White,shape=RoundedCornerShape(16.dp),border=BorderStroke(1.dp,E)){
        Column(Modifier.padding(12.dp),verticalArrangement=Arrangement.spacedBy(7.dp),content=content)
    }
}
@OptIn(ExperimentalMaterial3Api::class)
@Composable
internal fun P131ScheduleScreen(surahs:List<P55SurahInfo>,defaultReciter:String,onBack:()->Unit,onStart:(P131ListenSchedule)->Unit){
    val c=LocalContext.current
    var rows by remember{mutableStateOf(P131ListenSchedules.all(c))}
    var legacy by remember{mutableStateOf(P129ListenState.scheduleText(c))}
    var editing by remember{mutableStateOf<P131ListenSchedule?>(null)}
    var deleting by remember{mutableStateOf<P131ListenSchedule?>(null)}
    var message by remember{mutableStateOf("")}
    fun refresh(){rows=P131ListenSchedules.all(c)}
    fun newSchedule()=P131ListenSchedule(P131ListenSchedules.id(),defaultReciter,emptyList(),20,0,(1..7).toSet(),false)
    P131Frame(if(editing==null)"جدول الاستماع" else "إعداد موعد الاستماع",{if(editing!=null)editing=null else onBack()}){
        val draft=editing
        if(draft==null){
            Row(Modifier.fillMaxWidth().padding(12.dp),verticalAlignment=Alignment.CenterVertically){
                Column(Modifier.weight(1f)){
                    Text("مواعيدي",fontSize=20.sp,fontWeight=FontWeight.ExtraBold,color=G)
                    Text(rows.size.toString()+" موعد • تذكيرات محلية",fontSize=12.sp,color=Color.DarkGray)
                }
                Button(onClick={editing=newSchedule()},colors=ButtonDefaults.buttonColors(containerColor=G)){Icon(Icons.Rounded.Add,null);Text(" إضافة موعد")}
            }
            LazyColumn(Modifier.weight(1f).fillMaxWidth(),contentPadding=PaddingValues(horizontal=12.dp,vertical=6.dp),verticalArrangement=Arrangement.spacedBy(9.dp)){
                if(rows.isEmpty() && legacy.isBlank())item{
                    P131Card{
                        Image(painterResource(R.drawable.p128_continue),null,Modifier.fillMaxWidth().height(96.dp),contentScale=ContentScale.Fit)
                        Text("رتّب وقتك مع القرآن",fontWeight=FontWeight.Bold,fontSize=19.sp,color=G)
                        Text("أضف موعدًا واختر القارئ والسور والأيام. يظهر التذكير عند حلول الموعد.")
                    }
                }
                if(legacy.isNotBlank())item{P131Card{
                    Text("التذكير السابق",fontWeight=FontWeight.Bold,color=G)
                    Text(legacy)
                    Text("محفوظ من الإصدار السابق؛ يمكنك إلغاؤه صراحةً بعد إضافة موعد جديد.",fontSize=12.sp)
                    TextButton(onClick={P129ListenState.cancel(c);legacy=""}){Text("إلغاء التذكير القديم")}
                }}
                items(rows,key={it.id}){s->
                    P131Card{
                        Row(verticalAlignment=Alignment.CenterVertically){
                            Text(P131ListenSchedules.time(s),Modifier.weight(1f),color=G,fontWeight=FontWeight.ExtraBold,fontSize=24.sp)
                            Switch(checked=s.enabled,onCheckedChange={if(P131ListenSchedules.save(c,s.copy(enabled=it)))refresh()})
                        }
                        Text(P131ListenSchedules.days(s),color=G,fontWeight=FontWeight.Medium)
                        Text(surahs.filter{it.number in s.surahs}.joinToString("، "){it.name},maxLines=3,overflow=TextOverflow.Ellipsis,fontWeight=FontWeight.Bold)
                        Text(P52Reciters.byId(s.reciterId).name+" • "+(if(s.follow)"مع التظليل" else "عادي"),fontSize=12.sp,color=Color.DarkGray)
                        HorizontalDivider(color=E)
                        Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween,verticalAlignment=Alignment.CenterVertically){
                            TextButton(onClick={onStart(s)}){Icon(Icons.Rounded.PlayArrow,null);Text("استمع")}
                            TextButton(onClick={editing=s}){Icon(Icons.Rounded.Edit,null);Text("تعديل")}
                            TextButton(onClick={deleting=s}){Icon(Icons.Rounded.Delete,null);Text("حذف")}
                        }
                    }
                }
                item{Text("التذكيرات لا تشغّل الصوت تلقائيًا. قد يؤخرها نظام البطارية، ويجب السماح بالإشعارات.",fontSize=12.sp,color=Color.DarkGray,modifier=Modifier.padding(6.dp))}
            }
        }else{
            key(draft.id){
                var voice by remember{mutableStateOf(draft.reciterId)}
                var selected by remember{mutableStateOf(draft.surahs)}
                var hour by remember{mutableIntStateOf(draft.hour)}
                var minute by remember{mutableIntStateOf(draft.minute)}
                var days by remember{mutableStateOf(draft.days)}
                var follow by remember{mutableStateOf(draft.follow)}
                var voicePicker by remember{mutableStateOf(false)}
                var surahPicker by remember{mutableStateOf(false)}
                val r=P52Reciters.byId(voice)
                val result=draft.copy(reciterId=voice,surahs=selected,hour=hour,minute=minute,days=days,follow=follow)
                if(voicePicker)P55ReciterPicker({voicePicker=false}){new->
                    voice=new.id;selected=selected.filter(new::canRead)
                    if(new.ayahFolder==null)follow=false
                    voicePicker=false
                }
                if(surahPicker){
                    var query by remember{mutableStateOf("")}
                    var picks by remember{mutableStateOf(selected)}
                    P131Frame("اختيار السور",{surahPicker=false}){
                        OutlinedTextField(query,{query=it.take(60)},placeholder={Text("ابحث باسم السورة أو رقمها")},singleLine=true,modifier=Modifier.fillMaxWidth().padding(12.dp))
                        val q=p55Normalize(query).map{ch->ch.digitToIntOrNull()?.let{(48+it).toChar()}?:ch}.joinToString("")
                        LazyColumn(Modifier.weight(1f).fillMaxWidth(),contentPadding=PaddingValues(horizontal=12.dp)){
                            items(surahs.filter{r.canRead(it.number)&&(q.isBlank()||p55Normalize(it.name).contains(q)||it.number.toString()==q)},key={it.number}){s->
                                Row(Modifier.fillMaxWidth().heightIn(min=49.dp).clickable{picks=if(s.number in picks)picks-s.number else picks+s.number},verticalAlignment=Alignment.CenterVertically){
                                    Checkbox(s.number in picks,onCheckedChange={picks=if(it)picks+s.number else picks-s.number})
                                    Text(s.name,Modifier.weight(1f),fontWeight=FontWeight.Medium)
                                    Text(s.number.toString(),color=G)
                                }
                                HorizontalDivider(color=E)
                            }
                        }
                        Button(onClick={selected=picks.distinct();surahPicker=false},modifier=Modifier.fillMaxWidth().padding(12.dp),colors=ButtonDefaults.buttonColors(containerColor=G)){Text("اعتماد الاختيار • "+picks.size+" سورة")}
                    }
                }
                Column(Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(12.dp),verticalArrangement=Arrangement.spacedBy(9.dp)){
                    P131Card{
                        Text("القارئ والسور",fontWeight=FontWeight.Bold,fontSize=18.sp,color=G)
                        OutlinedButton(onClick={voicePicker=true},modifier=Modifier.fillMaxWidth()){Text(r.name+" ▾")}
                        OutlinedButton(onClick={surahPicker=true},modifier=Modifier.fillMaxWidth()){Text(if(selected.isEmpty())"اختر السور بالاسم" else "السور المختارة • "+selected.size)}
                        if(selected.isNotEmpty())Text(surahs.filter{it.number in selected}.joinToString("، "){it.name},fontSize=13.sp,maxLines=3,overflow=TextOverflow.Ellipsis)
                    }
                    P131Card{
                        Text("موعد التذكير",color=G,fontWeight=FontWeight.Bold,fontSize=18.sp)
                        OutlinedButton(onClick={TimePickerDialog(c,{_,h,m->hour=h;minute=m},hour,minute,false).show()},modifier=Modifier.fillMaxWidth().height(52.dp)){
                            Icon(Icons.Rounded.Timer,null);Spacer(Modifier.width(7.dp));Text(P131ListenSchedules.time(result),fontSize=19.sp)
                        }
                        FilterChip(selected=days.size==7,onClick={days=if(days.size==7)emptySet() else (1..7).toSet()},label={Text("يوميًا")})
                        (1..7).chunked(3).forEach{group->
                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(4.dp)){
                                group.forEach{d->FilterChip(selected=d in days,onClick={days=if(d in days)days-d else days+d},label={Text(names[d-1],fontSize=13.sp,maxLines=1)},modifier=Modifier.weight(1f))}
                            }
                        }
                    }
                    P131Card{
                        Text("طريقة الاستماع",color=G,fontWeight=FontWeight.Bold,fontSize=18.sp)
                        Row(horizontalArrangement=Arrangement.spacedBy(6.dp)){
                            FilterChip(selected=!follow,onClick={follow=false},label={Text("عادي")})
                            FilterChip(selected=follow,onClick={follow=true},enabled=r.ayahFolder!=null,label={Text("مع تظليل الآيات")})
                        }
                        if(r.ayahFolder==null)Text("القارئ المختار لا يدعم تظليل الآيات.",fontSize=12.sp)
                    }
                }
                Button(enabled=P131ListenSchedules.valid(result),onClick={
                    if(P131ListenSchedules.save(c,result)){refresh();editing=null}else message="تعذّر حفظ الموعد. الحد الأقصى 40 موعدًا."
                },modifier=Modifier.fillMaxWidth().padding(12.dp).height(48.dp),colors=ButtonDefaults.buttonColors(containerColor=G)){Text("حفظ الموعد",fontWeight=FontWeight.Bold)}
            }
        }
    }
    deleting?.let{s->AlertDialog(onDismissRequest={deleting=null},title={Text("حذف الموعد؟")},text={Text("سيتم إلغاء تذكيرات هذا الموعد فقط.")},confirmButton={TextButton(onClick={P131ListenSchedules.delete(c,s.id);deleting=null;refresh()}){Text("حذف")}},dismissButton={TextButton(onClick={deleting=null}){Text("إلغاء")}})}
    if(message.isNotEmpty())AlertDialog(onDismissRequest={message=""},title={Text("تنبيه")},text={Text(message)},confirmButton={TextButton(onClick={message=""}){Text("حسنًا")}})
}

private data class P131ArchiveReader(val name:String,val reciterIds:List<String> = emptyList(),val source:String?=null)
private val EgyptianArchive=listOf(
    P131ArchiveReader("محمد رفعت",listOf("refaat_archive"),source="https://alkabbah.com/scholar/109/mhmd-rfaat/recitations"),
    P131ArchiveReader("عبد الباسط عبد الصمد",listOf("abdulbasit_murattal","abdulbasit_mujawwad"),source="https://alkabbah.com/scholar/122/aabd-albast-aabd-alsmd/recitations"),
    P131ArchiveReader("محمد صديق المنشاوي",listOf("minshawi_murattal","minshawi_mujawwad"),source="https://alkabbah.com/scholar/1480/mhmd-sdyq-almnshawy/recitations"),
    P131ArchiveReader("مصطفى إسماعيل",listOf("mostafa_ismaeel"),source="https://alkabbah.com/scholar/1599/mstfa-ismaayl/recitations"),
    P131ArchiveReader("محمد الليثي",source="https://zekr.online/author/424/mohammadmohaamdleythy/quran"),
    P131ArchiveReader("محمود علي البنا",listOf("banna_murattal"),source="https://alkabbah.com/scholar/134/mhmod-aal-albna/recitations"),
    P131ArchiveReader("محمود خليل الحصري",listOf("husary_murattal","husary_mujawwad"),source="https://alkabbah.com/recitations/playlist/155694/alshykh-mhmod-khlyl-alhsry-bak-nadr-mn-agml-ma-kra-mgmoaa-mn-altlaoat-taard-hsrya-laol-mr-mhmod-khlyl-alhsr"),
    P131ArchiveReader("راغب مصطفى غلوش",source="https://way2quran.com/ar/reciters/raghib-mostafa-ghalwash"),
    P131ArchiveReader("كامل يوسف البهتيمي",source="https://www.zekr.online/author/6083/kaml-yosf-albhtymy/quran"),
    P131ArchiveReader("محمد عمران",source="https://www.zekr.online/mushaf/5760/mhmd-aamran"),
    P131ArchiveReader("الشحات محمد أنور",source="https://way2quran.com/en/reciters/al-shahat-muhammad-anwar/hafs-an-asim"),
    P131ArchiveReader("السيد متولي عبد العال",source="https://alkabbah.com/scholar/146/alsyd-mtol-aabd-alaaal/recitations"),
    P131ArchiveReader("محمد محمود الطبلاوي",listOf("tablawi"),source="https://alkabbah.com/scholar/2694/mhmd-mhmod-altblaoy/recitations"),
    P131ArchiveReader("محمود الشحات أنور",source="https://alkabbah.com/scholar/158/mhmod-alshhat/recitations"),
    P131ArchiveReader("عبد الفتاح الشعشاعي",source="https://way2quran.com/ar/reciters/abdul-fattah-al-shashaay"),
    P131ArchiveReader("أبو العينين شعيشع",source="https://zekr.online/author/242/shoaeshae/quran"),
    P131ArchiveReader("عبد العزيز حصان",source="https://alkabbah.com/recitations?scholar=160"),
    P131ArchiveReader("حمدي الزامل",source="https://alkabbah.com/scholar/161/hmdy-alzaml/recitations"),
    P131ArchiveReader("أحمد نعينع",source="https://alkabbah.com/scholar/131/ahmd-naaynaa/recitations"),
    P131ArchiveReader("أحمد عامر",source="https://alkabbah.com/scholar/221/ahmd-mhmd-aaamr/recitations"),
    P131ArchiveReader("شعبان الصياد",source="https://alkabbah.com/scholar/162/shaaban-alsyad"),
    P131ArchiveReader("محمد أحمد شبيب",source="https://alkabbah.com/scholar/178/mohmd-ahmd-shbyb/recitations"),
    P131ArchiveReader("محمد عبد الوهاب الطنطاوي",source="https://alkabbah.com/scholar/2480/mhmd-aabd-alohab-altntaoy/recitations"),
    P131ArchiveReader("محمود محمد الخشت",source="https://alkabbah.com/recitations/playlist/39342/mhmod-alkhsht-altlaoat-alkhashaa-o-alnadr-mhmod-alkhsht")
)
@OptIn(ExperimentalMaterial3Api::class)
@Composable
internal fun P131HeritageScreen(onBack:()->Unit,onSelect:(String)->Unit){
    val c=LocalContext.current
    val prefs=remember{c.getSharedPreferences("p131_archive",Context.MODE_PRIVATE)}
    var favorites by remember{mutableStateOf(prefs.getStringSet("favorites",emptySet())!!.toSet())}
    var onlyFavorites by remember{mutableStateOf(false)}
    var allReaders by remember{mutableStateOf(false)}
    var search by remember{mutableStateOf("")}
    var selected by remember{mutableStateOf<P131ArchiveReader?>(null)}
    var err by remember{mutableStateOf(false)}
    val catalog=remember(allReaders){
        if(!allReaders)EgyptianArchive else EgyptianArchive+P52Reciters.all.filter{r->r.section!="معاني بالإنجليزية"&&EgyptianArchive.none{e->r.id in e.reciterIds||r.name==e.name}}
            .groupBy{it.name}.map{(name,voices)->P131ArchiveReader(name,voices.map{it.id})}
    }
    val q=p55Normalize(search)
    val filtered=catalog.filter{(q.isBlank()||p55Normalize(it.name).contains(q))&&(!onlyFavorites||it.name in favorites)}
    fun toggle(name:String){
        favorites=if(name in favorites)favorites-name else favorites+name
        prefs.edit().putStringSet("favorites",favorites).apply()
    }
    fun open(url:String){runCatching{c.startActivity(Intent(Intent.ACTION_VIEW,Uri.parse(url)))}.onFailure{err=true}}
    P131Frame("نوادر التلاوات والسهرات",{if(selected!=null)selected=null else onBack()}){
        val s=selected
        if(s==null){
            OutlinedTextField(search,{search=it.take(60)},placeholder={Text("ابحث باسم الشيخ")},leadingIcon={Icon(Icons.Rounded.Search,null)},singleLine=true,modifier=Modifier.fillMaxWidth().padding(12.dp))
            Row(Modifier.fillMaxWidth().padding(horizontal=12.dp),horizontalArrangement=Arrangement.spacedBy(5.dp)){
                FilterChip(selected=!allReaders,onClick={allReaders=false},label={Text("قراء التراث")})
                FilterChip(selected=allReaders,onClick={allReaders=true},label={Text("كل القراء")})
                FilterChip(selected=onlyFavorites,onClick={onlyFavorites=!onlyFavorites},label={Text("المفضلة")})
            }
            Text(filtered.size.toString()+" قارئ • تتفاوت إتاحة التسجيلات",fontSize=12.sp,color=Color.DarkGray,modifier=Modifier.padding(horizontal=12.dp,vertical=3.dp))
            LazyColumn(Modifier.weight(1f).fillMaxWidth(),contentPadding=PaddingValues(12.dp),verticalArrangement=Arrangement.spacedBy(7.dp)){
                items(filtered,key={it.name}){r->
                    Surface(onClick={selected=r},modifier=Modifier.fillMaxWidth(),color=Color.White,shape=RoundedCornerShape(14.dp),border=BorderStroke(1.dp,E)){
                        Row(Modifier.padding(9.dp),verticalAlignment=Alignment.CenterVertically){
                            Image(painterResource(R.drawable.p128_recite),null,Modifier.size(54.dp).clip(RoundedCornerShape(10.dp)),contentScale=ContentScale.Fit)
                            Spacer(Modifier.width(9.dp))
                            Column(Modifier.weight(1f)){
                                Text(r.name,color=G,fontSize=16.sp,fontWeight=FontWeight.Bold)
                                Text(if(r.reciterIds.isNotEmpty() && r.source!=null)"داخل التطبيق • ومصدر للنوادر" else if(r.reciterIds.isNotEmpty())"تسجيلات متاحة داخل التطبيق" else if(r.source!=null)"تسجيلات في مصدر خارجي" else "لم تُعتمد تسجيلات داخلية بعد",fontSize=11.sp,color=Color.DarkGray)
                            }
                            IconButton(onClick={toggle(r.name)}){Icon(if(r.name in favorites)Icons.Rounded.Star else Icons.Rounded.StarBorder,"المفضلة",tint=A)}
                            Icon(Icons.Rounded.ChevronLeft,null,tint=G)
                        }
                    }
                }
                if(filtered.isEmpty())item{Text("لا يوجد قارئ مطابق.",color=G)}
            }
        }else{
            Column(Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(12.dp),verticalArrangement=Arrangement.spacedBy(9.dp)){
                P131Card{
                    Text(s.name,fontSize=23.sp,fontWeight=FontWeight.ExtraBold,color=G)
                    Text(if(s.reciterIds.isNotEmpty())"اختر التسجيلات المتاحة بصوت الشيخ." else "المكتبة التراثية • المصادر الأصلية")
                    OutlinedButton(onClick={toggle(s.name)},modifier=Modifier.fillMaxWidth()){Text(if(s.name in favorites)"إزالة من المفضلة" else "إضافة للمفضلة")}
                }
                s.reciterIds.forEach{id->
                    P52Reciters.all.firstOrNull{it.id==id}?.let{r->P131Card{
                        Text(if(r.style.isNotBlank())r.style else r.section,fontWeight=FontWeight.Bold,color=G)
                        Text((r.availableSurahs?.size?:114).toString()+" سورة متاحة في فهرس التطبيق")
                        Button(onClick={onSelect(r.id)},modifier=Modifier.fillMaxWidth(),colors=ButtonDefaults.buttonColors(containerColor=G)){Text("عرض السور والاستماع")}
                    }}
                }
                if(s.source!=null)P131Card{
                    Text("مصدر التلاوات الخارجية",fontWeight=FontWeight.Bold,color=G)
                    Text("الاستماع إلى تسجيلات المصدر من موقعه؛ لا يتم نسخها إلى التطبيق.")
                    OutlinedButton(onClick={open(s.source)},modifier=Modifier.fillMaxWidth()){Text("فتح تسجيلات الشيخ")}
                }
                if(s.name=="محمد الليثي")P131Card{
                    Text("مصادر أخرى",color=G,fontWeight=FontWeight.Bold)
                    OutlinedButton(onClick={open("https://www.sheikhleithy.com/")},modifier=Modifier.fillMaxWidth()){Text("موقع الشيخ")}
                    OutlinedButton(onClick={open("https://tilawah.net/authors/mhmd-allythy")},modifier=Modifier.fillMaxWidth()){Text("شبكة تلاوة")}
                }
                if(s.reciterIds.isEmpty()&&s.source==null)P131Card{
                    Text("لم نتحقق بعد من مصدر تسجيلات مسموح بدمجها لهذا القارئ.")
                    OutlinedButton(onClick={open("https://zekr.online/ar")},modifier=Modifier.fillMaxWidth()){Text("البحث في جامع التلاوات")}
                }
                Text("الاستماع الداخلي يقتصر على التسجيلات المتاحة في الفهرس الحالي. لا نعتبر المصحف المرتل سهرات خارجية، ولا نستخدم صورًا غير موثقة للقراء.",fontSize=12.sp,color=Color.DarkGray)
            }
        }
    }
    if(err)AlertDialog(onDismissRequest={err=false},title={Text("تعذّر فتح المصدر")},confirmButton={TextButton(onClick={err=false}){Text("حسنًا")}})
}
''')
# Calendar policy regression test, pure JVM.
test=root/'app/src/test/java/com/ab/khatma/quran/P131ListenSchedulesTest.kt'
test.write_text('''package com.ab.khatma.quran
import org.junit.Test
import org.junit.Assert.*
import java.util.Calendar
import java.util.TimeZone

class P131ListenSchedulesTest {
    @Test fun dailyAndWeeklyDelay() {
        val now=Calendar.getInstance(TimeZone.getTimeZone("UTC")).apply{clear();set(2026,Calendar.DECEMBER,1,12,0)}
        assertEquals(3600000L,P131ListenSchedules.delayToDay(now,Calendar.TUESDAY,13,0))
        assertEquals(7*24*3600000L,P131ListenSchedules.delayToDay(now,Calendar.TUESDAY,12,0))
        assertEquals(3*24*3600000L,P131ListenSchedules.delayToDay(now,Calendar.FRIDAY,12,0))
    }
}
''')

# P131 compile fix: forward the initial reminder to the private index composable
# and consume it once at the parent level so returning from the reader does not reopen it.
edit(ui+'QuranScreen.kt',[
('    var showSearch by remember { mutableStateOf(false) }','    var p131InitialReminder by remember(initialListenReminderId) { mutableStateOf<String?>(initialListenReminderId) }\n    var showSearch by remember { mutableStateOf(false) }'),
('            QuranIndexScreen(\n                repo = repo,','            QuranIndexScreen(\n                initialListenReminderId = p131InitialReminder,\n                onInitialReminderConsumed = { p131InitialReminder = null },\n                repo = repo,'),
('    onOpenPage: (Int) -> Unit = {},\n) {','    onOpenPage: (Int) -> Unit = {},\n    initialListenReminderId: String? = null,\n    onInitialReminderConsumed: () -> Unit = {},\n) {'),
('    var p129ListenHub by remember(initialListenReminderId) { mutableStateOf(initialListenReminderId!=null) }\n    var p131ReminderId by remember(initialListenReminderId){mutableStateOf(initialListenReminderId)}','    var p129ListenHub by remember { mutableStateOf(initialListenReminderId!=null) }\n    var p131ReminderId by remember { mutableStateOf<String?>(initialListenReminderId) }\n    LaunchedEffect(initialListenReminderId) { if(initialListenReminderId!=null){p131ReminderId=initialListenReminderId;p129ListenHub=true} }'),
('reminderId=p131ReminderId,onReminderConsumed={p131ReminderId=null},','reminderId=p131ReminderId,onReminderConsumed={p131ReminderId=null;onInitialReminderConsumed()},')
])

print("P131 adaptive layout, multiple reminders, searchable reciter directory; no Quran asset changed")
