from pathlib import Path
import sys
root=Path(sys.argv[1]);pub=Path(sys.argv[2]);src=root/"app/src/main/java/com/ab/khatma/ui/screens"
def once(t,a,b):
    assert t.count(a)==1,(a[:120],t.count(a))
    return t.replace(a,b,1)
g=root/"app/build.gradle.kts";t=g.read_text()
t=once(t,"versionCode = 166","versionCode = 167")
t=once(t,"0.19.139-p139-listen-scope-mushaf-safe","0.19.140-p140-compact-hifz-smart-range")
g.write_text(t)
for asset,remote in [("p135_archive_catalog.json","archive-v1.json"),("p136_tv_catalog.json","heritage-v1.json")]:
    assert (root/"app/src/main/assets"/asset).read_bytes()==(pub/"catalog"/remote).read_bytes()
p=src/"P139ListenPicker.kt";t=p.read_text()
t=once(t,'verticalArrangement=Arrangement.spacedBy(6.dp)){\n                        Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)){','verticalArrangement=Arrangement.spacedBy(3.dp)){\n                        Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(3.dp)){')
t=once(t,'''                        }
                        Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)){
                            P139ScopeTile("الأحزاب"''','''                            P139ScopeTile("الأحزاب"''')
t=once(t,'P139ScopeTile("من صفحة لصفحة",','P139ScopeTile("الصفحات",')
t=once(t,'Column(Modifier.weight(1f).fillMaxWidth().padding(12.dp)','Column(Modifier.weight(1f).fillMaxWidth().padding(horizontal=8.dp,vertical=4.dp)')
t=once(t,'Text("اختيار السور ونطاق الاستماع",fontSize=19.sp','Text("اختيار نطاق الاستماع",fontSize=16.sp')
t=once(t,'Row(Modifier.fillMaxWidth().background(p139Deep).padding(8.dp)','Row(Modifier.fillMaxWidth().background(p139Deep).padding(horizontal=5.dp,vertical=1.dp)')
a=t.index('                                Row(Modifier.horizontalScroll(rememberScrollState())')
b=t.index('                                LazyColumn(',a)
t=t[:a]+'''                                var filterMenu by remember{mutableStateOf(false)}
                                Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
                                    Box{
                                        TextButton(onClick={filterMenu=true},contentPadding=PaddingValues(horizontal=5.dp)){
                                            Text(listOf("الكل","المفضلة","المحفوظة")[filter]+" ▾",fontSize=12.sp)
                                        }
                                        DropdownMenu(expanded=filterMenu,onDismissRequest={filterMenu=false}){
                                            listOf("الكل","المفضلة","المحفوظة").forEachIndexed{i,label->
                                                DropdownMenuItem(text={Text(label)},onClick={filter=i;filterMenu=false})
                                            }
                                            P55Presets.take(3).forEach{preset->
                                                DropdownMenuItem(text={Text(preset.title)},onClick={selected=selected+preset.surahs.filter{voice.canRead(it)};filterMenu=false})
                                            }
                                            DropdownMenuItem(text={Text("الاختيار المتقدم")},onClick={filterMenu=false;onAdvanced()})
                                        }
                                    }
                                    Text("مختار: "+selected.size,Modifier.weight(1f),fontSize=12.sp,color=p139Green)
                                    TextButton(onClick={selected=selected+visible.map{it.number}},contentPadding=PaddingValues(horizontal=4.dp)){Text("تحديد الظاهر",fontSize=11.sp)}
                                    TextButton(onClick={selected=emptySet()},contentPadding=PaddingValues(horizontal=4.dp)){Text("مسح",fontSize=11.sp)}
                                }
'''+t[b:]
t=once(t,'Column(Modifier.weight(1f)){\n                                                    Text(s.number.toString()+" • "+s.name,fontWeight=FontWeight.Bold,color=p139Green,fontSize=16.sp)\n                                                    Text(s.ayahs.toString()+" آية",fontSize=12.sp,color=Color.DarkGray)\n                                                }','Text(s.number.toString()+" • "+s.name,Modifier.weight(1f),fontWeight=FontWeight.Bold,color=p139Green,fontSize=15.sp)\n                                                Text(s.ayahs.toString()+" آية",fontSize=11.sp,color=Color.DarkGray)')
t=once(t,'                                TextButton(onClick=onAdvanced,modifier=Modifier.fillMaxWidth()){Text("القوائم المحفوظة والتكرار والاختيار المتقدم",fontSize=12.sp,color=p139Green)}\n','')
t=once(t,'Column(Modifier.fillMaxWidth().padding(12.dp),verticalArrangement=Arrangement.spacedBy(6.dp)){\n                            Text("طريقة الاستماع",fontWeight=FontWeight.Bold,color=p139Green)','Column(Modifier.fillMaxWidth().padding(horizontal=8.dp,vertical=4.dp),verticalArrangement=Arrangement.spacedBy(3.dp)){')
t=once(t,'modifier=Modifier.fillMaxWidth().heightIn(min=48.dp),shape=RoundedCornerShape(13.dp)','modifier=Modifier.fillMaxWidth().heightIn(min=44.dp),shape=RoundedCornerShape(13.dp)')
t=once(t,'modifier=modifier.heightIn(min=44.dp)','modifier=modifier.heightIn(min=40.dp)')
t=once(t,'horizontal=5.dp,vertical=10.dp','horizontal=2.dp,vertical=6.dp')
p.write_text(t)
p=src/"P62Hifz.kt";t=p.read_text()
t=once(t,'    val resumed = remember(context) { P117MuallimProgress.read(context) }','    val resumed = remember(context) { P140HifzProgress.read(context) ?: P117MuallimProgress.read(context) }')
t=once(t,'    var optionsOpen by remember { mutableStateOf(false) }','''    var optionsOpen by remember { mutableStateOf(false) }
    var rangePicker by remember { mutableIntStateOf(-1) }
    var hard by remember { mutableStateOf(P140HifzProgress.hard(context)) }
    var full by remember { mutableStateOf(false) }
    var hifzQueue by remember { mutableStateOf<List<Int>>(emptyList()) }''')
