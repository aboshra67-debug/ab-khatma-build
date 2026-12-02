from pathlib import Path
import sys
root=Path(sys.argv[1]);pub=Path(sys.argv[2]);src=root/"app/src/main/java/com/ab/khatma/ui/screens"
def once(t,a,b):
    assert t.count(a)==1,(a[:120],t.count(a))
    return t.replace(a,b,1)
g=root/"app/build.gradle.kts";t=g.read_text()
t=once(t,"versionCode = 170","versionCode = 171")
t=once(t,"0.19.143-p143-hifz-two-stage-guided-safe","0.19.144-p144-simple-hifz-scope-safe")
g.write_text(t)
for asset,remote in [("p135_archive_catalog.json","archive-v1.json"),("p136_tv_catalog.json","heritage-v1.json")]:
    assert (root/"app/src/main/assets"/asset).read_bytes()==(pub/"catalog"/remote).read_bytes()
p=src/"P62Hifz.kt";t=p.read_text()
t=once(t,"import com.ab.khatma.quran.QuranRepository","import com.ab.khatma.quran.QuranRepository\nimport com.ab.khatma.quran.QuranAyah")
t=once(t,'    var currentAyah by remember { mutableIntStateOf(resumedVerse) }','''    var scopeKind by remember { mutableIntStateOf(0) }
    var hizbNumber by remember { mutableIntStateOf(1) }
    var pageNumber by remember { mutableIntStateOf(1) }
    // Session positions are 1-based within the exact ordered list, not ayah numbers.
    var currentAyah by remember { mutableIntStateOf(1) }''')
t=once(t,'var tasmee by remember { mutableStateOf<Pair<Int,Int>?>(null) }','var tasmee by remember { mutableStateOf<List<QuranAyah>?>(null) }')
t=once(t,'val revealed = remember { mutableStateMapOf<Int, Boolean>() }','val revealed = remember { mutableStateMapOf<String, Boolean>() }')
t=once(t,'    val verses = remember(surah, from, to) { repo.loadSurah(surah).filter { it.ayah in from..to } }','''    fun scopeVerses():List<QuranAyah> = when(scopeKind){
        1 -> P64Hizb.verses(context,repo,hizbNumber,0)
        2 -> repo.loadPage(pageNumber)
        else -> repo.loadSurah(surah).filter{it.ayah in from..to}
    }
    val verses = remember(scopeKind,hizbNumber,pageNumber,surah,from,to){
        scopeVerses().distinctBy{it.surah to it.ayah}.sortedWith(compareBy({it.surah},{it.ayah}))
    }
    val scopeLabel=when(scopeKind){1->"الحزب "+p61Digits(hizbNumber);2->"صفحة "+p61Digits(pageNumber);else->repo.surahName(surah)}''')
t=once(t,'            P140HifzProgress.saveSession(context,surah,from,to,currentAyah,guided,confirmed,review,verseRepeat,rangeRepeat,hide)','''            val items=scopeVerses()
            if(currentAyah !in 1..items.size)return
            val offset=if(scopeKind==0)from-1 else 0
            P140HifzProgress.saveSession(context,surah,
                if(scopeKind==0)from else 1,if(scopeKind==0)to else items.size,
                currentAyah+offset,guided,confirmed.map{it+offset}.toSet(),review.map{it+offset}.toSet(),
                verseRepeat,rangeRepeat,hide,scopeKind,if(scopeKind==1)hizbNumber else if(scopeKind==2)pageNumber else 0)''')
