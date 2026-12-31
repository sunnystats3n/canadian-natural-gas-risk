// Run the generated script against a minimal DOM and compare to Python's CSV.
const fs=require('node:fs'), assert=require('node:assert/strict');
const elements={};
global.document={getElementById(id){
 return elements[id]??={clientWidth:490,lastChild:{style:{}},value:({qa:10000,qh:-10000,span:0,win:6})[id]};
},querySelectorAll(){return []}};
global.window={};
const script=fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0];
const ui=new Function(script+';return {draw,ledger:()=>csv.split("\\n").slice(1).map(r=>r.split(","))}')();
const py=fs.readFileSync('ledger.csv','utf8').trim().split(/\r?\n/).slice(1);
assert.equal(ui.ledger().length,py.length);
ui.ledger().forEach((row,i)=>assert.deepEqual(row.slice(-3).map(Number),py[i].split(',').slice(-3).map(Number)));
for(const id of ['prices','vol','basis','stocks','pnl','equity']){
 assert.match(elements[id].innerHTML,/<svg/);
 assert.doesNotMatch(elements[id].innerHTML,/NaN|Infinity/);
}
elements.span.value=6;elements.win.value=12;elements.qa.value=elements.qh.value=0;
ui.draw();
assert.equal(ui.ledger().length,6);
assert.equal(Number(ui.ledger().at(-1).at(-2)),0);
elements.reset.onclick();
assert.equal(elements.qa.value,10000);
console.log('UI calculations match Python. Controls passed.');
