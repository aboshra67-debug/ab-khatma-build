package com.ab.khatma.ui.screens

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import org.json.JSONObject
import java.util.UUID

private fun JSONObject.chatRows(key:String):List<JSONObject>{
    val a=optJSONArray(key)?:return emptyList()
    return (0 until a.length()).mapNotNull{a.optJSONObject(it)}
}

@Composable
internal fun P149ChatScreen(circle:JSONObject,request:suspend(String,String,JSONObject?)->JSONObject,onBack:()->Unit,onHome:()->Unit){
    val cid=circle.getString("id")
    val teacher=circle.optBoolean("teacher")
    val scope=rememberCoroutineScope()
    val owner=LocalLifecycleOwner.current
    var threads by remember{mutableStateOf(emptyList<JSONObject>())}
    var thread by remember{mutableStateOf<JSONObject?>(null)}
    var rows by remember{mutableStateOf(emptyList<JSONObject>())}
    var more by remember{mutableStateOf(false)}
    var blocked by remember{mutableStateOf(false)}
    var mineBlocked by remember{mutableStateOf(false)}
    var ready by remember{mutableStateOf(false)}
    var busy by remember{mutableStateOf(false)}
    var error by remember{mutableStateOf("")}
    var draft by remember{mutableStateOf("")}
    var event by remember{mutableStateOf("")}
    var hide by remember{mutableStateOf<JSONObject?>(null)}
    val state=rememberLazyListState()
    suspend fun listThreads(){threads=request("/"+cid+"/chat/threads","GET",null).chatRows("threads")}
    fun prefix(t:JSONObject)="/"+cid+"/chat/"+t.getString("id")
    suspend fun load(t:JSONObject,before:Int=0){
        val result=request(prefix(t)+"/messages/"+before,"GET",null)
        if(thread?.optString("id")!=t.optString("id"))return
        val incoming=result.chatRows("messages")
        rows=if(before>0)(incoming+rows).distinctBy{it.optInt("id")}.sortedBy{it.optInt("id")} else {
            val first=incoming.firstOrNull()?.optInt("id")?:Int.MAX_VALUE
            // Retain older pages, replace current page so moderation changes are reflected.
            (rows.filter{it.optInt("id")<first}+incoming).distinctBy{it.optInt("id")}.sortedBy{it.optInt("id")}.takeLast(500)
        }
        if(before>0||rows.size<=50)more=result.optBoolean("more")
        blocked=result.optBoolean("blocked");mineBlocked=result.optBoolean("mine_blocked");ready=true
    }
    fun act(op:suspend()->Unit){
        if(busy)return
        busy=true;error=""
        scope.launch{
            try{op()}catch(e:CancellationException){throw e}
            catch(e:Exception){error="تعذر تنفيذ الطلب. تحقق من الاتصال أو عضويتك وحاول مجددًا."}
            finally{busy=false}
        }
    }
    fun leaveThread(){thread=null;rows=emptyList();draft="";event="";ready=false;error=""}
    LaunchedEffect(cid){act{listThreads()}}
    LaunchedEffect(thread?.optString("id")){
        val t=thread?:return@LaunchedEffect
        while(true){
            if(!busy && owner.lifecycle.currentState.isAtLeast(Lifecycle.State.STARTED)){
                try{load(t);error=""}catch(e:CancellationException){throw e}
                catch(e:Exception){ready=false;rows=emptyList();error="تعذر تحديث المحادثة. تحقق من الاتصال أو صلاحية العضوية."}
            }
            delay(5000)
        }
    }
    val newest=rows.lastOrNull()?.optInt("id")?:0
    LaunchedEffect(newest){if(rows.isNotEmpty())state.animateScrollToItem(rows.lastIndex)}
    BackHandler{if(!busy){if(thread!=null)leaveThread()else onBack()}}
    Column(Modifier.fillMaxSize().background(P61Paper).windowInsetsPadding(WindowInsets.safeDrawing).padding(12.dp),
        verticalArrangement=Arrangement.spacedBy(8.dp)){
        Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween,verticalAlignment=Alignment.CenterVertically){
            TextButton(onClick={if(thread!=null)leaveThread()else onBack()},enabled=!busy){Text("رجوع")}
            Text(if(thread==null)"محادثات الحلقة" else thread?.optString("name").orEmpty(),fontSize=19.sp,fontWeight=FontWeight.Bold,color=P61Green,modifier=Modifier.weight(1f))
            TextButton(onClick=onHome,enabled=!busy){Text("الرئيسية")}
        }
        Text(circle.optString("title"),color=P61Ink,fontSize=13.sp)
        if(error.isNotBlank())Text(error,color=MaterialTheme.colorScheme.error)
        if(busy)LinearProgressIndicator(Modifier.fillMaxWidth())
        val t=thread
        if(t==null){
            Text("محادثات نصية فقط • لا توجد محادثات خاصة بين الطلاب",fontSize=13.sp,color=P61Ink)
            OutlinedButton(onClick={act{listThreads()}},enabled=!busy,modifier=Modifier.fillMaxWidth()){Text("تحديث المحادثات")}
            LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(8.dp)){
                items(threads,key={it.getString("id")}){item->
                    Card(onClick={if(!busy){rows=emptyList();more=false;blocked=false;mineBlocked=false;ready=false;draft="";event="";thread=item}},modifier=Modifier.fillMaxWidth()){
                        Column(Modifier.padding(14.dp)){
                            Text(item.optString("name"),fontWeight=FontWeight.Bold,fontSize=18.sp,color=P61Green)
                            Text(if(item.optString("id")=="group")"أعضاء الحلقة المقبولون" else "محادثة المعلم والطالب فقط",fontSize=12.sp)
                        }
                    }
                }
            }
        }else{
            if(t.optString("id")!="group"&&ready){
                Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
                    Text(if(blocked)"المراسلة الخاصة متوقفة" else "محادثة خاصة",modifier=Modifier.weight(1f),fontSize=13.sp)
                    TextButton(onClick={act{request(prefix(t)+"/block","POST",JSONObject().put("blocked",!mineBlocked));load(t)}},enabled=!busy){
                        Text(if(mineBlocked)"رفع الحظر" else "إيقاف المراسلة")
                    }
                }
            }
            if(more&&rows.isNotEmpty())TextButton(onClick={act{load(t,rows.first().getInt("id"))}},enabled=!busy){Text("عرض رسائل أقدم")}
            LazyColumn(Modifier.weight(1f).fillMaxWidth(),state=state,verticalArrangement=Arrangement.spacedBy(6.dp)){
                items(rows,key={it.getInt("id")}){m->
                    val mine=m.optBoolean("mine")
                    val hidden=m.optBoolean("hidden")
                    Column(Modifier.fillMaxWidth(),horizontalAlignment=if(mine)Alignment.End else Alignment.Start){
                        Surface(shape=RoundedCornerShape(12.dp),color=if(mine)Color(0xFFDCEEE3)else Color.White,modifier=Modifier.fillMaxWidth(.9f)){
                            Column(Modifier.padding(10.dp)){
                                Text(if(mine)"أنت" else m.optString("sender"),fontSize=12.sp,color=P61Green,fontWeight=FontWeight.Bold)
                                Text(if(hidden)"رسالة مخفية" else m.optString("text"),color=P61Ink)
                                Text(m.optString("created_at").take(16).replace('T',' '),fontSize=10.sp)
                                if(!hidden&&(mine||(teacher&&t.optString("id")=="group")))TextButton(onClick={hide=m},enabled=!busy){Text("إخفاء الرسالة")}
                            }
                        }
                    }
                }
            }
            if(!ready)Text("جارٍ الاتصال بالمحادثة…",fontSize=12.sp)
            if(ready&&!blocked){
                OutlinedTextField(draft,{if(!busy){draft=it.take(1000);event=""}},label={Text("اكتب رسالة")},modifier=Modifier.fillMaxWidth(),maxLines=3,enabled=!busy)
                Button(onClick={
                    if(event.isBlank())event=UUID.randomUUID().toString()
                    val id=event;val text=draft.trim()
                    act{request(prefix(t)+"/send","POST",JSONObject().put("event_id",id).put("text",text));draft="";event="";load(t)}
                },enabled=!busy&&draft.isNotBlank(),modifier=Modifier.fillMaxWidth(),colors=ButtonDefaults.buttonColors(containerColor=P61Green)){Text("إرسال")}
            }
        }
        hide?.let{m->AlertDialog(onDismissRequest={hide=null},title={Text("إخفاء الرسالة؟")},text={Text("ستختفي الرسالة من المحادثة لدى الجميع.")},
            confirmButton={TextButton(onClick={hide=null;if(t!=null)act{request(prefix(t)+"/hide/"+m.getInt("id"),"POST",JSONObject());rows=rows.map{if(it.optInt("id")==m.optInt("id"))JSONObject(it.toString()).put("hidden",true).put("text","")else it};load(t)}}){Text("إخفاء")}},
            dismissButton={TextButton(onClick={hide=null}){Text("إلغاء")}})}
    }
}
