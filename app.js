const SCRAP_KEY="folktale_scrap_ids_v1",KEYWORDS=["구렁이","구렝이","구링이","뱀","이무기","용","지네","두꺼비","호랭이","호랑이"];
let allTales=[],onlyScrapped=false,scrappedIds=new Set(JSON.parse(localStorage.getItem(SCRAP_KEY)||"[]"));
const listEl=document.getElementById("taleList"),statusEl=document.getElementById("statusText"),searchEl=document.getElementById("searchInput"),
scrapFilterBtn=document.getElementById("scrapFilterBtn"),exportJsonBtn=document.getElementById("exportJsonBtn"),
fnPopup=document.getElementById("fnPopup"),fnPopupTitle=document.getElementById("fnPopupTitle"),fnPopupBody=document.getElementById("fnPopupBody"),fnCloseBtn=document.getElementById("fnCloseBtn");
const escapeHtml=s=>String(s||"").replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;");
const highlightKeywords=t=>t.replace(new RegExp(`(${KEYWORDS.map(k=>k.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")).join("|")})`,"g"),'<strong class="kw">$1</strong>');
function renderBody(tale){const raw=tale.body_for_web||tale["원문_정리본"]||"",notes=Array.isArray(tale.footnotes)?tale.footnotes:[],noteMap=new Map(notes.map(n=>[String(n.num),n.text]));
let html=escapeHtml(raw);const tokens=[];html=html.replace(/\[\[fn:(\d+)\]\]/g,(_,num)=>{const i=tokens.length;tokens.push({num,text:noteMap.get(String(num))||"각주 내용 없음"});return`@@FN_${i}@@`;});
html=highlightKeywords(html);return html.replace(/@@FN_(\d+)@@/g,(_,i)=>{const it=tokens[Number(i)];return`<button type="button" class="fn-btn" data-tale-id="${escapeHtml(tale.id)}" data-fn-num="${escapeHtml(it.num)}">(${escapeHtml(it.num)})</button>`;});}
function updateScrapUI(){localStorage.setItem(SCRAP_KEY,JSON.stringify([...scrappedIds]));scrapFilterBtn.textContent=`스크랩만 보기 (${scrappedIds.size})`;}
function renderList(){const q=(searchEl.value||"").trim().toLowerCase(),filtered=allTales.filter(t=>{const id=String(t.id??t.seq_no??"");if(onlyScrapped&&!scrappedIds.has(id))return false;if(!q)return true;
return[t.title||t["제목"]||"",t.summary||t["요약"]||"",t.body_for_web||t["원문_정리본"]||""].join(" ").toLowerCase().includes(q);});
statusEl.textContent=`표시 중: ${filtered.length}건 / 전체 ${allTales.length}건 (수동 검토본)`;listEl.innerHTML="";
filtered.forEach(tale=>{const id=String(tale.id??t.seq_no??""),saved=scrappedIds.has(id),title=tale.title||tale["제목"]||`설화 #${id}`,summary=tale.summary||tale["요약"]||"";
const el=document.createElement("article");el.className="tale-card";el.innerHTML=`<div class="tale-header"><h2>${escapeHtml(title)}</h2>
<button type="button" class="scrap-btn ${saved?"saved":""}" data-scrap-id="${escapeHtml(id)}">${saved?"스크랩됨":"스크랩"}</button></div>
<div class="meta">ID: ${escapeHtml(id)} · 검토상태: ${escapeHtml(tale.review_status||"manual_reviewed")}</div>
${summary?`<div class="summary">${escapeHtml(summary)}</div>`:""}<div class="body-text">${renderBody(tale)}</div>`;listEl.appendChild(el);});}
listEl.addEventListener("click",e=>{const sb=e.target.closest("[data-scrap-id]");if(sb){const id=sb.dataset.scrapId;scrappedIds.has(id)?scrappedIds.delete(id):scrappedIds.add(id);updateScrapUI();renderList();return;}
const fb=e.target.closest(".fn-btn");if(fb){const tale=allTales.find(t=>String(t.id??t.seq_no??"")===fb.dataset.taleId),note=(tale?.footnotes||[]).find(n=>String(n.num)===fb.dataset.fnNum);
fnPopupTitle.textContent=`각주 (${fb.dataset.fnNum})`;fnPopupBody.textContent=note?note.text:"각주 내용을 찾지 못했습니다.";fnPopup.classList.remove("hidden");}});
fnCloseBtn.addEventListener("click",()=>fnPopup.classList.add("hidden"));
document.addEventListener("keydown",e=>{if(e.key==="Escape")fnPopup.classList.add("hidden");});
searchEl.addEventListener("input",renderList);scrapFilterBtn.addEventListener("click",()=>{onlyScrapped=!onlyScrapped;scrapFilterBtn.classList.toggle("active",onlyScrapped);renderList();});
exportJsonBtn.addEventListener("click",()=>{const picked=allTales.filter(t=>scrappedIds.has(String(t.id??t.seq_no??"")));
const blob=new Blob([JSON.stringify(picked,null,2)],{type:"application/json"});const url=URL.createObjectURL(blob);const a=document.createElement("a");a.href=url;a.download="scrapped_tales.json";a.click();URL.revokeObjectURL(url);});
fetch("./data/tales_ready.json").then(r=>{if(!r.ok)throw new Error(`HTTP ${r.status}`);return r.json();})
.then(d=>{allTales=Array.isArray(d)?d:[];updateScrapUI();renderList();}).catch(err=>{statusEl.textContent=`데이터 로드 실패: ${err.message}`;});