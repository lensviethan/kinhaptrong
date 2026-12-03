#!/usr/bin/env python3
"""Nối form đặt hàng của các trang cửa hàng với Google Apps Script (Sheet + email).
Dùng: python3 _tools/set_order.py https://script.google.com/macros/s/XXX/exec
- Bấm gửi: khóa nút + khóa ô nhập, hiện "Đang gửi đơn hàng…"; chỉ mở lại khi gửi lỗi (sau 3 lần thử).
- Gửi thành công (Apps Script trả {ok:true}): popup "Gửi đơn hàng thành công" + biên nhận.
Chạy lại nhiều lần được (chỉ thay link GAS nếu đã áp dụng)."""
import glob, re, sys
url = sys.argv[1]
assert re.match(r'^https://script\.google\.com/macros/s/[\w-]+/exec$', url) or url.startswith('http://localhost'), url
MARK = '/*qs-order-v2*/'

POST_OLD = 'if(GAS)return fetch(GAS,{method:"POST",mode:"no-cors",keepalive:true,headers:{"Content-Type":"text/plain;charset=utf-8"},body:JSON.stringify(o)}).then(function(){return 1});'
POST_NEW = 'if(GAS)return fetch(GAS,{method:"POST",headers:{"Content-Type":"text/plain;charset=utf-8"},body:JSON.stringify(o)}).then(function(r){return r.json()}).then(function(j){if(!j||!j.ok)throw 0;return j});'

HANDLER = r'''document.addEventListener("submit",function(e){if(e.target.id!=="of")return;e.preventDefault();var f=e.target,sb=$("#sb"),st=$("#os");if(sb.disabled||!cart.length)return;
var left=(+localStorage.getItem(LK)||0)-Date.now();if(left>0){st.textContent="Đơn trước vừa được gửi. Bạn có thể gửi đơn mới sau "+Math.ceil(left/1000)+" giây.";return}
var id=f.dataset.id||(f.dataset.id="@PFX@"+Date.now().toString(36).toUpperCase()),t=0,rc="";cart.forEach(function(i){t+=i.p*i.q;rc+="<li>"+esc(i.n)+(i.v?" ("+esc(i.v)+")":"")+" x"+i.q+(i.od?" | OD: "+esc(i.od):"")+(i.os?" | OS: "+esc(i.os):"")+"</li>"});
var o={"_subject":"Đơn hàng mới @NAME@ - "+id,"_template":"table","_captcha":"false","Trang":location.href,"Mã đơn":id,"Họ tên":f.n.value,"Số điện thoại":f.t.value,"Địa chỉ":f.a.value,"Ghi chú":f.g.value,"Chi tiết đơn hàng":text(f),"Tạm tính":money(t)};
var rcp='<ul class="rcp">'+rc+'</ul><p><strong>Tạm tính: '+money(t)+'</strong></p><p>Người nhận: '+esc(f.n.value)+" - "+esc(f.t.value)+"<br>"+esc(f.a.value)+"</p>";
if(!GAS&&!EP){sb.disabled=true;$("#cb").innerHTML='<p id="rs"></p>';@MESS@}
@MARK@var els=[].slice.call(f.querySelectorAll("input,textarea,select")),lk=function(v){sb.disabled=v;if(v)sb.setAttribute("aria-busy","true");else sb.removeAttribute("aria-busy");els.forEach(function(x){x.readOnly=v})};
if(!document.getElementById("qsoc")){var cs=document.createElement("style");cs.id="qsoc";cs.textContent='.qspin{display:inline-block;width:16px;height:16px;border:2px solid rgba(255,255,255,.45);border-top-color:#fff;border-radius:50%;animation:qsp .8s linear infinite;vertical-align:-3px;margin-right:8px}@keyframes qsp{to{transform:rotate(360deg)}}#sb[aria-busy]{opacity:.85;cursor:wait}.qsok{position:fixed;inset:0;z-index:99999;background:rgba(15,30,40,.55);display:flex;align-items:center;justify-content:center;padding:16px}.qsok>div{background:#fff;border-radius:20px;max-width:380px;width:100%;padding:28px 24px;text-align:center;box-shadow:0 20px 50px rgba(0,0,0,.3);font-family:inherit}.qsok i{display:flex;width:68px;height:68px;margin:0 auto 14px;border-radius:50%;background:#1FA463;color:#fff;font:700 38px/68px sans-serif;justify-content:center;font-style:normal}.qsok h3{margin:0 0 8px;font-size:21px;color:#13202b}.qsok p{margin:0 0 6px;font-size:15px;line-height:1.5;color:#3b4a57}.qsok button{margin-top:14px;border:0;border-radius:999px;background:#1FA463;color:#fff;font:700 15px inherit;padding:12px 34px;cursor:pointer}';document.head.appendChild(cs)}
lk(true);sb.innerHTML='<span class="qspin"></span>Đang gửi đơn hàng…';st.textContent="Vui lòng không tắt trang cho đến khi có thông báo gửi đơn thành công.";
var tries=0;(function send(){post(o).then(function(){cart=[];save();try{localStorage.setItem(LK,String(Date.now()+180000))}catch(x){}
$("#cb").innerHTML='<p id="rs"><strong>✓ Đã gửi đơn hàng thành công!</strong><br>@NAME@ sẽ liên hệ xác nhận sớm. Cần hỗ trợ, gọi @TEL@.</p><p>Mã đơn: <strong>'+id+"</strong></p>"+rcp;
var p=document.createElement("div");p.className="qsok";p.setAttribute("role","alertdialog");p.setAttribute("aria-modal","true");p.innerHTML='<div><i aria-hidden="true">✓</i><h3>Gửi đơn hàng thành công!</h3><p>Mã đơn: <strong>'+id+'</strong></p><p>@NAME@ sẽ gọi xác nhận đơn qua số điện thoại bạn đã để lại.</p><button type="button">Đóng</button></div>';
p.onclick=function(ev){if(ev.target===p||ev.target.tagName==="BUTTON")p.remove()};document.body.appendChild(p);p.querySelector("button").focus()
}).catch(function(){tries++;if(tries<3){st.textContent="Kết nối chậm, đang thử gửi lại (lần "+(tries+1)+")…";setTimeout(send,3000)}else{lk(false);sb.textContent="Gửi lại đơn hàng";st.innerHTML="<strong>Chưa gửi được đơn hàng.</strong> Vui lòng kiểm tra kết nối mạng rồi bấm Gửi lại, hoặc gọi @TEL@."}})})()});
window.addEventListener("online",function(){flush()});flush();'''

