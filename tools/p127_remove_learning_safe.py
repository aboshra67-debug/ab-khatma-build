#!/usr/bin/env python3
"""Safe removal of the standalone Quran-learning module from P126/VC153.
Preserve P117 Muallim Progress (used by the separate Hifz module), Quran data,
user data, and all 604 original Mushaf pages. Stop if baseline differs.
"""
import sys,hashlib,re
from pathlib import Path
root=Path(sys.argv[1])
pfx="app/src/main/java/com/ab/khatma/ui/screens/"
expected={
"QuranScreen.kt":"52197f73145794b36dd7d8b0a9f10e26a337e84475efe19540bb1dc0fd3bb52f",
"P108MushafUi.kt":"d6b4e60b5d5be424683d836cb35921466a2edf94233cbf2665f9ff9c374d4707",
"P107MushafHub.kt":"2016b6dfda359e407eb38e61d0481c933325b80970ba96eeb54800fee13030d2"
}
for name,sha in expected.items():
    assert hashlib.sha256((root/pfx/name).read_bytes()).hexdigest()==sha,name+" is not original P126"
assert hashlib.sha256((root/"app/build.gradle.kts").read_bytes()).hexdigest()=="aa49273479099570778ee64fd0e867ef53ca32e1743f1600714e741b75ac0f30"
main=root/"app/src/main"
assert len(list((main/"assets/quran_pages_colored").glob("*.webp")))==604
assert len(list((main/"assets/quran_pages").glob("*.webp")))==604
assert len(list((main/"res/raw").glob("p126_l*.wav")))==56
def edit(name, edits):
    path=root/name
    src=path.read_text("utf-8")
    for before,after,expected_count in edits:
        assert src.count(before)==expected_count,(name,before[:60],src.count(before))
        src=src.replace(before,after)
    path.write_text(src,encoding="utf-8")
def bounded(s,start,end):
    assert s.count(start)==1,(start,end)
    a=s.index(start)
    b=s.find(end,a+len(start))
    assert b>a,(start,end)
    return s[:a]+s[b:]
q=root/pfx/"QuranScreen.kt"
s=q.read_text("utf-8")
s=s.replace("    var p115ReturnToLearning by remember { mutableStateOf(false) }\n","")
s=bounded(s,"                reopenLearning = p115ReturnToLearning,","                onOpenPage = { page ->")
back='''                    onBack = if (currentTarget.assigned) onBack else ({
                        if (currentTarget.key.startsWith("learning_page_")) p115ReturnToLearning=true
                        target = null
                    }),'''
assert s.count(back)==2
s=s.replace(back,"                    onBack = if (currentTarget.assigned) onBack else ({ target = null }),")
s=bounded(s,"                    onOpenIndex = {\n                        if (currentTarget.key.startsWith(\"learning_page_\")", "                    onOpenSavedPage = { page ->")
s=s.replace("                    onOpenSavedPage = { page ->",
            "                    onOpenIndex = { target = null },\n                    onOpenSavedPage = { page ->",1)
s=s.replace('''    onOpenPage: (Int) -> Unit = {},
    onOpenLearningPage: (Int) -> Unit = {},
    reopenLearning: Boolean = false,
    onLearningReturnConsumed: () -> Unit = {},''','''    onOpenPage: (Int) -> Unit = {},''')