a=t.index('        if(resume){',t.index('    fun beginSession'))
b=t.index('        stopOwn();guidedHidden=hide;',a)
t=t[:a]+'''        if(resume){
            val savedSession=resumeSession
            if(savedSession!=null){
                scopeKind=savedSession.kind
                if(scopeKind==1)hizbNumber=savedSession.number
                if(scopeKind==2)pageNumber=savedSession.number
                surah=savedSession.surah
                if(scopeKind==0){from=savedSession.from;to=savedSession.to}
                val items=scopeVerses()
                if(items.isEmpty()){message="تعذر استعادة النطاق.";return}
                val offset=if(scopeKind==0)from-1 else 0
                currentAyah=(savedSession.current-offset).coerceIn(1,items.size)
                guided=savedSession.guided
                confirmed=savedSession.confirmed.map{it-offset}.filter{it in 1..items.size}.toSet()
                review=savedSession.review.map{it-offset}.filter{it in 1..items.size}.toSet()
                verseRepeat=savedSession.repeats;rangeRepeat=savedSession.rangeRepeats;hide=savedSession.hide
            }else{
                val last=P140HifzProgress.read(context)?:P117MuallimProgress.read(context)
                if(last!=null){
                    scopeKind=0
                    val limit=surahs.firstOrNull{it.index==last.first}?.ayahs?:1
                    surah=last.first;from=last.second.coerceIn(1,limit);to=(from+6).coerceAtMost(limit)
                }
                currentAyah=1;confirmed=emptySet();review=emptySet()
            }
        }else{currentAyah=1;confirmed=emptySet();review=emptySet()}
        if(scopeVerses().isEmpty()){message="اختر نطاقًا صحيحًا للحفظ.";return}
'''+t[b:]
t=once(t,'''        val first=P52SurahAudio.ayahCode(surah,a)
        if(voice.ayahFolder==null || !voice.canRead(first)){''','''        val items=verses.drop(a-1).take(b-a+1)
        val codes=items.map{P52SurahAudio.ayahCode(it.surah,it.ayah)}
        if(codes.isEmpty() || voice.ayahFolder==null || codes.any{!voice.canRead(it)}){''')
t=once(t,'val one=(a..b).flatMap{x->List(verseRepeat){P52SurahAudio.ayahCode(surah,x)}}','val one=codes.flatMap{x->List(verseRepeat){x}}')
t=once(t,'message=null;all.forEach{P52SurahAudio.customLabels[it]="حفظ: "+repo.surahName(surah)}','message=null;items.forEach{P52SurahAudio.customLabels[P52SurahAudio.ayahCode(it.surah,it.ayah)]="حفظ: "+repo.surahName(it.surah)}')
t=once(t,'currentAyah=next.coerceIn(from,to)','currentAyah=next.coerceIn(1,verses.size.coerceAtLeast(1))')
t=once(t,'if(currentAyah==to)finishSession() else moveAyah(currentAyah+1)','if(currentAyah==verses.size)finishSession() else moveAyah(currentAyah+1)')
t=once(t,'''        val key=surah.toString()+":"+currentAyah
        if(key !in hard)hard=P140HifzProgress.toggle(context,surah,currentAyah)''','''        val v=verses.getOrNull(currentAyah-1)?:return
        val key=v.surah.toString()+":"+v.ayah
        if(key !in hard)hard=P140HifzProgress.toggle(context,v.surah,v.ayah)''')
t=once(t,'    fun openTasmee(a:Int,b:Int){stopOwn();checkpoint();tasmee=a to b}','''    fun openTasmee(a:Int,b:Int){
        val range=verses.drop(a-1).take(b-a+1)
        if(range.isNotEmpty()){stopOwn();checkpoint();tasmee=range}
    }''')
t=once(t,'    tasmee?.let{(a,b)->','    tasmee?.let{range->')
t=once(t,'P61TasmeeScreen(repo,initialSurah=surah,initialFrom=a,initialTo=b,onClose={tasmee=null})','P61TasmeeScreen(repo,initialSurah=range.first().surah,initialFrom=range.first().ayah,initialTo=range.first().ayah,exactVerses=range,onClose={tasmee=null})')
t=once(t,'var page by remember(surah,from,to){mutableIntStateOf(firstPage)}','var page by remember(scopeKind,hizbNumber,pageNumber,surah,from,to){mutableIntStateOf(firstPage)}')
t=once(t,'if(inSession&&!guided&&s==surah&&a in from..to){currentAyah=a;checkpoint()}','''if(inSession&&!guided){
                val index=verses.indexOfFirst{it.surah==s&&it.ayah==a}
                if(index>=0){currentAyah=index+1;checkpoint()}
            }''')