n = 0
for f in sorted(glob.glob('*.html')):
    s = open(f, encoding='utf-8').read()
    if 'var GAS=' not in s:
        continue
    t = re.sub(r'var GAS="[^"]*"', 'var GAS="%s"' % url, s)
    if MARK not in t:
        t = t.replace(POST_OLD, POST_NEW)
        assert POST_NEW in t, f
        m = re.search(r'document\.addEventListener\("submit",function\(e\)\{if\(e\.target\.id!=="of"\).*?window\.addEventListener\("online",function\(\)\{flush\(\)\}\);flush\(\);', t, re.S)
        h = m.group(0)
        name = re.search(r'"_subject":"Đơn hàng mới (.*?) - "', h).group(1)
        pfx = re.search(r'var id="(\w+)"\+Date', h).group(1)
        tel = re.search(r'Cần hỗ trợ, gọi ([0-9 ]+)\.', h)
        tel = tel.group(1) if tel else '0906 629 366'
        mess = re.search(r"if\(!GAS&&!EP\)\{(var tx=.*?return)\}var a=pend\(\)", h, re.S).group(1)
        new = (HANDLER.replace('@MESS@', mess).replace('@MARK@', MARK).replace('@NAME@', name)
               .replace('@PFX@', pfx).replace('@TEL@', tel))
        t = t[:m.start()] + new + t[m.end():]
        t = t.replace('>Gửi đơn qua Messenger</button>', '>Gửi đơn hàng</button>')
        t = re.sub(r'Đơn hàng được gửi qua Messenger fanpage ([^.<]+)\.', r'Đơn hàng được gửi trực tiếp về \1.', t)
    if t != s:
        open(f, 'w', encoding='utf-8').write(t); n += 1
print('đã cập nhật', n, 'trang')
