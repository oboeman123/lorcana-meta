(function(){
var DM=localStorage.getItem('detail-v1')||'simple';function setDM(m){DM=m;localStorage.setItem('detail-v1',m);document.body.classList.toggle('simple',m==='simple');document.body.classList.toggle('deep',m==='deep');document.querySelectorAll('.dm button').forEach(function(b){b.classList.toggle('on',b.dataset.d===m)});window.dispatchEvent(new Event('detailchange'))}
document.querySelectorAll('.dm button').forEach(function(b){b.onclick=function(){setDM(b.dataset.d)}});setDM(DM);
const here=location.pathname.split('/').pop()||'index.html';
const PR=['mulligan.html','playbook.html','matchday.html','replays.html'];document.querySelectorAll('.nav a,.menu a,.btab a').forEach(a=>{if(a.getAttribute('href')===here||(PR.includes(here)&&a.getAttribute('href')==='journal.html')){a.classList.add('on');const d=a.closest('.dd');if(d)d.classList.add('on')}});
document.addEventListener('click',e=>{document.querySelectorAll('.dd[open]').forEach(d=>{if(!d.contains(e.target))d.removeAttribute('open')})});
document.querySelectorAll('.dd').forEach(d=>d.addEventListener('toggle',()=>{if(d.open)document.querySelectorAll('.dd[open]').forEach(o=>{if(o!==d)o.removeAttribute('open')})}));
function stack(root){root.querySelectorAll('table:not(.nw):not(.st)').forEach(t=>{if(document.getElementById('rbar'))return;const hr=[...t.rows].find(r=>r.querySelector('th'));if(!hr)return;const hs=[...hr.cells].map(c=>c.textContent.trim());if(hs.length<4)return;t.classList.add('st');hr.classList.add('hd');[...t.rows].forEach(r=>{if(r===hr)return;[...r.cells].forEach((c,i)=>{if(hs[i])c.setAttribute('data-l',hs[i])})})})}
function wrap(root){stack(root);root.querySelectorAll('table').forEach(t=>{if(t.parentElement.classList.contains('tw'))return;const w=document.createElement('div');w.className='tw';t.parentNode.insertBefore(w,t);w.appendChild(t)})}
wrap(document);new MutationObserver(m=>{wrap(document)}).observe(document.body,{childList:true,subtree:true});
const dr=document.getElementById('drop');if(dr){['dragenter','dragover'].forEach(ev=>dr.addEventListener(ev,()=>dr.classList.add('over')));['dragleave','drop'].forEach(ev=>dr.addEventListener(ev,()=>dr.classList.remove('over')))}
})();
window.INK={amber:'#f2b134',amethyst:'#9b6bd1',emerald:'#2fa86a',ruby:'#d8434f',sapphire:'#3f86d6',steel:'#8a96a3'};
window.dots=c=>'<span class="dots">'+(c||[]).map(x=>`<i style="background:${INK[x]||'#888'}"></i>`).join('')+'</span>';
