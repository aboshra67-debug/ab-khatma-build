from pathlib import Path
import sys
root=Path(sys.argv[1])
src=root/'app/src/main/java/com/ab/khatma/ui/screens'
def replace(path,old,new):
    p=src/path
    t=p.read_text()
    assert t.count(old)==1,(path,old[:100],t.count(old))
    p.write_text(t.replace(old,new,1))
p=root/'app/build.gradle.kts';t=p.read_text()
assert t.count('versionCode = 160')==1
assert t.count('0.19.133-p133-heritage-catalog-surah-filter-safe')==1
p.write_text(t.replace('versionCode = 160','versionCode = 161').replace('0.19.133-p133-heritage-catalog-surah-filter-safe','0.19.134-p134-archive-provider-safe'))
p='P132HeritageScreen.kt'
replace(p,'val sourcePath:String){\n    val url get()="https://download.tvquran.com/download/"+sourcePath','val sourcePath:String,val archiveUrl:String?=null,val archiveSource:String?=null){\n    val url get()=archiveUrl?:"https://download.tvquran.com/download/"+sourcePath\n    val canSave get()=archiveUrl==null')
replace(p,'val catalog by produceState(p132Recordings,refreshCatalog){','val tvCatalog by produceState(p132Recordings,refreshCatalog){')
replace(p,'    var selected by remember{mutableStateOf<String?>(null)}','''    val archiveCatalog by produceState(emptyList<P132Recording>(),refreshCatalog){
        value=withContext(Dispatchers.IO){P134ArchiveCatalog.cached(c)}
        val remote=withContext(Dispatchers.IO){P134ArchiveCatalog.refresh(c,refreshCatalog>0)}
        if(remote!=null)value=remote
    }
    val catalog=remember(tvCatalog,archiveCatalog){(tvCatalog+archiveCatalog).distinctBy{it.id}}
    var selected by remember{mutableStateOf<String?>(null)}''')
replace(p,'        if(P91OfflineAudio.saved(c,r.url)!=null || saveJob?.isActive==true)return','        if(!r.canSave || P91OfflineAudio.saved(c,r.url)!=null || saveJob?.isActive==true)return')
replace(p,'p.setDataSource(P91OfflineAudio.saved(c,r.url)?.absolutePath?:r.url)','p.setDataSource(if(r.canSave)P91OfflineAudio.saved(c,r.url)?.absolutePath?:r.url else r.url)')
replace(p,'if(autoSave)save(r)','if(autoSave && r.canSave)save(r)')
replace(p,'val saved=remember(r.id,revision){P91OfflineAudio.saved(c,r.url)!=null}','val saved=remember(r.id,revision){r.canSave && P91OfflineAudio.saved(c,r.url)!=null}')
replace(p,'else "تسجيل مستقل • TVQuran"','else if(r.canSave)"تسجيل مستقل • TVQuran" else "Internet Archive • تشغيل مباشر"')
replace(p,'IconButton(enabled=savingId<0 && !(saved&&current?.id==r.id),onClick={','IconButton(enabled=r.canSave && savingId<0 && !(saved&&current?.id==r.id),onClick={')
replace(p,'المصدر: TVQuran • مختارات وتلاوات نادرة. يُحدّث الفهرس عند توفر تسجيلات موثقة؛ لا يمثل كل الحفلات.','المصادر: TVQuran وInternet Archive • تلاوات مستقلة وأرشيفية، مع تحديث الفهرس إلكترونيًا. تسجيلات الأرشيف للتشغيل المباشر.')
replace(p,'Text(r.title,fontWeight=FontWeight.Bold,color=P132Green)\n                                if(loading)','''Text(r.title,fontWeight=FontWeight.Bold,color=P132Green)
                                r.archiveSource?.let{source->
                                    Text("Internet Archive • "+source.substringAfterLast("/"),fontSize=11.sp,color=Color.DarkGray)
                                }
                                if(loading)''')
