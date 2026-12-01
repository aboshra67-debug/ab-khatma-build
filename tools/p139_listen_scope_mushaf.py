from pathlib import Path
import sys
root=Path(sys.argv[1]); pub=Path(sys.argv[2]); src=root/"app/src/main/java/com/ab/khatma/ui/screens"
def once(t,a,b):
    assert t.count(a)==1,(a[:120],t.count(a))
    return t.replace(a,b,1)
g=root/"app/build.gradle.kts"; t=g.read_text()
t=once(t,"versionCode = 165","versionCode = 166")
t=once(t,"0.19.138-p138-listen-surah-filter-safe","0.19.139-p139-listen-scope-mushaf-safe")
g.write_text(t)
for asset,remote in [("p135_archive_catalog.json","archive-v1.json"),("p136_tv_catalog.json","heritage-v1.json")]:
    assert (root/"app/src/main/assets"/asset).read_bytes()==(pub/"catalog"/remote).read_bytes()
p=src/"P129ListenHub.kt"; t=p.read_text()
t=once(t,"import kotlinx.coroutines.withContext","import kotlinx.coroutines.withContext\nimport kotlinx.coroutines.launch\nimport com.ab.khatma.quran.QuranRepository")
t=once(t,"onReminderConsumed:()->Unit={}){","onReminderConsumed:()->Unit={},repo:QuranRepository,onExactFollow:(List<Int>)->Unit){")
t=once(t,'    val c=LocalContext.current\n    LaunchedEffect(Unit)','    val c=LocalContext.current\n    val p139Scope=rememberCoroutineScope()\n    var p139Busy by remember{mutableStateOf(false)}\n    LaunchedEffect(Unit)')
a=t.index('    if(sheet=="surah_filter") P138SurahFilterDialog')
b=t.index('    if(picker)',a)
t=t[:a]+'''    fun p139Start(choice:P139ListenChoice){
        if(p139Busy)return
        val voice=r
        val exact=choice.kind!=P139ListenKind.SURAHS || choice.follow
        if(exact && !p139CanFollow(voice)){
            error="هذا القارئ لا يدعم نطاق الآيات بدقة. اختر قارئًا يدعم التلاوة آية بآية."
            return
        }
        if(!exact){
            val valid=choice.surahs.distinct().sorted().filter(voice::canRead)
            if(valid.isEmpty()){error="اختر سورة متاحة أولًا.";return}
            sheet="";follow=false
            withConsent{P52SurahAudio.play(c,valid,cacheFirst=true);revision++}
            return
        }
        sheet="";p139Busy=true
        p139Scope.launch{
            val codes=runCatching{withContext(Dispatchers.Default){p139ListenCodes(c,repo,choice)}}.getOrDefault(emptyList())
            p139Busy=false
            if(P52SurahAudio.savedReciter.id!=voice.id){error="تغير القارئ، أعد تحديد نطاق الاستماع.";return@launch}
            if(codes.isEmpty()){error="تعذر تحديد الآيات لهذا النطاق.";return@launch}
            follow=choice.follow
            withConsent{
                if(choice.follow)onExactFollow(codes)
                else P52SurahAudio.play(c,codes,cacheFirst=true)
                revision++
            }
        }
    }
    if(sheet=="surah_filter") P139ListenPicker(
        available=available,voice=r,favorites=favs,saved=saved.keys,
        initialFollow=follow,onDismiss={sheet=""},
        onFavorite={number->P129ListenState.favorite(c,r.id,number);revision++},
        onAdvanced={sheet="";onAdvanced()},onStart=::p139Start
    )
'''+t[b:]
a=t.index('                    LazyColumn(Modifier.weight(1f).fillMaxWidth()')
b=t.index('                        item{\n                            P129PhotoCard(if(r.availableSurahs',a)
t=t[:a]+'''                    Surface(color=Paper,modifier=Modifier.fillMaxWidth(),shadowElevation=1.dp){
                        Column(Modifier.fillMaxWidth().padding(horizontal=12.dp,vertical=8.dp),verticalArrangement=Arrangement.spacedBy(3.dp)){
                            Button(onClick={sheet="surah_filter"},enabled=!p139Busy,modifier=Modifier.fillMaxWidth().heightIn(min=52.dp),
                                shape=RoundedCornerShape(14.dp),colors=ButtonDefaults.buttonColors(containerColor=Green)){
                                Icon(Icons.Rounded.MenuBook,null,Modifier.size(23.dp),tint=Gold)
                                Spacer(Modifier.width(9.dp))
                                Text("اختيار السور",Modifier.weight(1f),fontSize=18.sp,fontWeight=FontWeight.Bold)
                                Icon(Icons.Rounded.ArrowDropDown,null,tint=Gold)
                            }
                            Text(if(p139Busy)"جارٍ تجهيز نطاق الآيات..." else "السور • الأجزاء • الأحزاب • نطاق الصفحات",fontSize=12.sp,color=Green,
                                modifier=Modifier.fillMaxWidth(),textAlign=TextAlign.Center)
                        }
                    }
                    LazyColumn(Modifier.weight(1f).fillMaxWidth(),contentPadding=PaddingValues(10.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
'''+t[b:]
a=t.index('                        item{\n                            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){\n                                Text("السور"')
b=t.index('                        item{\n                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(5.dp)){\n                                P129PhotoCard("الختمة الصوتية"',a)
t=t[:a]+t[b:]
a=t.index('                        item{\n                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(5.dp)){\n                                P129PhotoCard("الختمة الصوتية"')
b=t.index('                        item{Text("ⓘ',a)
t=t[:a]+'''                        item{
                            P129PhotoCard("الحفلات ونوادر التلاوات","التسجيلات الأصلية",R.drawable.p128_recite,Modifier.fillMaxWidth(),80){sheet="heritage"}
                        }
                        item{
                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(8.dp)){
                                P129PhotoCard("الختمة الصوتية","ورد يومي",R.drawable.p128_read,Modifier.weight(1f),110){sheet="plan"}
                                P129PhotoCard("جدولة الاستماع","تذكير محلي",R.drawable.p128_continue,Modifier.weight(1f),110){sheet="schedule"}
                            }
                        }
                        item{
                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(8.dp)){
                                P129PhotoCard("المحفوظات","الاستماع دون نت",R.drawable.p128_words,Modifier.weight(1f),110){savedReciterFilter=r.id;sheet="saved"}
                                P129PhotoCard("إذاعة القرآن","البث الرسمي",R.drawable.p128_listen,Modifier.weight(1f),110){sheet="radio"}
                            }
                        }
'''+t[b:]
t=once(t,'Icon(Icons.Rounded.Search,"بحث",tint=Gold)','Icon(Icons.Rounded.Search,"اختيار نطاق الاستماع",tint=Gold)')
# Existing favorites, downloads and advanced selection are relocated, not deleted.
for s in [
'    var query by remember{mutableStateOf("")}\n',
'    var surahFilter by remember(r.id){mutableIntStateOf(0)}\n',
'    var all by remember{mutableStateOf(false)}\n',
'    var favoritesOnly by remember{mutableStateOf(false)}\n',
'    var downloadedOnly by remember{mutableStateOf(false)}\n',
'    val normalized=p55Normalize(query).map{it.digitToIntOrNull()?.let{n->(48+n).toChar()}?:it}.joinToString("")\n',
'    val searchFocus=remember{FocusRequester()}\n',
'    val shown=available.filter{(surahFilter==0 || it.number==surahFilter)&&(normalized.isBlank()||p55Normalize(it.name).contains(normalized)||it.number.toString()==normalized)&&(!favoritesOnly||it.number in favs)&&(!downloadedOnly||it.number in saved)}\n']:
    t=once(t,s,"")
