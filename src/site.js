/* Space for the active table and a visible hint only when scrolling is needed. */
function tableHints(){
 document.querySelectorAll('main .scroll').forEach(el=>{
  if(el.scrollWidth>el.clientWidth+1) el.dataset.hint="Swipe or scroll to see more columns →";
  else delete el.dataset.hint;
 });
}
new MutationObserver(tableHints).observe(document.querySelector('main'),{childList:true});
addEventListener('resize',tableHints);
document.fonts.ready.then(tableHints);
