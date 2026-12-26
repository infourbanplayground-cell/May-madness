import { createRequire } from 'module'; const {chromium}=createRequire(import.meta.url)('playwright');
const d=process.argv[2]; const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium'}); const p=await b.newPage({viewport:{width:1080,height:1350}});
await p.goto('file://'+d+'/portfolio.html'); await p.evaluate(()=>document.fonts.ready);
console.log(await p.evaluate(()=>{const o=[...document.fonts].map(f=>f.family+f.status);[...document.querySelectorAll('section')].forEach((s,i)=>{const B=s.getBoundingClientRect();for(const e of s.querySelectorAll('figure,p,h1,h2,li,.t,span')){const r=e.getBoundingClientRect();if(r.bottom>B.bottom-20||r.right>B.right-20||e.scrollWidth>e.clientWidth+1&&e.clientWidth)o.push(`p${i+1} ${e.tagName} ${e.innerText.slice(0,20)} ${Math.round(r.bottom-B.top)}`)}});return o.join('\n')}));
await p.pdf({path:d+'/HEADLINERS-portfolio.pdf',width:'1080px',height:'1350px',printBackground:true}); await b.close();
