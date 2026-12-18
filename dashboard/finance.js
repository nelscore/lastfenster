function investment(gross,capital,opex,rate,years,realization){
 const annual=gross-(1-realization)*Math.abs(gross)-opex
 const pv=(r)=>Array.from({length:years},(_,i)=>annual/(1+r)**(i+1)).reduce((a,b)=>a+b,-capital)
 let lo=-.999999,hi=1
 if(annual>0){while(pv(hi)>0)hi*=2
 for(let i=0;i<90;i++){let mid=(hi+lo)/2;if(pv(mid)>0)lo=mid;else hi=mid}}
 return {annual,npv:pv(rate),irr:annual>0?100*hi:null,roi:100*(annual*years-capital)/capital,payback:annual>0?capital/annual:null}
}
if(typeof module!=='undefined')module.exports=investment
