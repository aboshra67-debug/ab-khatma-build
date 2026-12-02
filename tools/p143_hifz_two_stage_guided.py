from pathlib import Path
import sys
root=Path(sys.argv[1]);pub=Path(sys.argv[2]);src=root/"app/src/main/java/com/ab/khatma/ui/screens"
def once(t,a,b):
    assert t.count(a)==1,(a[:110],t.count(a))
    return t.replace(a,b,1)
g=root/"app/build.gradle.kts";t=g.read_text()
t=once(t,"versionCode = 169","versionCode = 170")
t=once(t,"0.19.142-p142-hifz-inline-range-reading-safe","0.19.143-p143-hifz-two-stage-guided-safe")
g.write_text(t)
for asset,remote in [("p135_archive_catalog.json","archive-v1.json"),("p136_tv_catalog.json","heritage-v1.json")]:
    assert (root/"app/src/main/assets"/asset).read_bytes()==(pub/"catalog"/remote).read_bytes()
p=src/"P62Hifz.kt";t=p.read_text()
t=once(t,"import androidx.compose.runtime.Composable","import androidx.compose.runtime.Composable\nimport androidx.compose.runtime.DisposableEffect\nimport androidx.compose.ui.window.Dialog\nimport androidx.compose.ui.window.DialogProperties\nimport com.ab.khatma.quran.P52Reciters")
t=once(t,'    var full by remember { mutableStateOf(false) }\n    BackHandler {\n        if(inlineQuery.isNotBlank())inlineQuery=""\n        else if(full)full=false\n        else onClose()\n    }','''    var full by remember { mutableStateOf(false) }
    var inSession by remember { mutableStateOf(false) }
    var guided by remember { mutableStateOf(true) }
    var currentAyah by remember { mutableIntStateOf(resumedVerse) }
    var confirmed by remember { mutableStateOf(setOf<Int>()) }
    var review by remember { mutableStateOf(setOf<Int>()) }
    var finished by remember { mutableStateOf(false) }
    var tasmee by remember { mutableStateOf<Pair<Int,Int>?>(null) }
    var leaveAsk by remember { mutableStateOf(false) }
    var pauseConfirm by remember { mutableStateOf(false) }
    var guidedHidden by remember { mutableStateOf(false) }
    var resumeSession by remember { mutableStateOf(P140HifzProgress.readSession(context)) }''')
