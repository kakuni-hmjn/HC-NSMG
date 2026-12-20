// SPDX-License-Identifier: AGPL-3.0-only
"use strict";
const $ = id => document.getElementById(id);
const notice = message => { $("notice").textContent = message; };
async function api(path, method="GET", payload) {
  const response = await fetch("/api/v1/" + path, {
    method, headers: {"X-NSMG-Request":"1", "Content-Type":"application/json"},
    body: payload === undefined ? undefined : JSON.stringify(payload)
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Request failed");
  return data;
}
function cell(row, value, className="") {
  const el = row.insertCell(); el.textContent = value; el.className = className; return el;
}
function action(parent, label, fn) {
  const btn = document.createElement("button"); btn.type = "button"; btn.textContent = label;
  btn.addEventListener("click", async () => { btn.disabled = true; try { await fn(); } catch (e) { notice(e.message); } finally { btn.disabled = false; } });
  parent.append(btn);
}
async function refresh() {
  const [devices, events] = await Promise.all([api("devices"), api("audit")]);
  $("total").textContent = devices.length;
  for (const s of ["reachable","unreachable","unknown"]) $(s).textContent = devices.filter(d => d.status===s).length;
  $("devices").replaceChildren();
  if (!devices.length) { const c= $("devices").insertRow().insertCell(); c.colSpan=6; c.textContent="No devices registered."; }
  for (const d of devices) {
    const r=$("devices").insertRow();
    cell(r,d.name); cell(r,d.address); cell(r,d.kind+" / "+(d.vendor||"—"));
    cell(r,d.status+(d.latency_ms===null?"":" · "+d.latency_ms+" ms"),d.status);
    cell(r,d.checked_at||"—"); const actions=r.insertCell();
    if (d.port!==null) action(actions,"Probe :"+d.port,async()=>{await api("devices/"+d.id+"/probe","POST"); await refresh(); notice("Probe completed.");});
    action(actions,"Remove",async()=>{if(!confirm("Remove "+d.name+" from inventory?"))return;await api("devices/"+d.id,"DELETE");await refresh();notice("Device removed.");});
  }
  $("events").replaceChildren();
  for(const event of events){const li=document.createElement("li");li.textContent=event.at+" · "+event.event+" · #"+event.device_id;$("events").append(li);}
  if (!events.length) { const li=document.createElement("li");li.textContent="No activity."; $("events").append(li); }
}
$("refresh").addEventListener("click",()=>refresh().catch(e=>notice(e.message)));
$("device-form").addEventListener("submit", async e=>{
  e.preventDefault();const form=e.currentTarget;const btn=form.querySelector("button");btn.disabled=true;
  const d=Object.fromEntries(new FormData(form));d.port=d.port?Number(d.port):null;
  try{await api("devices","POST",d);form.reset();await refresh();notice("Device registered.");}catch(err){notice(err.message);}finally{btn.disabled=false;}
});
refresh().catch(e=>notice(e.message));