new=src/'P134ArchiveCatalog.kt'
assert not new.exists()
new.write_text(r'''package com.ab.khatma.ui.screens

import android.content.Context
import android.net.Uri
import android.util.AtomicFile
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.io.File
import java.net.HttpURLConnection
import java.net.URL

internal object P134ArchiveCatalog {
    private const val endpoint="https://raw.githubusercontent.com/aboshra67-debug/ab-khatma-build/heritage-catalog-v1/catalog/archive-v1.json"
    private const val limit=16*1024*1024
    private const val interval=12*60*60*1000L
    private val licenses=setOf(
        "http://creativecommons.org/licenses/publicdomain/",
        "https://creativecommons.org/publicdomain/mark/1.0/",
        "http://creativecommons.org/publicdomain/zero/1.0/",
        "https://creativecommons.org/publicdomain/zero/1.0/",
        "https://creativecommons.org/licenses/by/4.0/"
    )
    private fun cache(c:Context)=AtomicFile(File(c.filesDir,"p134_archive_v1.json"))
    private fun parse(bytes:ByteArray):List<P132Recording>{
        require(bytes.size in 1..limit)
        val root=JSONObject(bytes.toString(Charsets.UTF_8))
        require(root.getInt("schema")==1 && root.getString("source")=="Internet Archive")
        val rows=root.getJSONArray("recordings")
        require(rows.length() in 1..50000)
        val ids=HashSet<Int>()
        val hashes=HashSet<String>()
        return (0 until rows.length()).mapNotNull{i->
            val o=rows.getJSONObject(i)
            val hash=o.getString("sha1")
            val item=o.getString("item")
            val file=o.getString("file")
            val reader=o.getString("reader").trim()
            val title=o.getString("title").trim()
            require(hash.matches(Regex("[a-f0-9]{40}")) && o.getString("key")=="ia-"+hash)
            require(item.matches(Regex("[A-Za-z0-9_.-]{1,180}")) && item!="." && item!="..")
            require(file.length in 1..350 && file.endsWith(".mp3",true) && !file.contains("/") && !file.contains('\\') && file.none{it.isISOControl()})
            require(reader.length in 1..120 && title.length in 1..400)
            require(o.getString("license") in licenses)
            val source="https://archive.org/details/"+item
            require(o.getString("source")==source)
            if(!hashes.add(hash))return@mapNotNull null
            val id=100000000+hash.take(7).toInt(16)
            require(ids.add(id))
            val url="https://archive.org/download/"+item+"/"+Uri.encode(file)
            P132Recording(id,reader,title,"archive/"+hash,url,source)
        }
    }
    fun cached(c:Context):List<P132Recording> = runCatching{
        val f=cache(c)
        require(f.baseFile.length() in 1..limit.toLong())
        parse(f.readFully())
    }.getOrDefault(emptyList())
    fun refresh(c:Context,force:Boolean):List<P132Recording>?{
        val old=cached(c)
        if(!force && old.isNotEmpty() && System.currentTimeMillis()-cache(c).baseFile.lastModified() in 0..interval)return old
        return runCatching{
            val conn=URL(endpoint).openConnection() as HttpURLConnection
            try{
                conn.instanceFollowRedirects=false
                conn.connectTimeout=7000
                conn.readTimeout=12000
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
                val f=cache(c)
                val stream=f.startWrite()
                try{stream.write(bytes);f.finishWrite(stream)}
                catch(e:Exception){f.failWrite(stream);throw e}
                result
            }finally{conn.disconnect()}
        }.getOrNull()
    }
}
''')
(root/'P134_ARCHIVE_SOURCES.md').write_text("""P134: direct streaming of source-indexed original archive MP3s; no file rehosting.
Archive item-level public-domain marks/CC0 are recorded as uploader declarations, not independent legal determinations. Original file SHA1 deduplication excludes exact byte copies, but alternate encodings and excerpts may still overlap. No claim that all entries are complete live gatherings. No offline download of the new provider in this patch. Existing TVQuran behavior unchanged.
""")
print("P134 safe patch applied")
