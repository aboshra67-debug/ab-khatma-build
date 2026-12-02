package com.ab.khatma.ui.screens

import android.Manifest
import android.annotation.SuppressLint
import android.content.pm.PackageManager
import android.net.Uri
import android.webkit.JavascriptInterface
import android.webkit.PermissionRequest
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.viewinterop.AndroidView
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import com.ab.khatma.quran.QuranRepository
import com.ab.khatma.secure.SecureV2Api
import kotlinx.coroutines.*
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayInputStream
import java.util.UUID

private const val P146_ORIGIN="https://appassets.androidplatform.net"
private const val P146_PAGE="$P146_ORIGIN/p146/live.html"
private val P146_ACTIONS=setOf("start","poll","turn","raise","signal","leave","scope")

/** Local trusted WebView, audio capture only with OS permission and an explicit tap.
 * Never exposes bearer credentials or remote pages to JavaScript.
 */
@SuppressLint("SetJavaScriptEnabled")
@Composable
internal fun P146LiveScreen(
    repo:QuranRepository, token:String, circle:JSONObject, initialWork:JSONObject?, onBack:()->Unit
){
    val context=LocalContext.current
    val owner=LocalLifecycleOwner.current
    val back by rememberUpdatedState(onBack)
    val client=remember{UUID.randomUUID().toString()}
    val cid=circle.getString("id")
    val coroutine=rememberCoroutineScope()
    val config=remember(circle,initialWork){
        val names=JSONObject()
        repo.surahs().forEach{names.put(it.index.toString(),it.name)}
        val members=JSONArray()
        val list=circle.optJSONArray("members")?:JSONArray()
        for(i in 0 until list.length()){
            val m=list.optJSONObject(i)?:continue
            if(m.optString("state")=="active")members.put(JSONObject().put("id",m.getString("id")).put("name",m.optString("name")))
        }
        val works=JSONArray()
        val assignments=circle.optJSONArray("work")?:JSONArray()
        for(i in 0 until assignments.length()){
            val a=assignments.optJSONObject(i)?:continue
            val w=a.optJSONObject("work")?:continue
            works.put(JSONObject().put("id",w.getString("id")).put("seat_id",w.getString("seat_id"))
                .put("scope",a.getString("scope")).put("value",a.getInt("value"))
                .put("first",a.getInt("first")).put("last",a.getInt("last")))
        }
        JSONObject().put("title",circle.optString("title","التسميع المباشر")).put("teacher",circle.optBoolean("teacher"))
            .put("surahs",names).put("members",members).put("work",works)
            .put("target",initialWork?.optJSONObject("work")?.optString("seat_id").orEmpty())
            .put("initialWork",initialWork?.optJSONObject("work")?.optString("id").orEmpty())
    }
    val view=remember{WebView(context)}
    var alive by remember{mutableStateOf(true)}
    var pendingPermission by remember{mutableStateOf<PermissionRequest?>(null)}
    val permission=rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()){granted->
        val req=pendingPermission
        pendingPermission=null
        if(req!=null){
            if(alive&&granted)req.grant(arrayOf(PermissionRequest.RESOURCE_AUDIO_CAPTURE))else req.deny()
        }
    }
    fun reply(id:Int,body:JSONObject){
        if(alive)view.evaluateJavascript("window.P146Result("+id+","+JSONObject.quote(body.toString())+")",null)
    }
    val bridge=remember{
        object {
            @JavascriptInterface
            fun call(action:String,raw:String,id:Int){
                if(action !in P146_ACTIONS || raw.length>18000 || id<=0)return
                view.post{
                    if(!alive)return@post
                    coroutine.launch{
                        val result=try{
                            val body=JSONObject(raw)
                            val value=withContext(Dispatchers.IO){
                                if(action=="scope"){
                                    val range=P145Scope.from(body)
                                    require(range.valid(context,repo))
                                    JSONObject().put("text",range.verses(context,repo).take(286)
                                        .joinToString("\n"){it.text+" ﴿"+it.ayah+"﴾"})
                                }else{
                                    body.put("client",client)
                                    SecureV2Api.hifzCircleRequest(token,"/"+cid+"/live/"+action,"POST",body)
                                }
                            }
                            JSONObject().put("ok",true).put("data",value)
                        }catch(e:CancellationException){throw e}
                        catch(e:Exception){
                            JSONObject().put("ok",false).put("error",when(e){
                                is SecureV2Api.SessionExpiredException->"انتهت جلسة الدخول. سجل الدخول مرة أخرى."
                                is SecureV2Api.PermissionDeniedException->"ليست لديك صلاحية دخول هذه الجلسة."
                                else->"تعذر تنفيذ الطلب. تحقق من الاتصال وصلاحية الجلسة."
                            })
                        }
                        reply(id,result)
                    }
                }
            }
        }
    }
    DisposableEffect(view,owner){
        with(view.settings){
            javaScriptEnabled=true
            allowFileAccess=false
            allowContentAccess=false
            domStorageEnabled=false
            mixedContentMode=android.webkit.WebSettings.MIXED_CONTENT_NEVER_ALLOW
            javaScriptCanOpenWindowsAutomatically=false
            setSupportMultipleWindows(false)
            mediaPlaybackRequiresUserGesture=false
            setGeolocationEnabled(false)
        }
        view.addJavascriptInterface(bridge,"P146Native")
        view.webViewClient=object:WebViewClient(){
            override fun shouldOverrideUrlLoading(v:WebView,r:WebResourceRequest)=true
            override fun shouldInterceptRequest(v:WebView,r:WebResourceRequest):WebResourceResponse {
                val url=r.url.toString()
                val file=when(url){
                    P146_PAGE->"p146/live.html"
                    "$P146_ORIGIN/p146/live.js"->"p146/live.js"
                    else->null
                }
                if(r.method=="GET"&&file!=null){
                    return WebResourceResponse(if(file.endsWith(".html"))"text/html" else "application/javascript","UTF-8",
                        200,"OK",mapOf("Cache-Control" to "no-store","X-Content-Type-Options" to "nosniff"),context.assets.open(file))
                }
                return WebResourceResponse("text/plain","UTF-8",403,"Forbidden",emptyMap(),ByteArrayInputStream(ByteArray(0)))
            }
            override fun onPageFinished(v:WebView,url:String){
                if(alive&&url==P146_PAGE)v.evaluateJavascript("window.P146Init("+JSONObject.quote(config.toString())+")",null)
            }
            override fun onReceivedSslError(v:WebView,h:android.webkit.SslErrorHandler,e:android.net.http.SslError){h.cancel()}
        }
        view.webChromeClient=object:WebChromeClient(){
            override fun onPermissionRequest(req:PermissionRequest){
                val uri:Uri=req.origin
                if(!alive||uri.scheme!="https"||uri.host!="appassets.androidplatform.net"||
                    (uri.port!=-1&&uri.port!=443)||req.resources.toSet()!=setOf(PermissionRequest.RESOURCE_AUDIO_CAPTURE)){
                    req.deny();return
                }
                if(ContextCompat.checkSelfPermission(context,Manifest.permission.RECORD_AUDIO)==PackageManager.PERMISSION_GRANTED){
                    req.grant(arrayOf(PermissionRequest.RESOURCE_AUDIO_CAPTURE))
                }else{
                    if(pendingPermission!=null){req.deny();return}
                    pendingPermission=req
                    permission.launch(Manifest.permission.RECORD_AUDIO)
                }
            }
            override fun onPermissionRequestCanceled(req:PermissionRequest){if(pendingPermission==req)pendingPermission=null}
        }
        val observer=LifecycleEventObserver{_,event->
            // No background microphone: leaving foreground closes the entire call screen.
            if(event==Lifecycle.Event.ON_STOP&&alive)back()
        }
        owner.lifecycle.addObserver(observer)
        view.loadUrl(P146_PAGE)
        onDispose{
            alive=false
            owner.lifecycle.removeObserver(observer)
            pendingPermission?.deny();pendingPermission=null
            view.evaluateJavascript("window.P146Close && window.P146Close()",null)
            view.removeJavascriptInterface("P146Native")
            view.stopLoading()
            view.onPause()
            view.destroy()
            // Best-effort signal cleanup; the server also expires the short lease.
            CoroutineScope(Dispatchers.IO).launch{
                runCatching{SecureV2Api.hifzCircleRequest(token,"/"+cid+"/live/leave","POST",JSONObject().put("client",client))}
            }
        }
    }
    BackHandler{back()}
    Column(Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.safeDrawing)){
        Row(Modifier.fillMaxWidth().padding(8.dp),horizontalArrangement=Arrangement.SpaceBetween){
            TextButton(onClick={back()}){Text("رجوع وإنهاء الاتصال")}
            Text("التسميع المباشر",modifier=Modifier.padding(top=12.dp))
        }
        AndroidView(factory={view},modifier=Modifier.weight(1f).fillMaxWidth())
    }
}
