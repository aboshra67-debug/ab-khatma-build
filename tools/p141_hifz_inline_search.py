from pathlib import Path
import sys
root=Path(sys.argv[1]);pub=Path(sys.argv[2]);src=root/"app/src/main/java/com/ab/khatma/ui/screens"
def once(t,a,b):
    assert t.count(a)==1,(a[:100],t.count(a))
    return t.replace(a,b,1)
g=root/"app/build.gradle.kts";t=g.read_text()
t=once(t,"versionCode = 167","versionCode = 168")
t=once(t,"0.19.140-p140-compact-hifz-smart-range","0.19.141-p141-hifz-inline-search-safe")
g.write_text(t)
for asset,remote in [("p135_archive_catalog.json","archive-v1.json"),("p136_tv_catalog.json","heritage-v1.json")]:
    assert (root/"app/src/main/assets"/asset).read_bytes()==(pub/"catalog"/remote).read_bytes()
for name in ("P141ArabicSearch.kt","P141HifzSearch.kt"):
    assert not (src/name).exists()
    (src/name).write_text((Path(__file__).parent/"p141"/name).read_text())
p=src/"P140HifzRange.kt";t=p.read_text()
a=t.index('        }else if(tab==1 && p140SearchNorm(query).length>=3){')
b=t.index('\n    }\n    Dialog',a)
t=t[:a]+'''        }else if(tab==1 && query.isNotBlank()){
            searching=true
            try{
                delay(120)
                matches=P141VerseIndex.search(repo,query,s)
            }finally{searching=false}
        }'''+t[b:]
p.write_text(t)
p=src/"P62Hifz.kt";t=p.read_text()
t=once(t,'    var optionsOpen by remember { mutableStateOf(false) }','''    var optionsOpen by remember { mutableStateOf(false) }
    var rangeOpen by remember { mutableStateOf(false) }
    var reciterOpen by remember { mutableStateOf(false) }
    var inlineQuery by remember { mutableStateOf("") }''')
t=once(t,'    BackHandler { onClose() }','')
t=once(t,'    var full by remember { mutableStateOf(false) }','''    var full by remember { mutableStateOf(false) }
    BackHandler {
        if(inlineQuery.isNotBlank())inlineQuery=""
        else if(full)full=false
        else onClose()
    }''')
t=once(t,'    val paragraphIndex = 2','''    val paragraphIndex = 0
    LaunchedEffect(surah,from,to,inlineQuery.isBlank()){if(inlineQuery.isBlank())listState.scrollToItem(0)}''')
a=t.index('                // 0 — the range')
b=t.index('                // 2 — the verses',a)
old=t[a:b]
# Retain the original numeric inputs, shortcuts, and reciter/options functionality inside compact dialogs.
ra=old.index('                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)){')
rb=old.index('                            P64ReciterButton()',ra)
range_controls=old[ra:rb].replace('onClick={rangePicker=3}','onClick={rangeOpen=false;rangePicker=3}')
oa=old.index('                                Text("تكرار كل آية"')
ob=old.index('                                P55VerseReciterRow()',oa)+len('                                P55VerseReciterRow()')
options=old[oa:ob]
dialogs='''    if(rangeOpen)AlertDialog(onDismissRequest={rangeOpen=false},title={Text("تحديد نطاق الحفظ")},
        text={Column(Modifier.verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(4.dp)){
            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
                TextButton(onClick={rangeOpen=false;rangePicker=0},modifier=Modifier.weight(1f)){Text(repo.surahName(surah)+" ▾",fontWeight=FontWeight.Bold,color=P61Green)}
                TextButton(onClick={rangeOpen=false;rangePicker=2}){Text("من المصحف")}
            }
'''+range_controls+'''
        }},confirmButton={TextButton(onClick={rangeOpen=false}){Text("تم")}})
    if(optionsOpen)AlertDialog(onDismissRequest={optionsOpen=false},title={Text("إعدادات الحفظ والتكرار")},
        text={Column(Modifier.verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(6.dp)){
'''+options+'''
        }},confirmButton={TextButton(onClick={optionsOpen=false}){Text("تم")}})
    if(reciterOpen)P55ReciterPicker(onDismiss={reciterOpen=false}){
        P52SurahAudio.selectReciter(context,it.id);reciterOpen=false
    }
'''
t=t[:a]+t[b:]
a=t.index('    CompositionLocalProvider(LocalLayoutDirection provides LayoutDirection.Rtl) {\n        Column(Modifier.fillMaxSize()')
t=t[:a]+dialogs+t[a:]
t=once(t,'TextButton(onClick={full=!full})','TextButton(onClick={full=!full;inlineQuery=""})')
needle='''            LazyColumn(
                state = listState,'''
