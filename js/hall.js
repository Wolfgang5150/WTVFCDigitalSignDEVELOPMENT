(()=>{'use strict';
for(const box of document.querySelectorAll('[data-hall-gallery]')){
 const key=box.dataset.hallGallery;
 const controls=document.querySelector('[data-hall-controls="'+key+'"]');
 const count=controls?.querySelector('.hall-slide-count');
 let slides=Array.from(box.querySelectorAll('[data-slide]')), i=0;
 function show(n){if(!slides.length)return;i=(n+slides.length)%slides.length;slides.forEach((el,j)=>{el.hidden=j!==i});if(count)count.textContent=(i+1)+' / '+slides.length;if(controls)controls.hidden=slides.length<2;}
 controls?.addEventListener('click',e=>{const b=e.target.closest('[data-step]');if(b)show(i+Number(b.dataset.step));});
 show(0);
 fetch('../data/hall-photos.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error('Gallery unavailable');return r.json()}).then(data=>{
 const items=Array.isArray(data[key])?data[key].filter(x=>x&&typeof x.src==='string'&&typeof x.caption==='string'&&x.src.startsWith('../assets/images/')&&!x.src.slice(3).includes('..')):[];
 if(!items.length)return;
 const next=items.map((item,j)=>{const f=document.createElement('figure'),img=document.createElement('img'),cap=document.createElement('figcaption');f.dataset.slide=j;img.src=item.src;img.alt=item.caption;img.loading=j===0?'eager':'lazy';cap.textContent=item.caption;f.append(img,cap);return f;});
 box.replaceChildren(...next);box.classList.remove('empty');slides=next;show(i);
 }).catch(()=>{/* bundled HTML gallery remains usable */});
}
})();
