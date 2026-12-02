package com.ab.khatma.ui.screens

import android.app.Activity
import android.content.Context
import android.content.Intent
import android.speech.RecognizerIntent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import com.ab.khatma.quran.QuranRepository
import com.ab.khatma.quran.QuranAyah
import com.ab.khatma.secure.SecureSessionStore
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext

internal fun p140Number(raw:String)=raw.mapNotNull{it.digitToIntOrNull()}.joinToString("").take(3)
internal fun p140ValidRange(a:Int,b:Int,count:Int)=a in 1..count && b in a..count
internal fun p140SearchNorm(t:String)=P61Words.norm(t).filter{it.isLetterOrDigit()||it.isWhitespace()}.replace(Regex("\\s+")," ").trim()

internal object P140HifzProgress {
    private fun prefs(c:Context)=c.getSharedPreferences("p140_hifz_progress",Context.MODE_PRIVATE)
    private fun key(c:Context):String {
        val id=runCatching{SecureSessionStore(c).load()?.userId}.getOrNull()
        return if(id!=null && id>0)"user_$id" else "local_guest"
    }
    fun read(c:Context):Pair<Int,Int>? {
        val p=prefs(c); val k=key(c); val s=p.getInt(k+"_s",0); val a=p.getInt(k+"_a",0)
        return if(s in 1..114 && a in 1..286)s to a else null
    }
    fun save(c:Context,s:Int,a:Int){
        if(s !in 1..114 || a !in 1..286)return
        val k=key(c);prefs(c).edit().putInt(k+"_s",s).putInt(k+"_a",a).apply()
    }
    fun hard(c:Context)=prefs(c).getStringSet(key(c)+"_hard",emptySet()).orEmpty().toSet()
    fun toggle(c:Context,s:Int,a:Int):Set<String>{
        val k=s.toString()+":"+a
        val old=hard(c); val next=if(k in old)old-k else old+k
        prefs(c).edit().putStringSet(key(c)+"_hard",next).apply()
        return next
    }
}

@Composable
internal fun P140RangeNumber(label:String,value:Int,max:Int,modifier:Modifier=Modifier,onChange:(Int)->Unit){
    var draft by remember(value){mutableStateOf(value.toString())}
    val valid=draft.toIntOrNull()?.let{it in 1..max}==true
    OutlinedTextField(value=draft,onValueChange={raw->
        draft=p140Number(raw)
        draft.toIntOrNull()?.takeIf{it in 1..max}?.let(onChange)
    },modifier=modifier,label={Text(label,fontSize=11.sp)},singleLine=true,isError=draft.isNotBlank()&&!valid,
        keyboardOptions=KeyboardOptions(keyboardType=KeyboardType.Number),shape=RoundedCornerShape(10.dp))
}

