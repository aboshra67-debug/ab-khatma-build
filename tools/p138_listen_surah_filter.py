from pathlib import Path
import sys,json,hashlib
root=Path(sys.argv[1]); pub=Path(sys.argv[2])
src=root/"app/src/main/java/com/ab/khatma/ui/screens"
def once(s,a,b):
    assert s.count(a)==1,(a[:120],s.count(a))
    return s.replace(a,b,1)
g=root/"app/build.gradle.kts"
t=g.read_text()
t=once(t,"versionCode = 164","versionCode = 165")
t=once(t,"0.19.137-p137-heritage-expansion","0.19.138-p138-listen-surah-filter-safe")
g.write_text(t)
for asset,remote in [("p135_archive_catalog.json","archive-v1.json"),("p136_tv_catalog.json","heritage-v1.json")]:
    assert (root/"app/src/main/assets"/asset).read_bytes()==(pub/"catalog"/remote).read_bytes()
p=src/"P129ListenHub.kt";t=p.read_text()
a=t.index('    if(sheet=="surah_filter") AlertDialog(')
b=t.index('    if(picker)',a)
t=t[:a]+'''    if(sheet=="surah_filter") P138SurahFilterDialog(available,surahFilter,{sheet=""}){number->
        surahFilter=number;query="";all=number!=0;favoritesOnly=false;downloadedOnly=false;sheet=""
    }
'''+t[b:]
t=once(t,'''                            OutlinedTextField(query,{query=it.take(45);surahFilter=0;all=true},placeholder={Text("ابحث باسم السورة أو رقمها")},leadingIcon={Icon(Icons.Rounded.Search,null)},singleLine=true,modifier=Modifier.fillMaxWidth().focusRequester(searchFocus),shape=RoundedCornerShape(22.dp))
                            OutlinedButton(onClick={sheet="surah_filter"},modifier=Modifier.fillMaxWidth()){
                                Text(if(surahFilter==0)"اختيار السورة • كل السور" else "السورة: "+P52SurahAudio.surahName(surahFilter),Modifier.weight(1f))
                                Text("▾")
                            }''','''                            P138SurahFilterButton(
                                selected=surahFilter,
                                name=available.firstOrNull{it.number==surahFilter}?.name.orEmpty(),
                                count=shown.size,
                                onChoose={sheet="surah_filter"},
                                onClear={surahFilter=0;query="";favoritesOnly=false;downloadedOnly=false;all=false}
                            )
                            if(query.isNotBlank())OutlinedTextField(query,{query=it.take(45);all=true},placeholder={Text("ابحث باسم السورة أو رقمها")},leadingIcon={Icon(Icons.Rounded.Search,null)},singleLine=true,modifier=Modifier.fillMaxWidth().focusRequester(searchFocus),shape=RoundedCornerShape(16.dp))''')
t=once(t,'IconButton(onClick={runCatching{searchFocus.requestFocus()};all=true})','IconButton(onClick={sheet="surah_filter"})')
# Only list matching results; never make the selected-sura filter invisible when toggling display.
t=once(t,'if(all||query.isNotBlank()||favoritesOnly||downloadedOnly)shown','if(all||surahFilter!=0||query.isNotBlank()||favoritesOnly||downloadedOnly)shown')
t=once(t,'TextButton(onClick={all=!all}){Text(if(all)"عرض مختصر" else "عرض الكل")}','if(surahFilter==0)TextButton(onClick={all=!all}){Text(if(all)"عرض مختصر" else "عرض الكل")}')
t=once(t,'P132HeritageScreen(onBack={sheet=""},onHome={sheet="";onHome()})','P132HeritageScreen(onBack={sheet=""},onHome={sheet="";onHome()},surahs=surahs)')
p.write_text(t)
p=src/"P132HeritageScreen.kt";t=p.read_text()
t=once(t,'internal fun P132HeritageScreen(onBack:()->Unit,onHome:()->Unit){','internal fun P132HeritageScreen(onBack:()->Unit,onHome:()->Unit,surahs:List<P55SurahInfo> = emptyList()){')
t=once(t,'    var selected by remember{mutableStateOf<String?>(null)}','''    var selected by remember{mutableStateOf<String?>(null)}
    var surahFilter by remember{mutableIntStateOf(0)}
    var filterDialog by remember{mutableStateOf(false)}
    var activeQueue by remember{mutableStateOf<List<P132Recording>>(emptyList())}
    val readerList=remember(selected,catalog){catalog.filter{it.reader==selected}}
    val selectedSurah=surahs.firstOrNull{it.number==surahFilter}
    val list=remember(readerList,selectedSurah){if(selectedSurah==null)readerList else readerList.filter{p138TitleMatchesSurah(it.title,selectedSurah.name,selectedSurah.number)}}
    val availableSurahs=remember(readerList,surahs){surahs.filter{s->readerList.any{p138TitleMatchesSurah(it.title,s.name,s.number)}}}
    if(filterDialog)P138SurahFilterDialog(availableSurahs,surahFilter,{filterDialog=false}){number->
        surahFilter=number;filterDialog=false
    }''')