t=once(t,'    val playing = p62PlayingVerse()','''    val playing = p62PlayingVerse()
    fun stopOwn(){
        if(hifzQueue.isNotEmpty()&&P52SurahAudio.queue==hifzQueue)P52SurahAudio.stop()
        hifzQueue=emptyList()
    }
    fun checkpoint(){
        if(inSession && !finished) {
            P140HifzProgress.saveSession(context,surah,from,to,currentAyah,guided,confirmed,review,verseRepeat,rangeRepeat,hide)
            resumeSession=P140HifzProgress.readSession(context)
        }
    }
    fun leaveSession(){
        checkpoint();stopOwn();inSession=false;finished=false;full=false;inlineQuery="";selected=null;message=null
    }
    BackHandler {
        if(inlineQuery.isNotBlank())inlineQuery=""
        else if(inSession && !finished)leaveAsk=true
        else if(inSession)leaveSession()
        else onClose()
    }
    val latestOwnQueue=androidx.compose.runtime.rememberUpdatedState(hifzQueue)
    DisposableEffect(Unit){
        onDispose{
            val owned=latestOwnQueue.value
            if(owned.isNotEmpty()&&P52SurahAudio.queue==owned)P52SurahAudio.stop()
        }
    }
    fun beginSession(resume:Boolean=false){
        if(resume){
            val savedSession=resumeSession
            if(savedSession!=null){
                val limit=surahs.firstOrNull{it.index==savedSession.surah}?.ayahs?:1
                if(p140ValidRange(savedSession.from,savedSession.to,limit)){
                    surah=savedSession.surah;from=savedSession.from;to=savedSession.to
                    currentAyah=savedSession.current.coerceIn(from,to);guided=savedSession.guided
                    confirmed=savedSession.confirmed.filter{it in from..to}.toSet()
                    review=savedSession.review.filter{it in from..to}.toSet()
                    verseRepeat=savedSession.repeats;rangeRepeat=savedSession.rangeRepeats;hide=savedSession.hide
                }else{currentAyah=from;confirmed=emptySet();review=emptySet()}
            }else{
                val last=P140HifzProgress.read(context)?:P117MuallimProgress.read(context)
                if(last!=null){
                    val limit=surahs.firstOrNull{it.index==last.first}?.ayahs?:1
                    surah=last.first;from=last.second.coerceIn(1,limit);to=(from+6).coerceAtMost(limit)
                }
                currentAyah=from;confirmed=emptySet();review=emptySet()
            }
        }else{currentAyah=from;confirmed=emptySet();review=emptySet()}
        stopOwn();guidedHidden=hide;finished=false;selected=null;revealed.clear();inlineQuery="";message=null;inSession=true
        checkpoint()
    }
    fun playHifz(a:Int,b:Int,whole:Boolean){
        val voice=if(teacherMode)P52Reciters.byId("husary_muallim") else P52SurahAudio.savedReciter
        val first=P52SurahAudio.ayahCode(surah,a)
        if(voice.ayahFolder==null || !voice.canRead(first)){
            message="اختر قارئًا يدعم التلاوة آية بآية من تجهيز الحفظ.";return
        }
        val one=(a..b).flatMap{x->List(verseRepeat){P52SurahAudio.ayahCode(surah,x)}}
        val all=List(if(whole)rangeRepeat else 1){one}.flatten()
        if(all.size>600){message="المقطع طويل مع التكرار. قلّل التكرار أو احفظ مجموعة أصغر.";return}
        message=null;all.forEach{P52SurahAudio.customLabels[it]="حفظ: "+repo.surahName(surah)}
        hifzQueue=all.toList()
        P52SurahAudio.play(context,all,sampleId=if(teacherMode)"husary_muallim" else null,
            gapAfterAyahMs=if(teacherMode)repeatGapSeconds*1000 else 0)
    }
    fun moveAyah(next:Int){
        stopOwn();currentAyah=next.coerceIn(from,to);guidedHidden=hide;message=null;selected=null
        checkpoint()
    }
    fun finishSession(){
        stopOwn();finished=true;P140HifzProgress.clearSession(context);resumeSession=null
    }
    fun markAndNext(){
        confirmed=confirmed+currentAyah;review=review-currentAyah
        if(currentAyah==to)finishSession() else moveAyah(currentAyah+1)
    }
    fun markReview(){
        review=review+currentAyah;confirmed=confirmed-currentAyah
        val key=surah.toString()+":"+currentAyah
        if(key !in hard)hard=P140HifzProgress.toggle(context,surah,currentAyah)
        checkpoint()
    }
    fun openTasmee(a:Int,b:Int){stopOwn();checkpoint();tasmee=a to b}
    if(leaveAsk)AlertDialog(onDismissRequest={leaveAsk=false},title={Text("الرجوع للتجهيز؟")},
        text={Text("هيتم حفظ مكانك وتقدر تكمل بعدين.")},
        confirmButton={TextButton(onClick={leaveAsk=false;leaveSession()}){Text("حفظ ورجوع")}},
        dismissButton={TextButton(onClick={leaveAsk=false}){Text("كمّل الحفظ")}})
    tasmee?.let{(a,b)->
        Dialog(onDismissRequest={tasmee=null},properties=DialogProperties(usePlatformDefaultWidth=false)){
            Surface(Modifier.fillMaxSize(),color=P61Paper){
                P61TasmeeScreen(repo,initialSurah=surah,initialFrom=a,initialTo=b,onClose={tasmee=null})
            }
        }
    }''')
# Checkpoint free mode's last actually heard verse (not a claim of memorization).
t=once(t,'''        if(hifzQueue.isNotEmpty() && P52SurahAudio.queue==hifzQueue && P52SurahAudio.isPlaying)
            P140HifzProgress.save(context,s,a)''','''        if(hifzQueue.isNotEmpty() && P52SurahAudio.queue==hifzQueue && P52SurahAudio.isPlaying){
            P140HifzProgress.save(context,s,a)
            if(inSession&&!guided&&s==surah&&a in from..to){currentAyah=a;checkpoint()}
        }''')
