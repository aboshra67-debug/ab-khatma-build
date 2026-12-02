package com.ab.khatma.ui.screens

import android.app.Activity
import android.content.Intent
import android.speech.RecognizerIntent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.ab.khatma.quran.QuranAyah
import com.ab.khatma.quran.QuranRepository
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext
import kotlinx.coroutines.ensureActive
import java.util.WeakHashMap
import kotlin.coroutines.coroutineContext

internal object P141VerseIndex {
    private data class Row(val verse:QuranAyah,val tokens:List<Set<String>>)
    private val cache=WeakHashMap<QuranRepository,List<Row>>()
    private fun index(repo:QuranRepository):List<Row>{
        synchronized(cache){cache[repo]?.let{return it}}
        val built=(1..114).flatMap{repo.loadSurah(it)}.map{Row(it,P141ArabicSearch.tokens(P61Words.body(it)))}
        synchronized(cache){cache[repo]=built}
        return built
    }
    suspend fun search(repo:QuranRepository,query:String,preferred:Int):List<QuranAyah> = withContext(Dispatchers.Default){
        val q=P141ArabicSearch.tokens(query)
        if(q.isEmpty())return@withContext emptyList()
        val rows=index(repo)
        val result=ArrayList<QuranAyah>(100)
        for(same in listOf(true,false)){
            for(r in rows){
                coroutineContext.ensureActive()
                if((r.verse.surah==preferred)!=same)continue
                if(P141ArabicSearch.matches(r.tokens,q)){
                    result.add(r.verse)
                    if(result.size>=100)return@withContext result
                }
            }
        }
        result
    }
}
@Composable
internal fun P141SearchBar(query:String,onQuery:(String)->Unit,onNote:(String)->Unit){
    val focus=LocalFocusManager.current
    val speech=rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()){r->
        if(r.resultCode==Activity.RESULT_OK){
            val heard=r.data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)?.firstOrNull().orEmpty()
            if(heard.isNotBlank())onQuery(heard.take(120))else onNote("لم يتم التعرف على الكلمات.")
        }
    }
    Row(Modifier.fillMaxWidth().padding(horizontal=8.dp,vertical=3.dp),verticalAlignment=Alignment.CenterVertically){
        OutlinedTextField(query,{onQuery(it.take(120))},modifier=Modifier.weight(1f),singleLine=true,
            placeholder={Text("ابحث بكلمات من الآية...",fontSize=14.sp)},leadingIcon={Icon(Icons.Rounded.Search,null,tint=P61Green)},
            trailingIcon={if(query.isNotEmpty())IconButton(onClick={onQuery("");focus.clearFocus()}){Icon(Icons.Rounded.Close,"مسح البحث")}},
            shape=RoundedCornerShape(12.dp))
        IconButton(onClick={
            focus.clearFocus()
            runCatching{speech.launch(Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply{
                putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                putExtra(RecognizerIntent.EXTRA_LANGUAGE,"ar-SA")
                putExtra(RecognizerIntent.EXTRA_MAX_RESULTS,1)
            })}.onFailure{onNote("البحث الصوتي غير متاح على هذا الجهاز.")}
        }){Icon(Icons.Rounded.Mic,"بحث صوتي",tint=P61Green)}
    }
}
@Composable
internal fun P141SearchResults(repo:QuranRepository,query:String,preferred:Int,modifier:Modifier,onPick:(QuranAyah)->Unit){
    var result by remember{mutableStateOf<List<QuranAyah>>(emptyList())}
    var busy by remember{mutableStateOf(true)}
    val focus=LocalFocusManager.current
    LaunchedEffect(query,preferred){
        result=emptyList();busy=true
        try{
            delay(120)
            result=P141VerseIndex.search(repo,query,preferred)
        }finally{busy=false}
    }
    Column(modifier.padding(horizontal=8.dp,vertical=2.dp)){
        if(busy)LinearProgressIndicator(Modifier.fillMaxWidth())
        Text(if(busy)"جارٍ البحث..." else if(result.isEmpty())"لا توجد آيات مطابقة. جرّب كلمات أخرى." else "نتائج البحث: "+result.size+(if(result.size==100)" أو أكثر" else "")+" • اضغط لاختيار بداية الحفظ",
            color=P61Green,fontSize=12.sp,modifier=Modifier.padding(vertical=4.dp))
        LazyColumn(Modifier.weight(1f).fillMaxWidth(),verticalArrangement=Arrangement.spacedBy(4.dp)){
            items(result,key={it.surah.toString()+":"+it.ayah}){v->
                Surface(onClick={focus.clearFocus();onPick(v)},shape=RoundedCornerShape(10.dp),color=Color.White,
                    border=BorderStroke(1.dp,Color(0xFFE6DCC2))){
                    Column(Modifier.fillMaxWidth().padding(8.dp)){
                        Text(repo.surahName(v.surah)+" • الآية "+v.ayah,fontSize=12.sp,color=P61Green,fontWeight=FontWeight.Bold)
                        Text(P61Words.body(v),fontFamily=P61Amiri,fontSize=20.sp,lineHeight=32.sp,color=P61Ink)
                    }
                }
            }
        }
    }
}
