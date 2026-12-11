(function(){
const here=location.pathname.split('/').pop()||'index.html';
document.querySelectorAll('.nav a,.menu a').forEach(a=>{if(a.getAttribute('href')===here){a.classList.add('on');const d=a.closest('.dd');if(d)d.classList.add('on')}});
document.addEventListener('click',e=>{document.querySelectorAll('.dd[open]').forEach(d=>{if(!d.contains(e.target))d.removeAttribute('open')})});
document.querySelectorAll('.dd').forEach(d=>d.addEventListener('toggle',()=>{if(d.open)document.querySelectorAll('.dd[open]').forEach(o=>{if(o!==d)o.removeAttribute('open')})}));
function wrap(root){root.querySelectorAll('table:not(.nw)').forEach(t=>{if(t.parentElement.classList.contains('tw'))return;const w=document.createElement('div');w.className='tw';t.parentNode.insertBefore(w,t);w.appendChild(t)})}
wrap(document);new MutationObserver(m=>{wrap(document)}).observe(document.body,{childList:true,subtree:true});
const dr=document.getElementById('drop');if(dr){['dragenter','dragover'].forEach(ev=>dr.addEventListener(ev,()=>dr.classList.add('over')));['dragleave','drop'].forEach(ev=>dr.addEventListener(ev,()=>dr.classList.remove('over')))}
})();
window.INK={amber:'#f2b134',amethyst:'#9b6bd1',emerald:'#2fa86a',ruby:'#d8434f',sapphire:'#3f86d6',steel:'#8a96a3'};
window.dots=c=>'<span class="dots">'+(c||[]).map(x=>`<i style="background:${INK[x]||'#888'}"></i>`).join('')+'</span>';
