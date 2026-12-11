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
 log('app rendered',txt().includes('Complaint Predictor')&&txt().includes('ILLUSTRATIVE DATA'));
 log('overview: crisp, no events',txt().includes('Product design driver')&&txt().includes('5–7 year terms complain')&&txt().includes('Other single drivers')&&txt().includes('Together, they compound')&&!txt().includes('complaint events')&&!txt().includes('Key insights'));
 log('overview: short term is the risky one',/5–7 yr\s*3\.3%/.test(txt())&&/11–15 yr\s*1\.5%/.test(txt()));
 click(byText('button','Drivers'));await sleep(400);
 log('drivers: two views only',txt().includes('One factor at a time')&&txt().includes('Combine factors')&&!txt().includes('Check the mix')&&!txt().includes('Where to start'));
 log('one factor: no service group',['Customer','Affordability','Product','Sales'].every(x=>txt().includes(x))&&!txt().includes('Welcome call')&&!$('button').some(b=>b.textContent.trim()=='Service'));
 log('one factor: customer cards',['Age','Region','City tier','Annual income','Customer type','Language'].every(x=>txt().includes(x))&&txt().includes('Highest in customer'));
 for(const [f,k] of [['Affordability','Premium vs income'],['Product','Premium term'],['Sales','Sale timing']]){click(byText('button',f));await sleep(200);log('family '+f,txt().includes(k)&&txt().includes('Highest in '+f.toLowerCase()))}
 click(byText('button','Product'));await sleep(150);log('term: 5–7 yr highest',/5–7 yr\s*3\.3%/.test(txt()));
 const bar=$('button').find(b=>b.textContent.startsWith('Cash or cheque'));click(bar);await sleep(400);
 log('click a bar opens combine view with it',txt().includes('Or build your own')&&txt().includes('Cash or cheque')&&txt().includes('Add another factor'));
 click(byText('button','Customer •')||byText('button','Customer'));await sleep(200);
 click($('button').find(b=>b.textContent.trim()=='60+'));await sleep(250);log('add a second factor',txt().includes('Together')&&txt().includes('What would help'));
 click(byText('button','Start over'));await sleep(250);
 log('combine: top 3 cards',$('button').filter(b=>/^#\d/.test(b.textContent.trim())).length==3&&txt().includes('Together'));
 click($('button').filter(b=>/^#2/.test(b.textContent.trim()))[0]);await sleep(250);log('select top combo 2',txt().includes('Test actions'));
 click(byText('button','Sales'));await sleep(150);click($('button').find(b=>b.textContent.trim()=='Quarter-end sale'));await sleep(250);log('toggle a sales chip',txt().includes('Quarter-end sale'));
 click(byText('button','See the data'));await sleep(500);log('res -> evidence',txt().includes('By driver')&&txt().includes('Data used'));
 log('evidence: drivers listed',['Premium term','Premium vs income','Payment mode','Who the customer is','How it was sold','What customers complain about'].every(x=>txt().includes(x)));
 log('evidence: data used chips',txt().includes('Policy extract')&&txt().includes('Complaint log')&&txt().includes('50,000 policies'));
 log('evidence: term table observed',txt().includes('5–7 yr')||txt().includes('PPT 5–7 years'));
 for(const [d,k] of [['Premium vs income','20%+ of income'],['Payment mode','Cash or cheque'],['Who the customer is','Age 60+'],['How it was sold','Bancassurance'],['What customers complain about','Complaint theme']]){click($('button').find(b=>b.textContent.includes(d)&&b.textContent.includes('×')||b.textContent.includes(d)&&b.textContent.length<90));await sleep(250);log('evidence '+d,txt().includes(k))}
 click(byText('button','Source data'));await sleep(200);for(const t of ['Complaint records','NPS responses','Product documents','Customer journey']){click(byText('button',t));await sleep(150);log('source '+t,true)}
 for(const n of ['Overview','Risk Analysis','Actionables','Saved','＋ New']){const b=byText('button',n);if(!b){log('nav '+n,false);continue}click(b);await sleep(250);log('nav '+n+' renders',errs.length==0&&w.document.querySelector('#root').textContent.length>300)}
 click(byText('button','Risk Analysis'));await sleep(200);click(byText('button','Explore combinations'));await sleep(200);log('risk -> drivers link',txt().includes('Combine factors'));
 click(byText('button','Overview'));await sleep(200);click(byText('button','Explore drivers'));await sleep(200);log('overview -> drivers',txt().includes('One factor at a time'));
 click(byText('button','＋ New'));await sleep(200);log('new analysis',txt().includes('Upload F&U'));
 console.log(errs.length?'ERRORS:\n'+errs.join('\n'):'no runtime errors');process.exit(0)})();
