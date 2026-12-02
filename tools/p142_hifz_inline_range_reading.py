from pathlib import Path
import sys
root=Path(sys.argv[1]);pub=Path(sys.argv[2]);src=root/"app/src/main/java/com/ab/khatma/ui/screens"
def once(t,a,b):
    assert t.count(a)==1,(a[:120],t.count(a))
    return t.replace(a,b,1)
g=root/"app/build.gradle.kts";t=g.read_text()
t=once(t,"versionCode = 168","versionCode = 169")
t=once(t,"0.19.141-p141-hifz-inline-search-safe","0.19.142-p142-hifz-inline-range-reading-safe")
g.write_text(t)
for asset,remote in [("p135_archive_catalog.json","archive-v1.json"),("p136_tv_catalog.json","heritage-v1.json")]:
    assert (root/"app/src/main/assets"/asset).read_bytes()==(pub/"catalog"/remote).read_bytes()
p=src/"P62Hifz.kt";t=p.read_text()
t=once(t,"import androidx.compose.foundation.lazy.LazyColumn","import androidx.compose.foundation.lazy.LazyColumn\nimport androidx.compose.foundation.lazy.items\nimport androidx.compose.foundation.layout.width\nimport androidx.compose.foundation.layout.heightIn\nimport androidx.compose.foundation.text.BasicTextField\nimport androidx.compose.foundation.text.KeyboardOptions\nimport androidx.compose.ui.focus.onFocusChanged\nimport androidx.compose.ui.text.input.KeyboardType\nimport androidx.compose.ui.text.style.TextDirection\nimport androidx.compose.material3.HorizontalDivider\nimport androidx.compose.runtime.mutableFloatStateOf")
t=once(t,'    var rangeOpen by remember { mutableStateOf(false) }','    var rangeOpen by remember { mutableStateOf(true) }\n    var mushafMode by remember { mutableStateOf(false) }')
t=once(t,'    val playing = p62PlayingVerse()','''    val playing = p62PlayingVerse()
    val firstPage=verses.firstOrNull()?.page?:1
    val lastPage=verses.lastOrNull()?.page?:firstPage
    val showMushaf=mushafMode&&!hide
    var page by remember(surah,from,to){mutableIntStateOf(firstPage)}
    var zoom by remember(page){mutableFloatStateOf(1f)}''')