replacement='''            if(!full){
                P141SearchBar(inlineQuery,{inlineQuery=it},{message=it})
                if(inlineQuery.isBlank()){
                    Surface(onClick={rangeOpen=true},modifier=Modifier.fillMaxWidth().padding(horizontal=8.dp,vertical=2.dp),
                        shape=RoundedCornerShape(10.dp),color=Color(0xFFE5EFE5)){
                        Row(Modifier.fillMaxWidth().padding(horizontal=10.dp,vertical=8.dp),verticalAlignment=Alignment.CenterVertically){
                            Text(repo.surahName(surah)+" • الآيات "+p61Digits(from)+"–"+p61Digits(to),Modifier.weight(1f),
                                fontWeight=FontWeight.Bold,color=P61Green,fontSize=14.sp)
                            Text("تغيير ▾",fontSize=12.sp,color=P61Green)
                        }
                    }
                    Row(Modifier.fillMaxWidth().padding(horizontal=8.dp,vertical=2.dp),horizontalArrangement=Arrangement.spacedBy(5.dp)){
                        Surface(onClick={reciterOpen=true},modifier=Modifier.weight(1f),shape=RoundedCornerShape(10.dp),color=Color.White,
                            border=BorderStroke(1.dp,Color(0xFFE6DCC2))){
                            Column(Modifier.padding(horizontal=8.dp,vertical=5.dp)){
                                Text("القارئ ▾",fontSize=11.sp,color=P61Green)
                                Text(P52SurahAudio.savedReciter.name,fontSize=13.sp,maxLines=1,
                                    overflow=androidx.compose.ui.text.style.TextOverflow.Ellipsis,color=P61Green,fontWeight=FontWeight.Bold)
                            }
                        }
                        Surface(onClick={optionsOpen=true},modifier=Modifier.weight(1f),shape=RoundedCornerShape(10.dp),color=Color.White,
                            border=BorderStroke(1.dp,Color(0xFFE6DCC2))){
                            Column(Modifier.padding(horizontal=8.dp,vertical=5.dp)){
                                Text("⚙ إعدادات التكرار",fontSize=11.sp,color=P61Green)
                                Text(p62Times(verseRepeat)+" • "+p61SpeedLabel(P52SurahAudio.speed)+(if(hide)" • مخفي" else ""),
                                    fontSize=13.sp,color=P61Green,fontWeight=FontWeight.Bold,maxLines=1)
                            }
                        }
                    }
                    if(P52SurahAudio.savedReciter.ayahFolder==null)
                        Text("القارئ المختار للسور الكاملة؛ اختر قارئًا يدعم الآيات للتكرار الدقيق.",fontSize=11.sp,color=P61Wrong,
                            modifier=Modifier.padding(horizontal=10.dp))
                }
            }
            if(inlineQuery.isNotBlank()&&!full){
                P141SearchResults(repo,inlineQuery,surah,Modifier.weight(1f).fillMaxWidth()){v->
                    val length=(to-from+1).coerceAtLeast(1)
                    surah=v.surah;from=v.ayah
                    to=(v.ayah+length-1).coerceAtMost(surahs.firstOrNull{it.index==v.surah}?.ayahs?:v.ayah)
                    selected=v.surah.toString()+":"+v.ayah
                    revealed.clear();inlineQuery="";message=null
                }
            }else LazyColumn(
                state = listState,'''
t=once(t,needle,replacement)
t=once(t,'                // 2 — the verses','                // The original text and verse tap actions are preserved.')
t=once(t,'fontSize = 26.sp, lineHeight = 46.sp,','fontSize = 26.sp, lineHeight = 42.sp,')
t=once(t,'Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 12.dp).pointerInput(annotated)','Modifier.fillMaxWidth().padding(horizontal = 9.dp, vertical = 7.dp).pointerInput(annotated)')
t=once(t,'            Column(\n                Modifier.fillMaxWidth().background(Color(0xFFF6F0DD)).padding(horizontal = 12.dp, vertical = 8.dp),','            if(inlineQuery.isBlank()||full)Column(\n                Modifier.fillMaxWidth().background(Color(0xFFF6F0DD)).padding(horizontal = 8.dp, vertical = 4.dp),')
t=once(t,'                verticalArrangement = Arrangement.spacedBy(8.dp),\n            ) {\n                P52MiniPlayer()','                verticalArrangement = Arrangement.spacedBy(4.dp),\n            ) {\n                P52MiniPlayer()')
t=t.replace('modifier = Modifier.weight(2f).height(50.dp)','modifier = Modifier.weight(2f).height(44.dp)').replace('modifier = Modifier.weight(1f).height(50.dp)','modifier = Modifier.weight(1f).height(44.dp)')
t=once(t,'            P53BottomNav(onBack = onClose, onHome = onClose)','            if(inlineQuery.isBlank())P53BottomNav(onBack = onClose, onHome = onClose,compact=true)')
p.write_text(t)
test=root/"app/src/test/java/com/ab/khatma/ui/screens/P141ArabicSearchTest.kt"
test.parent.mkdir(parents=True,exist_ok=True)
test.write_text('''package com.ab.khatma.ui.screens
import org.junit.Assert.*
import org.junit.Test
class P141ArabicSearchTest{
    private fun match(verse:String,q:String)=P141ArabicSearch.matches(P141ArabicSearch.tokens(verse),P141ArabicSearch.tokens(q))
    @Test fun superscriptAlif(){
        assertTrue(match("ذَٰلِكَ ٱلْكِتَٰبُ لَا رَيْبَ","ذلك الكتاب"))
        assertTrue(match("وَأَقِيمُوا۟ ٱلصَّلَوٰةَ وَءَاتُوا۟ ٱلزَّكَوٰةَ","وأقيموا الصلاة"))
        assertTrue(match("وَسِعَ كُرْسِيُّهُ ٱلسَّمَٰوَٰتِ","وسع كرسيه السماوات"))
        assertTrue(match("بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ","بسم الله الرحمن الرحيم"))
    }
    @Test fun orderingAndPartial(){
        assertTrue(match("ٱلْحَمْدُ لِلَّهِ رَبِّ ٱلْعَٰلَمِينَ","الحمد لله رب العال"))
        assertFalse(match("ٱلْحَمْدُ لِلَّهِ رَبِّ ٱلْعَٰلَمِينَ","رب الحمد"))
        assertFalse(match("ٱلْحَمْدُ لِلَّهِ",""))
    }
}
''')
print("P141 compact Hifz + inline search; original text, audio engine and catalog unchanged")