p.write_text(t)
p=src/"QuranScreen.kt";t=p.read_text()
t=once(t,'''                onOpenPage = { page ->
                    target = ReadingTarget(key = "saved_page_$page", title = "المنفردات — صفحة $page",''','''                onOpenListenAt = { surah, ayah ->
                    repo.ayah(surah,ayah)?.let { first ->
                        target = ReadingTarget(key="surah_listen_"+surah+"_"+ayah,title="المصحف الشريف",
                            pages=1..604,startPage=first.page,focusAyah=surah to ayah)
                    }
                },
                onOpenPage = { page ->
                    target = ReadingTarget(key = "saved_page_$page", title = "المنفردات — صفحة $page",''')
t=once(t,'                if (P61Flow.enabled) P61FlowReader(','                if (P61Flow.enabled && !currentTarget.key.startsWith("surah_listen_")) P61FlowReader(')
t=once(t,'    initialListenReminderId: String? = null,\n    onInitialReminderConsumed: () -> Unit = {},','    initialListenReminderId: String? = null,\n    onInitialReminderConsumed: () -> Unit = {},\n    onOpenListenAt: (Int,Int)->Unit = { s, _ -> onOpenSurah(s) },')
t=once(t,'''        onAdvanced = { p129ListenHub = false; p55Picker = true },
        onPlanFollow''','''        onAdvanced = { p129ListenHub = false; p55Picker = true },
        repo=repo,
        onExactFollow={ codes ->
            if(codes.isNotEmpty() && p139CanFollow(P52SurahAudio.savedReciter)){
                val first=codes.first()-P52SurahAudio.AYAH_BASE
                P52SurahAudio.play(listenContext,codes,cacheFirst=true)
                P52SurahAudio.followReader=true
                p129ListenHub=false
                onOpenListenAt(first/1000,first%1000)
            }
        },
        onPlanFollow''')