t=once(t,'        if (P52SurahAudio.reciter.id == "husary_muallim") P117MuallimProgress.save(context,s,a)','''        if (P52SurahAudio.reciter.id == "husary_muallim") P117MuallimProgress.save(context,s,a)
        if(hifzQueue.isNotEmpty() && P52SurahAudio.queue==hifzQueue && P52SurahAudio.isPlaying)
            P140HifzProgress.save(context,s,a)''')
# Observe queue index too, so repeated identical verse codes still update UI state.
t=once(t,'    LaunchedEffect(playing) {\n        val parts','    LaunchedEffect(playing,P52SurahAudio.index,P52SurahAudio.isPlaying) {\n        val parts')
t=once(t,'    val listState = rememberLazyListState()','''    if(rangePicker>=0)P140HifzPickDialog(repo,surah,from,to,rangePicker,hard,onClose={rangePicker=-1}){s,a,b->
        surah=s;from=a;to=b;revealed.clear();selected=null
    }
    val listState = rememberLazyListState()''')
t=once(t,'    BackHandler { onClose() }','    BackHandler { onClose() }') # standard exit maintained
t=once(t,'            P62Header("📖 وضع الحفظ والتسميع", "اختر السورة والآيات وكرر التلاوة", onClose)','''            Row(Modifier.fillMaxWidth().background(P61Green).padding(horizontal=8.dp),verticalAlignment=Alignment.CenterVertically){
                TextButton(onClick=onClose){Text("رجوع",color=Color.White)}
                Text("الحفظ والتسميع",Modifier.weight(1f),color=Color.White,fontWeight=FontWeight.Bold,fontSize=18.sp)
                TextButton(onClick={full=!full}){Text(if(full)"الإعدادات" else "تكبير النص",color=Color.White,fontSize=12.sp)}
            }''')
t=once(t,'contentPadding = PaddingValues(horizontal = 14.dp, vertical = 12.dp),\n                verticalArrangement = Arrangement.spacedBy(12.dp),','contentPadding = PaddingValues(horizontal = 8.dp, vertical = 6.dp),\n                verticalArrangement = Arrangement.spacedBy(6.dp),')
t=once(t,'''                    Surface(
                        shape = RoundedCornerShape(18.dp), color = Color.White.copy(alpha = 0.8f),
                        border = BorderStroke(1.dp, Color(0xFFE6DCC2)),
                    ) {
                        Column(Modifier.fillMaxWidth().padding(12.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                            P62SurahPicker(repo, surah) { chooseSurah(it) }
                            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceEvenly) {
                                P62Stepper("من الآية", from, 1, to, Modifier.weight(1f)) { from = it; revealed.clear() }
                                P62Stepper("إلى الآية", to, from, count, Modifier.weight(1f)) { to = it; revealed.clear() }
                            }
                            P64ReciterButton()
                        }
                    }''','''                    if(!full)Surface(
                        shape = RoundedCornerShape(12.dp), color = Color.White,
                        border = BorderStroke(1.dp, Color(0xFFE6DCC2)),
                    ) {
                        Column(Modifier.fillMaxWidth().padding(8.dp), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
                                TextButton(onClick={rangePicker=0},modifier=Modifier.weight(1f)){Text(repo.surahName(surah)+" ▾",fontWeight=FontWeight.Bold,color=P61Green)}
                                TextButton(onClick={rangePicker=1}){Text("بحث الآية")}
                                TextButton(onClick={rangePicker=2}){Text("المصحف")}
                            }
                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)){
                                P140RangeNumber("من الآية",from,count,Modifier.weight(1f)){from=it;to=maxOf(to,it);revealed.clear();selected=null}
                                P140RangeNumber("إلى الآية",to,count,Modifier.weight(1f)){to=it;from=minOf(from,it);revealed.clear();selected=null}
                            }
                            P62ChipRow(listOf("٣ آيات","٥ آيات","١٠ آيات","كاملة").map{it to false}){i->
                                if(i==3){from=1;to=count}else to=(from+listOf(3,5,10)[i]-1).coerceAtMost(count)
                                revealed.clear();selected=null
                            }
                            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
                                Text((to-from+1).toString()+" آية",Modifier.weight(1f),fontSize=12.sp,color=P61Green)
                                TextButton(onClick={rangePicker=3}){Text("الآيات الصعبة",fontSize=12.sp)}
                            }
                            P64ReciterButton()
                        }
                    }''')
