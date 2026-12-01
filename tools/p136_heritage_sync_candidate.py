from pathlib import Path
import sys, json, re, shutil
root=Path(sys.argv[1])
published=Path(sys.argv[2])
src=root/"app/src/main/java/com/ab/khatma/ui/screens"
def once(t, old, new):
    assert t.count(old)==1, (old[:180],t.count(old))
    return t.replace(old,new,1)
def edit(p, old, new):
    p.write_text(once(p.read_text(),old,new))
p=root/"app/build.gradle.kts"
edit(p,"versionCode = 162","versionCode = 163")
edit(p,"0.19.135-p135-catalog-fallback-safe","0.19.136-p136-heritage-sync-candidate")
# Retain the previously validated archive asset exactly; add only the verified published TV index.
assert (root/"app/src/main/assets/p135_archive_catalog.json").read_bytes()==(published/"catalog/archive-v1.json").read_bytes()
tv=published/"catalog/heritage-v1.json"
j=json.loads(tv.read_bytes())
assert j["schema"]==1 and j["source"]=="TVQuran"
ids=set()
for x in j["recordings"]:
    i=x["id"]; pth=x["sourcePath"]
    assert isinstance(i,int) and i>0 and i not in ids
    ids.add(i)
    assert 1<=len(x["reader"].strip())<=120 and 1<=len(x["title"].strip())<=400
    assert re.fullmatch(r"[A-Za-z0-9_./-]+[.][mM][pP]3",pth) and not pth.startswith("/") and ".." not in pth and all(seg not in ("",".") for seg in pth.split("/"))
    assert x["source"]==f"https://www.tvquran.com/ar/selection/{i}/embeddable"
assert len(ids)>0
dest=root/"app/src/main/assets/p136_tv_catalog.json"
assert not dest.exists()
shutil.copyfile(tv,dest)
helper=src/"P136CatalogTransport.kt"
assert not helper.exists()
helper.write_text('''package com.ab.khatma.ui.screens

import java.io.ByteArrayOutputStream
import java.net.HttpURLConnection
import java.net.URL
import android.util.Log

// Fixed public metadata endpoints only. Never forward credentials or follow redirects.
internal object P136CatalogTransport {
    private const val rawBase="https://raw.githubusercontent.com/aboshra67-debug/ab-khatma-build/heritage-catalog-v1/catalog/"
    private const val apiBase="https://api.github.com/repos/aboshra67-debug/ab-khatma-build/contents/catalog/"
    fun <T> fetch(name:String,limit:Int,parse:(ByteArray)->T):Pair<ByteArray,T>? {
        require(name=="archive-v1.json" || name=="heritage-v1.json")
        val endpoints=listOf(
            rawBase+name to "application/json",
            apiBase+name+"?ref=heritage-catalog-v1" to "application/vnd.github.raw+json"
        )
        for((url,accept) in endpoints){
            try{
                val conn=URL(url).openConnection() as HttpURLConnection
                try{
                    conn.instanceFollowRedirects=false
                    conn.connectTimeout=6000
                    conn.readTimeout=9000
                    conn.setRequestProperty("Accept",accept)
                    conn.setRequestProperty("User-Agent","AB-Khatma-Catalog/163")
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
                    return bytes to parse(bytes)
                }finally{conn.disconnect()}
            }catch(e:Exception){
                Log.w("KhatmaCatalog",name+" transport failed: "+e.javaClass.simpleName)
            }
        }
        return null
    }
}
''')
for klass,name,asset in [("P133HeritageCatalog","heritage-v1.json","p136_tv_catalog.json"),("P134ArchiveCatalog","archive-v1.json","p135_archive_catalog.json")]:
    p=src/(klass+".kt")
    t=p.read_text()
    if klass=="P133HeritageCatalog":
        t=once(t,'Regex("[A-Za-z0-9_/-]+[.][mM][pP]3")','Regex("[A-Za-z0-9_./-]+[.][mM][pP]3")')
        t=once(t,'!path.contains("..")','!path.contains("..") && path.split("/").none{it.isEmpty() || it=="."}')
        t=once(t,"    }.getOrDefault(emptyList())\n    fun refresh",'''    }.getOrElse{
        runCatching{parse(c.assets.open("p136_tv_catalog.json").use{it.readBytes()})}.getOrDefault(emptyList())
    }
    fun refresh''')
        t=once(t,"if(!force && old.isNotEmpty()","if(!force && cache(c).baseFile.exists() && old.isNotEmpty()")
    # Keep cache API and parser unchanged; only replace network transport + atomic write block.
    start=t.index("        return runCatching",t.index("    fun refresh"))
    end=t.index("}.getOrNull()",start)+len("}.getOrNull()")
    t=t[:start]+'''        val fetched=P136CatalogTransport.fetch("'''+name+'''",limit,::parse) ?: return null
        val (bytes,result)=fetched
        return runCatching{
            val f=cache(c)
            val stream=f.startWrite()
            try{stream.write(bytes);f.finishWrite(stream)}
            catch(e:Exception){f.failWrite(stream);throw e}
            result
        }.getOrNull()'''+t[end:]
    p.write_text(t)
p=src/"P132HeritageScreen.kt"
t=p.read_text()
t=once(t,'var catalogStatus by remember{mutableStateOf("")}', '''var catalogStatus by remember{mutableStateOf("")}
    var archiveStatus by remember{mutableStateOf("")}''')
t=once(t,'catalogStatus="جاري تحديث الفهرس..."','catalogStatus="جارٍ تحديث مختارات TVQuran..."')
t=once(t,'catalogStatus="تتعذر مزامنة الفهرس؛ التسجيلات السابقة متاحة."','catalogStatus="تعذر تحديث TVQuran؛ الفهرس السابق متاح."')
t=once(t,'''        val remote=withContext(Dispatchers.IO){P134ArchiveCatalog.refresh(c,refreshCatalog>0)}
        if(remote!=null)value=remote''','''        archiveStatus="جارٍ تحديث فهرس الأرشيف..."
        val remote=withContext(Dispatchers.IO){P134ArchiveCatalog.refresh(c,refreshCatalog>0)}
        if(remote!=null){value=remote;archiveStatus=""}
        else archiveStatus="تعذر تحديث الأرشيف؛ الفهرس السابق متاح."''')
t=once(t,'if(catalogStatus.isNotBlank())Text(catalogStatus,fontSize=12.sp,color=Color.DarkGray)','''if(catalogStatus.isNotBlank())Text(catalogStatus,fontSize=12.sp,color=Color.DarkGray)
                                if(archiveStatus.isNotBlank())Text(archiveStatus,fontSize=12.sp,color=Color.DarkGray)''')
p.write_text(t)
(root/"P136_HERITAGE_SYNC_CANDIDATE.md").write_text(
    "P136 VC163 candidate: separate provider sync status, verified bundled TV metadata, bounded fixed-host HTTPS fallback for metadata, atomic cache writes. Existing archive fallback retained byte-for-byte. No new recording is published; the 7000 rare/acoustically unique release gate remains unmet. No changes to audio host authorization, existing native player, Quran pages or other modules.\n")
print("P136 candidate sync patch applied; no unverified recordings added")
