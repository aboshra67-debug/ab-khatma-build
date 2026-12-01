from pathlib import Path
import sys
root=Path(sys.argv[1])
src=root/'app/src/main/java/com/ab/khatma'
def edit(p,pairs):
    t=p.read_text()
    for a,b in pairs:
        assert t.count(a)==1,(str(p),a[:100],t.count(a))
        t=t.replace(a,b,1)
    p.write_text(t)
edit(root/'app/build.gradle.kts',[('versionCode = 159','versionCode = 160'),('0.19.132-p132-heritage-native-quiz-navigation-safe','0.19.133-p133-live-heritage-catalog-safe')])
ui=src/'ui/screens'
p=ui/'P133ArchiveCatalog.kt'
assert not p.exists()
p.write_text('''package com.ab.khatma.ui.screens

import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URI
import java.net.URL

internal data class P133CatalogResult(val tracks:List<P132Recording>,val incomplete:Boolean=false)
internal object P133ArchiveCatalog {
    // The developer API was queried before adding these exact artist IDs.
    // Do not guess IDs, infer event names, or include full studio mushafs as concerts.
    val artists=linkedMapOf(
        "عبد الباسط عبد الصمد" to 13,
        "محمد صديق المنشاوي" to 112,
        "مصطفى إسماعيل" to 425,
        "محمد الليثي" to 424,
        "السيد متولي عبد العال" to 6130,
        "أبو العينين شعيشع" to 242,
        "كامل يوسف البهتيمي" to 6083,
        "إبراهيم الشعشاعي" to 241,
        "محمود خليل الحصري" to 61,
        "محمود علي البنا" to 93,
        "محمد محمود الطبلاوي" to 113,
        "الشحات محمد أنور" to 243,
        "أحمد نعينع" to 33,
        "محمد عبد الوهاب الطنطاوي" to 427,
        "محمود الخشت" to 428,
        "محمود أبو الوفا الصعيدي" to 266
    )
    private const val BASE="https://zekr.online/api/v1/"
    private const val MAX_BYTES=4*1024*1024
    private const val MAX_GROUPS=32
    internal fun liveLabel(value:String):Boolean =
        listOf("حفلات","حفلة","نوادر","نادرة","تلاوات خارجية","تسجيلات خارجية","محافل","سهرات").any{value.contains(it)}
    internal fun isArchive(type:String,description:String,completed:Int):Boolean {
        return liveLabel(type+" "+description) || (type.trim()=="مجود" && completed==0)
    }
    internal fun validAudio(raw:String):Boolean=runCatching{
        val u=URI(raw)
        u.scheme=="https" && u.userInfo==null && (u.port==-1 || u.port==443) &&
            u.host!=null && Regex("cdns[0-9]+[.]zekr[.]online").matches(u.host.lowercase()) &&
            u.rawPath.startsWith("/quran/") && u.rawPath.lowercase().endsWith(".mp3") &&
            u.rawQuery==null && u.fragment==null
    }.getOrDefault(false)
    private fun get(path:String):String{
        val conn=URL(BASE+path).openConnection() as HttpURLConnection
        try{
            conn.instanceFollowRedirects=false
            conn.connectTimeout=8000;conn.readTimeout=12000
            conn.setRequestProperty("Accept","application/json")
            conn.setRequestProperty("User-Agent","AB-Khatma/1.0 (Quran catalogue)")
            if(conn.responseCode!=200)throw java.io.IOException("HTTP "+conn.responseCode)
            if(conn.contentLengthLong>MAX_BYTES)throw java.io.IOException("Catalogue too large")
            return conn.inputStream.use{input->
                val out=java.io.ByteArrayOutputStream()
                val buffer=ByteArray(8192)
                while(true){
                    val n=input.read(buffer)
                    if(n<0)break
                    if(out.size()+n>MAX_BYTES)throw java.io.IOException("Catalogue too large")
                    out.write(buffer,0,n)
                }
                out.toString("UTF-8")
            }
        }finally{conn.disconnect()}
    }
    private fun JSONArray.objects()=(0 until length()).mapNotNull{optJSONObject(it)}
    private fun belongs(j:JSONObject,id:Int)=j.optJSONArray("artists")?.objects()?.any{it.optInt("id",-1)==id}==true
    private fun clean(s:String)=s.replace(Regex("<[^>]*>")," ").replace(Regex("\\\\s+")," ").trim().take(160)
    suspend fun load(name:String):P133CatalogResult=withContext(Dispatchers.IO){
        val id=artists[name]?:return@withContext P133CatalogResult(emptyList())
        val groups=JSONObject(get("authors/"+id+"/quran/masahif?lang=ar"))
            .getJSONArray("data").objects()
            .filter{g->
                val type=g.optString("type_name")
                val label=g.optString("name")+" "+g.optString("description")
                belongs(g,id) && (type.trim()=="مجود" || liveLabel(type+" "+label))
            }.distinctBy{it.optInt("id")}
            // Prioritize documented archive groups, then short collections, without merging by surah.
            .sortedWith(compareByDescending<JSONObject>{liveLabel(it.optString("name")+" "+it.optString("type_name")+" "+it.optString("description"))}
                .thenBy{it.optInt("nb_tracks",114)==114})
        val tracks=linkedMapOf<Int,P132Recording>()
        val seen=hashSetOf<String>()
        var incomplete=groups.size>MAX_GROUPS
        for(g in groups.take(MAX_GROUPS)){
            currentCoroutineContext().ensureActive()
            val groupId=g.optInt("id",-1)
            if(groupId<=0)continue
            val type=g.optString("type_name")
            val label=clean(g.optString("name")+" "+g.optString("description"))
            val explicit=liveLabel(type+" "+label)
            // The API includes complete 114-surah studio editions; do not inflate archive totals.
            if(g.optInt("nb_tracks")==114 && !explicit)continue
            val rows=try{JSONArray(get("quran/mushaf/"+groupId+"?lang=ar")).objects()}
                catch(e:CancellationException){throw e}
                catch(_:Exception){incomplete=true;continue}
            for(r in rows){
                val trackId=r.optInt("id",-1)
                val url=r.optString("url")
                if(trackId<=0 || r.optInt("is_active",0)!=1 || r.optInt("is_deleted",1)!=0 ||
                    !belongs(r,id) || r.optInt("mushaf_id",-1)!=groupId || !validAudio(url) ||
                    !isArchive(type,label,r.optInt("is_completed",-1)))continue
                val surah=clean(r.optJSONObject("sura_info")?.optString("name").orEmpty())
                val title=clean(r.optString("title").takeUnless{it=="null"}.orEmpty()).ifBlank{
                    if(surah.isBlank())"تلاوة مجودة" else if(r.optInt("is_completed")==0)"من سورة "+surah else "سورة "+surah
                }
                if(-trackId in tracks || !seen.add(url))continue
                val seconds=r.optInt("duration",0).coerceIn(0,86400)
                tracks[-trackId]=P132Recording(-trackId,name,title,"",remoteUrl=url,durationSeconds=seconds,
                    archiveLabel=if(explicit)"تسجيل من مجموعة تراثية" else "مقطع مجوّد • المجلس غير محدد",
                    narration=clean(g.optString("narration")))
            }
        }
        P133CatalogResult(tracks.values.toList(),incomplete)
    }
}
''')
p=ui/'P132HeritageScreen.kt'
edit(p,[
('internal data class P132Recording(val id:Int,val reader:String,val title:String,val sourcePath:String){\n    val url get()="https://download.tvquran.com/download/"+sourcePath\n}', '''internal data class P132Recording(val id:Int,val reader:String,val title:String,val sourcePath:String,
    val remoteUrl:String?=null,val durationSeconds:Int=0,val archiveLabel:String="",val narration:String=""){
    val url get()=remoteUrl?:"https://download.tvquran.com/download/"+sourcePath
    val canSave get()=remoteUrl==null
    val sourceLabel get()=if(canSave)"TVQuran" else "جامع التلاوات"
}'''),
('    var selected by remember{mutableStateOf<String?>(null)}','''    var selected by remember{mutableStateOf<String?>(null)}
    val liveCatalog=remember{mutableStateMapOf<String,List<P132Recording>>()}
    val catalogWarnings=remember{mutableStateMapOf<String,String>()}
    var catalogLoading by remember{mutableStateOf(false)}
    var catalogRevision by remember{mutableIntStateOf(0)}
    fun recordings(name:String?):List<P132Recording>{
        if(name==null)return emptyList()
        return (p132Recordings.filter{it.reader==name}+liveCatalog[name].orEmpty()).distinctBy{it.url}
    }
    LaunchedEffect(selected,catalogRevision){
        val name=selected
        if(name==null || name !in P133ArchiveCatalog.artists){catalogLoading=false;return@LaunchedEffect}
        if(name in liveCatalog && catalogRevision==0){catalogLoading=false;return@LaunchedEffect}
        catalogLoading=true
        catalogWarnings.remove(name)
        try{
            val result=P133ArchiveCatalog.load(name)
            if(!result.incomplete || name !in liveCatalog)liveCatalog[name]=result.tracks
            else liveCatalog[name]=(liveCatalog[name].orEmpty()+result.tracks).distinctBy{it.id}
            if(result.incomplete)catalogWarnings[name]="بعض مجموعات المصدر لم تتحمل. يمكنك إعادة المحاولة."
        }catch(e:CancellationException){throw e}
        catch(_:Exception){catalogWarnings[name]="تعذّر تحديث مكتبة الشيخ. تحقق من الاتصال وحاول مرة أخرى."}
        finally{catalogLoading=false}
    }'''),
('    fun save(r:P132Recording){\n        if(P91OfflineAudio.saved(c,r.url)!=null || saveJob?.isActive==true)return','''    fun save(r:P132Recording){
        if(!r.canSave)return
        if(P91OfflineAudio.saved(c,r.url)!=null || saveJob?.isActive==true)return'''),
('p.setDataSource(P91OfflineAudio.saved(c,r.url)?.absolutePath?:r.url)','''p.setDataSource(if(r.canSave)P91OfflineAudio.saved(c,r.url)?.absolutePath?:r.url else r.url)'''),
('if(autoSave)save(r)','if(autoSave && r.canSave)save(r)'),
('val list=p132Recordings.filter{it.reader==r.reader}','val list=recordings(r.reader)'),
('    val list=remember(selected){p132Recordings.filter{it.reader==selected}}\n    val names=remember{p132Recordings.map{it.reader}.distinct()}','''    val list=recordings(selected)
    val names=remember{(P133ArchiveCatalog.artists.keys.toList()+p132Recordings.map{it.reader}).distinct()}
    LaunchedEffect(player,loading){
        if(loading && player!=null){
            delay(25000)
            if(loading){release();error="تأخر مصدر الصوت. اختر التسجيل مجددًا للمحاولة."}
        }
    }'''),
('Text(p132Recordings.count{it.reader==name}.toString()+" تسجيل",fontSize=12.sp)','''Text(if(name in liveCatalog || name !in P133ArchiveCatalog.artists)recordings(name).size.toString()+" تسجيل" else "تحديث التسجيلات عند الفتح",fontSize=12.sp)'''),
('Text("المصدر: TVQuran • مختارات وتلاوات نادرة. لا تشمل القائمة كل حفلات القراء بعد.",fontSize=12.sp,color=Color.DarkGray)','''Text("المصادر: TVQuran وجامع التلاوات. تُعرض المقاطع المستقلة عند فتح القارئ، ولا تُعدّ المصاحف الكاملة حفلات.",fontSize=12.sp,color=Color.DarkGray)'''),
('''                            item{
                                Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
                                    Text("حفظ التسجيل على الهاتف عند التشغيل",Modifier.weight(1f),color=P132Green,fontSize=13.sp)''','''                            item{
                                Column(verticalArrangement=Arrangement.spacedBy(6.dp)){
                                    Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
                                        Text(list.size.toString()+" تسجيل متاح الآن",Modifier.weight(1f),fontSize=19.sp,color=P132Green,fontWeight=FontWeight.Bold)
                                        if(selected in P133ArchiveCatalog.artists)TextButton(onClick={catalogRevision++},enabled=!catalogLoading){Text("تحديث")}
                                    }
                                    if(catalogLoading){LinearProgressIndicator(Modifier.fillMaxWidth());Text("جاري جلب تسجيلات الشيخ من المصدر...",fontSize=12.sp)}
                                    catalogWarnings[selected]?.let{Text(it,fontSize=12.sp,color=Color(0xFF9A3030))}
                                    if(!catalogLoading && list.isEmpty() && catalogWarnings[selected]==null)Text("لم يُرجع المصدر مقاطع مستقلة موثقة لهذا الشيخ حتى الآن.",fontSize=13.sp)
                                    Text("تلاوات جامع التلاوات تُشغّل مباشرة من المصدر فقط. الحفظ متاح للتسجيلات التي تدعم ذلك.",fontSize=12.sp,color=Color.DarkGray)
                                }
                                Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
                                    Text("الحفظ التلقائي للتسجيلات المتاحة للحفظ",Modifier.weight(1f),color=P132Green,fontSize=13.sp)'''),
('val saved=remember(r.id,revision){P91OfflineAudio.saved(c,r.url)!=null}','val saved=remember(r.id,revision){r.canSave && P91OfflineAudio.saved(c,r.url)!=null}'),
('Text(if(saved)"محفوظ على الهاتف" else if(savingId==r.id)"جاري الحفظ "+percent.coerceAtLeast(0)+"%" else "تسجيل مستقل • TVQuran",fontSize=12.sp)','''Text(if(saved)"محفوظ على الهاتف" else if(savingId==r.id)"جاري الحفظ "+percent.coerceAtLeast(0)+"%" else r.sourceLabel+(if(r.durationSeconds>0)" • "+(r.durationSeconds/60)+" د" else ""),fontSize=12.sp)
                                            if(!r.canSave)Text(r.archiveLabel+(if(r.narration.isNotBlank())" • "+r.narration else ""),fontSize=11.sp,color=Color.DarkGray)'''),
('''                                        IconButton(enabled=savingId<0 && !(saved&&current?.id==r.id),onClick={
                                            if(saved){P91OfflineAudio.removeSaved(c,r.url);revision++}else askSave=r
                                        }){Icon(if(saved)Icons.Rounded.Delete else Icons.Rounded.Download,if(saved)"حذف الحفظ" else "حفظ",tint=P132Green)}''','''                                        if(r.canSave)IconButton(enabled=savingId<0 && !(saved&&current?.id==r.id),onClick={
                                            if(saved){P91OfflineAudio.removeSaved(c,r.url);revision++}else askSave=r
                                        }){Icon(if(saved)Icons.Rounded.Delete else Icons.Rounded.Download,if(saved)"حذف الحفظ" else "حفظ",tint=P132Green)}''')
])
# Avoid nullable map key type mismatch in Kotlin; selected is mutable state and cannot be smart cast.
t=p.read_text().replace('catalogWarnings[selected]?.let','selected?.let{catalogWarnings[it]}?.let').replace('catalogWarnings[selected]==null','selected?.let{catalogWarnings[it]}==null').replace('if(selected in P133ArchiveCatalog.artists)','if(selected?.let{it in P133ArchiveCatalog.artists}==true)')
p.write_text(t)
test=root/'app/src/test/java/com/ab/khatma/ui/screens/P133ArchiveCatalogTest.kt'
test.parent.mkdir(parents=True,exist_ok=True)
test.write_text('''package com.ab.khatma.ui.screens
import org.junit.Test
import org.junit.Assert.*
class P133ArchiveCatalogTest{
    @Test fun archiveEligibility(){
        assertTrue(P133ArchiveCatalog.isArchive("مجود","",0))
        assertFalse(P133ArchiveCatalog.isArchive("مجود","",1))
        assertFalse(P133ArchiveCatalog.isArchive("مرتل","",0))
        assertTrue(P133ArchiveCatalog.isArchive("مجود","حفلات خارجية",1))
        assertFalse(P133ArchiveCatalog.isArchive("مجود","",-1))
    }
    @Test fun hostAllowlist(){
        assertTrue(P133ArchiveCatalog.validAudio("https://cdns1.zekr.online/quran/5749/1/64.mp3"))
        assertFalse(P133ArchiveCatalog.validAudio("http://cdns1.zekr.online/quran/5749/1/64.mp3"))
        assertFalse(P133ArchiveCatalog.validAudio("https://cdns1.zekr.online.evil.example/quran/x.mp3"))
        assertFalse(P133ArchiveCatalog.validAudio("https://cdns1.zekr.online@evil.example/quran/x.mp3"))
        assertFalse(P133ArchiveCatalog.validAudio("https://cdns1.zekr.online:8080/quran/x.mp3"))
        assertFalse(P133ArchiveCatalog.validAudio("https://cdns1.zekr.online/private/x.mp3"))
    }
    @Test fun keepExistingIds(){
        val r=P132Recording(1,"قارئ","تلاوة","example.mp3")
        val z=P132Recording(-1,"قارئ","تلاوة","",remoteUrl="https://cdns1.zekr.online/quran/1/1/64.mp3")
        assertTrue(r.canSave)
        assertFalse(z.canSave)
        assertNotEquals(r.id,z.id)
        assertEquals(16,P133ArchiveCatalog.artists.size)
    }
}
''')
(root/'P133_LIVE_CATALOG.md').write_text("""# P133 dynamic heritage catalog
Baseline: P132 VC159 verified build run 46703717853. Preserves 23 prior TVQuran tracks and favorites.
Source: https://zekr.online/dev and actual successful JSON responses from https://zekr.online/api/v1/authors/424/quran/masahif?lang=ar and https://zekr.online/api/v1/quran/mushaf/5749?lang=ar; verified analogous author IDs and collections.
Provider's developer page explicitly describes displaying recitations in applications. Legal terms clauses 11 and 24 limit reproduction and rights. New provider is streaming-only from the original host with attribution, no audio copying, bundling, offline download, proxy, or claim of commercial rights. Any commercial distribution/licensed offline usage needs source confirmation.
Fetch on demand per known author; no full archive scan or fixed track count. Only explicitly identified archive collections and partial mujawwad records; excludes ordinary complete studio mushafs, unknown attribution and untrusted hosts. Partial status is not proof of live venue; UI marks venue unconfirmed. Distinct source record IDs and URLs kept even for same surah.
Observed sample partial tracks before release: 22 Leithy (5749), 16 Metwally (5795), 38 Shuaisha (5783), 25 Kamel (5743), 22 Ibrahim Shashai (9888), 123 total sample partial metadata records. Actual player and audio identity not device-tested. No claim of 500 tracks per reader, and no claim of thousands. Other providers require approval/validated API access.
""")
print("P133 dynamic provider patch applied; previous tracks and Quran preserved")
