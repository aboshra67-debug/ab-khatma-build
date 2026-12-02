package com.ab.khatma.ui.screens

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.ab.khatma.quran.QuranAyah
import com.ab.khatma.quran.QuranRepository
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import org.json.JSONArray
import org.json.JSONObject
import java.time.LocalDateTime
import java.time.OffsetDateTime
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import java.util.UUID

internal data class P148Pending(val circle:String,val work:String,val body:JSONObject)

private fun p148Ids(values:Collection<Int>)=JSONArray(values.distinct().sorted())
internal fun p148HifzReport(verses:List<QuranAyah>,confirmed:Set<Int>,review:Set<Int>):JSONObject{
    fun keys(indices:Set<Int>)=indices.mapNotNull{verses.getOrNull(it-1)}.map{it.surah*1000+it.ayah}
    return JSONObject().put("event_id",UUID.randomUUID().toString()).put("kind","hifz")
        .put("confirmed",p148Ids(keys(confirmed))).put("review",p148Ids(keys(review)))
}
internal fun p148TasmeeReport(verses:List<QuranAyah>,r:P61Compare,extraOk:Int):JSONObject{
    var pos=0
    val review=mutableSetOf<Int>()
    for(v in verses){
        val n=P61Words.words(P61Words.body(v)).size
        if((pos until pos+n).any{r.state.getOrNull(it) in listOf(P61WordState.WRONG,P61WordState.MISSING)})review.add(v.surah*1000+v.ayah)
        pos+=n
    }
    return JSONObject().put("event_id",UUID.randomUUID().toString()).put("kind","tasmee")
        .put("covered",p148Ids(verses.map{it.surah*1000+it.ayah})).put("review",p148Ids(review))
        .put("words",r.words.size).put("good",r.good).put("overrides",extraOk)
}
private fun JSONObject.p148Items(k:String):List<JSONObject>{
    val a=optJSONArray(k)?:return emptyList()
    return (0 until a.length()).mapNotNull{a.optJSONObject(it)}
}
private fun p148Review(repo:QuranRepository,a:JSONArray?):String{
    if(a==null||a.length()==0)return "لا توجد آيات محددة للمراجعة"
    return (0 until minOf(a.length(),20)).mapNotNull{i->
        val n=a.optInt(i);if(n<1001)null else repo.surahName(n/1000)+" "+n%1000
    }.joinToString("، ")+(if(a.length()>20)" …" else "")
}
private fun p148Time(s:String):String=runCatching{
    OffsetDateTime.parse(s).atZoneSameInstant(ZoneId.of("Africa/Cairo"))
        .format(DateTimeFormatter.ofPattern("yyyy/MM/dd  HH:mm"))
}.getOrDefault(s.take(16))
private fun p148Presence(s:String)=when(s){"present"->"حاضر";"absent"->"غائب";"excused"->"بعذر";else->"لم يُسجل"}
@Composable
private fun P148Card(content:@Composable ColumnScope.()->Unit){
    Surface(shape=RoundedCornerShape(14.dp),color=Color.White,border=BorderStroke(1.dp,Color(0xFFD6E0D4))){
        Column(Modifier.fillMaxWidth().padding(12.dp),verticalArrangement=Arrangement.spacedBy(6.dp),content=content)
    }
}

