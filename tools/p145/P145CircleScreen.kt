package com.ab.khatma.ui.screens

import android.content.Context
import android.content.Intent
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.ab.khatma.quran.QuranRepository
import com.ab.khatma.quran.QuranAyah
import com.ab.khatma.secure.SecureSessionStore
import com.ab.khatma.secure.SecureV2Api
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.time.LocalDate
import java.time.ZoneId

internal data class P145Scope(val kind:String,val value:Int,val first:Int=1,val last:Int=1){
    fun label(repo:QuranRepository):String=when(kind){
        "hizb"->"الحزب "+value
        "page"->"صفحة "+value
        else->repo.surahName(value)+" • الآيات "+first+"–"+last
    }
    fun verses(c:Context,repo:QuranRepository):List<QuranAyah> = when(kind){
        "hizb"->if(value in 1..60) P64Hizb.verses(c,repo,value,0) else emptyList()
        "page"->if(value in 1..604)repo.loadPage(value) else emptyList()
        "ayahs"->if(value in 1..114 && first in 1..last && last<=286)repo.loadSurah(value).filter{it.ayah in first..last} else emptyList()
        else->emptyList()
    }.distinctBy{it.surah to it.ayah}.sortedWith(compareBy({it.surah},{it.ayah}))
    fun valid(c:Context,repo:QuranRepository):Boolean{
        val items=verses(c,repo)
        return items.isNotEmpty() && (kind!="ayahs" || items.size==last-first+1)
    }
    companion object {
        fun from(j:JSONObject)=P145Scope(j.getString("scope"),j.getInt("value"),j.getInt("first"),j.getInt("last"))
    }
}

private fun JSONObject.objects(key:String):List<JSONObject>{
    val a=optJSONArray(key)?:return emptyList()
    return (0 until a.length()).mapNotNull{a.optJSONObject(it)}
}
private fun p145Kind(k:String)=when(k){"review"->"مراجعة";"tasmee"->"تسميع";else->"حفظ جديد"}
private fun p145State(k:String)=when(k){"pending"->"بانتظار الموافقة";"assigned"->"واجب جديد";"submitted"->"بانتظار التقييم";"evaluated"->"تم التقييم";"repeat"->"مطلوب إعادة الحفظ";else->"عضو مقبول"}
private fun p145Share(c:Context,title:String,code:String):Boolean{
    if(!code.matches(Regex("[0-9]{6}")))return false
    // Never claim an unverified website is an official download. Release gate must supply the public URL.
    val link=com.ab.khatma.BuildConfig.HIFZ_INVITE_DOWNLOAD_URL
    val msg="دعوة لحلقة تحفيظ القرآن — AB ختمة\n"+title+"\nكود الانضمام: "+code+
        (if(link.startsWith("https://"))"\nتحميل التطبيق: "+link else "")+
        "\nافتح التطبيق ← القرآن ← حلقات التحفيظ ← انضمام، ثم اكتب الكود."
    fun send()=Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT,msg)
    for(pkg in listOf("com.whatsapp","com.whatsapp.w4b")){
        try{c.startActivity(send().setPackage(pkg));return true}catch(_:android.content.ActivityNotFoundException){}catch(_:SecurityException){}
    }
    return runCatching{c.startActivity(Intent.createChooser(send(),"مشاركة الدعوة"));true}.getOrDefault(false)
}

