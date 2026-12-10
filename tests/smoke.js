const {JSDOM,VirtualConsole}=require('jsdom');const fs=require('fs'),path=require('path');
let html=fs.readFileSync(path.join(__dirname,'..','index.html'),'utf8');
const map={'react.production.min.js':'react/umd/react.production.min.js','react-dom.production.min.js':'react-dom/umd/react-dom.production.min.js','htm.umd.js':'htm/dist/htm.umd.js'};
const lib=k=>fs.readFileSync(path.join(__dirname,'node_modules',map[k]),'utf8');
html=html.replace(/<script src="[^"]*react@18[^"]*react\.production\.min\.js"><\/script>/,()=>'<script>'+lib('react.production.min.js')+'</script>').replace(/<script src="[^"]*react-dom@18[^"]*"><\/script>/,()=>'<script>'+lib('react-dom.production.min.js')+'</script>').replace(/<script src="[^"]*htm[^"]*"><\/script>/,()=>'<script>'+lib('htm.umd.js')+'</script>').replace(/<script src="https:\/\/(cdn\.tailwindcss|cdnjs)[^"]*"><\/script>/g,'');

const errs=[];const vc=new VirtualConsole();vc.on('jsdomError',e=>errs.push('jsdomError: '+(e.detail&&e.detail.stack||e.message).split('\n').slice(0,9).join(' | ')));vc.on('error',e=>errs.push('console.error: '+String(e&&e.stack||e).slice(0,700)));
const dom=new JSDOM(html,{runScripts:'dangerously',virtualConsole:vc,pretendToBeVisual:true,url:'https://example.com/'});
const w=dom.window;w.HTMLElement.prototype.scrollIntoView=function(){};w.claude={use:async()=>null};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const $=(sel)=>[...w.document.querySelectorAll(sel)];
const click=(el)=>{if(!el)throw new Error('missing element');el.dispatchEvent(new w.MouseEvent('click',{bubbles:true}))};
const byText=(tag,t)=>$(tag).find(e=>e.textContent.trim().startsWith(t));
const txt=()=>w.document.querySelector('#root').textContent;
process.on('uncaughtException',e=>{console.log('EXC',e.message);console.log(errs.join('\n'));process.exit(1)});
(async()=>{await sleep(4500);
 const log=(m,ok)=>(errs.length&&!log.seen&&(log.seen=1,console.log('ERRORS FIRST SEEN BEFORE: '+m)),console.log((ok?'PASS ':'FAIL ')+m));
 const sel=(i)=>$('main select')[i],setSel=(el,v)=>{el.value=String(v);el.dispatchEvent(new w.Event('change',{bubbles:true}))};
 log('app rendered',txt().includes('Complaint Predictor')&&txt().includes('ILLUSTRATIVE DATA'));
 click(byText('button','Drivers'));await sleep(400);
 log('drivers hero names a cohort and a lever',txt().includes('Biggest driver')&&txt().includes('Lever ·')&&/\d\.\d×/.test(txt()));
 log('step2 default shows hotspots + detail with levers',txt().includes('Combinations')&&txt().includes('Hidden')&&txt().includes('Low-risk')&&txt().includes('Together')&&txt().includes('Levers')&&txt().includes('Association, not proof'));
 log('hotspot rows name a persona and use 3-factor mixes',$('button').filter(b=>b.textContent.includes('policies')&&b.textContent.includes('×')).length>=5);
 for(const f of ['Hidden','Single factors','Low-risk','Combinations']){click(byText('button',f));await sleep(150);log('filter: '+f,$('button').filter(b=>b.textContent.includes(' policies')).length>=4)}
  click(byText('button','Hidden'));await sleep(150);
 click($('button').find(b=>b.textContent.includes(' policies')&&b.textContent.includes('Hidden')));await sleep(250);log('select a hidden cohort',txt().includes('Hidden: no single factor'));
 click(byText('button','Break down'));await sleep(200);log('break down tab',txt().includes('Break it down by'));
 click(byText('button','Why'));await sleep(200);log('why tab',txt().includes('Start with')&&txt().includes('hypothesis to test'));
 click(byText('button','Levers'));await sleep(200);
 click(byText('button','Cohort map'));await sleep(250);log('cohort map renders',$('svg circle').length>=30&&txt().includes('Bubble size'));
 click($('svg g.cursor-pointer')[0]);await sleep(200);log('map click selects',txt().includes('Together')||txt().includes('Break down'));
 click(byText('button','Hotspots'));await sleep(150);click(byText('button','Low-risk'));await sleep(150);click($('button').find(b=>b.textContent.includes(' policies')));await sleep(200);log('low-risk cohort selectable',txt().includes('Levers'));
 click(byText('button','1One factor'));await sleep(200);log('step1 customer family',['Age','Region','City tier','Annual income','Customer type','Language'].every(x=>txt().includes(x))&&txt().includes('Click any bar'));
 for(const [f,k] of [['Affordability','Premium vs income'],['Product','Payment mode'],['Sales','Sale timing'],['Service','Welcome call']]){click(byText('button',f));await sleep(150);log('step1 family '+f,txt().includes(k))}
 click(byText('button','Product'));await sleep(100);
 const pbar=$('button').find(b=>b.textContent.startsWith('11–15 yr')&&b.textContent.includes('%')&&b.textContent.length<24);
 click(pbar);await sleep(500);log('clicking a bar jumps to step 2 with single-factor detail',txt().includes('Levers')&&!txt().includes('Stronger together')&&!txt().includes('About what each factor'));
 click(byText('button','3Check the mix'));await sleep(200);log('step3',txt().includes('Hold constant')&&txt().includes('Gap, 11–15'));
 for(const [b,t] of [['Channel','same channel mix'],['Customer','same customer mix'],['Affordability','share of income'],['Service','same service mix']]){click(byText('button',b));await sleep(200);log('step3 '+b,txt().includes(t))}
 click(byText('button','2Find segments'));await sleep(200);
 click(byText('button','Heatmap'));await sleep(200);log('heatmap',txt().includes('Rows')&&txt().includes('Columns')&&txt().includes('Click a cell'));
 const cellBtn=$('button[title*="Not reached"]')[0];click(cellBtn);await sleep(250);log('heatmap cell select shows detail',txt().includes('Not reached')&&txt().includes('Levers'));
 setSel(sel(0),1);await sleep(200);log('heatmap re-axis (region rows)',txt().includes('North'));
 click(byText('button','Build your own'));await sleep(200);log('builder',txt().includes('Try')&&txt().includes('Mix factors'));
 click(byText('button','Seniors'));await sleep(250);log('preset selects cohort',txt().includes('Cash or cheque')&&txt().includes('Not reached')&&txt().includes('Together'));
 click(byText('button','Service'));await sleep(150);click($('button').find(b=>b.textContent.trim()=='Not on the app'));await sleep(200);log('toggle a service chip',txt().includes('Not on the app'));
 click(byText('button','4Where to start'));await sleep(200);log('step4',txt().includes('Test in the cascade')&&['Product','Sales','Servicing','Recovery'].every(x=>txt().includes(x))&&txt().includes('early query'));
 click($('button').filter(b=>b.textContent.trim()=='Open')[0]);await sleep(300);log('action opens its cohort',txt().includes('Levers'));
 for(const n of ['Overview','Risk Analysis','Actionables','Evidence','Saved','＋ New']){const b=byText('button',n);if(!b){log('nav '+n,false);continue}click(b);await sleep(250);log('nav '+n+' renders',errs.length==0&&w.document.querySelector('#root').textContent.length>300)}
 click(byText('button','Risk Analysis'));await sleep(200);click(byText('button','Explore combinations'));await sleep(200);log('risk -> drivers link',txt().includes('Biggest driver'));
 click(byText('button','Overview'));await sleep(200);log('overview combo insight',txt().includes("It's the combination, not one factor"));
 click(byText('button','Evidence'));await sleep(200);click(byText('button','Policy and cohort data'));await sleep(100);
 click(byText('button','Customers'));await sleep(150);click(byText('button','Annual income'));await sleep(150);log('evidence annual income cut',txt().includes('Income under ₹5L'));
 click(byText('button','Profile (50)'));await sleep(200);log('evidence profile cut',txt().includes('30–39 · First-time')&&txt().includes('reconciles'));
 click(byText('button','Service'));await sleep(150);click(byText('button','Welcome call'));await sleep(150);log('evidence welcome call cut',txt().includes('Not reached')&&txt().includes('reconciles'));
 click(byText('button','Affordability'));await sleep(150);click(byText('button','Premium vs income'));await sleep(150);log('evidence affordability cut',txt().includes('20%+ of income')&&txt().includes('reconciles'));
 click(byText('button','＋ New'));await sleep(200);log('new analysis',txt().includes('Upload F&U'));
 console.log(errs.length?'ERRORS:\n'+errs.join('\n'):'no runtime errors');process.exit(0)})();
