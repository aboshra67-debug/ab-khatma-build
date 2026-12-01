package com.ab.khatma.ui.screens

import android.content.Context
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import com.ab.khatma.quran.P52Reciter
import com.ab.khatma.quran.P52SurahAudio
import com.ab.khatma.quran.QuranRepository

internal enum class P139ListenKind { SURAHS,JUZ,HIZB,PAGES }
internal data class P139ListenChoice(val kind:P139ListenKind,val surahs:List<Int>,val number:Int,val first:Int,val last:Int,val follow:Boolean)
internal fun p139CanFollow(r:P52Reciter):Boolean =
    r.ayahFolder!=null && r.availableSurahs==null && r.section in setOf("مرتّل","مجوّد")
internal fun p139Digits(raw:String)=raw.mapNotNull{it.digitToIntOrNull()}.joinToString("").take(3)
internal fun p139ValidPages(first:Int,last:Int)=first in 1..604 && last in first..604
internal fun p139ListenCodes(c:Context,repo:QuranRepository,choice:P139ListenChoice):List<Int>{
    val verses=when(choice.kind){
        P139ListenKind.SURAHS->choice.surahs.distinct().sorted().filter{it in 1..114}.flatMap(repo::loadSurah)
        P139ListenKind.JUZ->if(choice.number in 1..30)repo.loadJuz(choice.number)else emptyList()
        P139ListenKind.HIZB->if(choice.number in 1..60)P64Hizb.verses(c,repo,choice.number,0)else emptyList()
        P139ListenKind.PAGES->if(p139ValidPages(choice.first,choice.last))(choice.first..choice.last).flatMap(repo::loadPage)else emptyList()
    }
    return verses.distinctBy{it.surah to it.ayah}.sortedWith(compareBy({it.surah},{it.ayah})).map{P52SurahAudio.ayahCode(it.surah,it.ayah)}
}
private val p139Green=Color(0xFF064D3B)
private val p139Deep=Color(0xFF003C2F)
private val p139Gold=Color(0xFFE4B65C)
private val p139Paper=Color(0xFFFCF8EF)
private val p139Edge=Color(0xFFE4D5B7)

