package com.ab.khatma.secure

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import androidx.work.*
import com.ab.khatma.MainActivity
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import java.security.KeyStore
import java.util.concurrent.TimeUnit
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

/** Per-account, authenticated encryption. Never store bearer tokens or audio in this queue. */
internal object P149Outbox{
    data class Item(val circle:String,val work:String,val body:JSONObject,val paused:Boolean=false)
    private val lock=Any()
    val changes=MutableStateFlow(0L)
    private val keyAlias="ab_khatma_p149_practice_aes"
    private fun prefs(c:Context)=c.getSharedPreferences("p149_practice_outbox",Context.MODE_PRIVATE)
    private fun secret():SecretKey{
        val ks=KeyStore.getInstance("AndroidKeyStore").apply{load(null)}
        (ks.getKey(keyAlias,null) as? SecretKey)?.let{return it}
        return KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES,"AndroidKeyStore").run{
            init(KeyGenParameterSpec.Builder(keyAlias,KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
                .setKeySize(256).setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).build());generateKey()
        }
    }
    private fun aad(uid:Long)=("p149-practice:"+uid).toByteArray(Charsets.UTF_8)
    private fun read(c:Context,uid:Long):List<Item>{
        val raw=prefs(c).getString(uid.toString(),null)?:return emptyList()
        val bytes=Base64.decode(raw,Base64.NO_WRAP)
        require(bytes.size>28)
        val cipher=Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.DECRYPT_MODE,secret(),GCMParameterSpec(128,bytes.copyOfRange(0,12)))
        cipher.updateAAD(aad(uid))
        val a=JSONArray(cipher.doFinal(bytes.copyOfRange(12,bytes.size)).toString(Charsets.UTF_8))
        return (0 until a.length()).map{i->val o=a.getJSONObject(i);Item(o.getString("circle"),o.getString("work"),o.getJSONObject("body"),o.optBoolean("paused"))}
    }
    private fun write(c:Context,uid:Long,rows:List<Item>){
        val a=JSONArray()
        rows.forEach{a.put(JSONObject().put("circle",it.circle).put("work",it.work).put("body",it.body).put("paused",it.paused))}
        val bytes=a.toString().toByteArray(Charsets.UTF_8)
        require(bytes.size<=3_000_000){"مساحة التقارير المعلقة ممتلئة"}
        val cipher=Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.ENCRYPT_MODE,secret());cipher.updateAAD(aad(uid))
        val encoded=Base64.encodeToString(cipher.iv+cipher.doFinal(bytes),Base64.NO_WRAP)
        check(prefs(c).edit().putString(uid.toString(),encoded).commit()){"تعذر حفظ التقرير على الجهاز"}
        changes.value+=1
    }
    fun snapshot(c:Context,uid:Long):List<Item> = synchronized(lock){read(c,uid)}
    fun add(c:Context,uid:Long,circle:String,work:String,body:JSONObject)=synchronized(lock){
        require(uid>0&&circle.matches(Regex("[a-f0-9-]{36}"))&&work.matches(Regex("[a-f0-9-]{36}")))
        val rows=read(c,uid);val id=body.getString("event_id")
        if(rows.any{it.body.getString("event_id")==id})return@synchronized
        require(rows.size<500){"التقارير المعلقة ممتلئة"}
        write(c,uid,rows+Item(circle,work,JSONObject(body.toString())))
    }
    fun complete(c:Context,uid:Long,id:String)=synchronized(lock){
        write(c,uid,read(c,uid).filterNot{it.body.getString("event_id")==id})
    }
    fun pause(c:Context,uid:Long,id:String)=synchronized(lock){
        write(c,uid,read(c,uid).map{if(it.body.getString("event_id")==id)it.copy(paused=true)else it})
    }
    fun retry(c:Context,uid:Long)=synchronized(lock){write(c,uid,read(c,uid).map{it.copy(paused=false)})}
}

