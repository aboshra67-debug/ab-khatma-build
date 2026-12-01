from pathlib import Path
import concurrent.futures, json, re, struct, subprocess, sys, urllib.parse, urllib.request, unicodedata
root=Path(sys.argv[1]); pub=Path(sys.argv[2]); artifact=Path(sys.argv[3])
assets=root/"app/src/main/assets"
archive=pub/"catalog/archive-v1.json"; tv=pub/"catalog/heritage-v1.json"
assert (assets/"p135_archive_catalog.json").read_bytes()==archive.read_bytes()
assert (assets/"p136_tv_catalog.json").read_bytes()==tv.read_bytes()
old=json.loads(archive.read_bytes()); tvdata=json.loads(tv.read_bytes())
assert old["schema"]==1 and old["source"]=="Internet Archive"
assert len(old["recordings"])==1850 and len(tvdata["recordings"])==27
report=json.loads(artifact.read_bytes())
assert report["tested"]==60 and len(report["candidates"])==60
reader="محمد محمود الطبلاوي"; item="20240305_20240305_1210"
assert not any(x["reader"]==reader for x in old["recordings"])
assert sum(x["reader"]==reader for x in tvdata["recordings"])==1
def norm(t):
    t=unicodedata.normalize("NFKC",t).lower().translate(str.maketrans("أإآىة","ااايه"))
    return re.sub(r"[\u064b-\u065f\u0670\u0640]","",t)
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"AB-Khatma catalog verification"}),timeout=30) as f:
        return json.load(f)
m=get("https://archive.org/metadata/"+item)
md=m["metadata"]; license=md.get("licenseurl")
assert license=="https://creativecommons.org/publicdomain/mark/1.0/"
rights=str(md.get("rights",""))+" "+str(md.get("access-restricted-item",""))
assert not re.search(r"all rights reserved|permission required|noncommercial|copyrighted|جميع الحقوق محفوظة|true",rights,re.I)
assert "الطبلاوي" in norm(str(md["title"]))
files={f["name"]:f for f in m["files"] if f.get("source")=="original" and f["name"].lower().endswith(".mp3")}
oldhash={x["sha1"] for x in old["recordings"]}; oldids={100000000+int(h[:7],16) for h in oldhash}
rare=re.compile(r"حفل[هةات]|محفل|خارجي[هة]|مسجد|اذاع[هة]|ذكري|عام\s*[0-9٠-٩]{4}|سن[هة]\s*[0-9٠-٩]{4}")
ordinary=re.compile(r"ختم[هة]|المصحف|مصحف كامل|مرتل|فيديو|حالات واتس|حقوق|حصري|مرئي|انشاد|ابتهال|دعاء")
def candidate(x):
    t=norm(x["title"])
    # Existing TVQuran recording is Al Imran, so hold all overlapping/ambiguous titles.
    if not rare.search(t) or ordinary.search(t) or "عمران" in t or re.match(r"^\s*0*3\s*s\b",t): return False
    f=files.get(x["file"],{})
    h=x["sha1"]
    return (x["item"]==item and x["reader"]==reader and x["license"]==license
            and re.fullmatch("[a-f0-9]{40}",h) and f.get("sha1")==h and h not in oldhash
            and 100000000+int(h[:7],16) not in oldids and "/" not in x["file"] and "\\" not in x["file"]
            and 3<=len(x["title"])<=400 and len(x["file"])<=350
            and not any(ord(c)<32 or 127<=ord(c)<=159 for c in x["file"]))
def fingerprint(x):
    url="https://archive.org/download/"+item+"/"+urllib.parse.quote(x["file"],safe="")
    p=subprocess.run(["ffmpeg","-nostdin","-v","error","-rw_timeout","20000000","-i",url,"-t","90","-map","0:a:0","-f","chromaprint","-fp_format","raw","-"],capture_output=True,timeout=110)
    if p.returncode or len(p.stdout)<180 or len(p.stdout)%4: return None
    return struct.unpack("<"+"I"*(len(p.stdout)//4),p.stdout)
def checked(x):
    try: return x,fingerprint(x)
    except Exception: return x,None
def similar(a,b):
    # Compare overlapping 12s windows at offset, robust to modest shifts and encodings.
    for offset in range(-min(160,len(b)-45),min(160,len(a)-45)+1):
        ai=max(0,offset); bi=max(0,-offset)
        n=min(len(a)-ai,len(b)-bi)
        if n<45: continue
        errors=[(a[ai+i]^b[bi+i]).bit_count() for i in range(n)]
        s=sum(errors[:45])
        if s<=45*32*.18:return True
        for i in range(45,n):
            s+=errors[i]-errors[i-45]
            if s<=45*32*.18:return True
    return False
discovered=list(report["candidates"])
known={x["file"] for x in discovered}
for name,f in files.items():
    if name in known: continue
    h=f.get("sha1","")
    if not re.fullmatch("[a-f0-9]{40}",h): continue
    title=str(f.get("title") or name.rsplit(".",1)[0]).strip()
    discovered.append({"key":"ia-"+h,"reader":reader,"title":title,"item":item,"file":name,"sha1":h,"license":license,"source":"https://archive.org/details/"+item,"sampleDecoded":False})
pool=[x for x in discovered if candidate(x)]
accepted=[]; fps=[]; seen=set(); ids=set(oldids)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
    for x,fp in ex.map(checked,pool):
        id=100000000+int(x["sha1"][:7],16)
        if fp is None or id in ids or x["sha1"] in seen or any(similar(fp,f) for f in fps): continue
        # Conservative same-sura duplicate rule unless distinct event/year is documented.
        title=norm(x["title"]); match=re.match(r"^\s*(\d{3})\s*s",title)
        if match and any(re.match(r"^\s*"+match.group(1)+r"\s*s",norm(y["title"])) for y in accepted): continue
        accepted.append({k:x[k] for k in ("key","reader","title","item","file","sha1","license","source")})
        fps.append(fp); seen.add(x["sha1"]); ids.add(id)
assert accepted,"No eligible additions; do not build or publish"
new=dict(old,recordings=old["recordings"]+accepted)
assert new["recordings"][:1850]==old["recordings"]
archive.write_text(json.dumps(new,ensure_ascii=False,separators=(",",":")))
(assets/"p135_archive_catalog.json").write_bytes(archive.read_bytes())
gradle=root/"app/build.gradle.kts"; s=gradle.read_text()
assert s.count("versionCode = 163")==1 and s.count("0.19.136-p136-heritage-sync-candidate")==1
gradle.write_text(s.replace("versionCode = 163","versionCode = 164").replace("0.19.136-p136-heritage-sync-candidate","0.19.137-p137-heritage-expansion"))
audit={"old_archive":1850,"tv":27,"screened":len(pool),"added":len(accepted),"new_total":len(new["recordings"])+27,"records":accepted,"limitations":["Public domain mark is the archive uploader's declaration, not independent chain-of-title proof.","Metadata links only; no audio redistribution.","Sample fingerprint comparison is not proof of full-recording uniqueness.","Existing TVQuran Al Imran and all overlapping candidates held. No same-reader archive records existed."]}
Path("p137-expansion-audit.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2))
(root/"P137_HERITAGE_EXPANSION.md").write_text("P137 VC164: append-only archive metadata expansion, source-declared public domain links, unchanged native player, UI and Quran assets. "+str(audit["added"])+" additions screened with 90-second audio fingerprints; no assertion of full acoustic or legal verification.\n")
print("P137_EXPANSION",json.dumps({k:v for k,v in audit.items() if k not in ("records","limitations")}))