t=once(t,'    fun chooseSurah(n: Int) {\n        surah = n','    fun chooseSurah(n: Int) {\n        scopeKind=0\n        surah = n')
t=once(t,'        surah=s;from=a;to=b;revealed.clear();selected=null','        scopeKind=0;surah=s;from=a;to=b;revealed.clear();selected=null')
t=once(t,'LaunchedEffect(surah,from,to,inlineQuery.isBlank(),showMushaf)','LaunchedEffect(verses,inlineQuery.isBlank(),showMushaf)')
t=once(t,'OutlinedButton(onClick = { openTasmee(a,a) })','OutlinedButton(onClick = { val i=verses.indexOfFirst{it.surah==s&&it.ayah==a};if(i>=0)openTasmee(i+1,i+1) })')
t=once(t,'else if(finished)"أحسنت!" else repo.surahName(surah)','else if(finished)"أحسنت!" else scopeLabel')
t=once(t,'                        surah=v.surah;from=v.ayah;to=','                        scopeKind=0;surah=v.surah;from=v.ayah;to=')
a=t.index('                        P143SetupCard("١ • ماذا ستحفظ؟"){')
b=t.index('                        P143SetupCard("٢ • اسمع وكرر"){',a)
t=t[:a]+'''                        P143SetupCard("ماذا تريد أن تحفظ؟"){
                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(5.dp)){
                                listOf("سورة","حزب","صفحة").forEachIndexed{i,label->
                                    Button(onClick={scopeKind=i;message=null},modifier=Modifier.weight(1f).heightIn(min=48.dp),
                                        contentPadding=PaddingValues(horizontal=2.dp),
                                        shape=RoundedCornerShape(10.dp),
                                        colors=ButtonDefaults.buttonColors(containerColor=if(scopeKind==i)P61Green else Color(0xFFE5EFE5),
                                            contentColor=if(scopeKind==i)Color.White else P61Green)){
                                        Text(label,fontSize=17.sp,fontWeight=FontWeight.Bold)
                                    }
                                }
                            }
                            when(scopeKind){
                                0->{
                                    P62SurahPicker(repo,surah){chooseSurah(it)}
                                    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(8.dp)){
                                        P142RangeField("من الآية",from,count,Modifier.weight(1f)){from=it;to=maxOf(it,to)}
                                        P142RangeField("إلى الآية",to,count,Modifier.weight(1f)){to=it;from=minOf(it,from)}
                                    }
                                }
                                1->P142RangeField("رقم الحزب (١–٦٠)",hizbNumber,60,Modifier.fillMaxWidth()){hizbNumber=it}
                                2->P142RangeField("رقم الصفحة (١–٦٠٤)",pageNumber,604,Modifier.fillMaxWidth()){pageNumber=it}
                            }
                            if(verses.isNotEmpty())Text("النطاق: "+p61Digits(verses.size)+" آية",color=P61Green,fontSize=13.sp)
                        }
'''+t[b:]
# Relocate shortcuts and review selection rather than deleting them.
t=once(t,'                                Text("تكرار كل آية", color = P61Ink.copy(alpha = 0.65f), fontSize = 12.sp)','''                                if(scopeKind==0){
                                    Text("اختصار نطاق الآيات",color=P61Green,fontSize=13.sp)
                                    P62ChipRow(listOf("٣ آيات","٥ آيات","١٠ آيات","كاملة").mapIndexed{i,n->n to (if(i==3)from==1&&to==count else to-from+1==listOf(3,5,10)[i])}){i->
                                        if(i==3){from=1;to=count}else to=(from+listOf(3,5,10)[i]-1).coerceAtMost(count)
                                    }
                                }
                                Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween){
                                    TextButton(onClick={optionsOpen=false;rangePicker=2}){Text("من المصحف")}
                                    TextButton(onClick={optionsOpen=false;rangePicker=3}){Text("الآيات الصعبة")}
                                }
                                Text("تكرار كل آية", color = P61Ink.copy(alpha = 0.65f), fontSize = 12.sp)''')
