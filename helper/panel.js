const msg=document.querySelector('#msg'),go=document.querySelector('#go')
document.querySelector('#clear').onclick=async()=>{await chrome.storage.session.clear();window.close()}
async function setup(){
 const [tab]=await chrome.tabs.query({active:true,currentWindow:true})
 const url=new URL(tab.url)
 const capture=url.origin==='http://127.0.0.1:8765'
 const market=url.protocol==='https:'&&/(^|\.)(facebook|ebay|poshmark|depop|vinted)\.com$/.test(url.hostname)
 const {item}=await chrome.storage.session.get('item')
 if(!capture&&(!market||!item)){go.hidden=true;return}
 if(!capture)msg.textContent=item.title+' • $'+item.price+' • Check this is a new listing form before filling.'
 go.textContent=capture?'Capture open item':'Fill empty fields'
 go.onclick=async()=>{
 const [{result}]=await chrome.scripting.executeScript({target:{tabId:tab.id},args:[capture,item||null],func:(capture,item)=>{
 if(capture){
 const dialog=document.querySelector('#detail[open]')
 if(!dialog||dialog.querySelector('h2').textContent.includes('Sold'))return null
 return {title:dialog.querySelector('#title').value,description:dialog.querySelector('#description').value,price:dialog.querySelector('h2').textContent.slice(1).trim()}
 }
 const filled=[]
 for(const e of document.querySelectorAll('input,textarea')){
 if(!['text','number','textarea'].includes(e.type)||e.value||e.disabled||e.readOnly||!e.getClientRects().length)continue
 const labels=[e.name,e.placeholder,e.getAttribute('aria-label'),e.labels?.[0]?.innerText].map(x=>(x||'').trim().toLowerCase().replace(/[*:]/g,'').trim())
 for(let k of ['title','description','price']){
 if(!item[k]||filled.includes(k)||!labels.some(l=>[k,'listing '+k,'item '+k,k+' ($)'].includes(l)))continue
 if(e.maxLength>0&&item[k].length>e.maxLength)continue
 Object.getOwnPropertyDescriptor(Object.getPrototypeOf(e),'value').set.call(e,item[k])
 e.dispatchEvent(new Event('input',{bubbles:true}))
 e.dispatchEvent(new Event('change',{bubbles:true}))
 if(e.value)filled.push(k)
 break
 }
 }
 return filled
 }})
 if(capture){
 await chrome.storage.session.clear()
 if(result)await chrome.storage.session.set({item:result})
 msg.textContent=result?'Captured. Open the seller form next.':'Open an unsold item first.'
 }else msg.textContent=(result.length?'Filled '+result.join(', '):'No matching empty fields found.')+'. Check all fields and attach photos manually.'
 }
}
setup().catch(e=>msg.textContent=e.message)
