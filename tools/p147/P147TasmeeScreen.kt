package com.ab.khatma.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.saveable.rememberSaveableStateHolder
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.ab.khatma.quran.QuranRepository

/** One Tasmee destination. Only the visible mode is composed, so switching to live
 * never leaves the self-recognition microphone or a second dialog alive. */
@Composable
internal fun P147TasmeeScreen(
    repo: QuranRepository,
    initialSurah:Int=1,
    initialFrom:Int=1,
    initialTo:Int?=null,
    initialOnline:Boolean=false,
    onClose:()->Unit,
    onHome:()->Unit,
){
    var online by rememberSaveable { mutableStateOf(initialOnline) }
    val holder=rememberSaveableStateHolder()
    CompositionLocalProvider(LocalLayoutDirection provides LayoutDirection.Rtl){
        if(online){
            P145CircleScreen(repo,onBack={online=false},onHome=onHome,onSelf={online=false})
        }else{
            holder.SaveableStateProvider("p147-self-setup"){
                P61TasmeeScreen(repo,initialSurah,initialFrom,initialTo,
                    onClose=onClose,onOnline={online=true},onHome=onHome)
            }
        }
    }
}

@Composable
internal fun P147TasmeeHeader(online:Boolean,onSelf:()->Unit,onOnline:()->Unit){
    Column(Modifier.fillMaxWidth(),verticalArrangement=Arrangement.spacedBy(8.dp)){
        Text("التسميع",fontSize=25.sp,fontWeight=FontWeight.ExtraBold,color=P61Green)
        Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(8.dp)){
            P147ModeTile("التسميع الذاتي","اختبر حفظك بنفسك",!online,onSelf,Modifier.weight(1f))
            P147ModeTile("التسميع أون لاين","مع المعلمة والحلقات",online,onOnline,Modifier.weight(1f))
        }
    }
}

@Composable
private fun P147ModeTile(title:String,subtitle:String,selected:Boolean,onClick:()->Unit,modifier:Modifier){
    Surface(modifier.selectable(selected=selected,role=Role.Tab,onClick=onClick),
        shape=RoundedCornerShape(14.dp),
        color=if(selected)P61Green else Color.White,
        border=BorderStroke(1.dp,if(selected)P61Green else Color(0xFFCFD9CC))){
        Column(Modifier.fillMaxWidth().heightIn(min=72.dp).padding(horizontal=6.dp,vertical=10.dp),
            horizontalAlignment=Alignment.CenterHorizontally,verticalArrangement=Arrangement.Center){
            Text(title,fontSize=15.sp,fontWeight=FontWeight.Bold,
                color=if(selected)Color.White else P61Green,textAlign=TextAlign.Center)
            Spacer(Modifier.height(3.dp))
            Text(subtitle,fontSize=11.sp,color=if(selected)Color(0xFFE6F1E9) else P61Ink.copy(alpha=.75f),
                textAlign=TextAlign.Center)
        }
    }
}

/** Compact scope choices: wrapping in two rows keeps all four options visible on small phones. */
@Composable
internal fun P147ScopeChoice(title:String,selected:Boolean,onClick:()->Unit,modifier:Modifier){
    Surface(modifier.selectable(selected=selected,role=Role.RadioButton,onClick=onClick),
        shape=RoundedCornerShape(10.dp),
        color=if(selected)Color(0xFFFFE8AC) else Color.White,
        border=BorderStroke(1.dp,if(selected)Color(0xFFB48B38) else Color(0xFFCFD9CC))){
        Box(Modifier.fillMaxWidth().heightIn(min=44.dp).padding(horizontal=6.dp,vertical=9.dp),
            contentAlignment=Alignment.Center){
            Text(title,fontWeight=if(selected)FontWeight.Bold else FontWeight.Medium,
                fontSize=14.sp,color=P61Ink,textAlign=TextAlign.Center)
        }
    }
}