t=once(t,'enabled=p140ValidRange(from,to,count),modifier=Modifier.fillMaxWidth()','enabled=verses.isNotEmpty()&&(scopeKind!=0||p140ValidRange(from,to,count)),modifier=Modifier.fillMaxWidth()')
t=once(t,'P143Summary(confirmed.size,to-from+1,review.size,guided,','P143Summary(confirmed.size,verses.size,review.size,guided,')
t=once(t,'onRepeat={finished=false;currentAyah=from;','onRepeat={finished=false;currentAyah=1;')
t=once(t,'onTasmee={openTasmee(from,to)},onBack','onTasmee={openTasmee(1,verses.size)},onBack')
t=once(t,'val v=verses.firstOrNull{it.ayah==currentAyah}','val v=verses.getOrNull(currentAyah-1)')
t=once(t,'text=v?.let{P61Words.body(it)}.orEmpty(),ayah=currentAyah,position=currentAyah-from+1,total=to-from+1,','text=v?.let{P61Words.body(it)}.orEmpty(),ayah=v?.ayah?:1,position=currentAyah,total=verses.size,surahName=v?.let{repo.surahName(it.surah)}.orEmpty(),')
t=once(t,'if(currentAyah==to)finishSession()else moveAyah(currentAyah+1)','if(currentAyah==verses.size)finishSession()else moveAyah(currentAyah+1)')
# The free reader has no search field in-session; leave its legacy path intact but use actual verse identities.
t=once(t,'if(ss==surah&&aa in from..to)selected=ss.toString()+":"+aa','if(verses.any{it.surah==ss&&it.ayah==aa})selected=ss.toString()+":"+aa')
t=once(t,'val shown=!hide||revealed[v.ayah]==true','val shown=!hide||revealed[key]==true')
t=once(t,'if(hide)revealed[v.ayah]=!(revealed[v.ayah]?:false)','if(hide)revealed[key]=!(revealed[key]?:false)')
t=once(t,'                        Surface(onClick={selected=if(chosen&&!hide)null else key;','''                        if(scopeKind!=0 && (verses.firstOrNull()?.let{it.surah==v.surah&&it.ayah==v.ayah}==true || v.ayah==1))
                            Text(repo.surahName(v.surah),Modifier.fillMaxWidth().padding(6.dp),textAlign=TextAlign.Center,color=P61Green,fontWeight=FontWeight.Bold)
                        Surface(onClick={selected=if(chosen&&!hide)null else key;''')
t=once(t,'onClick = { playHifz(from,to,true) },','onClick = { playHifz(1,verses.size,true) },')
t=once(t,'onClick = { openTasmee(from,to) },','onClick = { openTasmee(1,verses.size) },')
# Invalid numeric drafts must not silently start a different range.
t=once(t,'    var pageNumber by remember { mutableIntStateOf(1) }','''    var pageNumber by remember { mutableIntStateOf(1) }
    var invalidFields by remember(scopeKind,surah){mutableStateOf(setOf<String>())}
    fun validateField(key:String,valid:Boolean){invalidFields=if(valid)invalidFields-key else invalidFields+key}''')
t=once(t,'P142RangeField("من الآية",from,count,Modifier.weight(1f)){','P142RangeField("من الآية",from,count,Modifier.weight(1f),{validateField("from",it)}){')
t=once(t,'P142RangeField("إلى الآية",to,count,Modifier.weight(1f)){','P142RangeField("إلى الآية",to,count,Modifier.weight(1f),{validateField("to",it)}){')
t=once(t,'P142RangeField("رقم الحزب (١–٦٠)",hizbNumber,60,Modifier.fillMaxWidth()){','P142RangeField("رقم الحزب (١–٦٠)",hizbNumber,60,Modifier.fillMaxWidth(),{validateField("hizb",it)}){')
t=once(t,'P142RangeField("رقم الصفحة (١–٦٠٤)",pageNumber,604,Modifier.fillMaxWidth()){','P142RangeField("رقم الصفحة (١–٦٠٤)",pageNumber,604,Modifier.fillMaxWidth(),{validateField("page",it)}){')
t=once(t,'enabled=verses.isNotEmpty()&&(scopeKind!=0||p140ValidRange(from,to,count))','enabled=invalidFields.isEmpty()&&verses.isNotEmpty()&&(scopeKind!=0||p140ValidRange(from,to,count))')
t=once(t,'private fun P142RangeField(label:String,value:Int,max:Int,modifier:Modifier=Modifier,onChange:(Int)->Unit)','private fun P142RangeField(label:String,value:Int,max:Int,modifier:Modifier=Modifier,onValidity:(Boolean)->Unit={},onChange:(Int)->Unit)')
t=once(t,'    val valid=draft.toIntOrNull()?.let{it in 1..max}==true','    val valid=draft.toIntOrNull()?.let{it in 1..max}==true\n    LaunchedEffect(valid){onValidity(valid)}')
t=once(t,'                draft=p140Number(raw)\n                draft.toIntOrNull()?.takeIf{it in 1..max}?.let(onChange)','                draft=p140Number(raw)\n                val number=draft.toIntOrNull()?.takeIf{it in 1..max}\n                onValidity(number!=null)\n                number?.let(onChange)')
t=once(t,'modifier=Modifier.weight(1f).onFocusChanged{if(!it.isFocused&&!valid)draft=value.toString()},','modifier=Modifier.weight(1f),')
t=once(t,'                            if(verses.isNotEmpty())Text("النطاق: "+p61Digits(verses.size)+" آية",color=P61Green,fontSize=13.sp)','''                            if(invalidFields.isNotEmpty())Text("أدخل رقمًا صحيحًا ضمن النطاق.",color=P61Wrong,fontSize=13.sp)
                            else if(verses.isNotEmpty())Text("النطاق: "+p61Digits(verses.size)+" آية",color=P61Green,fontSize=13.sp)''')