t=once(t,'''        if(inlineQuery.isNotBlank())return@LaunchedEffect
        val index=verses.indexOfFirst''','''        if(inlineQuery.isNotBlank()||!inSession||guided)return@LaunchedEffect
        val index=verses.indexOfFirst''')
# Reuse the old actions, but return to this session after voice tasmee.
t=once(t,'OutlinedButton(onClick = { onTasmee(s, a, a) })','OutlinedButton(onClick = { openTasmee(a,a) })')
t=once(t,'                                            P52SurahAudio.play(context, List(verseRepeat) { code },','                                            hifzQueue=List(verseRepeat){code}\n                                            P52SurahAudio.play(context, hifzQueue,')
# Prepare simple 2-page shell, using existing selectors and dialogs.
a=t.index('            Row(Modifier.fillMaxWidth().background(P61Green).padding(horizontal=8.dp)')
b=t.index('            if(!full){',a)
t=t[:a]+'''            Row(Modifier.fillMaxWidth().background(P61Green).padding(horizontal=8.dp),verticalAlignment=Alignment.CenterVertically){
                TextButton(onClick={if(inSession&&!finished)leaveAsk=true else if(inSession)leaveSession() else onClose()}){
                    Text("رجوع",color=Color.White,fontSize=15.sp)
                }
                Column(Modifier.weight(1f)){
                    Text(if(!inSession)"الحفظ" else if(finished)"أحسنت!" else repo.surahName(surah),
                        color=Color.White,fontWeight=FontWeight.Bold,fontSize=20.sp)
                    Text(if(!inSession)"١ • تجهيز الحفظ" else "٢ • جلسة الحفظ",color=Color(0xFFEBD9A5),fontSize=12.sp)
                }
                if(inSession&&!guided&&!finished)TextButton(onClick={full=!full}){Text("تكبير",color=Color.White)}
            }
            if(!inSession){
                P141SearchBar(inlineQuery,{inlineQuery=it},{message=it})
                if(inlineQuery.isNotBlank()){
                    P141SearchResults(repo,inlineQuery,surah,Modifier.weight(1f).fillMaxWidth()){v->
                        val length=(to-from+1).coerceAtLeast(1)
                        surah=v.surah;from=v.ayah;to=(v.ayah+length-1).coerceAtMost(surahs.firstOrNull{it.index==v.surah}?.ayahs?:v.ayah)
                        revealed.clear();selected=null;inlineQuery="";message=null
                    }
                }else{
                    Column(Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState()).padding(12.dp),verticalArrangement=Arrangement.spacedBy(9.dp)){
                        P143SetupCard("١ • ماذا ستحفظ؟"){
                            Button(onClick={rangePicker=0},modifier=Modifier.fillMaxWidth().heightIn(min=48.dp),
                                colors=ButtonDefaults.buttonColors(containerColor=P61Green),shape=RoundedCornerShape(12.dp)){
                                Text(repo.surahName(surah)+"  ▾",fontSize=19.sp,fontWeight=FontWeight.Bold)
                            }
                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(8.dp)){
                                P142RangeField("من الآية",from,count,Modifier.weight(1f)){from=it;to=maxOf(it,to)}
                                P142RangeField("إلى الآية",to,count,Modifier.weight(1f)){to=it;from=minOf(it,from)}
                            }
                            P62ChipRow(listOf("٣ آيات","٥ آيات","١٠ آيات","كاملة").mapIndexed{i,n->n to (if(i==3)from==1&&to==count else to-from+1==listOf(3,5,10)[i])}){i->
                                if(i==3){from=1;to=count}else to=(from+listOf(3,5,10)[i]-1).coerceAtMost(count)
                            }
                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween){
                                TextButton(onClick={rangePicker=2}){Text("اختيار من المصحف",fontSize=14.sp)}
                                TextButton(onClick={rangePicker=3}){Text("الآيات الصعبة",fontSize=14.sp)}
                            }
                        }
                        P143SetupCard("٢ • اسمع وكرر"){
                            OutlinedButton(onClick={reciterOpen=true},modifier=Modifier.fillMaxWidth().heightIn(min=48.dp)){
                                Text(P52SurahAudio.savedReciter.name+" ▾",fontSize=17.sp)
                            }
                            if(P52SurahAudio.savedReciter.ayahFolder==null)
                                Text("اختر قارئًا يدعم التلاوة آية بآية.",color=P61Wrong,fontSize=13.sp)
                            Text("كرر الآية",fontSize=15.sp,color=P61Green)
                            P62ChipRow(listOf(1,3,5,10).map{p62Times(it) to (verseRepeat==it)}){verseRepeat=listOf(1,3,5,10)[it]}
                        }
                        P143SetupCard("٣ • طريقة الحفظ"){
                            P143Choice("حفظ موجّه","آية واحدة في كل مرة",guided){guided=true}
                            P143Choice("حفظ حر","جميع الآيات أو صفحة المصحف",!guided){guided=false}
                            TextButton(onClick={optionsOpen=true},modifier=Modifier.fillMaxWidth()){Text("إعدادات متقدمة",fontSize=14.sp)}
                        }
                        message?.let{Text(it,color=P61Wrong,fontSize=14.sp)}
                    }
                    Column(Modifier.fillMaxWidth().padding(horizontal=12.dp,vertical=5.dp),verticalArrangement=Arrangement.spacedBy(5.dp)){
                        Button(onClick={beginSession()},enabled=p140ValidRange(from,to,count),modifier=Modifier.fillMaxWidth().heightIn(min=54.dp),
                            shape=RoundedCornerShape(14.dp),colors=ButtonDefaults.buttonColors(containerColor=P61Green)){
                            Text("ابدأ الحفظ  ▶",fontWeight=FontWeight.Bold,fontSize=20.sp)
                        }
                        if(resumeSession!=null||P140HifzProgress.read(context)!=null||resumed!=null)
                            OutlinedButton(onClick={beginSession(true)},modifier=Modifier.fillMaxWidth().heightIn(min=48.dp)){
                                Text("أكمل من حيث توقفت",fontSize=16.sp,fontWeight=FontWeight.Bold)
                            }
                    }
                }
                P53BottomNav(onBack=onClose,onHome=onClose,compact=true)
            }else if(finished){
                P143Summary(confirmed.size,to-from+1,review.size,guided,
                    onRepeat={finished=false;currentAyah=from;guidedHidden=hide;confirmed=emptySet();review=emptySet();checkpoint()},
                    onTasmee={openTasmee(from,to)},onBack={leaveSession()})
            }else if(guided){
                val v=verses.firstOrNull{it.ayah==currentAyah}
                val owned=hifzQueue.isNotEmpty()&&P52SurahAudio.queue==hifzQueue
                val busy=owned&&P52SurahAudio.isLoading
                val playingNow=owned&&(P52SurahAudio.isPlaying||P52SurahAudio.awaitingStudentRepeat)
                P143GuidedPane(
                    text=v?.let{P61Words.body(it)}.orEmpty(),ayah=currentAyah,position=currentAyah-from+1,total=to-from+1,
                    confirmed=confirmed.size,hidden=guidedHidden,marked=currentAyah in review,
                    loading=busy,playing=playingNow,paused=owned&&!busy&&!playingNow&&P52SurahAudio.message==null,
                    repeat=verseRepeat,repeatIndex=if(owned)P52SurahAudio.index+1 else 0,
                    note=message?:if(owned)P52SurahAudio.message else null,
                    onPlay={if(owned&&!busy&&playingNow){stopOwn()}else if(owned&&!busy&&P52SurahAudio.message==null){P52SurahAudio.togglePause()}else playHifz(currentAyah,currentAyah,false)},
                    onRepeat={playHifz(currentAyah,currentAyah,false)},
                    onHide={guidedHidden=!guidedHidden},
                    onTasmee={guidedHidden=true;openTasmee(currentAyah,currentAyah)},
                    onReview={markReview();guidedHidden=false},
                    onPrevious={moveAyah(currentAyah-1)},
                    onNext={markAndNext()},
                    onSkip={markReview();if(currentAyah==to)finishSession()else moveAyah(currentAyah+1)})
            }else{
'''+t[b:]
# Free session: retain original reader body and actions; remove setup-only controls from it.
a=t.index('            if(!full){',t.index('            }else if(guided){'))
b=t.index('            if(inlineQuery.isBlank()){\n                Row(',a)
t=t[:a]+t[b:]
# The legacy free session still uses the existing full-width Quran reader and original Mushaf.
a=t.index('                        onClick = {\n                            val one = (from..to).flatMap',t.index('            // pinned controls'))
b=t.index('                        modifier = Modifier.weight(2f)',a)
t=t[:a]+'''                        onClick = { playHifz(from,to,true) },
'''+t[b:]
t=once(t,'onClick = { onTasmee(surah, from, to) },','onClick = { openTasmee(from,to) },')
t=once(t,'            if(inlineQuery.isBlank())P53BottomNav(onBack = onClose, onHome = onClose,compact=true)','''            Row(Modifier.fillMaxWidth().padding(horizontal=8.dp),horizontalArrangement=Arrangement.spacedBy(6.dp)){
                OutlinedButton(onClick={leaveAsk=true},modifier=Modifier.weight(1f)){Text("التجهيز")}
                Button(onClick={finishSession()},modifier=Modifier.weight(1f),colors=ButtonDefaults.buttonColors(containerColor=P61Green)){Text("إنهاء الجلسة")}
            }
            }''')
