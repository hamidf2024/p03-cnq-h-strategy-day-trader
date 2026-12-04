(function(){
Array.prototype.forEach.call(document.querySelectorAll('.hm'),function(hm){
 var card=hm.parentNode;while(card&&!card.querySelector('.tipbox'))card=card.parentNode;if(!card)return;
 var tip=card.querySelector('.tipbox'),def=tip.textContent;
 function show(e){var c=e.target.closest?e.target.closest('.hm-c[data-tip]'):null;if(!c)return;
  tip.textContent=c.parentNode.querySelector('.hm-name').textContent+' \u00b7 '+c.getAttribute('data-tip');}
 hm.addEventListener('mouseover',show);hm.addEventListener('click',show);
 hm.addEventListener('mouseleave',function(){tip.textContent=def;});});
var fb=document.querySelectorAll('.fgrp button[data-g]'),rows=document.querySelectorAll('#score tbody tr'),sel={},fc=document.getElementById('fcount');
function apply(){var n=0;Array.prototype.forEach.call(rows,function(r){var ok=true;for(var g in sel){if(sel[g]&&r.getAttribute('data-'+g)!==sel[g])ok=false;}r.hidden=!ok;if(ok)n++;});
 if(fc)fc.textContent=n===rows.length?'':('Showing '+n+' of '+rows.length+' models');}
Array.prototype.forEach.call(fb,function(b){b.addEventListener('click',function(){var g=b.getAttribute('data-g');
 Array.prototype.forEach.call(document.querySelectorAll('.fgrp button[data-g="'+g+'"]'),function(x){x.setAttribute('aria-pressed',x===b?'true':'false');});
 sel[g]=b.getAttribute('data-v');apply();});});
})();