t=once(t,'''                    Surface(
                        shape = RoundedCornerShape(18.dp), color = Color.White.copy(alpha = 0.8f),
                        border = BorderStroke(1.dp, Color(0xFFE6DCC2)),
                    ) {
                        Column(Modifier.fillMaxWidth().padding(12.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                            Text("خيارات الحفظ والتكرار",color=P61Green,fontWeight=FontWeight.Bold,fontSize=17.sp)
                            Text("اختر القارئ الذي تفضّله من القائمة بالأعلى، ثم حدّد عدد التكرارات والتسميع.",
                                color=P61Ink.copy(alpha=0.7f),fontSize=12.sp,lineHeight=19.sp)''','''                    if(!full)Surface(
                        shape = RoundedCornerShape(12.dp), color = Color.White,
                        border = BorderStroke(1.dp, Color(0xFFE6DCC2)),
                    ) {
                        Column(Modifier.fillMaxWidth().padding(8.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {''')
# Keep existing tapped verse actions and add a manual review marker.
t=once(t,'                                        OutlinedButton(onClick = { onTasmee(s, a, a) }) { Text("🎙 سمّع هذه") }','''                                        OutlinedButton(onClick = { onTasmee(s, a, a) }) { Text("🎙 سمّع هذه") }
                                        OutlinedButton(onClick={hard=P140HifzProgress.toggle(context,s,a)}){
                                            Text(if((s.toString()+":"+a) in hard)"إزالة من الصعبة" else "★ آية صعبة")
                                        }''')
t=once(t,'                P52MiniPlayer()\n                message?.let','''                P52MiniPlayer()
                if(hifzQueue.isNotEmpty()&&P52SurahAudio.queue==hifzQueue&&P52SurahAudio.index>=0){
                    val i=P52SurahAudio.index
                    Text("التكرار "+(i+1)+" من "+hifzQueue.size+" • المتبقي "+(hifzQueue.size-i-1),
                        fontSize=12.sp,color=P61Green)
                }
                message?.let''')
t=once(t,'                                P52SurahAudio.play(context, all,','                                hifzQueue=all.toList()\n                                P52SurahAudio.play(context, all,')
# Initial automatic resume is unchanged for the teaching mode and extended only for explicit hifz queues.
t=once(t,'                                        selected = hit.item','                                        selected = hit.item')
p.write_text(t)
helper=src/"P140HifzRange.kt";assert not helper.exists()
helper.write_text((Path(__file__).parent/"p140/P140HifzRange.kt").read_text())
test=root/"app/src/test/java/com/ab/khatma/ui/screens/P140HifzRangeTest.kt"
test.parent.mkdir(parents=True,exist_ok=True)
test.write_text('''package com.ab.khatma.ui.screens
import org.junit.Assert.*
import org.junit.Test
class P140HifzRangeTest{
    @Test fun digits(){assertEquals("255",p140Number("٢٥٥"));assertEquals("12",p140Number("1a2"))}
    @Test fun ranges(){assertTrue(p140ValidRange(255,257,286));assertFalse(p140ValidRange(5,3,7));assertFalse(p140ValidRange(1,8,7));assertFalse(p140ValidRange(0,1,7))}
    @Test fun normalizedSearch(){assertEquals("الحمد لله",p140SearchNorm("الْحَمْدُ لِلَّهِ"));assertEquals("الحمد لله",p140SearchNorm("الحمد  لله"))}
}
''')
print("P140 compact listening + smart hifz selection; player, tasmee and original library preserved")