@Composable
internal fun P139ListenPicker(available:List<P55SurahInfo>,voice:P52Reciter,favorites:Set<Int>,saved:Set<Int>,
    initialFollow:Boolean,onDismiss:()->Unit,onFavorite:(Int)->Unit,onAdvanced:()->Unit,onStart:(P139ListenChoice)->Unit){
    var kind by remember{mutableStateOf(P139ListenKind.SURAHS)}
    var selected by remember{mutableStateOf(setOf<Int>())}
    var number by remember{mutableIntStateOf(1)}
    var first by remember{mutableStateOf("1")}
    var last by remember{mutableStateOf("1")}
    var query by remember{mutableStateOf("")}
    var filter by remember{mutableIntStateOf(0)}
    var follow by remember{mutableStateOf(initialFollow && p139CanFollow(voice))}
    val supports=p139CanFollow(voice)
    val exact=kind!=P139ListenKind.SURAHS || follow
    val a=first.toIntOrNull()?:0
    val b=last.toIntOrNull()?:0
    val valid=when(kind){
        P139ListenKind.SURAHS->selected.isNotEmpty()
        P139ListenKind.JUZ->number in 1..30
        P139ListenKind.HIZB->number in 1..60
        P139ListenKind.PAGES->p139ValidPages(a,b)
    } && (!exact || supports)
    val q=p55Normalize(query).map{it.digitToIntOrNull()?.let{n->(48+n).toChar()}?:it}.joinToString("")
    val visible=remember(available,q,filter,favorites,saved){
        available.filter{s->(q.isBlank()||p55Normalize(s.name).contains(q)||s.number.toString()==q)&&
            (filter!=1||s.number in favorites)&&(filter!=2||s.number in saved)}
    }
    Dialog(onDismissRequest=onDismiss,properties=DialogProperties(usePlatformDefaultWidth=false)){
        CompositionLocalProvider(LocalLayoutDirection provides LayoutDirection.Rtl){
            Surface(Modifier.fillMaxSize(),color=p139Paper){
                Column(Modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding()){
                    Row(Modifier.fillMaxWidth().background(p139Deep).padding(8.dp),verticalAlignment=Alignment.CenterVertically){
                        IconButton(onClick=onDismiss){Icon(Icons.Rounded.ChevronRight,"رجوع",tint=Color.White)}
                        Column(Modifier.weight(1f)){
                            Text("اختيار السور ونطاق الاستماع",fontSize=19.sp,fontWeight=FontWeight.Bold,color=Color.White)
                            Text(voice.name,fontSize=13.sp,color=p139Gold)
                        }
                    }
                    Column(Modifier.weight(1f).fillMaxWidth().padding(12.dp),verticalArrangement=Arrangement.spacedBy(6.dp)){
                        Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)){
                            P139ScopeTile("السور",kind==P139ListenKind.SURAHS,Modifier.weight(1f)){kind=P139ListenKind.SURAHS;query=""}
                            P139ScopeTile("الأجزاء",kind==P139ListenKind.JUZ,Modifier.weight(1f)){kind=P139ListenKind.JUZ;number=1}
                        }
                        Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)){
                            P139ScopeTile("الأحزاب",kind==P139ListenKind.HIZB,Modifier.weight(1f)){kind=P139ListenKind.HIZB;number=1}
                            P139ScopeTile("من صفحة لصفحة",kind==P139ListenKind.PAGES,Modifier.weight(1f)){kind=P139ListenKind.PAGES}
                        }
                        when(kind){
                            P139ListenKind.SURAHS->{
                                OutlinedTextField(query,{query=it.take(45)},modifier=Modifier.fillMaxWidth(),singleLine=true,
                                    placeholder={Text("ابحث باسم السورة أو رقمها")},leadingIcon={Icon(Icons.Rounded.Search,null)},
                                    trailingIcon={if(query.isNotEmpty())IconButton(onClick={query=""}){Icon(Icons.Rounded.Close,"مسح البحث")}},
                                    shape=RoundedCornerShape(12.dp))
                                Row(Modifier.horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(6.dp)){
                                    listOf("الكل","المفضلة","المحفوظة").forEachIndexed{i,label->
                                        FilterChip(selected=filter==i,onClick={filter=i},label={Text(label)})
                                    }
                                    P55Presets.take(3).forEach{preset->
                                        AssistChip(onClick={selected=selected+preset.surahs.filter{voice.canRead(it)}},label={Text(preset.title)})
                                    }
                                }
                                Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
                                    Text("تم اختيار "+selected.size+" سورة",Modifier.weight(1f),fontSize=13.sp,color=p139Green)
                                    TextButton(onClick={selected=selected+visible.map{it.number}}){Text("تحديد الظاهر")}
                                    TextButton(onClick={selected=emptySet()}){Text("مسح")}
                                }
                                LazyColumn(Modifier.weight(1f).fillMaxWidth(),verticalArrangement=Arrangement.spacedBy(5.dp)){
                                    items(visible,key={it.number}){s->
                                        Surface(onClick={selected=if(s.number in selected)selected-s.number else selected+s.number},
                                            shape=RoundedCornerShape(12.dp),color=if(s.number in selected)Color(0xFFE4F1E9)else Color.White,
                                            border=BorderStroke(1.dp,p139Edge)){
                                            Row(Modifier.fillMaxWidth().padding(horizontal=7.dp,vertical=2.dp),verticalAlignment=Alignment.CenterVertically){
                                                Checkbox(checked=s.number in selected,onCheckedChange={checked->selected=if(checked)selected+s.number else selected-s.number})
                                                Column(Modifier.weight(1f)){
                                                    Text(s.number.toString()+" • "+s.name,fontWeight=FontWeight.Bold,color=p139Green,fontSize=16.sp)
                                                    Text(s.ayahs.toString()+" آية",fontSize=12.sp,color=Color.DarkGray)
                                                }
                                                IconButton(onClick={onFavorite(s.number)}){Icon(if(s.number in favorites)Icons.Rounded.Star else Icons.Rounded.StarBorder,"المفضلة",tint=Color(0xFFAD852C))}
                                            }
                                        }
                                    }
                                    if(visible.isEmpty())item{Text("لا توجد سور مطابقة.",color=p139Green)}
                                }
                                TextButton(onClick=onAdvanced,modifier=Modifier.fillMaxWidth()){Text("القوائم المحفوظة والتكرار والاختيار المتقدم",fontSize=12.sp,color=p139Green)}
                            }
                            P139ListenKind.JUZ,P139ListenKind.HIZB->{
                                val limit=if(kind==P139ListenKind.JUZ)30 else 60
                                val label=if(kind==P139ListenKind.JUZ)"الجزء" else "الحزب"
                                Text("اختر "+label,color=p139Green,fontWeight=FontWeight.Bold)
                                LazyColumn(Modifier.weight(1f).fillMaxWidth(),verticalArrangement=Arrangement.spacedBy(5.dp)){
                                    items((1..limit).toList(),key={it}){n->
                                        Surface(onClick={number=n},shape=RoundedCornerShape(12.dp),
                                            color=if(n==number)Color(0xFFE4F1E9)else Color.White,border=BorderStroke(1.dp,p139Edge)){
                                            Row(Modifier.fillMaxWidth().padding(5.dp),verticalAlignment=Alignment.CenterVertically){
                                                RadioButton(selected=n==number,onClick={number=n})
                                                Text(label+" "+n,Modifier.weight(1f),fontSize=16.sp,color=p139Green)
                                            }
                                        }
                                    }
                                }
                            }
                            P139ListenKind.PAGES->{
                                Text("حدد الصفحتين من المصحف (1–604)",fontWeight=FontWeight.Bold,color=p139Green)
                                Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(8.dp)){
                                    OutlinedTextField(first,{first=p139Digits(it)},modifier=Modifier.weight(1f),label={Text("من صفحة")},
                                        keyboardOptions=KeyboardOptions(keyboardType=KeyboardType.Number),singleLine=true)
                                    OutlinedTextField(last,{last=p139Digits(it)},modifier=Modifier.weight(1f),label={Text("إلى صفحة")},
                                        keyboardOptions=KeyboardOptions(keyboardType=KeyboardType.Number),singleLine=true)
                                }
                                if(p139ValidPages(a,b))Text("عدد الصفحات: "+(b-a+1),color=p139Green,fontSize=14.sp)
                                else Text("أدخل نطاقًا صحيحًا بالترتيب من 1 إلى 604.",color=Color(0xFF9C4F16),fontSize=13.sp)
                                Spacer(Modifier.weight(1f))
                            }
                        }
                    }
                    Surface(color=Color.White,shadowElevation=4.dp){
                        Column(Modifier.fillMaxWidth().padding(12.dp),verticalArrangement=Arrangement.spacedBy(6.dp)){
                            Text("طريقة الاستماع",fontWeight=FontWeight.Bold,color=p139Green)
                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)){
                                P139ScopeTile("استماع عادي",!follow,Modifier.weight(1f)){follow=false}
                                P139ScopeTile("مع المصحف",follow,Modifier.weight(1f),supports){follow=true}
                            }
                            Text(if(!supports && exact)"اختر قارئًا يدعم تلاوة الآيات لتشغيل هذا النطاق." else if(!supports)"التظليل غير متاح لهذا القارئ." else if(follow)"تُفتح صفحة الآية تلقائيًا وتتبع التلاوة." else "استماع دون فتح المصحف.",fontSize=12.sp,color=p139Green)
                            Button(enabled=valid,onClick={onStart(P139ListenChoice(kind,selected.sorted(),number,a,b,follow))},
                                modifier=Modifier.fillMaxWidth().heightIn(min=48.dp),shape=RoundedCornerShape(13.dp),
                                colors=ButtonDefaults.buttonColors(containerColor=p139Green)){
                                Icon(Icons.Rounded.PlayArrow,null)
                                Spacer(Modifier.width(5.dp))
                                Text(if(follow)"ابدأ وافتح المصحف" else "ابدأ الاستماع",fontWeight=FontWeight.Bold,fontSize=16.sp)
                            }
                        }
                    }
                }
            }
        }
    }
}
@Composable
private fun P139ScopeTile(label:String,selected:Boolean,modifier:Modifier,enabled:Boolean=true,onClick:()->Unit){
    Surface(onClick=onClick,enabled=enabled,modifier=modifier.heightIn(min=44.dp),shape=RoundedCornerShape(11.dp),
        color=if(selected)p139Green else Color.White,border=BorderStroke(1.dp,if(selected)p139Green else p139Edge)){
        Box(Modifier.padding(horizontal=5.dp,vertical=10.dp),contentAlignment=Alignment.Center){
            Text(label,color=if(selected)Color.White else if(enabled)p139Green else Color.Gray,fontWeight=FontWeight.Bold,fontSize=13.sp)
        }
    }
}