# Preserve the existing outer callback for binary compatibility; both session modes use the original tasmee screen inline.
p.write_text(t)
# Account-scoped resume record, kept separate from the existing last-played verse and hard-verse set.
p=src/"P140HifzRange.kt";t=p.read_text()
t=once(t,'    fun hard(c:Context)=','''    data class Session(val surah:Int,val from:Int,val to:Int,val current:Int,val guided:Boolean,
        val confirmed:Set<Int>,val review:Set<Int>,val repeats:Int,val rangeRepeats:Int,val hide:Boolean)
    fun saveSession(c:Context,s:Int,a:Int,b:Int,cur:Int,guided:Boolean,confirmed:Set<Int>,review:Set<Int>,repeats:Int,rangeRepeats:Int,hide:Boolean){
        if(s !in 1..114 || !p140ValidRange(a,b,286) || cur !in a..b)return
        val j=org.json.JSONObject().put("s",s).put("a",a).put("b",b).put("cur",cur).put("guided",guided)
            .put("confirmed",org.json.JSONArray(confirmed.toList())).put("review",org.json.JSONArray(review.toList()))
            .put("repeats",repeats).put("rangeRepeats",rangeRepeats).put("hide",hide)
        prefs(c).edit().putString(key(c)+"_session",j.toString()).apply()
    }
    fun readSession(c:Context):Session?=runCatching{
        val raw=prefs(c).getString(key(c)+"_session",null)?:return null
        val j=org.json.JSONObject(raw)
        fun nums(k:String):Set<Int>{
            val arr=j.optJSONArray(k)?:return emptySet()
            return (0 until arr.length()).map{arr.optInt(it)}.filter{it in 1..286}.toSet()
        }
        val s=j.getInt("s");val a=j.getInt("a");val b=j.getInt("b");val cur=j.getInt("cur")
        if(s !in 1..114 || !p140ValidRange(a,b,286) || cur !in a..b)return null
        Session(s,a,b,cur,j.optBoolean("guided",true),nums("confirmed"),nums("review"),
            j.optInt("repeats",3).coerceIn(1,10),j.optInt("rangeRepeats",1).coerceIn(1,5),j.optBoolean("hide",false))
    }.getOrNull()
    fun clearSession(c:Context){prefs(c).edit().remove(key(c)+"_session").apply()}
    fun hard(c:Context)=''')
p.write_text(t)
# Add only new UI helpers; existing audio engine and Quran data are untouched.
helper=src/"P143HifzGuided.kt";assert not helper.exists()
helper.write_text((Path(__file__).parent/"p143/P143HifzGuided.kt").read_text())
# Name the actual visible entry consistently, not the guide or legacy archives.
p=src/"P108MushafUi.kt";t=p.read_text()
t=once(t,'P108Feature("المصحف المعلّم","الحصري · ترديد وتسميع",R.drawable.p128_learn,onHifz)','P108Feature("الحفظ","حفظ موجّه · تكرار وتسميع",R.drawable.p128_learn,onHifz)')
p.write_text(t)
print("P143: two-stage Hifz, guided per-ayah session, existing free reader, local resume, existing voice tasmee")
