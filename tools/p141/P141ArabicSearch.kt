package com.ab.khatma.ui.screens

/** Search-only spelling variants. The original QuranAyah text is never rewritten. */
internal object P141ArabicSearch {
    private val ignored=Regex("[\\u0610-\\u061A\\u064B-\\u065F\\u06D6-\\u06ED\\u08D3-\\u08FF\\u0640]")
    private val words=Regex("[\\p{L}\\u0670\\u064B-\\u065F\\u06D6-\\u06ED\\u0640]+")
    private fun letters(s:String)=s.map{when(it){
        'ٱ','أ','إ','آ'->'ا'
        'ى','ئ'->'ي'
        'ؤ'->'و'
        'ة'->'ه'
        else->it
    }}.joinToString("").filter{it.isLetter() && it!='ۥ' && it!='ۦ'}
    private fun variants(word:String):Set<String>{
        val raw=ignored.replace(word,"")
        val base=letters(raw)
        // Final alif maqsura + superscript alif is already a vowel letter.
        // The Quran's special spellings of prayer, alms and life use waw.
        val expanded=raw.replace("ىٰ","ى").replace("اٰ","ا")
            .replace("صلوٰ","صلا").replace("زكوٰ","زكا").replace("حيوٰ","حيا")
            .replace("ربوٰ","ربا").replace("تورىٰ","تورا").replace("مشكَوٰ","مشكا")
            .replace('ٰ','ا')
        val forms=listOf(base,letters(expanded),letters(raw.replace("ءا","ا").replace('ٰ','ا')),
            letters(raw.replace("ءا","ا")),letters(expanded.replace("ءا","ا")))
        return forms.flatMap{v->listOf(v,v.replace("ء",""),v.replace("ء","ا"))}.filter{it.isNotBlank()}.toSet()
    }
    fun tokens(text:String):List<Set<String>> = words.findAll(text).map{variants(it.value)}.filter{it.isNotEmpty()}.toList()
    fun matches(row:List<Set<String>>,query:List<Set<String>>):Boolean {
        if(query.isEmpty() || row.size<query.size)return false
        for(start in 0..row.size-query.size){
            if(query.indices.all{i->
                row[start+i].any{r->query[i].any{q->r==q ||
                    (i==query.lastIndex && q.length>=2 && r.startsWith(q))}}
            })return true
        }
        return false
    }
}