a=t.index('    var layout by remember { mutableStateOf<TextLayoutResult?>(null) }')
b=t.index('    showSimilar?.let',a)
t=t[:a]+'''    LaunchedEffect(surah,from,to,inlineQuery.isBlank(),showMushaf){
        if(inlineQuery.isBlank()&&!showMushaf)listState.scrollToItem(0)
    }
    // The lazy list uses one verse per item, eliminating paragraph-wide layout work.
    LaunchedEffect(playing,verses,showMushaf,inlineQuery.isBlank()){
        if(inlineQuery.isNotBlank())return@LaunchedEffect
        val index=verses.indexOfFirst{it.surah.toString()+":"+it.ayah==playing}
        if(index<0)return@LaunchedEffect
        if(showMushaf)page=verses[index].page
        else if(!listState.layoutInfo.visibleItemsInfo.any{it.index==index})
            listState.animateScrollToItem(index)
    }

'''+t[b:]
a=t.index('    if(rangeOpen)AlertDialog(');b=t.index('    if(optionsOpen)AlertDialog(',a)
t=t[:a]+t[b:]
a=t.index('                // 3 — actions for the tapped verse')
b=t.index('            // pinned controls',a)
old=t[a:b]
aa=old.index('                    val sel = selected')
bb=old.index('                    Spacer(Modifier.height(4.dp))')
actions=old[aa:bb]
# Keep the existing actions exactly as they are, but display immediately below the selected verse.
actionLambda='''    val verseActions: @Composable ()->Unit = {
'''+actions+'''
    }
'''
t=t[:a]+t[b:]
# The old lazy list is replaced as a unit (the action code is moved, not discarded).
a=t.index('            }else LazyColumn(')
b=t.index('            // pinned controls',a)
t=t[:a]+'''            }else if(showMushaf){
                Column(Modifier.weight(1f).fillMaxWidth()){
                    Row(Modifier.fillMaxWidth().padding(horizontal=5.dp),verticalAlignment=Alignment.CenterVertically){
                        TextButton(enabled=page>firstPage,onClick={page--},contentPadding=PaddingValues(horizontal=8.dp)){Text("السابق")}
                        Text("صفحة "+p61Digits(page),Modifier.weight(1f),textAlign=TextAlign.Center,color=P61Green,fontSize=13.sp)
                        TextButton(enabled=page<lastPage,onClick={page++},contentPadding=PaddingValues(horizontal=8.dp)){Text("التالي")}
                    }
                    Box(Modifier.weight(1f).fillMaxWidth()){
                        P41OfflineMushafPage(pageNumber=page,colored=true,zoom=zoom,onZoomChange={zoom=it},
                            onToggleControls={},playingKey=playing,
                            onPlayVerse={ss,aa->
                                if(ss==surah&&aa in from..to)selected=ss.toString()+":"+aa
                            })
                    }
                    if(selected!=null)verseActions()
                }
            }else LazyColumn(
                state=listState,modifier=Modifier.weight(1f).fillMaxWidth(),
                contentPadding=PaddingValues(horizontal=4.dp,vertical=3.dp),
                verticalArrangement=Arrangement.spacedBy(0.dp)
            ){
                items(verses,key={it.surah.toString()+":"+it.ayah}){v->
                    val key=v.surah.toString()+":"+v.ayah
                    val shown=!hide||revealed[v.ayah]==true
                    val active=playing==key
                    val chosen=selected==key
                    Column(Modifier.fillMaxWidth()){
                        Surface(onClick={selected=if(chosen&&!hide)null else key;if(hide)revealed[v.ayah]=!(revealed[v.ayah]?:false)},
                            modifier=Modifier.fillMaxWidth(),
                            color=when{active->Color(0xFFDFEDDF);chosen->Color(0xFFF0E7CE);else->Color(0xFFFFFDF7)}){
                            Row(Modifier.fillMaxWidth().padding(horizontal=8.dp,vertical=5.dp),verticalAlignment=Alignment.CenterVertically){
                                Text(if(shown)P61Words.body(v) else "• • • • •",
                                    modifier=Modifier.weight(1f),
                                    style=TextStyle(fontFamily=P61Amiri,fontSize=if(full)30.sp else 26.sp,
                                        lineHeight=if(full)52.sp else 45.sp,
                                        textDirection=TextDirection.Rtl,textAlign=TextAlign.Start,
                                        color=if(shown)P61Ink else P61Ink.copy(alpha=.35f)))
                                Text(p61Digits(v.ayah),Modifier.width(29.dp),fontSize=12.sp,
                                    fontWeight=FontWeight.Medium,textAlign=TextAlign.Center,color=P61Gold)
                            }
                        }
                        HorizontalDivider(color=Color(0xFFE8DFCB),thickness=.5.dp)
                        if(chosen)verseActions()
                    }
                }
            }
'''+t[b:]
a=t.index('    CompositionLocalProvider(LocalLayoutDirection provides LayoutDirection.Rtl) {\n        Column(Modifier.fillMaxSize()')
t=t[:a]+actionLambda+t[a:]
a=t.index('                    Surface(onClick={rangeOpen=true},')
b=t.index('                    Row(Modifier.fillMaxWidth().padding(horizontal=8.dp,vertical=2.dp),horizontalArrangement=',a)
t=t[:a]+'''                    Surface(modifier=Modifier.fillMaxWidth().padding(horizontal=6.dp,vertical=2.dp),
                        shape=RoundedCornerShape(10.dp),color=Color(0xFFE5EFE5)){
                        Column(Modifier.fillMaxWidth().padding(horizontal=6.dp,vertical=2.dp)){
                            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
                                TextButton(onClick={rangePicker=0},modifier=Modifier.weight(1f),
                                    contentPadding=PaddingValues(horizontal=4.dp)){
                                    Text(repo.surahName(surah)+" ▾",fontWeight=FontWeight.Bold,color=P61Green,fontSize=14.sp)
                                }
                                TextButton(onClick={rangeOpen=!rangeOpen},contentPadding=PaddingValues(horizontal=5.dp)){
                                    Text(p61Digits(from)+"–"+p61Digits(to)+(if(rangeOpen)" ▴" else " ▾"),fontSize=13.sp,color=P61Green)
                                }
                                TextButton(onClick={rangePicker=2},contentPadding=PaddingValues(horizontal=4.dp)){Text("المصحف",fontSize=12.sp,color=P61Green)}
                            }
                            if(rangeOpen){
                                Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(5.dp),verticalAlignment=Alignment.CenterVertically){
                                    P142RangeField("من",from,count,Modifier.weight(1f)){from=it;to=maxOf(to,it);revealed.clear();selected=null}
                                    P142RangeField("إلى",to,count,Modifier.weight(1f)){to=it;from=minOf(from,it);revealed.clear();selected=null}
                                    Text(p61Digits(to-from+1)+" آية",fontSize=11.sp,color=P61Green)
                                }
                                Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(2.dp),verticalAlignment=Alignment.CenterVertically){
                                    listOf(3,5,10,0).forEach{n->
                                        TextButton(onClick={
                                            if(n==0){from=1;to=count}else to=(from+n-1).coerceAtMost(count)
                                            revealed.clear();selected=null
                                        },modifier=Modifier.weight(1f),contentPadding=PaddingValues(horizontal=1.dp,vertical=1.dp)){
                                            Text(if(n==0)"كاملة" else p61Digits(n),fontSize=13.sp,color=P61Green)
                                        }
                                    }
                                    TextButton(onClick={rangePicker=3},contentPadding=PaddingValues(horizontal=4.dp)){Text("الصعبة",fontSize=12.sp,color=P61Green)}
                                }
                            }
                        }
                    }
'''+t[b:]
needle='''            if(inlineQuery.isNotBlank()&&!full){
                P141SearchResults'''
