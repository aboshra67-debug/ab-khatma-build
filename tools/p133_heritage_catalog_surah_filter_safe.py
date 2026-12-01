from pathlib import Path
import sys, hashlib
root=Path(sys.argv[1])
src=root/'app/src/main/java/com/ab/khatma'
def replace(path,old,new):
    p=src/path
    t=p.read_text()
    assert t.count(old)==1,(str(path),old[:100],t.count(old))
    p.write_text(t.replace(old,new,1))
p=root/'app/build.gradle.kts'
t=p.read_text()
assert t.count('versionCode = 159')==1
assert t.count('0.19.132-p132-heritage-native-quiz-navigation-safe')==1
p.write_text(t.replace('versionCode = 159','versionCode = 160').replace('0.19.132-p132-heritage-native-quiz-navigation-safe','0.19.133-p133-heritage-catalog-surah-filter-safe'))
hub='ui/screens/P129ListenHub.kt'
replace(hub,'    var query by remember{mutableStateOf("")}', '''    var query by remember{mutableStateOf("")}
    var surahFilter by remember(r.id){mutableIntStateOf(0)}''')
replace(hub,'val shown=available.filter{','val shown=available.filter{(surahFilter==0 || it.number==surahFilter)&&')
replace(hub,'    if(picker)P55ReciterPicker','''    if(sheet=="surah_filter") AlertDialog(
        onDismissRequest={sheet=""},
        title={Text("اختيار السورة")},
        text={
            LazyColumn(Modifier.fillMaxWidth().heightIn(max=420.dp)){
                item{TextButton(onClick={surahFilter=0;query="";all=true;sheet=""},modifier=Modifier.fillMaxWidth()){Text("كل السور")}}
                items(available,key={it.number}){s->
                    TextButton(onClick={
                        surahFilter=s.number;query="";all=true;favoritesOnly=false;downloadedOnly=false;sheet=""
                    },modifier=Modifier.fillMaxWidth()){
                        Text(s.number.toString()+" • "+s.name,Modifier.weight(1f),color=Green)
                        if(surahFilter==s.number)Icon(Icons.Rounded.Check,"مختارة",tint=Green)
                    }
                }
            }
        },
        confirmButton={TextButton(onClick={sheet=""}){Text("إغلاق")}}
    )
    if(picker)P55ReciterPicker''')
replace(hub,'query=it.take(45);all=true','query=it.take(45);surahFilter=0;all=true')
replace(hub,'''                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(5.dp)){
                                FilterChip(selected=!follow''','''                            OutlinedButton(onClick={sheet="surah_filter"},modifier=Modifier.fillMaxWidth()){
                                Text(if(surahFilter==0)"اختيار السورة • كل السور" else "السورة: "+P52SurahAudio.surahName(surahFilter),Modifier.weight(1f))
                                Text("▾")
                            }
                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(5.dp)){
                                FilterChip(selected=!follow''')
# Cache the public metadata only. No audio is copied to the catalog repository.
archive='ui/screens/P132HeritageScreen.kt'
replace(archive,'import kotlinx.coroutines.delay','import kotlinx.coroutines.delay\nimport kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.withContext')
replace(archive,'    var selected by remember{mutableStateOf<String?>(null)}','''    var refreshCatalog by remember{mutableIntStateOf(0)}
    var catalogStatus by remember{mutableStateOf("")}
    val catalog by produceState(p132Recordings,refreshCatalog){
        val cached=withContext(Dispatchers.IO){P133HeritageCatalog.cached(c)}
        value=P133HeritageCatalog.merge(cached)
        catalogStatus="جاري تحديث الفهرس..."
        val result=withContext(Dispatchers.IO){P133HeritageCatalog.refresh(c,refreshCatalog>0)}
        if(result!=null){value=P133HeritageCatalog.merge(result);catalogStatus=""}
        else catalogStatus="تتعذر مزامنة الفهرس؛ التسجيلات السابقة متاحة."
    }
    var selected by remember{mutableStateOf<String?>(null)}''')
replace(archive,'val list=p132Recordings.filter{it.reader==r.reader}','val list=catalog.filter{it.reader==r.reader}')
replace(archive,'val list=remember(selected){p132Recordings.filter{it.reader==selected}}','val list=remember(selected,catalog){catalog.filter{it.reader==selected}}')
replace(archive,'val names=remember{p132Recordings.map{it.reader}.distinct()}','val names=remember(catalog){catalog.map{it.reader}.distinct()}')
replace(archive,'p132Recordings.count{it.reader==name}','catalog.count{it.reader==name}')
replace(archive,'item{Text("اختر القارئ",fontSize=21.sp,fontWeight=FontWeight.Bold,color=P132Green)}','''item{
                                Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
                                    Text("اختر القارئ • "+catalog.size+" تسجيل",Modifier.weight(1f),fontSize=18.sp,fontWeight=FontWeight.Bold,color=P132Green)
                                    TextButton(onClick={refreshCatalog++}){Text("تحديث")}
                                }
                                if(catalogStatus.isNotBlank())Text(catalogStatus,fontSize=12.sp,color=Color.DarkGray)
                            }''')