@Composable
internal fun P140HifzPickDialog(repo:QuranRepository,surah:Int,from:Int,to:Int,initialTab:Int=0,
    hard:Set<String>,onClose:()->Unit,onPick:(Int,Int,Int)->Unit){
    val c=LocalContext.current
    var tab by remember{mutableIntStateOf(initialTab)}
    var s by remember{mutableIntStateOf(surah)}
    var a by remember{mutableIntStateOf(from)}
    var b by remember{mutableIntStateOf(to)}
    var end by remember{mutableStateOf(false)}
    var query by remember{mutableStateOf("")}
    var page by remember{mutableIntStateOf(repo.ayah(surah,from)?.page?:1)}
    var zoom by remember{mutableFloatStateOf(1f)}
    var note by remember{mutableStateOf("")}
    val surahs=remember{repo.surahs()}
    val count=surahs.firstOrNull{it.index==s}?.ayahs?:1
    fun pickVerse(ss:Int,aa:Int){
        if(end && ss!=s){note="اختر نهاية من نفس السورة.";return}
        if(!end){s=ss;a=aa;b=if(ss==surah)maxOf(aa,b).coerceAtMost(surahs.first{it.index==ss}.ayahs) else aa;end=true}
        else {if(aa<a){note="النهاية قبل البداية؛ حدد آية البداية أولًا.";return};b=aa}
        note=""
    }
    val speech=rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()){result->
        if(result.resultCode==Activity.RESULT_OK){
            val heard=result.data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)?.firstOrNull().orEmpty()
            if(heard.isNotBlank()){query=heard.take(120);tab=1}else note="لم يتم التعرف على الكلمات."
        }
    }
    var matches by remember{mutableStateOf<List<QuranAyah>>(emptyList())}
    var searching by remember{mutableStateOf(false)}
    LaunchedEffect(query,tab,hard){
        matches=emptyList()
        if(tab==3){
            matches=withContext(Dispatchers.Default){hard.mapNotNull{k->
                val p=k.split(":");val ss=p.getOrNull(0)?.toIntOrNull();val aa=p.getOrNull(1)?.toIntOrNull()
                if(ss==null||aa==null)null else repo.ayah(ss,aa)
            }.sortedWith(compareBy({it.surah},{it.ayah}))}
        }else if(tab==1 && p140SearchNorm(query).length>=3){
            searching=true
            try{
                delay(180)
                val q=p140SearchNorm(query)
                matches=withContext(Dispatchers.Default){
                    val order=listOf(s)+(1..114).filter{it!=s}
                    order.asSequence().flatMap{repo.loadSurah(it).asSequence()}
                        .filter{p140SearchNorm(P61Words.body(it)).contains(q)}.take(100).toList()
                }
            }finally{searching=false}
        }
    }
    Dialog(onDismissRequest=onClose,properties=DialogProperties(usePlatformDefaultWidth=false)){
        Surface(Modifier.fillMaxSize(),color=P61Paper){
            Column(Modifier.fillMaxSize().safeDrawingPadding().padding(8.dp),verticalArrangement=Arrangement.spacedBy(5.dp)){
                Row(verticalAlignment=Alignment.CenterVertically){
                    Text("اختيار نطاق الحفظ",Modifier.weight(1f),fontWeight=FontWeight.Bold,color=P61Green,fontSize=18.sp)
                    TextButton(onClick=onClose){Text("إغلاق")}
                }
                P62ChipRow(listOf("السورة","نص الآية","المصحف","الصعبة").mapIndexed{i,v->v to (tab==i)}){tab=it;query="";note=""}
                Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(5.dp)){
                    P62Chip("اختيار البداية",!end,Modifier.weight(1f)){end=false}
                    P62Chip("اختيار النهاية",end,Modifier.weight(1f)){end=true}
                }
                Text(repo.surahName(s)+" • "+a+" إلى "+b,color=P61Green,fontSize=13.sp)
                if(note.isNotBlank())Text(note,color=Color(0xFF9B3628),fontSize=12.sp)
                when(tab){
                    0->{
                        OutlinedTextField(query,{query=it.take(45)},singleLine=true,placeholder={Text("اسم السورة أو رقمها")},modifier=Modifier.fillMaxWidth())
                        val q=p55Normalize(query)
                        LazyColumn(Modifier.weight(1f)){
                            items(surahs.filter{q.isBlank()||p55Normalize(it.name).contains(q)||it.index.toString()==p140Number(q)},key={it.index}){row->
                                TextButton(onClick={s=row.index;a=1;b=row.ayahs.coerceAtMost(7);end=false;page=repo.ayah(s,1)?.page?:1;tab=1;query=""},modifier=Modifier.fillMaxWidth()){
                                    Text(row.index.toString()+" • "+row.name,Modifier.weight(1f),fontSize=16.sp,color=P61Green)
                                    Text(row.ayahs.toString()+" آية",fontSize=12.sp)
                                }
                            }
                        }
                    }
                    1,3->{
                        if(tab==1){
                            Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(4.dp)){
                                OutlinedTextField(query,{query=it.take(120)},singleLine=true,placeholder={Text("اكتب كلمات من الآية")},modifier=Modifier.weight(1f))
                                TextButton(onClick={
                                    runCatching{speech.launch(Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply{
                                        putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                                        putExtra(RecognizerIntent.EXTRA_LANGUAGE,"ar-SA")
                                        putExtra(RecognizerIntent.EXTRA_MAX_RESULTS,1)
                                    })}.onFailure{note="البحث الصوتي غير متاح على هذا الجهاز."}
                                }){Text("🎙 صوت")}
                            }
                            Text("البحث الصوتي يستخدم خدمة التعرف على الكلام بالجهاز وقد يحتاج للإنترنت.",fontSize=10.sp)
                        }
                        if(searching && tab==1)LinearProgressIndicator(Modifier.fillMaxWidth())
                        val shown=if(tab==1 && query.isBlank())repo.loadSurah(s)else matches
                        LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(4.dp)){
                            items(shown,key={it.surah.toString()+":"+it.ayah}){v->
                                Surface(onClick={pickVerse(v.surah,v.ayah)},shape=RoundedCornerShape(10.dp),color=Color.White,border=BorderStroke(1.dp,Color(0xFFE6DCC2))){
                                    Column(Modifier.fillMaxWidth().padding(8.dp)){
                                        Text(repo.surahName(v.surah)+" • "+v.ayah,color=P61Green,fontSize=12.sp,fontWeight=FontWeight.Bold)
                                        Text(P61Words.body(v),fontFamily=P61Amiri,fontSize=20.sp,lineHeight=32.sp,color=P61Ink)
                                    }
                                }
                            }
                            if(shown.isEmpty()&&!searching)item{Text(if(tab==3)"لا توجد آيات معلّمة للمراجعة." else "لا توجد نتائج مطابقة.",fontSize=13.sp)}
                        }
                    }
                    2->{
                        Row(verticalAlignment=Alignment.CenterVertically){
                            TextButton(enabled=page>1,onClick={page--;zoom=1f}){Text("السابق")}
                            Text("صفحة "+page,Modifier.weight(1f),color=P61Green)
                            TextButton(enabled=page<604,onClick={page++;zoom=1f}){Text("التالي")}
                        }
                        Box(Modifier.weight(1f).fillMaxWidth()){
                            P41OfflineMushafPage(pageNumber=page,colored=true,zoom=zoom,onZoomChange={zoom=it},onToggleControls={},
                                onPlayVerse={ss,aa->pickVerse(ss,aa)},initialSelectedVerse=s to (if(end)b else a))
                        }
                    }
                }
                Button(enabled=p140ValidRange(a,b,count),onClick={onPick(s,a,b);onClose()},modifier=Modifier.fillMaxWidth(),colors=ButtonDefaults.buttonColors(containerColor=P61Green)){
                    Text("اعتماد النطاق • "+(b-a+1)+" آية",fontWeight=FontWeight.Bold)
                }
            }
        }
    }
}
