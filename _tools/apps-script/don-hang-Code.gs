/**
 * NHẬN ĐƠN HÀNG kinhaptrong.com.vn → Google Sheet + gửi email
 * Sheet: https://docs.google.com/spreadsheets/d/1L6SG__ECYpLzleSEURnLitsQU4sdOKuVSe8J4MjquRY
 * Triển khai: Deploy > New deployment > Web app; Execute as: Me; Who has access: Anyone.
 */
var SHEET_ID = '1L6SG__ECYpLzleSEURnLitsQU4sdOKuVSe8J4MjquRY';
var EMAILS = 'matviethanlens@gmail.com,lensviethan@gmail.com';
var HEAD = ['Thời gian', 'Mã đơn', 'Cửa hàng', 'Họ tên', 'Số điện thoại', 'Địa chỉ', 'Ghi chú', 'Chi tiết đơn hàng', 'Tạm tính', 'Trang đặt hàng', 'Trạng thái'];

function sheet_() {
  var ss = SpreadsheetApp.openById(SHEET_ID);
  var sh = ss.getSheets().filter(function (s) { return s.getSheetId() === 0; })[0] || ss.getSheets()[0];
  if (sh.getLastRow() === 0) {
    sh.appendRow(HEAD);
    sh.getRange(1, 1, 1, HEAD.length).setFontWeight('bold').setBackground('#0B6E8A').setFontColor('#ffffff');
    sh.setFrozenRows(1);
  }
  return sh;
}

// chặn công thức (=, +, -, @) và giới hạn độ dài
function clean_(v, max) {
  v = String(v == null ? '' : v).slice(0, max || 500);
  return /^[=+\-@]/.test(v) ? "'" + v : v;
}
function esc_(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

function doPost(e) {
  var lock = LockService.getScriptLock();
  try {
    var o = JSON.parse(e.postData.contents);
    var id = clean_(o['Mã đơn'], 40);
    var phone = String(o['Số điện thoại'] || '').replace(/[^\d+ ]/g, '').slice(0, 20);
    if (!id || !/^[A-Z]{2}[0-9A-Z]{4,}$/.test(id) || phone.replace(/\D/g, '').length < 9) return out_({ ok: false, err: 'invalid' });
    var store = String(o['_subject'] || '').replace(/^Đơn hàng mới\s*/, '').replace(/\s*-\s*[A-Z]{2}[0-9A-Z]+$/, '');
    lock.waitLock(20000);
    var sh = sheet_();
    // bỏ qua đơn gửi lại trùng mã (trình duyệt tự gửi lại khi mất mạng)
    var last = sh.getLastRow();
    if (last > 1) {
      var ids = sh.getRange(Math.max(2, last - 300), 2, Math.min(300, last - 1), 1).getValues();
      for (var i = 0; i < ids.length; i++) if (ids[i][0] === id) return out_({ ok: true, dup: true });
    }
    var row = [new Date(), id, clean_(store, 120), clean_(o['Họ tên'], 120), "'" + phone, clean_(o['Địa chỉ'], 400),
      clean_(o['Ghi chú'], 600), clean_(o['Chi tiết đơn hàng'], 3000), clean_(o['Tạm tính'], 40), clean_(o['Trang'], 300), 'Mới'];
    sh.appendRow(row);
    lock.releaseLock();

    var rows = [['Mã đơn', id], ['Cửa hàng', store], ['Họ tên', o['Họ tên']], ['Số điện thoại', phone], ['Địa chỉ', o['Địa chỉ']],
      ['Ghi chú', o['Ghi chú']], ['Chi tiết đơn hàng', o['Chi tiết đơn hàng']], ['Tạm tính', o['Tạm tính']], ['Trang đặt hàng', o['Trang']]];
    var html = '<h2 style="font-family:Arial;color:#0B6E8A">Đơn hàng mới ' + esc_(id) + '</h2><table cellpadding="8" style="border-collapse:collapse;font-family:Arial;font-size:14px">' +
      rows.map(function (r) { return '<tr><td style="border:1px solid #ddd;background:#f3f8fa"><b>' + r[0] + '</b></td><td style="border:1px solid #ddd;white-space:pre-wrap">' + esc_(String(r[1] || '').slice(0, 3000)) + '</td></tr>'; }).join('') +
      '</table><p style="font-family:Arial"><a href="https://docs.google.com/spreadsheets/d/' + SHEET_ID + '">Mở Google Sheet đơn hàng</a></p>';
    MailApp.sendEmail({ to: EMAILS, subject: 'Đơn hàng mới ' + (store ? store + ' - ' : '') + id, htmlBody: html, name: 'Đơn hàng kinhaptrong.com.vn' });
    return out_({ ok: true });
  } catch (err) {
    try { lock.releaseLock(); } catch (x) {}
    return out_({ ok: false, err: String(err) });
  }
}

function doGet() { return out_({ ok: true, service: 'don-hang kinhaptrong.com.vn' }); }
function out_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }

// Chạy thử 1 lần trong trình soạn Apps Script để cấp quyền Sheet + Gmail
function testDon() {
  doPost({ postData: { contents: JSON.stringify({ '_subject': 'Đơn hàng mới QEYE LENS HCM - QETEST1', 'Mã đơn': 'QETEST1', 'Họ tên': 'Đơn thử', 'Số điện thoại': '0906629366', 'Địa chỉ': 'Thử nghiệm', 'Ghi chú': 'Xoá dòng này', 'Chi tiết đơn hàng': 'Glam Brown x1', 'Tạm tính': '350.000đ', 'Trang': 'test' }) } });
}