s=bounded(s,"    var p114LearningVisible by remember { mutableStateOf(false) }", "    val listenContext = LocalContext.current")
s=bounded(s,"    // P114: real learning screen mounted within the original Quran hub only.", "    val lastPage = prefs.lastPage()")
s=s.replace("            onLearn = { p115ReturnToMushaf = false; p114LearningVisible = true },\n","")
s=s.replace('        if (target.key.startsWith("learning_page_")) P115LearningProgress.saveViewed(p55Ctx,currentPage)\n',"")
assert all(x not in s for x in ["p115ReturnToLearning","P115LearningProgress","p114LearningVisible","learning_page_","onOpenLearningPage","onLearningReturnConsumed"])
q.write_text(s,"utf-8")
edit(pfx+"P108MushafUi.kt",[
 ("    onMeanings: () -> Unit, onQuiz: () -> Unit, onLearn: () -> Unit,", "    onMeanings: () -> Unit, onQuiz: () -> Unit,",1),
 ('''            // P114: learning module directly beside the original group/individual quiz.
            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(9.dp)) {
                P114P108HubTile(Modifier.weight(1f),"اختبر حفظك","فردي وجماعي",
                    Icons.Rounded.FactCheck,onQuiz,Color(0xFFF3E8FA),Color(0xFFC7A5DD))
                P114P108HubTile(Modifier.weight(1f),"تعلّم قراءة القرآن","بالقاعدة النورانية",
                    Icons.Rounded.MenuBook,onLearn,Color(0xFFFFECC1),p108Gold)
            }''',
 '''            P114P108HubTile(Modifier.fillMaxWidth(),"اختبر حفظك","فردي وجماعي",
                Icons.Rounded.FactCheck,onQuiz,Color(0xFFF3E8FA),Color(0xFFC7A5DD))''',1),
 ("The two adjacent tiles in the active P108 Quran hub.","The memorization quiz tile in the active P108 Quran hub.",1)
])
edit(pfx+"P107MushafHub.kt",[
 ("    onQuiz: () -> Unit,\n    onLearn: () -> Unit,","    onQuiz: () -> Unit,",1),
 ('''            // Education and quiz sit side by side; quiz behavior is unchanged.
            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(9.dp)) {
                P114HubCard("📋", "اختبر حفظك", "فردي وجماعي", onQuiz,
                    Modifier.weight(1f),Color(0xFFF2EAF8),Color(0xFFBBA4D1))
                P114HubCard("📖", "تعلّم قراءة القرآن", "بالقاعدة النورانية", onLearn,
                    Modifier.weight(1f),Color(0xFFFFEFCB),Color(0xFFD5A749))
            }''',
 '''            P114HubCard("📋", "اختبر حفظك", "فردي وجماعي", onQuiz,
                Modifier.fillMaxWidth(),Color(0xFFF2EAF8),Color(0xFFBBA4D1))''',1)
])
edit("app/build.gradle.kts",[
 ('versionCode = 153','versionCode = 154',1),
 ('versionName = "0.19.126-p126-human-alphabet-audio-safe"',
  'versionName = "0.19.127-p127-remove-quran-learning-safe"',1)
])
exclusive=[
"P114QuranLearningScreen.kt","P115GuidedMushafScreen.kt","P116LearningMedia.kt",
"P118MakhrajLesson.kt","P119GuidedAyahAudio.kt","P120LearningStages.kt",
"P121QuranLearningCurriculum.kt","P123VerifiedTeacherAudio.kt",
"P125WordAudio.kt","P126HumanAlphabetAudio.kt"]
for name in exclusive:
    (root/pfx/name).unlink()
test_dir=root/"app/src/test/java/com/ab/khatma/ui/screens"
tests=0
for f in test_dir.glob("*Test.kt"):
    if re.match(r"P(114|115|118|119|120|121|122|123|124|125|126)",f.name):
        f.unlink();tests+=1
for file in (main/"res/raw").glob("p126_l*.wav"): file.unlink()
for file in (main/"res/raw").glob("p125_*.mp3"): file.unlink()
for file in ("res/drawable-nodpi/p118_anatomy.jpg","assets/P118_MEDIA_ATTRIBUTION.txt"):
    (main/file).unlink()
assert (root/"app/src/main/java/com/ab/khatma/quran/P117MuallimProgress.kt").exists()
assert (root/pfx/"P62Hifz.kt").exists()
assert len(list((main/"assets/quran_pages_colored").glob("*.webp")))==604
assert len(list((main/"assets/quran_pages").glob("*.webp")))==604
for f in (root/pfx).glob("*.kt"):
    x=f.read_text("utf-8")
    assert "P114QuranLearningScreen" not in x
    assert "P115LearningProgress" not in x
    assert "تعلّم قراءة القرآن" not in x
assert tests==11,tests
print("P127 COMPLETE SAFE REMOVAL; 10 exclusive Kotlin files, 11 tests, 60 audio, 2 assets; no user data migration")
