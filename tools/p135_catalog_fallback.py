from pathlib import Path
import sys, json, re, shutil
root=Path(sys.argv[1])
catalog=Path(sys.argv[2])
obj=json.loads(catalog.read_bytes())
assert obj["schema"]==1 and obj["source"]=="Internet Archive"
rows=obj["recordings"]
assert len(rows)==1850
hashes=set()
ids=set()
licenses={"http://creativecommons.org/licenses/publicdomain/","https://creativecommons.org/publicdomain/mark/1.0/","http://creativecommons.org/publicdomain/zero/1.0/","https://creativecommons.org/publicdomain/zero/1.0/","https://creativecommons.org/licenses/by/4.0/"}
for o in rows:
    h=o["sha1"]
    assert re.fullmatch("[a-f0-9]{40}",h) and o["key"]=="ia-"+h
    assert h not in hashes
    hashes.add(h)
    i=100000000+int(h[:7],16)
    assert i not in ids, "Existing runtime ID collision"
    ids.add(i)
    item=o["item"]
    assert re.fullmatch("[A-Za-z0-9_.-]{1,180}",item) and item not in (".","..")
    assert o["source"]=="https://archive.org/details/"+item
    f=o["file"]
    assert 1<=len(f)<=350 and f.lower().endswith(".mp3") and "/" not in f and chr(92) not in f and not any(ord(c)<32 or 127<=ord(c)<=159 for c in f)
    assert o["license"] in licenses
    assert 1<=len(o["reader"].strip())<=120 and 1<=len(o["title"].strip())<=400
p=root/"app/build.gradle.kts"
t=p.read_text()
for old,new in [("versionCode = 161","versionCode = 162"),("0.19.134-p134-archive-provider-safe","0.19.135-p135-catalog-fallback-safe")]:
    assert t.count(old)==1,old
    t=t.replace(old,new,1)
p.write_text(t)
p=root/"app/src/main/java/com/ab/khatma/ui/screens/P134ArchiveCatalog.kt"
t=p.read_text()
old='''    }.getOrDefault(emptyList())
    fun refresh(c:Context,force:Boolean):List<P132Recording>?{
        val old=cached(c)
        if(!force && old.isNotEmpty() && System.currentTimeMillis()-cache(c).baseFile.lastModified() in 0..interval)return old'''
new='''    }.getOrElse{
        runCatching{
            val bytes=c.assets.open("p135_archive_catalog.json").use{it.readBytes()}
            parse(bytes)
        }.getOrDefault(emptyList())
    }
    fun refresh(c:Context,force:Boolean):List<P132Recording>?{
        val old=cached(c)
        if(!force && cache(c).baseFile.exists() && old.isNotEmpty() && System.currentTimeMillis()-cache(c).baseFile.lastModified() in 0..interval)return old'''
assert t.count(old)==1
p.write_text(t.replace(old,new,1))
dest=root/"app/src/main/assets/p135_archive_catalog.json"
assert not dest.exists()
shutil.copyfile(catalog,dest)
(root/"P135_CATALOG_FALLBACK.md").write_text("P135 VC162: bundles 1850 already-published Internet Archive index rows as a fallback when the remote index or cached index is unavailable. Audio is not bundled and still requires network access. No unverified Tilawah or unpublished Archive candidates added. No claim of acoustic uniqueness or new playback verification. Existing provider behavior and data preserved.\\n")
print("P135 safe patch: 1850 published catalog rows validated")