/** Durable network-constrained jobs; periodic retry covers app restarts and interrupted immediate jobs. */
class P149SyncWorker(context:Context,params:WorkerParameters):CoroutineWorker(context,params){
    override suspend fun doWork():Result=withContext(Dispatchers.IO){
        gate.withLock{
            val c=applicationContext
            val session=SecureSessionStore(c).load()?:return@withLock Result.success()
            try{
                val rows=P149Outbox.snapshot(c,session.userId).filterNot{it.paused}
                for(row in rows.take(25)){
                    if(SecureSessionStore(c).load()?.localId!=session.localId)return@withLock Result.success()
                    val id=row.body.getString("event_id")
                    try{
                        val response=SecureV2Api.hifzCircleRequest(session.token,"/"+row.circle+"/work/"+row.work+"/practice","POST",row.body)
                        check(response.optBoolean("saved"))
                        P149Outbox.complete(c,session.userId,id)
                    }catch(e:CancellationException){throw e}
                    catch(_:SecureV2Api.SessionExpiredException){return@withLock Result.success()}
                    catch(_:SecureV2Api.TransientNetworkException){return@withLock Result.retry()}
                    catch(_:Exception){P149Outbox.pause(c,session.userId,id)}
                }
                if(rows.size>25)Result.retry()else Result.success()
            }catch(e:CancellationException){throw e}
            catch(_:Exception){Result.retry()}
        }
    }
    companion object{
        private val gate=Mutex()
        private fun constraints()=Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build()
        fun enqueue(c:Context){
            WorkManager.getInstance(c).enqueueUniqueWork("p149_report_flush",ExistingWorkPolicy.APPEND_OR_REPLACE,
                OneTimeWorkRequestBuilder<P149SyncWorker>().setConstraints(constraints()).build())
        }
        fun schedule(c:Context){
            WorkManager.getInstance(c).enqueueUniquePeriodicWork("p149_report_periodic",ExistingPeriodicWorkPolicy.KEEP,
                PeriodicWorkRequestBuilder<P149SyncWorker>(15,TimeUnit.MINUTES).setConstraints(constraints()).build())
        }
    }
}

class P149InboxWorker(context:Context,params:WorkerParameters):CoroutineWorker(context,params){
    override suspend fun doWork():Result=withContext(Dispatchers.IO){
        gate.withLock{
            val c=applicationContext
            val session=SecureSessionStore(c).load()?:return@withLock Result.success()
            if(Build.VERSION.SDK_INT>=33 && ContextCompat.checkSelfPermission(c,Manifest.permission.POST_NOTIFICATIONS)!=PackageManager.PERMISSION_GRANTED)return@withLock Result.success()
            if(!NotificationManagerCompat.from(c).areNotificationsEnabled())return@withLock Result.success()
            val manager=c.getSystemService(NotificationManager::class.java)
            manager.createNotificationChannel(NotificationChannel(CHANNEL,"تنبيهات حلقات التحفيظ",NotificationManager.IMPORTANCE_DEFAULT))
            if(manager.getNotificationChannel(CHANNEL)?.importance==NotificationManager.IMPORTANCE_NONE)return@withLock Result.success()
            try{
                val events=SecureV2Api.hifzCircleRequest(session.token,"/notifications/inbox").optJSONArray("events")?:JSONArray()
                val groups=(0 until events.length()).map{events.getJSONObject(it)}.groupBy{it.getString("kind")}
                for((kind,rows) in groups){
                    val title=when(kind){
                        "assignment"->"واجب جديد";"meeting"->"موعد حلقة جديد";"evaluation"->"تقييم واجب"
                        "submission"->"واجب بانتظار التقييم";"practice"->"تقرير تدريب جديد";"chat"->"رسالة جديدة"
                        else->"إعلان جديد"
                    }
                    // The notification is generic; no sender, circle name, scores or text on the lock screen.
                    val id=rows.first().getInt("id")
                    val pending=PendingIntent.getActivity(c,id,Intent(c,MainActivity::class.java),PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
                    val n=NotificationCompat.Builder(c,CHANNEL).setSmallIcon(android.R.drawable.ic_dialog_info)
                        .setContentTitle("AB ختمة • "+title).setContentText("افتح التسميع أون لاين لمتابعة حلقاتك.")
                        .setContentIntent(pending).setAutoCancel(true).setOnlyAlertOnce(true)
                        .setVisibility(NotificationCompat.VISIBILITY_PRIVATE).build()
                    synchronized(SecureSessionStore.lock){
                        if(SecureSessionStore(c).load()?.localId!=session.localId)return@withLock Result.success()
                        manager.notify("p149:"+session.userId,id,n)
                    }
                    val ids=JSONArray(rows.map{it.getInt("id")})
                    SecureV2Api.hifzCircleRequest(session.token,"/notifications/ack","POST",JSONObject().put("ids",ids))
                }
                Result.success()
            }catch(e:CancellationException){throw e}
            catch(_:SecureV2Api.SessionExpiredException){Result.success()}
            catch(_:Exception){Result.retry()}
        }
    }
    companion object{
        const val CHANNEL="ab_khatma_hifz_inbox"
        private val gate=Mutex()
        private fun constraints()=Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build()
        fun schedule(c:Context){
            WorkManager.getInstance(c).enqueueUniquePeriodicWork("p149_inbox_periodic",ExistingPeriodicWorkPolicy.KEEP,
                PeriodicWorkRequestBuilder<P149InboxWorker>(15,TimeUnit.MINUTES).setConstraints(constraints()).build())
        }
        fun enqueue(c:Context){
            WorkManager.getInstance(c).enqueueUniqueWork("p149_inbox_now",ExistingWorkPolicy.KEEP,
                OneTimeWorkRequestBuilder<P149InboxWorker>().setConstraints(constraints()).build())
        }
    }
}
