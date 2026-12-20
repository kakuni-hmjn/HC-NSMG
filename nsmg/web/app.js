// SPDX-License-Identifier: AGPL-3.0-only
"use strict";
const $ = id => document.getElementById(id);
const kindLabels = {"switch":"スイッチ","router":"ルーター","firewall":"ファイアウォール","ap":"無線AP","server":"サーバー","hypervisor":"仮想化基盤","other":"その他"};
const statusLabels = {reachable:"疎通成功",unreachable:"疎通失敗",unknown:"未確認"};
const eventLabels = {"device.add":"機器登録","device.delete":"機器削除","device.probe":"TCP疎通確認"};
const errorLabels = {"Authentication required":"認証が必要です","Mutation header required":"変更操作用ヘッダーが必要です","JSON required":"JSON形式で送信してください","Invalid JSON body":"JSONの内容が不正です","Not found":"見つかりません","Device not found":"機器が見つかりません","Address already registered":"IPアドレスは登録済みです","Use a literal IPv4 or IPv6 address":"IPv4またはIPv6アドレスを直接入力してください","Unsupported special-purpose address":"未対応の特殊用途IPアドレスです","Unknown device type":"機器の種別が不正です","Invalid device fields":"機器情報の項目が不正です","Port must be an integer from 1 to 65535 or null":"ポートは1～65535の整数で入力してください","No monitoring port configured":"監視ポート未設定です","Probe is not within the configured scope":"疎通確認が許可範囲外です","Invalid name":"名前が不正です","Invalid vendor":"メーカー名が不正です"};
function localError(message) { return Object.hasOwn(errorLabels,message) ? errorLabels[message] : "操作に失敗しました: "+message; }
const notice = message => { $("notice").textContent = message; };
async function api(path, method="GET", payload) {
  const response = await fetch("/api/v1/" + path, {
    method, headers: {"X-NSMG-Request":"1", "Content-Type":"application/json"},
    body: payload === undefined ? undefined : JSON.stringify(payload)
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error ? localError(data.error) : "リクエストに失敗しました");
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
  if (!devices.length) { const c= $("devices").insertRow().insertCell(); c.colSpan=6; c.textContent="登録機器がありません。"; }
  for (const d of devices) {
    const r=$("devices").insertRow();
    cell(r,d.name); cell(r,d.address); cell(r,(kindLabels[d.kind]||d.kind)+" / "+(d.vendor||"—"));
    cell(r,(statusLabels[d.status]||d.status)+(d.latency_ms===null?"":" · "+d.latency_ms+" ms"),d.status);
    cell(r,d.checked_at||"—"); const actions=r.insertCell();
    if (d.port!==null) action(actions,"疎通確認 :"+d.port,async()=>{await api("devices/"+d.id+"/probe","POST"); await refresh(); notice("疎通確認が完了しました。");});
    action(actions,"削除",async()=>{if(!confirm(d.name+" を機器台帳から削除しますか？"))return;await api("devices/"+d.id,"DELETE");await refresh();notice("機器を削除しました。");});
  }
  $("events").replaceChildren();
  for(const event of events){const li=document.createElement("li");li.textContent=event.at+" · "+(eventLabels[event.event]||event.event)+" · #"+event.device_id;$("events").append(li);}
  if (!events.length) { const li=document.createElement("li");li.textContent="操作履歴がありません。"; $("events").append(li); }
}
$("refresh").addEventListener("click",()=>refresh().catch(e=>notice(e.message)));
$("device-form").addEventListener("submit", async e=>{
  e.preventDefault();const form=e.currentTarget;const btn=form.querySelector("button");btn.disabled=true;
  const d=Object.fromEntries(new FormData(form));d.port=d.port?Number(d.port):null;
  try{await api("devices","POST",d);form.reset();await refresh();notice("機器を登録しました。");}catch(err){notice(err.message);}finally{btn.disabled=false;}
});
refresh().catch(e=>notice(e.message));
