"use strict";
const byId = id => document.getElementById(id);
const question = byId("question"), answer = byId("answer"), submit = byId("submit");
const sources = byId("sources"), trace = byId("trace");
function node(tag, text, className) {
  const e = document.createElement(tag); e.textContent = text;
  if (className) e.className = className; return e;
}
fetch("/health").then(r => r.json()).then(r => {
  byId("mode").textContent = r.mode === "local-extractive" ? "Local • TF-IDF extrativo" : "OCI • RAG";
}).catch(() => { byId("mode").textContent = "API indisponível"; });
document.querySelectorAll("[data-question]").forEach(b => b.addEventListener("click", () => {
  question.value = b.dataset.question; question.focus();
}));
byId("form").addEventListener("submit", async ev => {
  ev.preventDefault(); submit.disabled = true; submit.textContent = "Consultando…";
  answer.textContent = "Buscando evidências…"; sources.textContent = ""; trace.textContent = "";
  try {
    const r = await fetch("/ask", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({question:question.value,top_k:Number(byId("topk").value)})});
    if (!r.ok) throw new Error("Não foi possível consultar a API. Verifique o ambiente.");
    const d = await r.json();
    const flags = {answered:"Respondido",abstained:"Evidência insuficiente",blocked:"Bloqueado"};
    answer.replaceChildren(node("strong",flags[d.status] || d.status,"status"),node("p",d.answer));
    for(const [key,val] of Object.entries({"Modo":d.mode,"Estado":flags[d.status],"Latência":d.elapsed_ms+" ms","Recuperados":d.retrieved,"Request ID":d.request_id,"Corpus":d.corpus_version.slice(0,12)})) {
      const row=node("div","","metric");row.append(node("span",key),node("strong",String(val)));trace.append(row);
    }
    if (!d.sources.length) sources.textContent = "Nenhuma fonte foi citada.";
    d.sources.forEach(s => {
      const item=node("div","","source");
      item.append(node("h3",s.title),node("code",s.id+" · "+s.source),node("p","Similaridade: "+s.score.toFixed(3)),node("p",s.excerpt));
      sources.append(item);
    });
  } catch(e) { answer.textContent=e.message; sources.textContent="Nenhuma fonte citada."; }
  finally { submit.disabled = false; submit.textContent = "Consultar"; }
});