t=once(t,'var coloredMushaf by remember(target.key) { mutableStateOf(prefs.coloredMushaf() || !P55PlainPages.ready) }','var coloredMushaf by remember(target.key) { mutableStateOf(target.key.startsWith("surah_listen_") || prefs.coloredMushaf() || !P55PlainPages.ready) }')
p.write_text(t)
p=src/"P41OfflineMushafPage.kt";t=p.read_text()
t=once(t,'''    val hitMap by produceState<P45VerseHitMap?>(initialValue = null, pageNumber, decorated) {
        value = if (decorated) P45VerseHitMap.load(context,pageNumber) else null
    }''','''    val mapResult by produceState<Triple<Int,Boolean,P45VerseHitMap?>?>(initialValue = null, pageNumber, decorated) {
        value = Triple(pageNumber,decorated,if (decorated) P45VerseHitMap.load(context,pageNumber) else null)
    }
    val hitMap=mapResult?.takeIf{it.first==pageNumber && it.second==decorated}?.third''')
t=once(t,'''    val selectedImage by produceState<ImageBitmap?>(initialValue = null, hitMap, selectedVerse, playingVerse) {
        value = withContext(Dispatchers.Default) { hitMap?.highlight(playingVerse ?: selectedVerse) }
    }''','''    val wantedVerse=playingVerse ?: selectedVerse
    val maskResult by produceState<Triple<P45VerseHitMap?,Pair<Int,Int>?,ImageBitmap?>?>(initialValue = null, hitMap,wantedVerse) {
        value = Triple(hitMap,wantedVerse,withContext(Dispatchers.Default){hitMap?.highlight(wantedVerse)})
    }
    val selectedImage=maskResult?.takeIf{it.first===hitMap && it.second==wantedVerse}?.third''')
p.write_text(t)
helper=src/"P139ListenPicker.kt"
assert not helper.exists()
helper.write_text((Path(__file__).parent/"p139/P139ListenPicker.kt").read_text())
test=root/"app/src/test/java/com/ab/khatma/ui/screens/P139ListenScopeTest.kt"
test.parent.mkdir(parents=True,exist_ok=True)
test.write_text('''package com.ab.khatma.ui.screens
import org.junit.Assert.*
import org.junit.Test
class P139ListenScopeTest{
    @Test fun rangeValidation(){
        assertTrue(p139ValidPages(1,604));assertTrue(p139ValidPages(604,604))
        assertFalse(p139ValidPages(0,1));assertFalse(p139ValidPages(9,8));assertFalse(p139ValidPages(1,605))
    }
    @Test fun acceptsArabicDigits(){assertEquals("604",p139Digits("٦٠٤"));assertEquals("12",p139Digits("1a2"))}
    @Test fun exactRequiresCompatibleVerseAudio(){
        assertTrue(p139CanFollow(com.ab.khatma.quran.P52Reciters.byId("mostafa_ismaeel")))
        assertFalse(p139CanFollow(com.ab.khatma.quran.P52Reciters.byId("refaat_archive")))
        assertFalse(p139CanFollow(com.ab.khatma.quran.P52Reciters.byId("abdulbasit_warsh")))
    }
}
''')
print("P139 fixed scope picker, exact Mushaf navigation, stale highlight guard; library preserved")
