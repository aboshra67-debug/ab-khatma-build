from pathlib import Path
import sys
root=Path(sys.argv[1])
src=root/'app/src/main/java/com/ab/khatma'
def edit(path,pairs):
    p=src/path
    t=p.read_text()
    for a,b in pairs:
        assert t.count(a)==1,(path,a[:100],t.count(a))
        t=t.replace(a,b,1)
    p.write_text(t)
ui='ui/screens/'
p=root/'app/build.gradle.kts'; t=p.read_text();assert 'versionCode = 158' in t;t=t.replace('versionCode = 158','versionCode = 159').replace('0.19.131-p131-mushaf-schedules-library-safe','0.19.132-p132-heritage-native-quiz-navigation-safe');p.write_text(t)
# Keep old P131 directory implementation for rollback; the approved new route contains only real recordings.
edit(ui+'P129ListenHub.kt',[
('    if(sheet=="heritage")P131HeritageScreen({sheet=""},{id->\n        P52SurahAudio.stop();P52SurahAudio.selectReciter(c,id)\n        follow=false;favoritesOnly=false;downloadedOnly=false;query="";all=true;sheet="";revision++\n    })','    if(sheet=="heritage")P132HeritageScreen(onBack={sheet=""},onHome={sheet="";onHome()})'),
('P129PhotoCard("نوادر التلاوات","السهرات الخارجية"','P129PhotoCard("الحفلات ونوادر التلاوات","التسجيلات الأصلية"')
])
# Extend existing verified downloader to the exact provider host, not arbitrary URLs.
edit('media/P91OfflineAudio.kt',[('"download.quranicaudio.com", "everyayah.com")','"download.quranicaudio.com", "everyayah.com", "download.tvquran.com")')])
# Native archive recordings are individual stable source IDs, not synthetic surah indices.
p=src/'ui/screens/P132HeritageScreen.kt'; assert not p.exists()
p.write_text('''package com.ab.khatma.ui.screens

import android.media.AudioAttributes
import android.media.AudioManager
import android.media.AudioFocusRequest
import android.media.MediaPlayer
import android.content.Context
import android.os.Build
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import com.ab.khatma.media.P91OfflineAudio
import com.ab.khatma.quran.P52SurahAudio
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.Job
import kotlinx.coroutines.CancellationException

internal data class P132Recording(val id:Int,val reader:String,val title:String,val sourcePath:String){
    val url get()="https://download.tvquran.com/download/"+sourcePath
}
// Source: official TVQuran selection listings, with per-recording download links and embed controls.
// Labels reflect source metadata; no unverified venue/year or assertion that every item is a live concert.
internal val p132Recordings=listOf(
    P132Recording(1771,"عبد الباسط عبد الصمد","الرعد • الآيات 28–32","selections/42/5a89f0d48866b.mp3"),
    P132Recording(998,"عبد الباسط عبد الصمد","غافر • الآيات 10–17","selections/42/5913709c9cb66.mp3"),
    P132Recording(332,"عبد الباسط عبد الصمد","ق • الآيات 16–35","tilawa_04/TvQuran.com__144.mp3"),
    P132Recording(3833,"عبد الباسط عبد الصمد","قصار السور","selections/180/5e91afdcd42f0.mp3"),
    P132Recording(1785,"محمد صديق المنشاوي","يوسف • الآيات 108–111","selections/78/5a8a04632cee2.mp3"),
    P132Recording(327,"محمد صديق المنشاوي","البروج","tilawa_04/TvQuran.com__140.mp3"),
    P132Recording(4482,"محمد صديق المنشاوي","من سورتي الواقعة والحديد • التسجيل الأول","selections/180/6001a53349f25.mp3"),
    P132Recording(3575,"محمد صديق المنشاوي","الواقعة والحديد • تسجيل آخر","selections/180/5e3a9afa4e7eb.mp3"),
    P132Recording(3574,"مصطفى إسماعيل","التحريم","selections/180/5e3a98a167359.mp3"),
    P132Recording(704,"مصطفى إسماعيل","تلاوة مختارة للشيخ مصطفى إسماعيل","selections/180/58a0c79c2eeff.mp3"),
    P132Recording(4380,"شعبان الصياد","من سورة يوسف","selections/180/5fb60f6b2a168.mp3"),
    P132Recording(4155,"كامل يوسف البهتيمي","الفرقان • الآيات 64–77","selections/180/5f6aed19ac81c.mp3"),
    P132Recording(1870,"محمود أبو الوفا الصعيدي","من سورة البقرة","selections/180/5abf22a679fbf.mp3"),
    P132Recording(3612,"محمود أبو الوفا الصعيدي","من هود ويوسف","selections/180/5e454502c2b9d.MP3"),
    P132Recording(4381,"شعبان الصياد","من الجزأين 29 و30","selections/180/5fb610791c4a7.mp3"),
    P132Recording(4081,"محمود أبو الوفا الصعيدي","يس • الآيات 78–83","selections/180/5ef86f1c10733.mp3"),
    P132Recording(3842,"محمد رفعت","من سورة إبراهيم","selections/180/5e9a2e1aaa804.mp3"),
    P132Recording(3830,"محمد عبد الوهاب الطنطاوي","من سورة الإسراء","selections/180/5e908af24a10b.mp3"),
    P132Recording(3610,"محمود أبو الوفا الصعيدي","من سورة يوسف","selections/180/5e4542de425f8.MP3"),
    P132Recording(707,"سيد سعيد","من سورة يوسف","selections/180/58a1aed58ebb5.mp3"),
    P132Recording(242,"حجازي محمد يوسف","الروم • الآيات 40–45","tilawa_02/TvQuran.com__055.mp3"),
    P132Recording(2654,"السيد متولي عبد العال","القيامة • تسجيل رفعه أحد الزوار","selections/180/5bf6c76650715.mp3"),
    P132Recording(4591,"محمد محمود الطبلاوي","من آل عمران • تسجيل رفعه أحد الزوار","selections/180/6091881280cc0.mp3")
)
private val P132Green=Color(0xFF064D3B)
private val P132Paper=Color(0xFFFCF8EF)
private val P132Gold=Color(0xFFE4D5B7)

@Composable
internal fun P132HeritageScreen(onBack:()->Unit,onHome:()->Unit){
    val c=LocalContext.current
    val prefs=remember{c.getSharedPreferences("p132_heritage",Context.MODE_PRIVATE)}
    val scope=rememberCoroutineScope()
    val am=remember{c.getSystemService(Context.AUDIO_SERVICE) as AudioManager}
    val attrs=remember{AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build()}
    var selected by remember{mutableStateOf<String?>(null)}
    var current by remember{mutableStateOf<P132Recording?>(null)}
    var player by remember{mutableStateOf<MediaPlayer?>(null)}
    var ready by remember{mutableStateOf(false)}
    var playing by remember{mutableStateOf(false)}
    var loading by remember{mutableStateOf(false)}
    var position by remember{mutableIntStateOf(0)}
    var duration by remember{mutableIntStateOf(0)}
    var error by remember{mutableStateOf("")}
    var favorites by remember{mutableStateOf(prefs.getStringSet("favorites",emptySet()).orEmpty().toSet())}
    var autoSave by remember{mutableStateOf(prefs.getBoolean("auto_save",false))}
    var askSave by remember{mutableStateOf<P132Recording?>(null)}
    var revision by remember{mutableIntStateOf(0)}
    var saveJob by remember{mutableStateOf<Job?>(null)}
    var savingId by remember{mutableIntStateOf(-1)}
    var percent by remember{mutableIntStateOf(-1)}
    var focusRequest by remember{mutableStateOf<AudioFocusRequest?>(null)}
    val focusListener=remember{AudioManager.OnAudioFocusChangeListener{change->
        if(change<=0 && ready){
            runCatching{player?.pause()};playing=false
        }
    }}
    fun release(){
        val old=player;player=null
        runCatching{old?.release()}
        if(Build.VERSION.SDK_INT>=26)focusRequest?.let{am.abandonAudioFocusRequest(it)}
        else @Suppress("DEPRECATION") am.abandonAudioFocus(focusListener)
        focusRequest=null;ready=false;loading=false;playing=false;position=0;duration=0
    }
    fun focus():Boolean {
        val result=if(Build.VERSION.SDK_INT>=26){
            val req=AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN).setAudioAttributes(attrs)
                .setOnAudioFocusChangeListener(focusListener).build()
            focusRequest?.let{am.abandonAudioFocusRequest(it)}
            focusRequest=req;am.requestAudioFocus(req)
        }else @Suppress("DEPRECATION") am.requestAudioFocus(focusListener,AudioManager.STREAM_MUSIC,AudioManager.AUDIOFOCUS_GAIN)
        return result==AudioManager.AUDIOFOCUS_REQUEST_GRANTED
    }
    fun save(r:P132Recording){
        if(P91OfflineAudio.saved(c,r.url)!=null || saveJob?.isActive==true)return
        savingId=r.id;percent=0
        saveJob=scope.launch{
            try { P91OfflineAudio.acquire(c,r.url){percent=it} }
            catch(e:CancellationException){throw e}
            catch(_:Exception){error="تعذّر حفظ التسجيل؛ يمكنك الاستماع عبر الإنترنت."}
            finally{savingId=-1;percent=-1;revision++}
        }
    }
    fun start(r:P132Recording){
        release();P52SurahAudio.stop()
        current=r;error="";loading=true
        try {
            val p=MediaPlayer();player=p
            p.setAudioAttributes(attrs)
            p.setDataSource(P91OfflineAudio.saved(c,r.url)?.absolutePath?:r.url)
            p.setOnPreparedListener{mp->
                if(player===mp){
                    ready=true;loading=false;duration=mp.duration.coerceAtLeast(0)
                    if(focus()){mp.start();playing=true}else error="تعذّر الحصول على الصوت، اضغط تشغيل للمحاولة."
                    if(autoSave)save(r)
                }
            }
            p.setOnCompletionListener{mp->
                if(player===mp){
                    playing=false;position=duration
                    val list=p132Recordings.filter{it.reader==r.reader}
                    val next=list.getOrNull(list.indexOf(r)+1)
                    if(next!=null)start(next)
                }
            }
            p.setOnErrorListener{mp,_,_->if(player===mp){release();error="تعذّر تشغيل التسجيل. تحقق من الإنترنت ثم حاول مجددًا."};true}
            p.prepareAsync()
        }catch(_:Exception){release();error="تعذّر فتح التسجيل."}
    }
    fun back(){if(selected!=null){release();current=null;selected=null;error=""}else{release();onBack()}}
    fun home(){release();onHome()}
    DisposableEffect(Unit){onDispose{release();saveJob?.cancel()}}
    LaunchedEffect(player,ready){while(ready && player!=null){
        position=runCatching{player?.currentPosition?:0}.getOrDefault(0)
        delay(500)
    }}
    val list=remember(selected){p132Recordings.filter{it.reader==selected}}
    val names=remember{p132Recordings.map{it.reader}.distinct()}
    Dialog(onDismissRequest={back()},properties=DialogProperties(usePlatformDefaultWidth=false)){
        CompositionLocalProvider(LocalLayoutDirection provides LayoutDirection.Rtl){
            Surface(Modifier.fillMaxSize(),color=P132Paper){
                Column(Modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding()){
                    Row(Modifier.fillMaxWidth().background(P132Green).padding(12.dp),verticalAlignment=Alignment.CenterVertically){
                        IconButton(onClick={back()}){Icon(Icons.Rounded.ChevronRight,"رجوع",tint=Color.White)}
                        Text(selected?:"الحفلات ونوادر التلاوات",color=Color.White,fontSize=19.sp,fontWeight=FontWeight.Bold,modifier=Modifier.weight(1f))
                    }
                    LazyColumn(Modifier.weight(1f).fillMaxWidth(),contentPadding=PaddingValues(12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
                        if(selected==null){
                            item{Text("اختر القارئ",fontSize=21.sp,fontWeight=FontWeight.Bold,color=P132Green)}
                            items(names,key={it}){name->
                                Surface(onClick={selected=name},modifier=Modifier.fillMaxWidth(),color=Color.White,shape=RoundedCornerShape(14.dp),border=BorderStroke(1.dp,P132Gold)){
                                    Row(Modifier.padding(14.dp),verticalAlignment=Alignment.CenterVertically){
                                        Icon(Icons.Rounded.LibraryMusic,null,tint=P132Green)
                                        Spacer(Modifier.width(12.dp))
                                        Column(Modifier.weight(1f)){Text(name,fontSize=17.sp,fontWeight=FontWeight.Bold,color=P132Green);Text(p132Recordings.count{it.reader==name}.toString()+" تسجيل",fontSize=12.sp)}
                                        Icon(Icons.Rounded.ChevronLeft,null,tint=P132Green)
                                    }
                                }
                            }
                            item{Text("المصدر: TVQuran • مختارات وتلاوات نادرة. لا تشمل القائمة كل حفلات القراء بعد.",fontSize=12.sp,color=Color.DarkGray)}
                        }else{
                            item{
                                Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
                                    Text("حفظ التسجيل على الهاتف عند التشغيل",Modifier.weight(1f),color=P132Green,fontSize=13.sp)
                                    Switch(autoSave,onCheckedChange={autoSave=it;prefs.edit().putBoolean("auto_save",it).apply();if(it)current?.let{r->save(r)}})
                                }
                            }
                            items(list,key={it.id}){r->
                                val saved=remember(r.id,revision){P91OfflineAudio.saved(c,r.url)!=null}
                                Surface(color=Color.White,shape=RoundedCornerShape(14.dp),border=BorderStroke(1.dp,P132Gold)){
                                    Row(Modifier.fillMaxWidth().padding(7.dp),verticalAlignment=Alignment.CenterVertically){
                                        IconButton(onClick={start(r)}){Icon(Icons.Rounded.PlayArrow,"تشغيل",tint=P132Green)}
                                        Column(Modifier.weight(1f)){
                                            Text(r.title,fontWeight=FontWeight.Bold,color=P132Green,fontSize=16.sp)
                                            Text(if(saved)"محفوظ على الهاتف" else if(savingId==r.id)"جاري الحفظ "+percent.coerceAtLeast(0)+"%" else "تسجيل مستقل • TVQuran",fontSize=12.sp)
                                        }
                                        IconButton(onClick={
                                            val k=r.id.toString()
                                            favorites=if(k in favorites)favorites-k else favorites+k
                                            prefs.edit().putStringSet("favorites",favorites).apply()
                                        }){Icon(if(r.id.toString() in favorites)Icons.Rounded.Star else Icons.Rounded.StarBorder,"المفضلة",tint=P132Green)}
                                        IconButton(enabled=savingId<0 && !(saved&&current?.id==r.id),onClick={
                                            if(saved){P91OfflineAudio.removeSaved(c,r.url);revision++}else askSave=r
                                        }){Icon(if(saved)Icons.Rounded.Delete else Icons.Rounded.Download,if(saved)"حذف الحفظ" else "حفظ",tint=P132Green)}
                                    }
                                }
                            }
                        }
                    }
                    current?.let{r->
                        Surface(color=Color.White,border=BorderStroke(1.dp,P132Gold)){
                            Column(Modifier.fillMaxWidth().padding(10.dp)){
                                Text(r.title,fontWeight=FontWeight.Bold,color=P132Green)
                                if(loading)LinearProgressIndicator(Modifier.fillMaxWidth())
                                Slider(value=position.toFloat().coerceIn(0f,duration.coerceAtLeast(1).toFloat()),onValueChange={v->if(ready){runCatching{player?.seekTo(v.toInt())};position=v.toInt()}},valueRange=0f..duration.coerceAtLeast(1).toFloat(),enabled=ready)
                                Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.Center,verticalAlignment=Alignment.CenterVertically){
                                    IconButton(enabled=list.indexOf(r)>0,onClick={list.getOrNull(list.indexOf(r)-1)?.let{start(it)}}){Icon(Icons.Rounded.SkipPrevious,"السابق")}
                                    IconButton(enabled=!loading,onClick={
                                        if(!ready)start(r)else if(playing){runCatching{player?.pause()};playing=false}
                                        else if(focus()){runCatching{player?.start()};playing=true}
                                    }){Icon(if(playing)Icons.Rounded.Pause else Icons.Rounded.PlayArrow,if(playing)"إيقاف مؤقت" else "تشغيل",tint=P132Green)}
                                    IconButton(enabled=list.indexOf(r)<list.lastIndex,onClick={list.getOrNull(list.indexOf(r)+1)?.let{start(it)}}){Icon(Icons.Rounded.SkipNext,"التالي")}
                                }
                            }
                        }
                    }
                    if(error.isNotBlank())Text(error,color=Color(0xFF9A3030),modifier=Modifier.padding(8.dp),fontSize=12.sp)
                    P113ExamNavigation(onBack={back()},onHome={home()},modifier=Modifier.fillMaxWidth().padding(10.dp))
                }
            }
        }
        askSave?.let{r->AlertDialog(onDismissRequest={askSave=null},title={Text("حفظ التسجيل للاستماع دون إنترنت؟")},text={Text("يُحفظ التسجيل داخل مساحة التطبيق للاستخدام الشخصي. قد يستهلك الإنترنت ومساحة التخزين.")},confirmButton={TextButton(onClick={askSave=null;save(r)}){Text("حفظ")}},dismissButton={TextButton(onClick={askSave=null}){Text("إلغاء")}})}
    }
}
''')
# Quiz: one fixed footer per active screen; preserve current exam logic and server requests.
edit(ui+'P107QuizScreen.kt',[('onJoin = { view = "group_join" }, onBack = onClose)','onJoin = { view = "group_join" }, onBack = onClose, onHome=onHome)')])
edit(ui+'P109QuizHome.kt',[
('onJoin:()->Unit,onBack:()->Unit) {','onJoin:()->Unit,onBack:()->Unit,onHome:()->Unit=onBack) {'),
('Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp),','Column(Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState()).padding(16.dp),'),
('            Button(onClick=onBack,modifier=Modifier.fillMaxWidth().height(51.dp),\n                colors=ButtonDefaults.buttonColors(containerColor=p109Green),shape=RoundedCornerShape(25.dp)) {\n                Icon(Icons.Rounded.ArrowBack,null); Spacer(Modifier.width(10.dp));Text("رجوع",fontSize=20.sp)\n            }\n        }','        }\n        P113ExamNavigation(onBack=onBack,onHome=onHome,modifier=Modifier.fillMaxWidth().padding(12.dp))')
])
p=src/(ui+'P108IndividualQuiz.kt');t=p.read_text()
t=t.replace('    val totalPoints=items.indices.sumOf','''    var leaveTarget by remember { mutableStateOf<String?>(null) }
    fun leave(target:String){
        if(stage=="exam")leaveTarget=target
        else if(target=="home")onHome() else onClose()
    }
    leaveTarget?.let{target->AlertDialog(onDismissRequest={leaveTarget=null},
        title={Text("حفظ الاختبار والمغادرة؟")},
        text={Text("سيُحفظ تقدمك ويمكنك متابعة الاختبار المحفوظ لاحقًا.")},
        confirmButton={TextButton(onClick={
            if(items.getOrNull(page)?.voice==true)voiceAnswers=voiceAnswers+(page to draft)
            stopSpeech();saveProgress();leaveTarget=null
            if(target=="home")onHome() else onClose()
        }){Text("حفظ ومغادرة")}},dismissButton={TextButton(onClick={leaveTarget=null}){Text("متابعة")}})}
    val totalPoints=items.indices.sumOf''',1)
