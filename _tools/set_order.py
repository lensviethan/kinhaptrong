#!/usr/bin/env python3
"""Nối form đặt hàng của các trang cửa hàng với Google Apps Script (Sheet + email).
Dùng: python3 _tools/set_order.py https://script.google.com/macros/s/XXX/exec"""
import glob, re, sys
url = sys.argv[1]
assert re.match(r'^https://script\.google\.com/macros/s/[\w-]+/exec$', url), url
n = 0
for f in sorted(glob.glob('*.html')):
    s = open(f, encoding='utf-8').read()
    if 'var GAS=' not in s:
        continue
    t = re.sub(r'var GAS="[^"]*"', 'var GAS="%s"' % url, s)
    if '"Trang":' not in t:
        t = t.replace('"_captcha":"false",', '"_captcha":"false","Trang":location.href,', 1)
    t = t.replace('>Gửi đơn qua Messenger</button>', '>Gửi đơn hàng</button>')
    t = re.sub(r'Đơn hàng được gửi qua Messenger fanpage ([^.<]+)\.', r'Đơn hàng được gửi trực tiếp về \1.', t)
    if t != s:
        open(f, 'w', encoding='utf-8').write(t); n += 1
print('đã cập nhật', n, 'trang')