@Composable
internal fun P145CircleScreen(repo:QuranRepository,onBack:()->Unit,onHome:()->Unit){
    val c=LocalContext.current
    val session=remember{SecureSessionStore(c).load()}
    val coroutine=rememberCoroutineScope()
    var circles by remember{mutableStateOf(emptyList<JSONObject>())}
    var detail by remember{mutableStateOf<JSONObject?>(null)}
    var title by remember{mutableStateOf("")}
    var code by remember{mutableStateOf("")}
    var busy by remember{mutableStateOf(false)}
    var message by remember{mutableStateOf("")}
    var mode by remember{mutableStateOf("")}
    var kind by remember{mutableStateOf("hifz")}
    var selectedScope by remember{mutableStateOf("ayahs")}
    var number by remember{mutableIntStateOf(1)}
    var first by remember{mutableIntStateOf(1)}
    var last by remember{mutableIntStateOf(1)}
    var target by remember{mutableStateOf<String?>(null)}
    var deadline by remember{mutableStateOf("")}
    var practice by remember{mutableStateOf<P145Scope?>(null)}
    var practiceMode by remember{mutableStateOf("")}
    var evaluating by remember{mutableStateOf<JSONObject?>(null)}
    var score by remember{mutableStateOf("")}
    var note by remember{mutableStateOf("")}
    var repeat by remember{mutableStateOf(false)}
    suspend fun api(path:String="",method:String="GET",body:JSONObject?=null):JSONObject{
        val active=session?:error("سجل الدخول أولًا")
        return withContext(Dispatchers.IO){SecureV2Api.hifzCircleRequest(active.token,path,method,body)}
    }
    suspend fun list(){circles=api().objects("circles")}
    suspend fun refresh(id:String){detail=api("/"+id)}
    fun act(work:suspend()->Unit){
        if(busy)return
        busy=true;message=""
        coroutine.launch{
            try{work()}catch(e:CancellationException){throw e}
            catch(e:Exception){message=e.message?.take(140)?:"تعذر الاتصال. حاول مرة أخرى."}
            finally{busy=false}
        }
    }
    LaunchedEffect(session?.userId){if(session!=null)act{list()}}
    val p=practice
    if(p!=null){
        if(practiceMode=="hifz"){
            P62HifzScreen(repo,onClose={practice=null},onTasmee={_,_,_->practiceMode="tasmee"},assignmentScope=p)
        }else{
            val exact=remember(p){p.verses(c,repo)}
            if(exact.isEmpty()){Column(Modifier.padding(20.dp)){Text("تعذر تحديد آيات الواجب.");Button(onClick={practice=null}){Text("رجوع")}}}
            else P61TasmeeScreen(repo,exactVerses=exact,onClose={practice=null},allowRecording=false)
        }
        return
    }
    BackHandler{if(!busy){if(mode.isNotEmpty())mode="" else if(detail!=null){detail=null;act{list()}}else onBack()}}
    val d=detail
    val teacher=d?.optBoolean("teacher")==true
    val cid=d?.optString("id").orEmpty()
    Column(Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.safeDrawing)){
        Row(Modifier.fillMaxWidth().padding(8.dp),horizontalArrangement=Arrangement.SpaceBetween){
            TextButton(onClick={if(mode.isNotEmpty())mode="" else if(d!=null){detail=null;act{list()}}else onBack()},enabled=!busy){Text("رجوع")}
            Text("حلقات التحفيظ",fontSize=21.sp,fontWeight=FontWeight.Bold,modifier=Modifier.padding(top=10.dp))
            TextButton(onClick=onHome,enabled=!busy){Text("الرئيسية")}
        }
        Column(Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState()).padding(12.dp),
            verticalArrangement=Arrangement.spacedBy(10.dp)){
            if(busy)LinearProgressIndicator(Modifier.fillMaxWidth())
            if(message.isNotBlank())Text(message,color=MaterialTheme.colorScheme.error)
            if(session==null){Text("سجل الدخول بحسابك أولًا من الرئيسية، ثم ارجع إلى حلقات التحفيظ.")}
            else if(d==null){
                Text("حلقاتي",fontSize=22.sp,fontWeight=FontWeight.Bold)
                OutlinedTextField(title,{title=it.take(100)},label={Text("اسم الحلقة")},singleLine=true,modifier=Modifier.fillMaxWidth())
                Button(onClick={act{val r=api("", "POST",JSONObject().put("title",title.trim()));title="";refresh(r.getString("id"))}},enabled=!busy&&title.isNotBlank(),modifier=Modifier.fillMaxWidth()){Text("إنشاء حلقة")}
                HorizontalDivider()
                OutlinedTextField(code,{code=it.mapNotNull{ch->ch.digitToIntOrNull()}.joinToString("").take(6)},label={Text("كود الانضمام")},singleLine=true,modifier=Modifier.fillMaxWidth())
                Button(onClick={act{val r=api("/join","POST",JSONObject().put("code",code));code="";list();if(r.optString("state")=="active")refresh(r.getString("id")) else message="تم إرسال طلب الانضمام. انتظر موافقة المعلمة."}},enabled=!busy&&code.length==6,modifier=Modifier.fillMaxWidth()){Text("انضمام")}
                OutlinedButton(onClick={act{list()}},enabled=!busy){Text("تحديث الحلقات")}
                circles.forEach{r->
                    Card(Modifier.fillMaxWidth()){
                        Column(Modifier.padding(12.dp)){
                            Text(r.optString("title"),fontWeight=FontWeight.Bold,fontSize=19.sp)
                            Text(if(r.optBoolean("teacher"))"إدارة الحلقة" else p145State(r.optString("state")))
                            if(r.optString("state")=="active")TextButton(onClick={act{refresh(r.getString("id"))}},enabled=!busy){Text("فتح الحلقة")}
                        }
                    }
                }
            }else{
                Text(d.optString("title"),fontSize=23.sp,fontWeight=FontWeight.Bold)
                OutlinedButton(onClick={act{refresh(cid)}},enabled=!busy){Text("تحديث")}
                if(teacher){
                    Text("كود الدعوة: "+d.optString("code"),fontSize=19.sp,fontWeight=FontWeight.Bold)
                    Button(onClick={if(!p145Share(c,d.optString("title"),d.optString("code")))message="تعذرت مشاركة الدعوة."},enabled=!busy,modifier=Modifier.fillMaxWidth()){Text("مشاركة عبر واتساب")}
                    if(com.ab.khatma.BuildConfig.HIFZ_INVITE_DOWNLOAD_URL.isBlank())Text("رابط التحميل العام لم يُضبط بعد؛ المشاركة بالكود فقط.",fontSize=12.sp)
                    Text("الطلاب وطلبات الانضمام",fontWeight=FontWeight.Bold)
                    val members=d.objects("members")
                    members.forEach{m->
                        Card(Modifier.fillMaxWidth()){
                            Column(Modifier.padding(10.dp)){
                                Text(m.optString("name"),fontWeight=FontWeight.Bold)
                                if(m.optString("state")=="pending"){
                                    Row{
                                        TextButton(onClick={act{api("/"+cid+"/members/"+m.getString("id")+"/decision","POST",JSONObject().put("approve",true));refresh(cid)}},enabled=!busy){Text("قبول")}
                                        TextButton(onClick={act{api("/"+cid+"/members/"+m.getString("id")+"/decision","POST",JSONObject().put("approve",false));refresh(cid)}},enabled=!busy){Text("رفض")}
                                    }
                                }else{
                                    TextButton(onClick={target=m.getString("id");mode="assign"},enabled=!busy){Text("إرسال واجب لهذا الطالب")}
                                }
                            }
                        }
                    }
                    Button(onClick={target=null;mode="assign"},enabled=!busy,modifier=Modifier.fillMaxWidth()){Text("واجب لجميع الطلاب")}
                    if(mode=="assign"){
                        Text(if(target==null)"واجب جماعي" else "واجب فردي",fontSize=20.sp,fontWeight=FontWeight.Bold)
                        Row(horizontalArrangement=Arrangement.spacedBy(4.dp)){
                            listOf("hifz","review","tasmee").forEach{k->FilterChip(selected=kind==k,onClick={kind=k},label={Text(p145Kind(k))})}
                        }
                        Row(horizontalArrangement=Arrangement.spacedBy(4.dp)){
                            listOf("ayahs" to "سورة","hizb" to "حزب","page" to "صفحة").forEach{(k,label)->
                                FilterChip(selected=selectedScope==k,onClick={selectedScope=k;number=1;first=1;last=1},label={Text(label)})
                            }
                        }
                        if(selectedScope=="ayahs"){
                            P62SurahPicker(repo,number){number=it;first=1;last=1}
                            val max=repo.surahs().firstOrNull{it.index==number}?.ayahs?:1
                            Row(horizontalArrangement=Arrangement.spacedBy(6.dp)){
                                P140RangeNumber("من آية",first,max,Modifier.weight(1f)){first=it;last=maxOf(it,last)}
                                P140RangeNumber("إلى آية",last,max,Modifier.weight(1f)){last=it;first=minOf(it,first)}
                            }
                        }else P140RangeNumber(if(selectedScope=="page")"رقم الصفحة" else "رقم الحزب",number,if(selectedScope=="page")604 else 60,Modifier.fillMaxWidth()){number=it}
                        OutlinedTextField(deadline,{deadline=it.take(10)},label={Text("موعد التسليم (اختياري) YYYY-MM-DD")},singleLine=true,modifier=Modifier.fillMaxWidth())
                        Button(onClick={
                            val range=P145Scope(selectedScope,number,first,last)
                            if(!range.valid(c,repo)){message="النطاق غير صحيح";return@Button}
                            val due=runCatching{if(deadline.isBlank())null else LocalDate.parse(deadline).plusDays(1).atStartOfDay(ZoneId.of("Africa/Cairo")).minusSeconds(1).toInstant().toString()}
                            if(due.isFailure){message="اكتب تاريخًا صحيحًا";return@Button}
                            val body=JSONObject().put("kind",kind).put("scope",selectedScope).put("value",number).put("first",first).put("last",last)
                            target?.let{body.put("seat_id",it)};due.getOrNull()?.let{body.put("due",it)}
                            act{api("/"+cid+"/assignments","POST",body);mode="";deadline="";refresh(cid)}
                        },enabled=!busy,modifier=Modifier.fillMaxWidth()){Text("إرسال الواجب")}
                        TextButton(onClick={mode=""},enabled=!busy){Text("إلغاء")}
                    }
                }
                Text("الواجبات",fontSize=20.sp,fontWeight=FontWeight.Bold)
                val members=d.objects("members").associateBy{it.optString("id")}
                d.objects("work").forEach{item->
                    val w=item.optJSONObject("work")
                    val range=runCatching{P145Scope.from(item)}.getOrNull()
                    if(w!=null&&range!=null){
                        Card(Modifier.fillMaxWidth()){
                            Column(Modifier.padding(12.dp),verticalArrangement=Arrangement.spacedBy(5.dp)){
                                Text(p145Kind(item.optString("kind"))+" • "+range.label(repo),fontSize=18.sp,fontWeight=FontWeight.Bold)
                                if(teacher)Text(members[w.optString("seat_id")]?.optString("name")?:"طالب سابق")
                                Text(p145State(w.optString("state")))
                                if(!item.isNull("due"))Text("التسليم: "+item.optString("due").take(10))
                                if(!w.isNull("score"))Text("التقييم: "+w.optInt("score")+"/100")
                                if(!w.isNull("note"))Text(w.optString("note"))
                                if(teacher && w.optString("state") in listOf("submitted","evaluated","repeat")){
                                    OutlinedButton(onClick={evaluating=w;score=if(w.isNull("score"))"" else w.optInt("score").toString();note=if(w.isNull("note"))"" else w.optString("note");repeat=false},enabled=!busy){Text("تقييم الواجب")}
                                }else if(!teacher){
                                    Button(onClick={practice=range;practiceMode="hifz"},enabled=!busy,modifier=Modifier.fillMaxWidth()){Text("ابدأ الحفظ والمراجعة")}
                                    OutlinedButton(onClick={practice=range;practiceMode="tasmee"},enabled=!busy,modifier=Modifier.fillMaxWidth()){Text("تدرّب على التسميع")}
                                    if(w.optString("state") in listOf("assigned","repeat"))Button(onClick={act{api("/"+cid+"/work/"+w.getString("id")+"/submit","POST");refresh(cid)}},enabled=!busy,modifier=Modifier.fillMaxWidth()){Text("أتممت الواجب – أرسل للمعلمة")}
                                }
                            }
                        }
                    }
                }
                Text("التسميع الصوتي المباشر غير مفعّل في هذه المرحلة.",fontSize=13.sp)
            }
        }
    }
    evaluating?.let{w->
        AlertDialog(onDismissRequest={if(!busy)evaluating=null},title={Text("تقييم الحفظ")},
            text={Column(verticalArrangement=Arrangement.spacedBy(8.dp)){
                OutlinedTextField(score,{score=it.filter(Char::isDigit).take(3)},label={Text("الدرجة من 100")},singleLine=true)
                OutlinedTextField(note,{note=it.take(500)},label={Text("ملاحظات المعلمة")})
                Row{Checkbox(repeat,{repeat=it});Text("إعادة الحفظ",modifier=Modifier.padding(top=12.dp))}
            }},
            confirmButton={TextButton(onClick={act{api("/"+cid+"/work/"+w.getString("id")+"/evaluate","POST",JSONObject().put("score",score.toInt()).put("note",note).put("repeat",repeat));evaluating=null;refresh(cid)}},enabled=!busy&&score.toIntOrNull()?.let{it in 0..100}==true){Text("حفظ")}},
            dismissButton={TextButton(onClick={evaluating=null},enabled=!busy){Text("إلغاء")}})
    }
}
