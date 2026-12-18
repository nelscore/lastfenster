const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const nodes={},ctx={window:{},document:{querySelector:k=>nodes[k]??={}},location:{hash:''}}
for(const file of ['results','plants','finance','console'])vm.runInNewContext(fs.readFileSync('dashboard/'+file+'.js','utf8'),ctx)
function show(i,...inputs){
 ctx.location.hash='#'+i;ctx.render()
 for(const [key,x] of inputs)ctx.set(key,x)
 const html=nodes['#body'].innerHTML
 assert.ok(html.includes('<article>')&&!/NaN|undefined|Infinity/.test(html))
 return html
}
for(let i=0;i<9;i++)show(i)
for(let m=0;m<=12;m++)for(const i of [0,4,5,7])show(i,['month',m])
for(let p=0;p<50;p++)show(2,['plant',p])
assert.match(show(0,['month',0]),/66.537 €/)
assert.match(show(5),/2.774 €/)
assert.match(show(6),/-127.414 €/)
assert.match(show(6,['capital',100000]),/22.586 €/)
assert.match(show(7,['pv',0]),/690,8 t/)
const inv=require('./dashboard/finance.js')
assert.equal(inv(10,100,0,0,10,1).npv,0)
assert.equal(inv(-10,100,0,.1,10,1).irr,null)
assert.ok(Math.abs(inv(110,100,0,.1,1,1).irr-10)<1e-8)
console.log('PASS 9 pages, months, 50 profiles, finance scenarios and edge cases')
