"""P150: only the Mushaf hub and its Tasmee navigation change; all other active code and assets stay byte-identical."""
from pathlib import Path
import hashlib,sys
root=Path(sys.argv[1])
base=root/"app/src/main"
screens=base/"java/com/ab/khatma/ui/screens"
hub=screens/"P108MushafUi.kt"
quran=screens/"QuranScreen.kt"
gradle=root/"app/build.gradle.kts"
changed={hub,quran,gradle}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
protected={p:sha(p) for p in base.rglob("*") if p.is_file() and p not in changed}
def patch(path,edits):
    s=path.read_text()
    for old,new in edits:
        assert s.count(old)==1,(str(path),old,s.count(old))
        s=s.replace(old,new,1)
    path.write_text(s)
patch(gradle,[
    ("versionCode = 176","versionCode = 177"),
    ('versionName = "0.19.149-p149-circle-chat-sync-safe"','versionName = "0.19.150-p150-single-tasmee-entry-safe"'),
])
patch(hub,[
    ('import androidx.compose.ui.platform.LocalContext','import androidx.compose.ui.platform.LocalContext\nimport androidx.compose.ui.platform.LocalDensity'),
    ('''private fun P108Card(item:P108Feature,modifier:Modifier=Modifier,cardHeight:androidx.compose.ui.unit.Dp=78.dp) {
    Surface(onClick=item.action,modifier=modifier.height(cardHeight),
        color=Color(0xFFFFFDF8),shape=RoundedCornerShape(20.dp),
        border=BorderStroke(1.dp,p108Line), shadowElevation=3.dp) {
        Row(Modifier.fillMaxWidth().padding(6.dp),verticalAlignment=Alignment.CenterVertically) {
            Image(painterResource(item.photo),contentDescription=null,
                modifier=Modifier.size((cardHeight-14.dp).coerceIn(58.dp,100.dp)).clip(RoundedCornerShape(12.dp)),contentScale=ContentScale.Fit)
            Spacer(Modifier.width(7.dp))
            Column(Modifier.weight(1f)) {
                Text(item.title,color=p108Ink,fontWeight=FontWeight.ExtraBold,fontSize=14.sp,maxLines=2,lineHeight=17.sp)
                Text(item.detail,color=Color(0xFF70685E),fontSize=10.sp,maxLines=2,lineHeight=13.sp,overflow=TextOverflow.Ellipsis)
            }
        }
    }
}''',
     '''private fun P108Card(item:P108Feature,modifier:Modifier=Modifier,cardHeight:androidx.compose.ui.unit.Dp=86.dp) {
    Surface(onClick=item.action,modifier=modifier.heightIn(min=cardHeight),
        color=Color(0xFFFFFDF8),shape=RoundedCornerShape(17.dp),
        border=BorderStroke(1.dp,p108Line),shadowElevation=2.dp) {
        // Size photos from available card WIDTH, not height; reserve more space for Arabic text.
        BoxWithConstraints(Modifier.fillMaxWidth()) {
            val photoSize=(maxWidth*.32f).coerceIn(36.dp,64.dp)
            Row(Modifier.fillMaxWidth().heightIn(min=cardHeight).padding(7.dp),
                verticalAlignment=Alignment.CenterVertically) {
                Image(painterResource(item.photo),contentDescription=null,
                    modifier=Modifier.size(photoSize).clip(RoundedCornerShape(10.dp)),
                    contentScale=ContentScale.Crop)
                Spacer(Modifier.width(6.dp))
                Column(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(3.dp)) {
                    Text(item.title,color=p108Ink,fontWeight=FontWeight.ExtraBold,fontSize=14.sp,lineHeight=19.sp)
                    Text(item.detail,color=Color(0xFF70685E),fontSize=11.sp,lineHeight=15.sp)
                }
            }
        }
    }
}'''),
    ('onMeanings: () -> Unit, onQuiz: () -> Unit, onCircles: () -> Unit,','onMeanings: () -> Unit, onQuiz: () -> Unit,'),
    ('            val cardHeight=((maxHeight-59.dp-gap*4)/4).coerceAtLeast(78.dp)',
     '''            val fontScale=LocalDensity.current.fontScale
            // One column for narrow screens / accessibility font sizes; allow scrolling rather than cropping.
            val columns=if(maxWidth<308.dp || fontScale>1.2f) 1 else 2
            val cardHeight=((maxHeight-59.dp-gap*4)/4).coerceIn(86.dp,104.dp)'''),
    ('P108Feature("التسميع","ذاتي · أون لاين",R.drawable.p128_recite,onTasmee)',
     'P108Feature("التسميع","ذاتي وأون لاين",R.drawable.p128_recite,onTasmee)'),
    ('cards.chunked(2).forEach { pair ->','cards.chunked(columns).forEach { pair ->'),
    ('''                P114P108HubTile(Modifier.fillMaxWidth().height(cardHeight),"اختبر حفظك","فردي وجماعي",
                    R.drawable.p128_quiz,onQuiz,Color(0xFFF3E8FA),Color(0xFFC7A5DD))
                P114P108HubTile(Modifier.fillMaxWidth().height(cardHeight),"حلقات التحفيظ","المعلمة والطلاب والواجبات",
                    R.drawable.p128_learn,onCircles,Color(0xFFE5F4E9),Color(0xFF88B69A))''',
     '''                P114P108HubTile(Modifier.fillMaxWidth().heightIn(min=cardHeight),"اختبر حفظك","فردي وجماعي",
                    R.drawable.p128_quiz,onQuiz,Color(0xFFF3E8FA),Color(0xFFC7A5DD))
                // P150: all circle management is inside Tasmee > Online, not a second home tile.'''),
    ('Row(Modifier.fillMaxSize().padding(8.dp),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.Center)',
     'Row(Modifier.fillMaxWidth().padding(8.dp),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.Center)'),
    ('Column(horizontalAlignment=Alignment.CenterHorizontally) {\n                Text(title,color=p108Ink,fontWeight=FontWeight.ExtraBold,fontSize=17.sp,maxLines=2)\n                Text(subtitle,color=Color(0xFF645C52),fontSize=12.sp,maxLines=2)',
     'Column(Modifier.weight(1f),horizontalAlignment=Alignment.CenterHorizontally) {\n                Text(title,color=p108Ink,fontWeight=FontWeight.ExtraBold,fontSize=17.sp,textAlign=TextAlign.Center)\n                Text(subtitle,color=Color(0xFF645C52),fontSize=12.sp,textAlign=TextAlign.Center)'),
])
patch(quran,[
    ('    var p145Circles by remember { mutableStateOf(false) }\n',''),
    ('    // P147: both the Tasmee tile and the existing circle shortcut use one destination.\n    if (p61Tasmee || p145Circles)',
     '    // P150: the only Mushaf entry for self and online Tasmee, including circles.\n    if (p61Tasmee)'),
    ('                initialSurah = if(p145Circles) 1 else p61TasmeeArgs?.first ?: 1,','                initialSurah = p61TasmeeArgs?.first ?: 1,'),
    ('                initialFrom = if(p145Circles) 1 else p61TasmeeArgs?.second ?: 1,','                initialFrom = p61TasmeeArgs?.second ?: 1,'),
    ('                initialTo = if(p145Circles) null else p61TasmeeArgs?.third,','                initialTo = p61TasmeeArgs?.third,'),
    ('                initialOnline = p145Circles,','                initialOnline = false,'),
    ('                onClose = { p61Tasmee = false; p145Circles = false },','                onClose = { p61Tasmee = false },'),
    ('                onHome = { p61Tasmee = false; p145Circles = false; onHome() },','                onHome = { p61Tasmee = false; onHome() },'),
    ('            onCircles = { p145Circles = true },\n',''),
])
# Active routes and existing feature implementations remain intact.
h=hub.read_text();q=quran.read_text();t=(screens/"P147TasmeeScreen.kt").read_text()
assert '"حلقات التحفيظ"' not in h and 'onCircles' not in h and 'p145Circles' not in q
assert h.count('P108Feature("التسميع"')==1 and h.count('P108Feature(')==7
assert 'onTasmee = { p61TasmeeArgs = null; p61Tasmee = true }' in q
assert 'P147TasmeeScreen(' in q and 'P145CircleScreen(repo' in t and 'P61TasmeeScreen(repo' in t
assert 'onTasmee = { s, f, t -> p61TasmeeArgs = Triple(s, f, t);' in q
assert all(sha(p)==digest for p,digest in protected.items())
assert len(list((base/"assets/quran_pages").glob("*.webp")))==604
assert len(list((base/"assets/quran_pages_colored").glob("*.webp")))==604
print(f"P150 verified: single Tasmee entry, responsive Arabic cards, {len(protected)} protected files byte-identical; 604+604 Mushaf pages retained")
