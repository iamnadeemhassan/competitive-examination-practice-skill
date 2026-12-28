// Offline runner pure logic and simulated DOM event test. No external packages required.
const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict'),path=require('path');
const html=fs.readFileSync(path.join(__dirname,'../skills/competitive-exam/assets/quiz-runner.html'),'utf8');
const code=html.split('<script>')[1].split('</script>')[0];
const data={version:1,set_id:'demo',title:'Demo',duration_seconds:60,items:[
  {id:'q1',prompt:'বাংলা প্রশ্ন',options:{A:'1',B:'2'}},
  {id:'q2',prompt:'English question',options:{A:'yes',B:'no'}}]};
const pure=vm.createContext({});
vm.runInContext(code.split('// END PURE FUNCTIONS')[0],pure);
assert.equal(pure.validatePayload(data).items.length,2);
assert.throws(()=>pure.validatePayload({...data,items:[data.items[0],data.items[0]]}));
assert.throws(()=>pure.validatePayload({...data,items:[{...data.items[0],answer:'A'}]}));
assert.throws(()=>pure.validatePayload({...data,duration_seconds:0}));
assert.equal(pure.timeState(1000,60,61000).expired,true);
assert.equal(pure.timeState(1000,60,30001).remaining,31);
assert.equal(pure.timeState(1000,null,30100).elapsed,29);
const payload=pure.submission(data,new Map([['q1','A'],['q2','invalid']]),1000,80000);
assert.equal(payload.elapsed_seconds,60);
assert.equal(payload.answers.q1,'A');assert.equal(payload.answers.q2,null);
function harness(){
  let now=1000;const els=new Map();
  const node=()=>({hidden:false,value:'',textContent:'',children:[],attrs:{},disabled:false,append(b){this.children.push(b)},
    replaceChildren(){this.children=[]},setAttribute(k,v){this.attrs[k]=v},addEventListener(){},focus(){},select(){}});
  for(const m of html.matchAll(/id="([^"]+)"/g))els.set(m[1],node());
  for(const id of ['ready','exam','confirm','receipt'])els.get(id).hidden=true;
  const ctx=vm.createContext({document:{getElementById:id=>els.get(id),createElement:node,addEventListener(){}},
    Date:{now:()=>now},setInterval:()=>1,clearInterval(){},setTimeout(){},navigator:{},URL:{},Blob:function(){}});
  vm.runInContext(code,ctx);
  const el=id=>els.get(id),click=id=>el(id).onclick();
  el('payload').value=JSON.stringify(data);click('load');assert(!el('ready').hidden);click('start');
  return {el,click,ctx,setNow:n=>{now=n}};
}
let h=harness();h.el('choices').children[1].onclick();h.click('next');h.el('choices').children[0].onclick();h.click('clear');
h.click('prev');assert.equal(h.el('choices').children[1].attrs['aria-pressed'],'true');h.click('finish');
assert.match(h.el('confirmText').textContent,/1 answered, 1 skipped/);h.click('back');h.click('finish');h.click('submit');
let r=JSON.parse(h.el('result').value);assert.equal(r.answers.q1,'B');assert.equal(r.answers.q2,null);
assert.equal(r.set_id,'demo');assert(h.el('exam').hidden);assert(!h.el('receipt').hidden);
h=harness();h.el('choices').children[0].onclick();h.setNow(62000);vm.runInContext('tick()',h.ctx);
r=JSON.parse(h.el('result').value);assert.equal(r.elapsed_seconds,60);assert.equal(r.answers.q1,'A');assert.match(h.el('doneTitle').textContent,/Time expired/);
assert(h.el('exam').hidden);assert(!h.el('receipt').hidden);h.el('submit').onclick();assert.equal(JSON.parse(h.el('result').value).answers.q1,'A');
console.log('PASS: data, key exclusion, time, choice/skip/navigation, final receipt and expiry lock (simulated DOM).');