p.write_text(t)
p=src/"P140HifzRange.kt";t=p.read_text()
t=once(t,'val confirmed:Set<Int>,val review:Set<Int>,val repeats:Int,val rangeRepeats:Int,val hide:Boolean)','val confirmed:Set<Int>,val review:Set<Int>,val repeats:Int,val rangeRepeats:Int,val hide:Boolean,val kind:Int=0,val number:Int=0)')
t=once(t,'rangeRepeats:Int,hide:Boolean){\n        if(s !in 1..114 || !p140ValidRange(a,b,286) || cur !in a..b)return','''rangeRepeats:Int,hide:Boolean,kind:Int=0,number:Int=0){
        if(s !in 1..114 || !p144ValidStoredScope(kind,number,a,b,cur))return''')
t=once(t,'.put("repeats",repeats).put("rangeRepeats",rangeRepeats).put("hide",hide)','.put("repeats",repeats).put("rangeRepeats",rangeRepeats).put("hide",hide).put("kind",kind).put("number",number)')
t=once(t,'.filter{it in 1..286}.toSet()','.filter{it in 1..6236}.toSet()')
t=once(t,'        if(s !in 1..114 || !p140ValidRange(a,b,286) || cur !in a..b)return null','''        val kind=j.optInt("kind",0);val number=j.optInt("number",0)
        if(s !in 1..114 || !p144ValidStoredScope(kind,number,a,b,cur))return null''')
t=once(t,'j.optBoolean("hide",false))','j.optBoolean("hide",false),kind,number)')
t+='''
internal fun p144ValidStoredScope(kind:Int,number:Int,a:Int,b:Int,cur:Int):Boolean{
    val scopeValid=when(kind){
        0->number==0 && p140ValidRange(a,b,286)
        1->number in 1..60 && a==1 && b in 1..6236
        2->number in 1..604 && a==1 && b in 1..6236
        else->false
    }
    return scopeValid && cur in a..b
}
'''
p.write_text(t)
p=src/"P143HifzGuided.kt";t=p.read_text()
t=once(t,'internal fun ColumnScope.P143GuidedPane(text:String,ayah:Int,position:Int,total:Int,confirmed:Int,hidden:Boolean,','internal fun ColumnScope.P143GuidedPane(text:String,ayah:Int,position:Int,total:Int,surahName:String,confirmed:Int,hidden:Boolean,')
t=once(t,'Text("الآية "+p61Digits(ayah),','Text(surahName+" • الآية "+p61Digits(ayah),')
p.write_text(t)
p=src/"P61Tasmee.kt";t=p.read_text()
t=once(t,'    initialTo: Int? = null,\n    onClose: () -> Unit,','    initialTo: Int? = null,\n    exactVerses: List<QuranAyah>? = null,\n    onClose: () -> Unit,')
t=once(t,'remember(scopeMode, surah, from, to, pageFrom, pageTo, juz, hizb, quarter) {\n        when (scopeMode)','remember(scopeMode, surah, from, to, pageFrom, pageTo, juz, hizb, quarter, exactVerses) {\n        exactVerses ?: when (scopeMode)')
a=t.index('                        Row(Modifier.horizontalScroll(rememberScrollState())',t.index('P61Stage.SETUP -> {'))
b=t.index('                        Surface(shape = RoundedCornerShape(14.dp)',a)
t=t[:a]+'                        if(exactVerses==null){\n'+t[a:b]+'                        }\n'+t[b:]
a=t.index('                        Text("أو اكتب ما حفظته بنفسك:"')
b=t.index('                        Button(',a)
t=t[:a]+'                        if(exactVerses==null){\n'+t[a:b]+'                        }\n'+t[b:]
t=once(t,'transcript = (committed + " " + typed).trim()','transcript = (committed + if(exactVerses==null)" "+typed else "").trim()')
# For the Hifz route only, never suggest typed recitation as a fallback.
t=t.replace('recMessage = "التعرف على الصوت يحتاج إنترنت. اتصل بالشبكة وحاول تاني، أو اكتب ما حفظته بالكتابة."','recMessage = if(exactVerses!=null)"التعرف على الصوت يحتاج إنترنت. اتصل بالشبكة وحاول تاني." else "التعرف على الصوت يحتاج إنترنت. اتصل بالشبكة وحاول تاني، أو اكتب ما حفظته بالكتابة."')
t=t.replace('recMessage = "خدمة التعرف على الصوت لا تعمل الآن على هذا الموبايل. اكتب ما حفظته بالكتابة وسنقارنه."','recMessage = if(exactVerses!=null)"خدمة التعرف على الصوت لا تعمل الآن. حاول مرة أخرى." else "خدمة التعرف على الصوت لا تعمل الآن على هذا الموبايل. اكتب ما حفظته بالكتابة وسنقارنه."')
t=t.replace('recMessage = "خدمة التعرف على الصوت غير موجودة على هذا الموبايل. اكتب ما حفظته بالكتابة وسنقارنه."','recMessage = if(exactVerses!=null)"خدمة التعرف على الصوت غير متاحة على هذا الموبايل." else "خدمة التعرف على الصوت غير موجودة على هذا الموبايل. اكتب ما حفظته بالكتابة وسنقارنه."')
t=t.replace('else recMessage = "بدون إذن الميكروفون اكتب ما حفظته بالكتابة وسنقارنه."','else recMessage = if(exactVerses!=null)"اسمح باستخدام الميكروفون للتسميع الصوتي." else "بدون إذن الميكروفون اكتب ما حفظته بالكتابة وسنقارنه."')
t=once(t,'import kotlinx.coroutines.delay','import kotlinx.coroutines.delay\nimport kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.withContext\nimport androidx.compose.runtime.produceState\nimport androidx.compose.material3.LinearProgressIndicator')
t=once(t,'''    val result: P61Compare? = remember(stage, transcript, expected) {
        if (stage == P61Stage.CHECK) p61Compare(expected, transcript) else null
    }''','''    val result: P61Compare? by produceState<P61Compare?>(null,stage,transcript,expected){
        value=null
        if(stage==P61Stage.CHECK){
            value=withContext(Dispatchers.Default){p61Compare(expected,transcript)}
        }
    }''')
