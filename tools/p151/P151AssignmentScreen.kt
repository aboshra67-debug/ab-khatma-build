package com.ab.khatma.ui.screens

import android.app.DatePickerDialog
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.ab.khatma.quran.QuranRepository
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import org.json.JSONArray
import org.json.JSONObject
import java.time.LocalDate
import java.time.ZoneId
import java.util.UUID

@Composable
private fun P151Card(title:String,content:@Composable ColumnScope.()->Unit){
    Surface(shape=RoundedCornerShape(14.dp),color=Color.White,border=BorderStroke(1.dp,Color(0xFFD6E0D4))){
        Column(Modifier.fillMaxWidth().padding(12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
            Text(title,color=P61Green,fontSize=18.sp,fontWeight=FontWeight.Bold)
            content()
        }
    }
}
@Composable
private fun P151Number(label:String,value:String,max:Int,onChange:(String)->Unit,modifier:Modifier=Modifier){
    OutlinedTextField(value,{s->onChange(s.mapNotNull{it.digitToIntOrNull()}.joinToString("").take(3))},
        label={Text(label,fontSize=12.sp)},singleLine=true,isError=value.toIntOrNull()?.let{it !in 1..max}?:true,
        keyboardOptions=KeyboardOptions(keyboardType=KeyboardType.Number),modifier=modifier)
}

@Composable
internal fun P151AssignmentScreen(repo:QuranRepository,circle:JSONObject,initialTarget:String?,
    request:suspend(String,String,JSONObject?)->JSONObject,onBack:()->Unit,onHome:()->Unit,onSent:(Int)->Unit){
    val c=LocalContext.current
    val scope=rememberCoroutineScope()
    val cid=circle.getString("id")
    val members=remember(circle){val a=circle.optJSONArray("members")?:JSONArray()
        (0 until a.length()).mapNotNull{a.optJSONObject(it)}.filter{it.optString("state")=="active"}}
    val activeIds=members.map{it.getString("id")}.toSet()
    var recipient by rememberSaveable{mutableStateOf(if(initialTarget in activeIds)"single" else "all")}
    var selected by rememberSaveable{mutableStateOf(initialTarget?.takeIf{it in activeIds}.orEmpty())}
    var kind by rememberSaveable{mutableStateOf("hifz")}
    var rangeKind by rememberSaveable{mutableStateOf("ayahs")}
    var surah by rememberSaveable{mutableIntStateOf(1)}
    var first by rememberSaveable{mutableStateOf("1")}
    var last by rememberSaveable{mutableStateOf("7")}
    var hizb by rememberSaveable{mutableStateOf("1")}
    var pageFrom by rememberSaveable{mutableStateOf("1")}
    var pageTo by rememberSaveable{mutableStateOf("1")}
    var deadline by rememberSaveable{mutableStateOf("")}
    var pendingBody by rememberSaveable{mutableStateOf("")}
    var busy by remember{mutableStateOf(false)}
    var error by remember{mutableStateOf("")}
    var sent by rememberSaveable{mutableIntStateOf(0)}
    var exitConfirm by remember{mutableStateOf(false)}
    val chosen=selected.split(",").filter{it in activeIds}.toSet()
    val ids=if(recipient=="all")activeIds else chosen
    val zone=ZoneId.of("Africa/Cairo")
    val count=repo.surahs().firstOrNull{it.index==surah}?.ayahs?:1
    val range=remember(rangeKind,surah,first,last,hizb,pageFrom,pageTo,count){
        when(rangeKind){
            "ayahs"->{val a=first.toIntOrNull();val b=last.toIntOrNull()
                if(a!=null&&b!=null&&a in 1..count&&b in a..count)P145Scope("ayahs",surah,a,b)else null}
            "hizb"->hizb.toIntOrNull()?.takeIf{it in 1..60}?.let{P145Scope("hizb",it)}
            else->{val a=pageFrom.toIntOrNull();val b=pageTo.toIntOrNull()
                if(a!=null&&b!=null&&a in 1..604&&b in a..604&&b-a<20){
                    if(a==b)P145Scope("page",a)else P145Scope("pages",a,a,b)
                }else null}
        }
    }
    // Page/ayah lookup is bounded by the range and memoized; never calculate on every recomposition.
    val verses=remember(range){range?.verses(c,repo).orEmpty()}
    val rangeValid=range!=null&&verses.isNotEmpty()&&(range.kind!="pages"||verses.size<=286)&&
        (range.kind!="ayahs"||verses.size==range.last-range.first+1)
    val recipientValid=ids.isNotEmpty()&&(recipient!="single"||ids.size==1)
    fun close(home:Boolean=false){
        if(busy)return
        if(pendingBody.isNotBlank()&&sent==0){exitConfirm=true;return}
        if(home)onHome()else onBack()
    }
    BackHandler{close()}
    fun send(){
        if(busy||sent>0)return
        if(pendingBody.isBlank()){
            val r=range?:return
            if(!rangeValid||!recipientValid)return
            val due=runCatching{if(deadline.isBlank())null else LocalDate.parse(deadline).plusDays(1).atStartOfDay(zone).minusSeconds(1).toInstant().toString()}
            if(due.isFailure){error="تاريخ التسليم غير صحيح";return}
            val body=JSONObject().put("event_id",UUID.randomUUID().toString()).put("kind",kind)
                .put("scope",r.kind).put("value",r.value).put("first",r.first).put("last",r.last)
            // Snapshot recipients even for "all" so late joins cannot alter an ambiguous retry.
            body.put("seat_ids",JSONArray(ids.sorted()))
            due.getOrNull()?.let{body.put("due",it)}
            pendingBody=body.toString()
        }
        busy=true;error=""
        val body=JSONObject(pendingBody)
        scope.launch{
            try{
                val result=request("/"+cid+"/assignments","POST",body)
                val n=result.optInt("recipients",0)
                check(n>0)
                sent=n;pendingBody=""
            }catch(e:CancellationException){throw e}
            catch(_:Exception){error="لم نتأكد من وصول الواجب. أعد المحاولة بنفس البيانات لتجنب تكراره."}
            finally{busy=false}
        }
    }
    Column(Modifier.fillMaxSize().background(P61Paper).windowInsetsPadding(WindowInsets.safeDrawing)){
        Column(Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState()).padding(12.dp),
            verticalArrangement=Arrangement.spacedBy(10.dp)){
            Text("إنشاء واجب",fontSize=25.sp,fontWeight=FontWeight.ExtraBold,color=P61Green)
            Text(circle.optString("title"),color=P61Ink)
            if(sent>0){
                P151Card("تم إرسال الواجب"){
                    Text("تم تسجيل الواجب لعدد "+sent+" طالب.",fontWeight=FontWeight.Bold,color=P61Green)
                    Text("سيظهر لكل طالب في واجباته، مع تنبيه عند المزامنة التلقائية. لكل طالب تقرير وتقييم مستقل.")
                    Button(onClick={onSent(sent)},modifier=Modifier.fillMaxWidth(),colors=ButtonDefaults.buttonColors(containerColor=P61Green)){Text("الرجوع إلى الحلقة")}
                }
            }else if(pendingBody.isNotBlank()){
                P151Card("تأكيد الإرسال"){
                    if(busy)LinearProgressIndicator(Modifier.fillMaxWidth())
                    if(error.isNotBlank())Text(error,color=MaterialTheme.colorScheme.error)
                    Text("المقرر والمستلمون محفوظون لهذه المحاولة؛ إعادة الإرسال لن تنشئ واجبًا مكررًا.")
                    Button(onClick={send()},enabled=!busy,modifier=Modifier.fillMaxWidth()){Text("إعادة محاولة الإرسال")}
                    TextButton(onClick={exitConfirm=true},enabled=!busy){Text("إلغاء المحاولة")}
                }
            }else{
                P151Card("١. لمن الواجب؟"){
                    Column(verticalArrangement=Arrangement.spacedBy(5.dp)){
                        listOf("all" to "جميع الطلاب","single" to "طالب واحد","multiple" to "طلاب مختارون").forEach{(k,label)->
                            P147ScopeChoice(label,recipient==k,{recipient=k;if(k=="single"&&chosen.size>1)selected="";error=""},Modifier.fillMaxWidth())
                        }
                    }
                    if(recipient!="all"){
                        if(members.isEmpty())Text("لا يوجد طلاب مقبولون حتى الآن.")
                        members.forEach{m->
                            val id=m.getString("id");val checked=id in chosen
                            Row(Modifier.fillMaxWidth().toggleable(value=checked,role=if(recipient=="single")Role.RadioButton else Role.Checkbox,onValueChange={v->
                                selected=if(recipient=="single")id else (if(v)chosen+id else chosen-id).sorted().joinToString(",")
                            }).padding(vertical=5.dp),verticalAlignment=Alignment.CenterVertically){
                                if(recipient=="single")RadioButton(selected=checked,onClick=null)else Checkbox(checked=checked,onCheckedChange=null)
                                Spacer(Modifier.width(8.dp))
                                Text(m.optString("name"),modifier=Modifier.weight(1f))
                            }
                        }
                    }
                    Text("عدد المستلمين: "+ids.size,color=P61Green,fontWeight=FontWeight.Bold)
                }
                P151Card("٢. نوع الواجب"){
                    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)){
                        listOf("hifz" to "حفظ جديد","review" to "مراجعة","tasmee" to "تسميع").forEach{(k,label)->
                            P147ScopeChoice(label,kind==k,{kind=k},Modifier.weight(1f))
                        }
                    }
                }
                P151Card("٣. مقرر الواجب"){
                    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)){
                        listOf("ayahs" to "آيات","hizb" to "حزب","pages" to "صفحات").forEach{(k,label)->
                            P147ScopeChoice(label,rangeKind==k,{rangeKind=k},Modifier.weight(1f))
                        }
                    }
                    when(rangeKind){
                        "ayahs"->{
                            P62SurahPicker(repo,surah){s->surah=s;first="1";last=(repo.surahs().firstOrNull{it.index==s}?.ayahs?:1).coerceAtMost(7).toString()}
                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)){
                                P151Number("من الآية",first,count,{first=it},Modifier.weight(1f))
                                P151Number("إلى الآية",last,count,{last=it},Modifier.weight(1f))
                            }
                        }
                        "hizb"->P151Number("رقم الحزب",hizb,60,{hizb=it},Modifier.fillMaxWidth())
                        else->{
                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)){
                                P151Number("من صفحة",pageFrom,604,{pageFrom=it;val n=it.toIntOrNull();if(n!=null&&(pageTo.toIntOrNull()?:0)<n)pageTo=it},Modifier.weight(1f))
                                P151Number("إلى صفحة",pageTo,604,{pageTo=it},Modifier.weight(1f))
                            }
                            Text("اختر صفحة واحدة أو نطاقًا حتى 20 صفحة و286 آية. النطاق متعدد الصفحات يحتاج تحديث التطبيق لدى الطالب.",fontSize=12.sp,color=P61Ink)
                        }
                    }
                    if(rangeValid&&range!=null){
                        Text(range.label(repo),color=P61Green,fontWeight=FontWeight.Bold)
                        Text("عدد الآيات: "+verses.size,fontSize=13.sp)
                    }else Text("راجع حدود المقرر قبل الإرسال.",color=MaterialTheme.colorScheme.error,fontSize=13.sp)
                }
                P151Card("٤. موعد التسليم"){
                    OutlinedButton(onClick={
                        val today=LocalDate.now(zone)
                        val initial=runCatching{LocalDate.parse(deadline)}.getOrDefault(today)
                        DatePickerDialog(c,{_,y,m,d->deadline=LocalDate.of(y,m+1,d).toString()},initial.year,initial.monthValue-1,initial.dayOfMonth).apply{
                            datePicker.minDate=today.atStartOfDay(ZoneId.systemDefault()).toInstant().toEpochMilli()
                        }.show()
                    },modifier=Modifier.fillMaxWidth()){Text(if(deadline.isBlank())"اختيار التاريخ من التقويم (اختياري)" else deadline)}
                    if(deadline.isNotBlank())TextButton(onClick={deadline=""}){Text("بدون موعد تسليم")}
                }
                P151Card("مراجعة قبل الإرسال"){
                    Text("المستلمون: "+ids.size+" • "+when(kind){"review"->"مراجعة";"tasmee"->"تسميع";else->"حفظ جديد"})
                    Text(if(rangeValid)range?.label(repo).orEmpty() else "لم يُحدد مقرر صالح")
                    Text("سيُربط المقرر مباشرة بالحفظ والتسميع، ويصل تنبيه للطلاب عند المزامنة.",fontSize=13.sp)
                    if(error.isNotBlank())Text(error,color=MaterialTheme.colorScheme.error)
                    Button(onClick={send()},enabled=rangeValid&&recipientValid&&!busy,modifier=Modifier.fillMaxWidth().heightIn(min=48.dp),
                        colors=ButtonDefaults.buttonColors(containerColor=P61Green)){Text("إرسال الواجب للطلاب")}
                }
            }
        }
        P53BottomNav(onBack={if(sent>0)onSent(sent)else close()},onHome={close(true)})
    }
    if(exitConfirm)AlertDialog(onDismissRequest={exitConfirm=false},title={Text("مغادرة محاولة الإرسال؟")},
        text={Text("قد يكون الواجب وصل بالفعل. راجع قائمة الواجبات قبل إنشاء طلب جديد، أو أعد محاولة الإرسال هنا.")},
        confirmButton={TextButton(onClick={exitConfirm=false;onBack()}){Text("مغادرة")}},
        dismissButton={TextButton(onClick={exitConfirm=false}){Text("متابعة المحاولة")}})
}