t=t.replace('P109QuizHeader("الاختبار الفردي",{ stopSpeech();onClose() },showClose=stage!="exam")','P109QuizHeader("الاختبار الفردي",{ leave("back") },showClose=stage!="exam")')
t=t.replace('Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState())','Column(Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState())')
assert t.count('                P113ExamNavigation(onBack=onClose,onHome=onHome)')==2
t=t.replace('                P113ExamNavigation(onBack=onClose,onHome=onHome)','')
anchor='        }\n    }\n}'
assert t.endswith(anchor+'\n') or t.endswith(anchor)
i=t.rfind(anchor);t=t[:i]+'''        }
        P113ExamNavigation(onBack={leave("back")},onHome={leave("home")},modifier=Modifier.fillMaxWidth().padding(12.dp))
    }
}'''+t[i+len(anchor):];p.write_text(t)
p=src/(ui+'P109GroupRoomScreen.kt');t=p.read_text()
t=t.replace('    Column(Modifier.fillMaxSize().background(examCream)) {','''    var leaveTarget by remember { mutableStateOf<String?>(null) }
    fun leave(target:String){
        if(busy){error="انتظر انتهاء حفظ العملية الحالية";return}
        if(screen=="exam" || myState=="active"){leaveTarget=target;return}
        if(target=="home")onHome() else if(screen=="results"){screen="room";refresh()} else onClose()
    }
    leaveTarget?.let{target->AlertDialog(onDismissRequest={leaveTarget=null},title={Text("مغادرة الامتحان؟")},
        text={Text("الإجابات المؤكدة على الخادم محفوظة، وقد يستمر وقت الامتحان. لن يتم تسليم الاختبار تلقائيًا بسبب المغادرة.")},
        confirmButton={TextButton(onClick={leaveTarget=null;if(target=="home")onHome()else if(screen=="exam"){screen="room";refresh()}else onClose()}){Text("مغادرة")}},
        dismissButton={TextButton(onClick={leaveTarget=null}){Text("متابعة")}})}
    Column(Modifier.fillMaxSize().background(examCream)) {''',1)