t=once(t,needle,'''            if(inlineQuery.isBlank()){
                Row(Modifier.fillMaxWidth().padding(horizontal=8.dp),verticalAlignment=Alignment.CenterVertically){
                    Text("عرض الحفظ",Modifier.weight(1f),color=P61Green,fontSize=12.sp,fontWeight=FontWeight.Bold)
                    TextButton(onClick={mushafMode=false},contentPadding=PaddingValues(horizontal=6.dp)){
                        Text(if(!showMushaf)"✓ الآيات" else "الآيات",color=P61Green,fontSize=12.sp)
                    }
                    TextButton(enabled=!hide,onClick={mushafMode=true},contentPadding=PaddingValues(horizontal=6.dp)){
                        Text(if(showMushaf)"✓ صفحة المصحف" else "صفحة المصحف",color=if(hide)Color.Gray else P61Green,fontSize=12.sp)
                    }
                }
            }
            if(inlineQuery.isNotBlank()&&!full){
                P141SearchResults''')
t=once(t,'revealed.clear();inlineQuery="";message=null','revealed.clear();inlineQuery="";message=null;rangeOpen=true')
# Corrected range numbers remain local; malformed intermediate input cannot change playback bounds.
t+='''

@Composable
private fun P142RangeField(label:String,value:Int,max:Int,modifier:Modifier=Modifier,onChange:(Int)->Unit){
    var draft by remember(value){mutableStateOf(value.toString())}
    val valid=draft.toIntOrNull()?.let{it in 1..max}==true
    Surface(modifier=modifier.heightIn(min=38.dp),shape=RoundedCornerShape(8.dp),color=Color.White,
        border=BorderStroke(1.dp,if(valid)Color(0xFFD5DFD4) else P61Wrong)){
        Row(Modifier.fillMaxWidth().padding(horizontal=7.dp,vertical=6.dp),verticalAlignment=Alignment.CenterVertically){
            Text(label,fontSize=12.sp,color=P61Green,modifier=Modifier.padding(end=6.dp))
            BasicTextField(value=draft,onValueChange={raw->
                draft=p140Number(raw)
                draft.toIntOrNull()?.takeIf{it in 1..max}?.let(onChange)
            },modifier=Modifier.weight(1f).onFocusChanged{if(!it.isFocused&&!valid)draft=value.toString()},
                textStyle=TextStyle(fontSize=17.sp,color=P61Ink,textAlign=TextAlign.Center),
                singleLine=true,keyboardOptions=KeyboardOptions(keyboardType=KeyboardType.Number))
        }
    }
}
'''
# Preserve all original actions and controls. Only obsolete paragraph-renderer imports are removed.
for imp in [
'androidx.compose.foundation.border','androidx.compose.foundation.gestures.animateScrollBy',
'androidx.compose.foundation.gestures.detectTapGestures','androidx.compose.foundation.shape.CircleShape',
'androidx.compose.foundation.text.InlineTextContent','androidx.compose.foundation.text.appendInlineContent',
'androidx.compose.ui.input.pointer.pointerInput','androidx.compose.ui.text.AnnotatedString',
'androidx.compose.ui.text.Placeholder','androidx.compose.ui.text.PlaceholderVerticalAlign',
'androidx.compose.ui.text.SpanStyle','androidx.compose.ui.text.TextLayoutResult',
'androidx.compose.ui.text.buildAnnotatedString','androidx.compose.ui.unit.em']:
    t=t.replace("import "+imp+"\n","")
assert 'if(rangeOpen)AlertDialog' not in t
assert 'P141SearchResults' in t and 'P41OfflineMushafPage' in t
assert 'P52SurahAudio.play(context, all,' in t and 'onTasmee(surah, from, to)' in t
p.write_text(t)
print("P142 inline range, lazy verse reading, original Mushaf mode and existing actions; unchanged catalog")