t=once(t,'    fun start(r:P132Recording){\n        release();P52SurahAudio.stop()','''    fun start(r:P132Recording,queue:List<P132Recording> = list){
        activeQueue=if(queue.any{it.id==r.id})queue.toList() else listOf(r)
        release();P52SurahAudio.stop()''')
t=once(t,'''                    val list=catalog.filter{it.reader==r.reader}
                    val next=list.getOrNull(list.indexOf(r)+1)
                    if(next!=null)start(next)''','''                    val queue=activeQueue
                    val index=queue.indexOfFirst{it.id==r.id}
                    val next=if(index>=0)queue.getOrNull(index+1)else null
                    if(next!=null)start(next,queue)''')
t=once(t,'selected=null;error=""','selected=null;surahFilter=0;activeQueue=emptyList();error=""')
t=once(t,'    val list=remember(selected,catalog){catalog.filter{it.reader==selected}}\n','')
t=once(t,'Surface(onClick={selected=name},','Surface(onClick={surahFilter=0;selected=name},')
t=once(t,'''                            items(list,key={it.id}){r->''','''                            item{
                                P138SurahFilterButton(surahFilter,selectedSurah?.name.orEmpty(),list.size,
                                    onChoose={filterDialog=true},onClear={surahFilter=0})
                                if(surahFilter!=0)Text("الفلترة حسب اسم السورة في عنوان التسجيل؛ قد لا تظهر التسجيلات غير المعنونة.",fontSize=11.sp,color=Color.DarkGray)
                            }
                            if(list.isEmpty())item{Text("لا توجد تسجيلات مطابقة. اعرض كل السور.",color=P132Green)}
                            items(list,key={it.id}){r->''')