t=t.replace('onClose=onClose,showClose=screen!="exam"','onClose={leave("back")},showClose=screen!="exam"')
t=t.replace('Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState())','Column(Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState())')
t=t.replace('Column(Modifier.fillMaxSize().padding(22.dp)','Column(Modifier.weight(1f).fillMaxWidth().padding(22.dp)')
t=t.replace('Button(onClick=onClose,colors=ButtonDefaults.buttonColors(containerColor=examGreen)){Text("العودة إلى التطبيق")}\n            }\n            return@Column','Button(onClick=onClose,colors=ButtonDefaults.buttonColors(containerColor=examGreen)){Text("العودة إلى التطبيق")}\n            }\n            P113ExamNavigation(onBack=onClose,onHome=onHome,modifier=Modifier.fillMaxWidth().padding(12.dp))\n            return@Column')
t=t.replace('Column(Modifier.padding(20.dp)) {\n                        Text("يتم استعادة الأسئلة','Column(Modifier.weight(1f).fillMaxWidth().padding(20.dp)) {\n                        Text("يتم استعادة الأسئلة')
assert t.count('                P113ExamNavigation(onBack=onClose,onHome=onHome)')==2
t=t.replace('                P113ExamNavigation(onBack=onClose,onHome=onHome)','').replace('                P113ExamNavigation(onBack={screen="room";refresh()},onHome=onHome)','')
t=t.replace('        if(busy)LinearProgressIndicator(Modifier.fillMaxWidth(),color=examGold)','        if(busy)LinearProgressIndicator(Modifier.fillMaxWidth(),color=examGold)\n        P113ExamNavigation(onBack={leave("back")},onHome={leave("home")},modifier=Modifier.fillMaxWidth().padding(12.dp))',1)
p.write_text(t)
# Disable outside/system dismissal of quiz dialog so active exam cannot bypass its confirmation.
edit(ui+'QuranScreen.kt',[('    if (p107QuizVisible) androidx.compose.ui.window.Dialog(\n        onDismissRequest = { p107QuizVisible = false },\n        properties = androidx.compose.ui.window.DialogProperties(usePlatformDefaultWidth = false),','    if (p107QuizVisible) androidx.compose.ui.window.Dialog(\n        onDismissRequest = { },\n        properties = androidx.compose.ui.window.DialogProperties(usePlatformDefaultWidth = false,dismissOnBackPress=false,dismissOnClickOutside=false),')])
# Keep the user's saved audio policy, but stream ordinary surah recordings without waiting for full download.
# Existing offline downloader runs in its background scope; do not change verse-based plans or their state.
edit('quran/P52SurahAudio.kt',[
('            if (p129CacheFirst) return url\n            // Do not delay the foreground MediaPlayer on its first play.','            // P132: stream immediately while existing offline acquisition works independently.'),
('        if (p129CacheFirst && surah in 1..114) {','        if (false && p129CacheFirst && surah in 1..114) {')
])
# Source metadata and scope limits are explicit, not fabricated concerts.
(root/'P132_HERITAGE_SOURCES.md').write_text("""# P132 archive
Source selection listings:
https://www.tvquran.com/ar/selections/author/42/embeddable
https://www.tvquran.com/ar/selections/author/78/embeddable
https://www.tvquran.com/ar/selections/author/86/embeddable
https://www.tvquran.com/ar/selections/category/22
Provider describes its audio as a source for other apps and exposes embed and download controls:
https://www.tvquran.com/ar/page/2/
Native player requests source directly, credits provider, private opt-in downloads only, no redistribution of files.
23 source-indexed selections / twelve readers. Two visitor-contributed items are attributed according to provider titles; audio identity not independently verified. Live event, venue and date not asserted without metadata.
Zekr.online API not integrated: legal terms item 11 restricts republication; item 24 does not grant underlying rights; endpoint response not verified.
https://zekr.online/dev
https://zekr.online/pages/legal
No claim of complete archive or licensing for commercial redistribution. More recordings require verified source access and permission.
""")
print("P132 safe patch: fixed quiz navigation, independent 23-recording native archive, immediate surah streaming")
