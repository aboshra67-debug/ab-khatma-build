const { chromium } = require('playwright');
const assert=require('assert/strict');
const path=require('path');
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 const url='file://'+path.resolve(process.argv[2] || 'work/AB_Khatma_P156_VC183_CANDIDATE_SAFE_SOURCE/app/src/main/assets/p146/live.html');
 let count=0;
 for(const [width,height] of [[320,540],[360,620],[412,680],[480,800],[640,360]]){
 for(const teacher of [true,false]){
  const page=await browser.newPage({viewport:{width,height}});const errs=[];page.on('pageerror',e=>errs.push(e.message));await page.goto(url);
  await page.evaluate(teacher=>{
   window.P146Init(JSON.stringify({teacher,title:'مجموعة التحفيظ 1',members:[{id:'s1',name:'أحمد محمد'},{id:'s2',name:'مريم'},{id:'s3',name:'محمد'}],work:[],surahs:{1:'الفاتحة',2:'البقرة'},surahPages:{1:1,2:2}}));
  },teacher);
  assert.equal(await page.locator('#stageTabs button').count(),7);
  assert(await page.locator('#stageTabs').isVisible());
  await page.evaluate(()=>{running=true;$('setup').hidden=true;$('controls').hidden=false;$('mic').disabled=false;});
  const phases=['attendance','recite','explain','practice','questions','homework','report'];
  for(const phase of phases){
    await page.evaluate(({phase,teacher})=>{
      const c={phase,revision:1,page:phase==='recite'?(teacher?2:0):['explain','practice'].includes(phase)?2:0,teacher_name:'المعلمة',participants:[{id:'s1',name:'أحمد محمد',raised:true},{id:'s2',name:'مريم'}],active:'s1',queue:['s1'],pen:teacher?null:'s1',corrections:teacher?{s1:[]}:[],assignments:[]};
      if(teacher)roster(config.members.map(m=>({...m,online:true,raised:m.id==='s1'})));
      window.P154State({classroom:c,self_seat:teacher?null:'s1',scope:null});
    },{phase,teacher});
    assert(await page.locator('#participants').isVisible(),phase+' participants');
    assert(await page.locator('#stageToggle').isVisible());
    assert.equal(await page.locator('#stageTabs').isVisible(),false);
    assert.equal(await page.locator('#sharedPage').isVisible(),['explain','practice'].includes(phase)||(teacher&&phase==='recite'),phase+' page visibility');
    const metrics=await page.evaluate(()=>({footer:$('roomFooter').getBoundingClientRect(),content:$('lessonContent').getBoundingClientRect(),viewport:innerHeight,bodyScroll:document.body.scrollWidth,docWidth:innerWidth}));
    assert(metrics.footer.bottom<=height+1,JSON.stringify({width,height,teacher,phase,metrics}));
    assert(metrics.content.height>=60,JSON.stringify({width,height,teacher,phase,metrics}));
    assert(metrics.bodyScroll<=width+1);
    assert.equal(await page.locator('#stageNav').isVisible(),teacher);
    assert.equal(await page.locator('#penJump').isVisible(),['explain','practice'].includes(phase)||(teacher&&phase==='recite'));
    await page.locator('#stageToggle').click();
    assert(await page.locator('#stageTabs').isVisible());
    assert.equal(await page.locator('#stageTabs button').count(),7);
    await page.locator('#stageToggle').click();
    if(width===360&&height===620&&['attendance','recite','questions'].includes(phase))await page.screenshot({path:'room_qa/'+(teacher?'teacher':'student')+'-'+phase+'.png'});
    count++;
  }
  if(teacher){
    await page.evaluate(()=>{window.P154State({classroom:{phase:"questions",revision:2,page:0,teacher_name:"المعلمة",participants:[],queue:[],quiz:{id:"q",mode:"quick",shown:0,total:1,questions:[{prompt:"سؤال",options:["أ","ب"]}],closed:false}}})});
    assert(await page.locator('#stagePrev').isDisabled());
    assert(await page.locator('#stageNext').isDisabled());
    assert.equal(await page.locator('#stageTabs button:disabled').count(),6);
  }
  await page.evaluate(()=>{running=false;setup();window.P154Reset()});
  assert(!(await page.locator('body').evaluate(e=>e.classList.contains('in-lesson'))));
  assert(await page.locator('#stageTabs').isVisible());
  assert.deepEqual(errs,[]);

  await page.close();
 }
 }
 await browser.close();console.log('PASS',count,'phase/role/viewport combinations, preview, active layout, page visibility, stage lock and reset');
})().catch(e=>{console.error(e);process.exit(1)});