t=once(t,'                        val r = result\n                        if (r != null) {','''                        val r = result
                        if(r==null){
                            LinearProgressIndicator(Modifier.fillMaxWidth())
                            Text("جارٍ مراجعة التسميع...",color=P61Green)
                        }
                        if (r != null) {''')
a=t.index('                            Text("ما سمعه التطبيق (عدّله لو أخطأ في السمع):"')
b=t.index('                            Button(',a)
t=t[:a]+'                            if(exactVerses==null){\n'+t[a:b]+'                            }\n'+t[b:]
# Prevent empty automatic transcripts from being misinterpreted as a failed recitation in this route.
t=once(t,'                                transcript = (committed + if(exactVerses==null)" "+typed else "").trim()\n                                stage = P61Stage.CHECK','''                                transcript = (committed + if(exactVerses==null)" "+typed else "").trim()
                                if(exactVerses!=null && transcript.isBlank()){
                                    recMessage="لم يتم التعرف على تلاوة. أعد التسميع."
                                }else if(exactVerses!=null && expected.size.toLong()*P61Words.words(transcript).size>12000000L){
                                    recMessage="التسميع طويل جدًا للمراجعة الآلية؛ اختر مقطعًا أقصر."
                                }else stage = P61Stage.CHECK''')
p.write_text(t)
test=root/"app/src/test/java/com/ab/khatma/ui/screens/P144HifzScopeTest.kt";test.parent.mkdir(parents=True,exist_ok=True)
test.write_text('''package com.ab.khatma.ui.screens
import org.junit.Assert.*
import org.junit.Test
class P144HifzScopeTest{
    @Test fun legacySurahResume(){assertTrue(p144ValidStoredScope(0,0,255,257,256));assertFalse(p144ValidStoredScope(0,0,1,287,1))}
    @Test fun hizbAndPageBounds(){assertTrue(p144ValidStoredScope(1,60,1,150,149));assertTrue(p144ValidStoredScope(2,604,1,15,15));assertFalse(p144ValidStoredScope(1,61,1,5,1));assertFalse(p144ValidStoredScope(2,605,1,5,1));assertFalse(p144ValidStoredScope(2,1,1,5,6))}
}
''')
print("P144 simple scope selection, multi-surah guided/free Hifz, exact voice tasmee, legacy resume migration")