replace(archive,'المصدر: TVQuran • مختارات وتلاوات نادرة. لا تشمل القائمة كل حفلات القراء بعد.','المصدر: TVQuran • مختارات وتلاوات نادرة. يُحدّث الفهرس عند توفر تسجيلات موثقة؛ لا يمثل كل الحفلات.')
new=src/'ui/screens/P133HeritageCatalog.kt'
assert not new.exists()
new.write_text(r'''package com.ab.khatma.ui.screens

import android.content.Context
import android.util.AtomicFile
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.io.File
import java.net.HttpURLConnection
import java.net.URL

internal object P133HeritageCatalog {
    private const val endpoint="https://raw.githubusercontent.com/aboshra67-debug/ab-khatma-build/heritage-catalog-v1/catalog/heritage-v1.json"
    private const val limit=3*1024*1024
    private const val interval=12*60*60*1000L
    private val pathPattern=Regex("[A-Za-z0-9_/-]+[.][mM][pP]3")
    private fun cache(c:Context)=AtomicFile(File(c.filesDir,"p133_heritage_v1.json"))
    private fun parse(bytes:ByteArray):List<P132Recording>{
        require(bytes.size in 1..limit)
        val root=JSONObject(bytes.toString(Charsets.UTF_8))
        require(root.getInt("schema")==1 && root.getString("source")=="TVQuran")
        val rows=root.getJSONArray("recordings")
        require(rows.length() in 1..10000)
        val ids=HashSet<Int>()
        return (0 until rows.length()).map{i->
            val o=rows.getJSONObject(i)
            val id=o.getInt("id")
            val reader=o.getString("reader").trim()
            val title=o.getString("title").trim()
            val path=o.getString("sourcePath")
            require(id>0 && ids.add(id))
            require(reader.length in 1..120 && title.length in 1..400 && path.length in 1..300)
            require(pathPattern.matches(path) && !path.startsWith("/") && !path.contains(".."))
            require(o.getString("source")=="https://www.tvquran.com/ar/selection/"+id+"/embeddable")
            P132Recording(id,reader,title,path)
        }
    }
    fun merge(rows:List<P132Recording>)=(p132Recordings+rows).distinctBy{it.id}.distinctBy{it.sourcePath}
    fun cached(c:Context):List<P132Recording> = runCatching {
        val f=cache(c)
        require(f.baseFile.length() in 1..limit.toLong())
        parse(f.readFully())
    }.getOrDefault(emptyList())
    fun refresh(c:Context,force:Boolean):List<P132Recording>? {
        val old=cached(c)
        if(!force && old.isNotEmpty() && System.currentTimeMillis()-cache(c).baseFile.lastModified() in 0..interval)return old
        return runCatching {
            val conn=URL(endpoint).openConnection() as HttpURLConnection
            try {
                conn.instanceFollowRedirects=false
                conn.connectTimeout=6000
                conn.readTimeout=8000
                conn.setRequestProperty("Accept","application/json")
                require(conn.responseCode==200)
                val bytes=conn.inputStream.use{input->
                    val out=ByteArrayOutputStream()
                    val chunk=ByteArray(8192)
                    while(true){
                        val n=input.read(chunk)
                        if(n<0)break
                        require(out.size()+n<=limit)
                        out.write(chunk,0,n)
                    }
                    out.toByteArray()
                }
                val result=parse(bytes)
                val file=cache(c)
                val stream=file.startWrite()
                try{stream.write(bytes);file.finishWrite(stream)}
                catch(e:Exception){file.failWrite(stream);throw e}
                result
            } finally {conn.disconnect()}
        }.getOrNull()
    }
}
''')
(root/'P133_HERITAGE_CATALOG.md').write_text("""P133 VC160: selection filter for the chosen reader and independent HTTPS TVQuran metadata catalog.
The 23 P132 records remain embedded; the remote catalog is additive and retains their IDs.
Catalog branch: heritage-catalog-v1, catalog/heritage-v1.json; update metadata without rebuilding APK.
Only source-indexed TVQuran MP3 paths are accepted; no arbitrary audio hosts or fabricated concert dates.
Zekr.online developer API is documented but its response could not be verified and underlying audio rights are not granted automatically.
Do not label entire regular mujawwad/murattal collections as concert recordings.
""")
print("P133 exact safe patch applied")