t=once(t,'IconButton(enabled=list.indexOf(r)>0,onClick={list.getOrNull(list.indexOf(r)-1)?.let{start(it)}})','IconButton(enabled=activeQueue.indexOf(r)>0,onClick={activeQueue.getOrNull(activeQueue.indexOf(r)-1)?.let{start(it,activeQueue)}})')
t=once(t,'if(!ready)start(r)else if(playing)','if(!ready)start(r,activeQueue)else if(playing)')
t=once(t,'IconButton(enabled=list.indexOf(r)<list.lastIndex,onClick={list.getOrNull(list.indexOf(r)+1)?.let{start(it)}})','IconButton(enabled=activeQueue.indexOf(r) in 0 until activeQueue.lastIndex,onClick={activeQueue.getOrNull(activeQueue.indexOf(r)+1)?.let{start(it,activeQueue)}})')
p.write_text(t)
helper=src/"P138SurahFilter.kt"
assert not helper.exists()
helper.write_text('''package com.ab.khatma.ui.screens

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
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val filterGreen=Color(0xFF064D3B)
internal fun p138TitleMatchesSurah(title:String,name:String,number:Int):Boolean{
    val t=p55Normalize(title)
    val n=p55Normalize(name)
    if(n.isBlank())return false
    val aliases=when(number){
        17->listOf(n,"الاسرا","بني اسراييل")
        35->listOf(n,"فاطر","الملايكه")
        40->listOf(n,"غافر","المومن")
        41->listOf(n,"فصلت","حم السجده")
        76->listOf(n,"الانسان","الدهر")
        94->listOf(n,"الشرح","الانشراح")
        111->listOf(n,"المسد","تبت")
        else->listOf(n)
    }
    // Boundaries avoid matching one-letter surahs within unrelated words.
    // Conjunction prefixes allow titles such as "الواقعة والحديد".
    return aliases.any{alias->
        val escaped=Regex.escape(alias)
        val prefix=if(alias.length<=2)"" else "(?:و|ف)?"
        Regex("(?<![\\\\p{L}])"+prefix+escaped+"(?![\\\\p{L}])").containsMatchIn(t)
    }
}

@Composable
internal fun P138SurahFilterButton(selected:Int,name:String,count:Int,onChoose:()->Unit,onClear:()->Unit){
    Column(Modifier.fillMaxWidth(),verticalArrangement=Arrangement.spacedBy(4.dp)){
        Button(onClick=onChoose,modifier=Modifier.fillMaxWidth().heightIn(min=50.dp),
            shape=RoundedCornerShape(14.dp),colors=ButtonDefaults.buttonColors(containerColor=filterGreen)){
            Icon(Icons.Rounded.MenuBook,null,Modifier.size(20.dp))
            Spacer(Modifier.width(8.dp))
            Text("اختيار السورة",Modifier.weight(1f),fontWeight=FontWeight.Bold,fontSize=16.sp)
            Text(if(selected==0)"كل السور" else name,fontSize=13.sp)
            Icon(Icons.Rounded.ArrowDropDown,null)
        }
        Row(Modifier.fillMaxWidth().padding(horizontal=4.dp),verticalAlignment=Alignment.CenterVertically){
            Text("النتائج: "+count,Modifier.weight(1f),fontSize=12.sp,color=filterGreen)
            if(selected!=0)TextButton(onClick=onClear){Icon(Icons.Rounded.Close,null,Modifier.size(16.dp));Text("إلغاء الفلتر")}
        }
    }
}

@Composable
internal fun P138SurahFilterDialog(surahs:List<P55SurahInfo>,selected:Int,onDismiss:()->Unit,onPick:(Int)->Unit){
    var query by remember{mutableStateOf("")}
    val normalized=p55Normalize(query).map{it.digitToIntOrNull()?.let{n->('0'.code+n).toChar()}?:it}.joinToString("")
    val shown=remember(surahs,normalized){surahs.filter{normalized.isBlank()||p55Normalize(it.name).contains(normalized)||it.number.toString()==normalized}}
    AlertDialog(onDismissRequest=onDismiss,title={Text("اختيار السورة",fontWeight=FontWeight.Bold,color=filterGreen)},
        text={
            Column(verticalArrangement=Arrangement.spacedBy(6.dp)){
                OutlinedTextField(query,{query=it.take(45)},modifier=Modifier.fillMaxWidth(),singleLine=true,
                    placeholder={Text("ابحث باسم السورة أو رقمها")},leadingIcon={Icon(Icons.Rounded.Search,null)},
                    trailingIcon={if(query.isNotBlank())IconButton(onClick={query=""}){Icon(Icons.Rounded.Close,"مسح البحث")}},
                    shape=RoundedCornerShape(12.dp))
                TextButton(onClick={onPick(0)},modifier=Modifier.fillMaxWidth()){
                    Text("كل السور",Modifier.weight(1f),fontWeight=FontWeight.Bold,color=filterGreen)
                    if(selected==0)Icon(Icons.Rounded.Check,null,tint=filterGreen)
                }
                LazyColumn(Modifier.fillMaxWidth().heightIn(max=360.dp)){
                    items(shown,key={it.number}){s->
                        TextButton(onClick={onPick(s.number)},modifier=Modifier.fillMaxWidth()){
                            Text(s.number.toString()+" • "+s.name,Modifier.weight(1f),color=filterGreen,fontSize=15.sp)
                            if(s.number==selected)Icon(Icons.Rounded.Check,null,tint=filterGreen)
                        }
                        HorizontalDivider(color=Color(0xFFE4D5B7))
                    }
                    if(shown.isEmpty())item{Text("لا توجد سور مطابقة",Modifier.padding(8.dp))}
                }
            }
        },confirmButton={TextButton(onClick=onDismiss){Text("إغلاق")}})
}
''')
# Kotlin regex requires two backslashes inside the source string.
assert '\\\\p{L}' in helper.read_text()
test=root/"app/src/test/java/com/ab/khatma/ui/screens/P138SurahFilterTest.kt"
test.parent.mkdir(parents=True,exist_ok=True)
test.write_text('''package com.ab.khatma.ui.screens
import org.junit.Assert.*
import org.junit.Test
class P138SurahFilterTest{
    @Test fun compoundTitle(){
        assertTrue(p138TitleMatchesSurah("الواقعة والحديد • حفلة","الحديد",57))
        assertTrue(p138TitleMatchesSurah("من سورة يوسف","يوسف",12))
        assertTrue(p138TitleMatchesSurah("من آل عمران","آل عمران",3))
    }
    @Test fun noSubstringMatch(){
        assertFalse(p138TitleMatchesSurah("تسجيل من القمر","ق",50))
        assertFalse(p138TitleMatchesSurah("تلاوة نادرة","يوسف",12))
    }
    @Test fun diacriticsAndAlias(){
        assertTrue(p138TitleMatchesSurah("الإِسْرَاء","الإسراء",17))
        assertTrue(p138TitleMatchesSurah("الدهر","الإنسان",76))
    }
}
''')
print("P138 safe patch: 2 screens and 1 filter helper; original catalog preserved byte-for-byte")
