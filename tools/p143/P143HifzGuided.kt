package com.ab.khatma.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val edge=Color(0xFFDCD2BA)
private val warm=Color(0xFFFFFDF7)
@Composable
internal fun P143SetupCard(title:String,content:@Composable ColumnScope.()->Unit){
    Surface(Modifier.fillMaxWidth(),shape=RoundedCornerShape(14.dp),color=Color.White,border=BorderStroke(1.dp,edge)){
        Column(Modifier.padding(10.dp),verticalArrangement=Arrangement.spacedBy(5.dp)){
            Text(title,fontWeight=FontWeight.Bold,fontSize=17.sp,color=P61Green)
            content()
        }
    }
}
@Composable
internal fun P143Choice(title:String,subtitle:String,selected:Boolean,onClick:()->Unit){
    Surface(onClick=onClick,modifier=Modifier.fillMaxWidth(),shape=RoundedCornerShape(12.dp),
        color=if(selected)Color(0xFFE1EFE3)else warm,border=BorderStroke(1.dp,if(selected)P61Green else edge)){
        Row(Modifier.padding(horizontal=8.dp,vertical=4.dp),verticalAlignment=Alignment.CenterVertically){
            RadioButton(selected=selected,onClick=onClick)
            Column(Modifier.weight(1f)){
                Text(title,fontSize=18.sp,fontWeight=FontWeight.Bold,color=P61Green)
                Text(subtitle,fontSize=13.sp,color=P61Ink)
            }
        }
    }
}
@Composable
internal fun ColumnScope.P143GuidedPane(text:String,ayah:Int,position:Int,total:Int,confirmed:Int,hidden:Boolean,
    marked:Boolean,loading:Boolean,playing:Boolean,paused:Boolean,repeat:Int,repeatIndex:Int,note:String?,
    onPlay:()->Unit,onRepeat:()->Unit,onHide:()->Unit,onTasmee:()->Unit,onReview:()->Unit,
    onPrevious:()->Unit,onNext:()->Unit,onSkip:()->Unit){
    Column(Modifier.fillMaxWidth().padding(horizontal=12.dp,vertical=7.dp),verticalArrangement=Arrangement.spacedBy(5.dp)){
        Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween){
            Text("الآية "+p61Digits(ayah),color=P61Green,fontSize=17.sp,fontWeight=FontWeight.Bold)
            Text(p61Digits(position)+" من "+p61Digits(total),color=P61Green,fontSize=16.sp)
        }
        LinearProgressIndicator(progress={confirmed.toFloat()/total.coerceAtLeast(1)},modifier=Modifier.fillMaxWidth(),color=P61Green)
    }
    Surface(modifier=Modifier.weight(1f).fillMaxWidth().padding(horizontal=7.dp),shape=RoundedCornerShape(14.dp),color=warm,border=BorderStroke(1.dp,edge)){
        Box(Modifier.fillMaxSize(),contentAlignment=Alignment.Center){
            Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(horizontal=13.dp,vertical=16.dp),
                horizontalAlignment=Alignment.CenterHorizontally,verticalArrangement=Arrangement.spacedBy(8.dp)){
                if(hidden){
                    Text("سمّع الآية من ذاكرتك",fontSize=25.sp,fontWeight=FontWeight.Bold,color=P61Green,textAlign=TextAlign.Center)
                    TextButton(onClick=onHide){Text("إظهار الآية",fontSize=18.sp)}
                }else{
                    Text(text,modifier=Modifier.fillMaxWidth(),style=TextStyle(fontFamily=P61Amiri,
                        fontSize=if(text.length>350)27.sp else 32.sp,lineHeight=if(text.length>350)49.sp else 57.sp,
                        textDirection=TextDirection.Rtl,textAlign=TextAlign.Center,color=P61Ink))
                    Text("﴿"+p61Digits(ayah)+"﴾",fontSize=19.sp,color=P61Gold)
                }
            }
        }
    }
    Column(Modifier.fillMaxWidth().padding(horizontal=10.dp,vertical=6.dp),verticalArrangement=Arrangement.spacedBy(5.dp)){
        note?.let{Text(it,color=P61Wrong,fontSize=13.sp)}
        if(loading)LinearProgressIndicator(Modifier.fillMaxWidth())
        if(repeatIndex>0)Text("التكرار "+p61Digits(repeatIndex)+" من "+p61Digits(repeat),color=P61Green,fontSize=13.sp)
        Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)){
            Button(onClick=onPlay,enabled=!loading,modifier=Modifier.weight(1f).heightIn(min=48.dp),
                shape=RoundedCornerShape(12.dp),colors=ButtonDefaults.buttonColors(containerColor=P61Green)){
                Text(if(loading)"تحميل..." else if(playing)"إيقاف" else if(paused)"استكمال" else "استمع وكرر",fontSize=16.sp,fontWeight=FontWeight.Bold)
            }
            OutlinedButton(onClick=onHide,modifier=Modifier.weight(1f).heightIn(min=48.dp),shape=RoundedCornerShape(12.dp)){
                Text(if(hidden)"إظهار الآية" else "إخفاء الآية",fontSize=16.sp)
            }
        }
        Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)){
            OutlinedButton(onClick=onRepeat,enabled=!loading,modifier=Modifier.weight(1f).heightIn(min=46.dp)){Text("كرر تاني",fontSize=15.sp)}
            Button(onClick=onTasmee,modifier=Modifier.weight(1f).heightIn(min=46.dp),colors=ButtonDefaults.buttonColors(containerColor=P61Green)){Text("سمّع الآية",fontSize=16.sp)}
        }
        Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(4.dp)){
            TextButton(onClick=onReview,modifier=Modifier.weight(1f)){Text(if(marked)"✓ للمراجعة" else "آية صعبة",fontSize=13.sp)}
            TextButton(onClick=onSkip,modifier=Modifier.weight(1f)){Text("راجع لاحقًا",fontSize=13.sp)}
        }
        Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)){
            OutlinedButton(onClick=onPrevious,enabled=position>1,modifier=Modifier.weight(1f).heightIn(min=48.dp)){Text("السابقة",fontSize=15.sp)}
            Button(onClick=onNext,modifier=Modifier.weight(2f).heightIn(min=48.dp),colors=ButtonDefaults.buttonColors(containerColor=P61Green)){
                Text(if(position==total)"حفظتها • إنهاء" else "حفظتها • التالية",fontWeight=FontWeight.Bold,fontSize=17.sp)
            }
        }
    }
}
@Composable
internal fun ColumnScope.P143Summary(confirmed:Int,total:Int,review:Int,guided:Boolean,onRepeat:()->Unit,onTasmee:()->Unit,onBack:()->Unit){
    Column(Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState()).padding(18.dp),
        horizontalAlignment=Alignment.CenterHorizontally,verticalArrangement=Arrangement.spacedBy(14.dp)){
        Text("أحسنت، بارك الله فيك",fontSize=26.sp,color=P61Green,fontWeight=FontWeight.Bold,textAlign=TextAlign.Center)
        Text("انتهت جلسة الحفظ",fontSize=18.sp,color=P61Ink)
        P143SetupCard("ملخص الجلسة"){
            Text("الآيات المختارة: "+p61Digits(total),fontSize=18.sp)
            if(guided){
                Text("أكدت حفظ: "+p61Digits(confirmed)+" آية",fontSize=18.sp,color=P61Green)
                Text("للمراجعة: "+p61Digits(review)+" آية",fontSize=18.sp)
                if(total-confirmed-review>0)Text("لم تؤكدها: "+p61Digits(total-confirmed-review),fontSize=16.sp)
                Text("التأكيد من اختيارك، وليس شهادة بإتقان الحفظ.",fontSize=12.sp,color=P61Ink)
            }
        }
        Button(onClick=onTasmee,modifier=Modifier.fillMaxWidth().heightIn(min=52.dp),colors=ButtonDefaults.buttonColors(containerColor=P61Green)){Text("سمّع المقطع كله",fontSize=18.sp)}
        OutlinedButton(onClick=onRepeat,modifier=Modifier.fillMaxWidth().heightIn(min=48.dp)){Text("كرر الجلسة",fontSize=17.sp)}
        OutlinedButton(onClick=onBack,modifier=Modifier.fillMaxWidth().heightIn(min=48.dp)){Text("الرجوع لتجهيز الحفظ",fontSize=17.sp)}
    }
}