@Composable
internal fun P148DashboardScreen(
    repo:QuranRepository,circle:JSONObject,
    request:suspend(String,String,JSONObject?)->JSONObject,
    onBack:()->Unit,onHome:()->Unit
){
    val teacher=circle.optBoolean("teacher")
    val cid=circle.getString("id")
    val members=circle.p148Items("members").filter{it.optString("state")=="active"}
    val scope=rememberCoroutineScope()
    var data by remember{mutableStateOf<JSONObject?>(null)}
    var busy by remember{mutableStateOf(false)}
    var error by remember{mutableStateOf("")}
    var tab by remember{mutableIntStateOf(0)}
    var seat by remember{mutableStateOf("")}
    var selectSeat by remember{mutableStateOf(false)}
    var meetingTitle by remember{mutableStateOf("")}
    var date by remember{mutableStateOf("")}
    var time by remember{mutableStateOf("")}
    var minutes by remember{mutableStateOf("30")}
    var notice by remember{mutableStateOf("")}
    var attendanceId by remember{mutableStateOf("")}
    suspend fun load(){data=request("/"+cid+"/dashboard","GET",null)}
    fun act(op:suspend()->Unit){
        if(busy)return
        busy=true;error=""
        scope.launch{
            try{op();load()}
            catch(e:CancellationException){throw e}
            catch(e:Exception){error="تعذر الاتصال أو تنفيذ الطلب. تأكد من الإنترنت والبيانات وحاول مجددًا."}
            finally{busy=false}
        }
    }
    LaunchedEffect(cid){act{}}
    BackHandler{if(!busy)onBack()}
    Column(Modifier.fillMaxSize().background(P61Paper).windowInsetsPadding(WindowInsets.safeDrawing)){
        Column(Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState()).padding(12.dp),
            verticalArrangement=Arrangement.spacedBy(10.dp)){
            Text(if(teacher)"لوحة متابعة المعلم" else "متابعة الحفظ والواجبات",fontSize=23.sp,fontWeight=FontWeight.Bold,color=P61Green)
            Text(circle.optString("title"),color=P61Ink)
            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(5.dp)){
                listOf("التقارير","المواعيد","الإعلانات").forEachIndexed{i,t->
                    P147ScopeChoice(t,tab==i,{tab=i},Modifier.weight(1f))
                }
            }
            OutlinedButton(onClick={act{}},enabled=!busy,modifier=Modifier.fillMaxWidth()){Text("تحديث")}
            if(busy)LinearProgressIndicator(Modifier.fillMaxWidth())
            if(error.isNotEmpty())Text(error,color=MaterialTheme.colorScheme.error)
            val d=data
            if(d!=null){
                when(tab){
                    0->{
                        val all=d.p148Items("reports")
                        if(teacher){
                            val submitted=all.count{it.optString("state") in listOf("submitted","evaluated")}
                            P148Card{
                                Text("الطلاب: "+members.size+" • الواجبات المعروضة: "+all.size,fontWeight=FontWeight.Bold,color=P61Green)
                                Text("واجبات مرسلة أو مُقيّمة: "+submitted)
                                Text("آخر 200 واجب للطلاب المقبولين",fontSize=12.sp,color=P61Ink)
                            }
                            Box{
                                OutlinedButton(onClick={selectSeat=true},modifier=Modifier.fillMaxWidth()){
                                    Text(if(seat.isBlank())"كل الطلاب" else members.firstOrNull{it.optString("id")==seat}?.optString("name")?:"الطالب")
                                }
                                DropdownMenu(expanded=selectSeat,onDismissRequest={selectSeat=false}){
                                    DropdownMenuItem(text={Text("كل الطلاب")},onClick={seat="";selectSeat=false})
                                    members.forEach{m->DropdownMenuItem(text={Text(m.optString("name"))},onClick={seat=m.getString("id");selectSeat=false})}
                                }
                            }
                        }
                        val reports=all.filter{seat.isBlank()||it.optString("seat_id")==seat}
                        if(reports.isEmpty())Text("لا توجد واجبات لعرضها الآن.")
                        reports.forEach{r->
                            val range=r.optJSONObject("scope")?.let{runCatching{P145Scope.from(it).label(repo)}.getOrNull()}.orEmpty()
                            P148Card{
                                if(teacher)Text(r.optString("student"),fontSize=18.sp,fontWeight=FontWeight.Bold,color=P61Green)
                                Text(range,fontWeight=FontWeight.Bold)
                                val h=r.optJSONObject("hifz")
                                val t=r.optJSONObject("tasmee")
                                Text("الحفظ: "+if(h==null)"لم يصل تقرير تدريب" else {
                                    val n=h.optJSONArray("confirmed")?.length()?:0
                                    val total=h.optInt("total").coerceAtLeast(1)
                                    "${n} / ${total} آية أكدها الطالب بنفسه • ${100*n/total}%"
                                })
                                if(h!=null){
                                    Text("جلسات الحفظ المرسلة: "+r.optInt("hifz_sessions"),fontSize=13.sp)
                                    Text("مراجعة الحفظ: "+p148Review(repo,h.optJSONArray("review")),fontSize=13.sp)
                                }
                                if(t!=null){
                                    Text("آخر تقدير آلي للتسميع: "+t.optInt("percent")+"%",fontWeight=FontWeight.Bold,color=P61Green)
                                    Text("المحاولات: "+r.optInt("tasmee_attempts")+" • كلمات مطابقة: "+t.optInt("good")+" / "+t.optInt("words"),fontSize=13.sp)
                                    Text("الآيات المختبرة: "+(t.optJSONArray("covered")?.length()?:0)+" / "+t.optInt("total"),fontSize=13.sp)
                                    Text("مراجعة التسميع: "+p148Review(repo,t.optJSONArray("review")),fontSize=13.sp)
                                    if(t.optInt("overrides")>0)Text("تصحيحات الطالب اليدوية: "+t.optInt("overrides"),fontSize=12.sp)
                                }else Text("التسميع الذاتي: لا توجد نتيجة مرسلة.")
                                Text("تقييم المعلم: "+if(r.isNull("teacher_score"))"لم يتم التقييم" else r.optInt("teacher_score").toString()+"/100")
                                if(!r.isNull("teacher_note"))Text(r.optString("teacher_note"))
                                if(!r.isNull("updated_at"))Text("آخر تقرير: "+p148Time(r.optString("updated_at")),fontSize=12.sp)
                            }
                        }
                        Text("نتائج التدريب تقديرية وليست إثباتًا للحفظ أو التجويد. تقييم المعلم مستقل.",fontSize=12.sp,color=P61Ink)
                    }
                    1->{
                        if(teacher)P148Card{
                            Text("تحديد موعد الحلقة",fontWeight=FontWeight.Bold,color=P61Green)
                            OutlinedTextField(meetingTitle,{meetingTitle=it.take(100)},label={Text("عنوان اللقاء")},modifier=Modifier.fillMaxWidth(),singleLine=true)
                            OutlinedTextField(date,{date=it.take(10)},label={Text("التاريخ YYYY-MM-DD")},modifier=Modifier.fillMaxWidth(),singleLine=true)
                            OutlinedTextField(time,{time=it.take(5)},label={Text("الوقت HH:MM (24 ساعة)")},modifier=Modifier.fillMaxWidth(),singleLine=true)
                            OutlinedTextField(minutes,{minutes=it.filter(Char::isDigit).take(3)},label={Text("المدة بالدقائق")},modifier=Modifier.fillMaxWidth(),singleLine=true)
                            Button(onClick={
                                val start=runCatching{LocalDateTime.parse(date+"T"+time).atZone(ZoneId.of("Africa/Cairo")).toInstant().toString()}.getOrNull()
                                if(start==null){error="أدخل تاريخًا ووقتًا صحيحين.";return@Button}
                                act{request("/"+cid+"/meetings","POST",JSONObject().put("title",meetingTitle.trim()).put("starts",start).put("minutes",minutes.toInt()));meetingTitle="";date="";time=""}
                            },enabled=!busy&&meetingTitle.isNotBlank()&&minutes.toIntOrNull()?.let{it in 5..180}==true,modifier=Modifier.fillMaxWidth()){Text("إضافة الموعد")}
                        }
                        val meetings=d.p148Items("meetings")
                        if(meetings.isEmpty())Text("لا توجد مواعيد مسجلة.")
                        meetings.forEach{m->
                            val mid=m.getString("id")
                            val recorded=m.p148Items("attendance").associate{it.optString("seat_id") to it.optString("state")}
                            P148Card{
                                Text(m.optString("title"),fontWeight=FontWeight.Bold,color=P61Green)
                                Text(p148Time(m.optString("starts"))+" • "+m.optInt("minutes")+" دقيقة")
                                if(teacher){
                                    OutlinedButton(onClick={attendanceId=if(attendanceId==mid)"" else mid},modifier=Modifier.fillMaxWidth()){Text("تسجيل حضور الطلاب يدويًا")}
                                    if(attendanceId==mid)members.forEach{student->
                                        val sid=student.getString("id")
                                        Text(student.optString("name")+" — "+p148Presence(recorded[sid].orEmpty()))
                                        Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(4.dp)){
                                            listOf("present","absent","excused").forEach{state->
                                                TextButton(onClick={act{request("/"+cid+"/meetings/"+mid+"/attendance","POST",JSONObject().put("seat_id",sid).put("state",state))}},enabled=!busy,modifier=Modifier.weight(1f)){Text(p148Presence(state))}
                                            }
                                        }
                                    }
                                }else Text("الحضور: "+p148Presence(recorded.values.firstOrNull().orEmpty()))
                            }
                        }
                    }
                    else->{
                        if(teacher)P148Card{
                            Text("إعلان للطلاب",fontWeight=FontWeight.Bold,color=P61Green)
                            OutlinedTextField(notice,{notice=it.take(500)},label={Text("اكتب الإعلان أو التذكير")},modifier=Modifier.fillMaxWidth())
                            Button(onClick={act{request("/"+cid+"/notices","POST",JSONObject().put("text",notice.trim()));notice=""}},enabled=!busy&&notice.isNotBlank(),modifier=Modifier.fillMaxWidth()){Text("نشر الإعلان")}
                        }
                        val notices=d.p148Items("notices")
                        if(notices.isEmpty())Text("لا توجد إعلانات جديدة.")
                        notices.forEach{n->P148Card{Text(n.optString("text"));Text(p148Time(n.optString("created_at")),fontSize=12.sp)}}
                        Text("تظهر الإعلانات داخل الحلقة عند فتحها أو تحديثها؛ لا توجد إشعارات خارج التطبيق في هذه النسخة.",fontSize=12.sp)
                    }
                }
            }
        }
        P53BottomNav(onBack={if(!busy)onBack()},onHome={if(!busy)onHome()})
    }
}
