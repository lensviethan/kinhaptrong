#!/usr/bin/env python3
"""Bài SEO địa phương "Mua kính áp tròng ở <khu vực>" cho kinhaptrong.com.vn.

Hàng đợi bài: _tools/seo-local.json (status: todo | draft | published).
  python3 _tools/seo_local.py --init                 tạo hàng đợi (chỉ chạy 1 lần)
  python3 _tools/seo_local.py --next 5 --date 2026-11-15   viết 5 bài kế tiếp (status -> draft)
  python3 _tools/seo_local.py --publish              chuyển mọi bài draft -> published (sau khi sếp duyệt)
  python3 _tools/seo_local.py --render               dựng lại mọi bài draft/published + trang tổng hợp
Sau đó chạy: gen_directory.py, site_shell.py, seo.py (site_shell tự đăng ký các bài trong hàng đợi).
"""
import os, sys, json, re, hashlib, html, urllib.parse
T = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.dirname(T.rstrip('/'))
os.chdir(R)
Q = T + 'seo-local.json'
BASE = 'https://kinhaptrong.com.vn/'
HUB = 'dia-chi-mua-kinh-ap-trong'
e = html.escape


def h(s, n):
    """Chọn ổn định theo khu vực (không ngẫu nhiên giữa các lần chạy)."""
    return int(hashlib.md5(s.encode()).hexdigest(), 16) % n


def maps(addr):
    return 'https://maps.google.com/?q=' + urllib.parse.quote_plus(addr)


# ---------- hàng đợi ----------
def stores_by_slug():
    S = {x['slug']: x for x in json.load(open(T + 'stores2.json', encoding='utf-8'))}
    S['luxury-lens-quan-3-hcm'] = dict(name='Luxury Lens Shop Hồ Chí Minh', short='Quận 3', full='Quận 3, TP Hồ Chí Minh',
                                       addr='49B Nguyễn Thông, Phường Nhiêu Lộc, Quận 3, TP Hồ Chí Minh', group='hcm', slug='luxury-lens-quan-3-hcm')
    return S


# (slug bài, khu vực, khu vực đầy đủ, vùng, [trang cửa hàng]) — xếp theo thứ tự ưu tiên đăng
PLAN = [
    ('quan-7', 'Quận 7', 'Quận 7, TP Hồ Chí Minh', 'hcm', ['qeye-lens-sai-gon-quan-7']),
    ('binh-thanh', 'Bình Thạnh', 'Quận Bình Thạnh, TP Hồ Chí Minh', 'hcm', ['qeye-lens-343-binh-thanh']),
    ('go-vap', 'Gò Vấp', 'Quận Gò Vấp, TP Hồ Chí Minh', 'hcm', ['qeye-lens-hoang-ha-go-vap']),
    ('tan-binh', 'Tân Bình', 'Quận Tân Bình, TP Hồ Chí Minh', 'hcm', ['qeye-lens-hoang-ha-tan-binh']),
    ('phu-nhuan', 'Phú Nhuận', 'Quận Phú Nhuận, TP Hồ Chí Minh', 'hcm', ['qeye-lens-tan-anh-ngoc-phu-nhuan']),
    ('quan-10', 'Quận 10', 'Quận 10, TP Hồ Chí Minh', 'hcm', ['qeye-lens-hoang-ha-quan-10']),
    ('thu-duc', 'Thủ Đức', 'TP Thủ Đức, TP Hồ Chí Minh', 'hcm', ['qeye-lens-so-1-thu-duc']),
    ('quan-3', 'Quận 3', 'Quận 3, TP Hồ Chí Minh', 'hcm', ['luxury-lens-quan-3-hcm']),
    ('tan-phu', 'Tân Phú', 'Quận Tân Phú, TP Hồ Chí Minh', 'hcm', ['qeye-lens-tin-tan-phu']),
    ('quan-12', 'Quận 12', 'Quận 12, TP Hồ Chí Minh', 'hcm', ['qeye-lens-dien-bien-phu-quan-12']),
    ('quan-9', 'Quận 9', 'Quận 9 (TP Thủ Đức), TP Hồ Chí Minh', 'hcm', ['qeye-lens-sai-gon-quan-9']),
    ('quan-2', 'Quận 2', 'Quận 2 (TP Thủ Đức), TP Hồ Chí Minh', 'hcm', ['qeye-lens-sai-gon-new-quan-2']),
    ('quan-4', 'Quận 4', 'Quận 4, TP Hồ Chí Minh', 'hcm', ['qeye-lens-tam-mat-quan-4']),
    ('quan-5', 'Quận 5', 'Quận 5, TP Hồ Chí Minh', 'hcm', ['qeye-lens-tran-hung-dao-quan-5']),
    ('quan-6', 'Quận 6', 'Quận 6, TP Hồ Chí Minh', 'hcm', ['qeye-lens-cong-ty-quan-6']),
    ('quan-8', 'Quận 8', 'Quận 8, TP Hồ Chí Minh', 'hcm', ['qeye-lens-lien-tinh-quan-8']),
    ('quan-11', 'Quận 11', 'Quận 11, TP Hồ Chí Minh', 'hcm', ['qeye-lens-hoang-ha-quan-11']),
    ('binh-chanh', 'Bình Chánh', 'Huyện Bình Chánh, TP Hồ Chí Minh', 'hcm', ['qeye-lens-tan-tuc-binh-chanh']),
    ('can-tho', 'Cần Thơ', 'TP Cần Thơ', 'mt', ['qeye-lens-hoang-ha-ninh-kieu', 'qeye-lens-cai-rang', 'qeye-lens-sao-viet-binh-thuy']),
    ('bien-hoa', 'Biên Hòa', 'TP Biên Hòa, Đồng Nai', 'dn', ['qeye-lens-nguon-sang-bien-hoa']),
    ('di-an', 'Dĩ An', 'TP Dĩ An, Bình Dương', 'dn', ['qeye-lens-di-an']),
    ('ben-cat', 'Bến Cát', 'TP Bến Cát, Bình Dương', 'dn', ['qeye-lens-ben-cat']),
    ('vinh-long', 'Vĩnh Long', 'TP Vĩnh Long, Vĩnh Long', 'mt', ['qeye-lens-dien-bien-phu-vinh-long']),
    ('my-tho', 'Mỹ Tho', 'TP Mỹ Tho, Tiền Giang', 'mt', ['qeye-lens-dien-bien-phu-my-tho']),
    ('ca-mau', 'Cà Mau', 'TP Cà Mau, Cà Mau', 'mt', ['qeye-lens-au-viet-ca-mau']),
    ('ben-tre', 'Bến Tre', 'TP Bến Tre, Bến Tre', 'mt', ['qeye-lens-dien-bien-phu-ben-tre']),
    ('cao-lanh', 'Cao Lãnh', 'TP Cao Lãnh, Đồng Tháp', 'mt', ['qeye-lens-dien-bien-phu-cao-lanh']),
    ('sa-dec', 'Sa Đéc', 'TP Sa Đéc, Đồng Tháp', 'mt', ['qeye-lens-sa-dec']),
    ('soc-trang', 'Sóc Trăng', 'TP Sóc Trăng, Sóc Trăng', 'mt', ['qeye-lens-le-hong-phong-soc-trang']),
    ('bac-lieu', 'Bạc Liêu', 'TP Bạc Liêu, Bạc Liêu', 'mt', ['qeye-lens-tran-phu-bac-lieu']),
    ('tra-vinh', 'Trà Vinh', 'TP Trà Vinh, Trà Vinh', 'mt', ['qeye-lens-le-loi-tra-vinh']),
    ('go-cong', 'Gò Công', 'TX Gò Công, Tiền Giang', 'mt', ['qeye-lens-an-go-cong']),
    ('can-giuoc', 'Cần Giuộc', 'Huyện Cần Giuộc, Long An', 'mt', ['qeye-lens-can-giuoc']),
    ('hon-dat', 'Hòn Đất', 'Huyện Hòn Đất, Kiên Giang', 'mt', ['qeye-lens-hon-dat']),
]
REGION = {'hcm': 'TP Hồ Chí Minh', 'dn': 'Bình Dương – Đồng Nai', 'mt': 'Miền Tây'}


def init():
    if os.path.exists(Q):
        sys.exit('Đã có hàng đợi ' + Q)
    S = stores_by_slug()
    L = []
    for k, area, full, reg, ss in PLAN:
        for s in ss:
            assert s in S and os.path.exists(s + '.html'), s
        L.append(dict(slug='mua-kinh-ap-trong-' + k, area=area, full=full, region=reg, stores=ss, status='todo', date=None))
    json.dump(L, open(Q, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('queue', len(L))


# ---------- nội dung ----------
def prods():
    return {p['id']: p for p in json.load(open(T + 'prods.json', encoding='utf-8'))}


LEADS = [
    'Bạn đang ở {a} và cần mua kính áp tròng, lens màu hay nước ngâm lens nhưng chưa biết chỗ nào bán hàng chính hãng? Bài viết này tổng hợp địa chỉ cửa hàng Qeye Lens tại {a}, kèm chỉ đường Google Maps, các dòng lens đang có và giá tham khảo để bạn chọn nhanh, mua gần nhà.',
    'Tìm chỗ mua lens mắt uy tín gần nhà ở {a} không khó nếu bạn biết cửa hàng nào bán kính áp tròng chính hãng, có tư vấn độ và có sẵn nước ngâm lens. Dưới đây là địa chỉ đại lý Qeye Lens tại {a}, cách đi đến cửa hàng và những lưu ý khi chọn lens.',
    'Kính áp tròng là thiết bị y tế đeo trực tiếp trên mắt, vì vậy nên mua ở cửa hàng có nguồn gốc rõ ràng. Nếu bạn sống hoặc làm việc ở {a}, bạn có thể ghé đại lý Qeye Lens dưới đây để xem mẫu, thử màu và mua kèm nước ngâm, nước nhỏ mắt dành cho người đeo lens.',
]
TIPS = [
    ('Mang theo độ cận gần nhất', 'Nếu đã có đơn đo mắt, hãy mang theo để cửa hàng tư vấn đúng độ. Lens thường có độ từ 0.00 đến khoảng -8.00 hoặc -10.00 tùy mẫu.'),
    ('Kiểm tra hạn sử dụng và tem nhãn', 'Lens chính hãng có hộp, nhãn, số lô và hạn dùng rõ ràng. Nước ngâm lens cũng cần còn hạn và nắp còn niêm phong.'),
    ('Chọn màu theo nhu cầu', 'Đi học, đi làm nên chọn tông nâu hoặc xám tự nhiên như Dark Brown, Glam Brown, Luna Gray. Dự tiệc, chụp ảnh có thể chọn mẫu giãn tròng nhiều hơn.'),
    ('Mua kèm nước ngâm và khay đựng', 'Lens 1 tháng hay 6 tháng đều cần ngâm bằng dung dịch chuyên dụng mỗi ngày. Thay khay đựng lens định kỳ 1 đến 3 tháng.'),
    ('Đeo thử trước khi mua số lượng nhiều', 'Mắt nhạy cảm nên thử một cặp trước. Nếu thấy cộm, đỏ hoặc nhìn mờ, hãy tháo lens và nhờ chuyên viên tư vấn lại.'),
    ('Không ngủ khi đang đeo lens', 'Thời gian đeo khuyến nghị khoảng 6 đến 8 tiếng mỗi ngày. Tháo lens trước khi ngủ và khi đi bơi.'),
    ('Hỏi về đổi trả và bảo hành', 'Cửa hàng chính hãng có chính sách đổi lens lỗi do nhà sản xuất. Hãy giữ hóa đơn và hộp lens để được hỗ trợ.'),
    ('Dùng nước nhỏ mắt dành cho người đeo lens', 'Khi ngồi máy lạnh lâu, nhỏ 1 đến 2 giọt nước nhỏ mắt dành cho kính áp tròng để giữ ẩm, không dùng thuốc nhỏ mắt thông thường khi đang đeo lens.'),
]
PICKS = ['kinh-ap-trong-dark-brown', 'kinh-ap-trong-glam-brown', 'kinh-ap-trong-luna-gray', 'kinh-ap-trong-milky-brown',
         'kinh-ap-trong-rainshower-brown', 'kinh-ap-trong-elsa-brown', 'kinh-ap-trong-g101-choco', 'kinh-ap-trong-w223-gray',
         'kinh-ap-trong-glam-gray', 'kinh-ap-trong-luna-brown', 'kinh-ap-trong-mimo-gray', 'kinh-ap-trong-wbk-black']


def price(p):
    return p['pr'].split(' /')[0]


def article(it, queue, date_iso):
    if it.get('kind', 'local') != 'local':
        return article2(it, queue, date_iso)
    import article_base as AB
    AB.DATE_ISO = date_iso
    y, m, d = date_iso.split('-')
    AB.DATE_TXT = '%d/%d/%s' % (int(d), int(m), y)
    S = stores_by_slug()
    P = prods()
    a, full = it['area'], it['full']
    st = [S[s] for s in it['stores']]
    n = len(st)
    k = it['slug']
    first = st[0]
    # sản phẩm gợi ý xoay vòng theo khu vực
    off = h(k, len(PICKS))
    picks = [P[PICKS[(off + i) % len(PICKS)]] for i in range(4)]
    clear = [p for p in P.values() if p['c'] == 'trong']
    ngam = [p for p in P.values() if p['c'] == 'ngam']
    tips = [TIPS[(h(k + 't', len(TIPS)) + i * 3) % len(TIPS)] for i in range(4)]
    tips = list(dict.fromkeys(tips))
    same = [x for x in queue if is_local(x) and x['region'] == it['region'] and x['slug'] != k]
    near = [(x['slug'], 'Mua kính áp tròng ' + x['area']) for x in same if x['status'] in ('draft', 'published')][:6]
    near += [(x['stores'][0], 'Đại lý Qeye Lens ' + x['area']) for x in same if x['status'] == 'todo'][:max(0, 6 - len(near))]

    title = ('Mua kính áp tròng %s ở đâu? %d địa chỉ lens chính hãng' % (a, n)) if n > 1 else ('Mua kính áp tròng %s ở đâu? Địa chỉ lens chính hãng' % a)
    h1 = 'Mua kính áp tròng ở %s: địa chỉ bán lens mắt, nước ngâm lens chính hãng gần bạn' % a
    desc = ('Địa chỉ mua kính áp tròng, lens mắt, nước ngâm lens chính hãng tại %s: %s – %s. Chỉ đường Google Maps, mẫu lens và giá tham khảo.'
            % (full, first['name'], first['addr']))[:300]
    quick = ('Ở %s, bạn có thể mua kính áp tròng Qeye chính hãng tại <b>%s</b>, địa chỉ <b>%s</b>%s. Cửa hàng có lens màu, lens cận, lens trong suốt và nước ngâm lens; ngoài ra bạn có thể đặt online để được giao tận nơi.'
             % (e(a), e(first['name']), e(first['addr']), (' cùng %d cửa hàng khác trong khu vực' % (n - 1)) if n > 1 else ''))
    lead = LEADS[h(k, len(LEADS))].format(a=e(a))

    cards = ''.join(
        '<div class="sc"><h3><a href="%s.html">%s</a></h3><p class="ad">📍 %s</p><p class="bt"><a class="btn" href="%s" target="_blank" rel="noopener">Chỉ đường Google Maps</a>'
        '<a class="btn o" href="%s.html">Xem mẫu &amp; đặt hàng</a></p></div>' % (s['slug'], e(s['name']), e(s['addr']), maps(s['addr']), s['slug']) for s in st)
    lens_li = ''.join('<li><b>%s</b> (%s) – %s/cặp</li>' % (e(p['n']), e(p['tg'].title()), price(p)) for p in picks)
    clear_li = ', '.join('%s %s' % (e(p['n']), price(p)) for p in clear)
    ngam_rows = ''.join('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (e(p['n']), e(p['sp']), price(p)) for p in ngam)
    tip_li = ''.join('<li><b>%s.</b> %s</li>' % (e(t), e(x)) for t, x in tips)
    near_li = ''.join('<li><a href="%s.html">%s</a></li>' % (u, e(t)) for u, t in near)

    body = f'''
<h2 id="dia-chi">Địa chỉ mua kính áp tròng tại {e(a)}</h2>
<p>{'Các' if n > 1 else 'Cửa hàng'} đại lý Qeye Lens tại {e(full)} bán lens chính hãng nhập khẩu Hàn Quốc, có tư vấn chọn độ, chọn màu và hướng dẫn đeo, tháo lens cho người mới. Bấm <b>Chỉ đường Google Maps</b> để đi đến cửa hàng, hoặc <b>Xem mẫu &amp; đặt hàng</b> để chọn lens online.</p>
<div class="stores">{cards}</div>
<h2 id="mau-lens">Cửa hàng ở {e(a)} có những loại lens nào?</h2>
<p>Tất cả đại lý Qeye Lens dùng chung bảng giá niêm yết, bạn mua ở {e(a)} cũng được giá như mua online. Một số mẫu lens màu được khách ở {e(a)} chọn nhiều:</p>
<ul class="ck">{lens_li}</ul>
<p>Nếu bạn chỉ cần lens cận không màu, cửa hàng có <a href="./#tab-trong" data-tab="trong">lens trong suốt</a>: {clear_li}. Xem đầy đủ các mẫu tại <a href="./#san-pham">danh mục sản phẩm Qeye Lens</a>.</p>
<h2 id="nuoc-ngam">Mua nước ngâm lens ở {e(a)}</h2>
<p>Cửa hàng tại {e(a)} có sẵn nước ngâm kính áp tròng và nước nhỏ mắt dành cho người đeo lens, bạn có thể mua cùng lúc với lens để tiết kiệm thời gian:</p>
<div class="tbl"><table><tr><th>Sản phẩm</th><th>Thông tin</th><th>Giá</th></tr>{ngam_rows}</table></div>
<p>Chưa biết chọn loại nào? Xem bài <a href="nuoc-ngam-lens-mua-hang-nao-tot-nhat.html">nước ngâm lens mua hãng nào tốt nhất</a> và <a href="nuoc-nho-mat-deo-lens-giu-am-kinh-ap-trong.html">nước nhỏ mắt cho người đeo lens</a>.</p>
<h2 id="kinh-nghiem">Kinh nghiệm mua lens gần nhà ở {e(a)}</h2>
<ol class="st">{tip_li}</ol>
<p class="note">Lens áp tròng là thiết bị y tế. Nếu mắt đỏ, đau hoặc nhìn mờ kéo dài, hãy tháo lens và đến chuyên viên nhãn khoa &amp; nhãn kính để được kiểm tra.</p>
<h2 id="giao-hang">Không tiện ghé cửa hàng? Đặt online giao tận nơi</h2>
<p>Bạn có thể chọn mẫu và đặt hàng ngay trên trang của cửa hàng {e(first['name'])}, hoặc nhắn Zalo 0906 629 366. Đơn trong {e(a)} và khu vực lân cận được giao nhanh, các tỉnh khác giao trong 1 đến 2 ngày.</p>
''' + (f'<h2 id="lan-can">Mua kính áp tròng ở khu vực lân cận</h2>\n<ul class="ck">{near_li}</ul>\n{region_link(it, queue)}<p>Xem toàn bộ <a href="{HUB}.html">địa chỉ mua kính áp tròng gần bạn</a> hoặc <a href="dai-ly-qeye-lens-toan-quoc.html">hệ thống đại lý Qeye Lens toàn quốc</a>.</p>\n' if near else '')

    faq = [
        ('Mua kính áp tròng ở %s chỗ nào uy tín?' % a,
         'Bạn có thể mua tại %s, địa chỉ %s. Đây là đại lý Qeye Lens bán lens chính hãng nhập khẩu Hàn Quốc, có tư vấn độ và hướng dẫn đeo lens.' % (first['name'], first['addr'])),
        ('Cửa hàng ở %s có bán nước ngâm lens không?' % a,
         'Có. Cửa hàng có nước ngâm Qeye Care 140ml, 360ml, X2 Multiplus 360ml và nước nhỏ mắt Qeye Care Drop dành cho người đeo lens.'),
        ('Giá kính áp tròng ở %s bao nhiêu?' % a,
         'Lens màu Qeye có giá từ 280.000đ đến 350.000đ một cặp tùy dòng; lens trong suốt từ 80.000đ đến 300.000đ; nước ngâm từ 70.000đ.'),
        ('Có giao lens tận nhà ở %s không?' % a,
         'Có. Bạn đặt trên website hoặc nhắn Zalo 0906 629 366, đơn hàng được giao tận nơi; các tỉnh nhận hàng trong 1 đến 2 ngày.'),
    ]

    def card(p):
        return ('<a href="%s"><div class="ph"><img src="%s" alt="%s - kính áp tròng %s" width="500" height="500" loading="lazy"></div>'
                '<small>%s</small><strong>%s</strong><small>%s</small><span>%s</span></a>'
                % (first['slug'] + '.html#' + p['id'], p['img'], e(p['n']), e(a), e(p['tg'].title()), e(p['n']), e(p['sp']), price(p)))
    prod_cards = [card(p) for p in picks[:3]] + [card(ngam[1] if len(ngam) > 1 else ngam[0])]
    cta = ('Cần tư vấn mua lens ở %s?' % a, 'Nhắn Zalo hoặc gọi để được tư vấn chọn độ, chọn màu và chỉ đường đến cửa hàng gần bạn nhất.')
    AB.page(k, title, desc, 'Mua kính áp tròng %s' % e(a), h1, quick, lead, prod_cards, body, faq, cta, picks[0]['img'])
    fix_canonical(k)


def fix_canonical(k):
    f = k
    if os.path.exists(f):
        os.replace(f, f + '.html')
    s = open(k + '.html', encoding='utf-8').read()
    s = s.replace('<style>', '<style>\n.vk .stores{display:grid;gap:14px;margin:6px 0 18px}.vk .sc{border:1px solid #D5E3E9;border-radius:14px;padding:16px 18px;background:#fff}'
                  '.vk .sc h3{margin:0 0 6px;font-size:19px}.vk .sc h3 a{color:#10243A;text-decoration:none}.vk .sc .ad{margin:0 0 10px!important;text-align:left!important}'
                  '.vk .sc .bt{margin:0!important;display:flex;flex-wrap:wrap;gap:6px}.vk .sc .btn{margin:0;padding:9px 16px;font-size:15px}\n', 1)
    open(k + '.html', 'w', encoding='utf-8').write(s)


def hub(queue, date_iso):
    import article_base as AB
    AB.DATE_ISO = date_iso
    y, m, d = date_iso.split('-')
    AB.DATE_TXT = '%d/%d/%s' % (int(d), int(m), y)
    S = stores_by_slug()
    pub = [x for x in queue if x['status'] in ('draft', 'published')]
    body = '<h2 id="danh-sach">Chọn khu vực của bạn</h2>\n'
    for r, name in REGION.items():
        L = [x for x in pub if is_local(x) and x['region'] == r]
        if not L:
            continue
        body += '<h3>%s</h3><ul class="ck">%s</ul>\n' % (e(name), ''.join(
            '<li><a href="%s.html"><b>Mua kính áp tròng %s</b></a> – %s</li>' % (x['slug'], e(x['area']), e(S[x['stores'][0]]['addr'])) for x in L))
    body += hub2(pub)
    body += ('<h2 id="khac">Không thấy khu vực của bạn?</h2><p>Qeye Lens có hơn 100 đại lý trên toàn quốc. Xem <a href="dai-ly-qeye-lens-toan-quoc.html">hệ thống đại lý</a> '
             'hoặc đặt online, lens được giao tận nơi trong 1 đến 2 ngày.</p>\n')
    P = prods()
    picks = [P[i] for i in PICKS[:3]] + [p for p in P.values() if p['c'] == 'ngam'][1:2]
    cards = ['<a href="./#san-pham"><div class="ph"><img src="%s" alt="%s" width="500" height="500" loading="lazy"></div><small>%s</small><strong>%s</strong><span>%s</span></a>'
             % (p['img'], e(p['n']), e(p['tg'].title()), e(p['n']), price(p)) for p in picks]
    faq = [('Mua kính áp tròng gần đây ở đâu?', 'Chọn quận, huyện hoặc tỉnh của bạn trong danh sách trên để xem địa chỉ cửa hàng Qeye Lens gần nhất và chỉ đường Google Maps.'),
           ('Các cửa hàng có bán nước ngâm lens không?', 'Có. Mọi đại lý Qeye Lens đều có nước ngâm Qeye Care, X2 và nước nhỏ mắt dành cho người đeo lens.'),
           ('Mua ở cửa hàng và mua online giá có khác nhau không?', 'Không. Các đại lý dùng chung bảng giá niêm yết của Qeye Lens.')]
    AB.page(HUB, 'Địa chỉ mua kính áp tròng, nước ngâm lens gần bạn | Qeye Lens',
            'Danh sách địa chỉ mua kính áp tròng, lens mắt, nước ngâm lens chính hãng theo từng quận, huyện, tỉnh thành: TP HCM, Bình Dương, Đồng Nai, Miền Tây.',
            'Địa chỉ mua kính áp tròng', 'Địa chỉ mua kính áp tròng, lens mắt, nước ngâm lens gần bạn',
            'Chọn khu vực của bạn để xem địa chỉ đại lý Qeye Lens gần nhất, có chỉ đường Google Maps, mẫu lens và giá tham khảo.',
            'Danh sách được cập nhật thường xuyên theo hệ thống đại lý Qeye Lens tại TP Hồ Chí Minh và các tỉnh thành.',
            cards, body, faq, ('Cần tìm cửa hàng gần nhất?', 'Nhắn Zalo khu vực của bạn, Qeye Lens chỉ đường đến đại lý gần nhất.'), PICKS and P[PICKS[0]]['img'])
    fix_canonical(HUB)


# ---------- giai đoạn 2: bài tổng hợp vùng, nước ngâm lens, lens Hàn Quốc theo thành phố ----------
def is_local(x):
    return x.get('kind', 'local') == 'local'


def live(x):
    return x['status'] in ('draft', 'published')


# (khóa, tên ngắn, tên đầy đủ, vùng, [cửa hàng])
CITIES = [
    ('tp-hcm', 'TP HCM', 'TP Hồ Chí Minh', 'hcm', None),
    ('can-tho', 'Cần Thơ', 'TP Cần Thơ', 'mt', ['qeye-lens-hoang-ha-ninh-kieu', 'qeye-lens-cai-rang', 'qeye-lens-sao-viet-binh-thuy']),
    ('bien-hoa', 'Biên Hòa', 'TP Biên Hòa, Đồng Nai', 'dn', ['qeye-lens-nguon-sang-bien-hoa']),
    ('binh-duong', 'Bình Dương', 'Bình Dương (Dĩ An, Bến Cát)', 'dn', ['qeye-lens-di-an', 'qeye-lens-ben-cat']),
    ('my-tho', 'Mỹ Tho', 'TP Mỹ Tho, Tiền Giang', 'mt', ['qeye-lens-dien-bien-phu-my-tho']),
    ('vinh-long', 'Vĩnh Long', 'TP Vĩnh Long, Vĩnh Long', 'mt', ['qeye-lens-dien-bien-phu-vinh-long']),
    ('ben-tre', 'Bến Tre', 'TP Bến Tre, Bến Tre', 'mt', ['qeye-lens-dien-bien-phu-ben-tre']),
    ('dong-thap', 'Đồng Tháp', 'Đồng Tháp (Cao Lãnh, Sa Đéc)', 'mt', ['qeye-lens-dien-bien-phu-cao-lanh', 'qeye-lens-sa-dec']),
    ('ca-mau', 'Cà Mau', 'TP Cà Mau, Cà Mau', 'mt', ['qeye-lens-au-viet-ca-mau']),
    ('soc-trang', 'Sóc Trăng', 'TP Sóc Trăng, Sóc Trăng', 'mt', ['qeye-lens-le-hong-phong-soc-trang']),
    ('bac-lieu', 'Bạc Liêu', 'TP Bạc Liêu, Bạc Liêu', 'mt', ['qeye-lens-tran-phu-bac-lieu']),
    ('tra-vinh', 'Trà Vinh', 'TP Trà Vinh, Trà Vinh', 'mt', ['qeye-lens-le-loi-tra-vinh']),
]
VUNG = [('tp-hcm', 'TP HCM', 'TP Hồ Chí Minh', 'hcm'), ('mien-tay', 'Miền Tây', 'các tỉnh Miền Tây', 'mt'),
        ('binh-duong-dong-nai', 'Bình Dương – Đồng Nai', 'Bình Dương và Đồng Nai', 'dn')]
KIND_SLUG = {'vung': 'mua-kinh-ap-trong-', 'ngam': 'mua-nuoc-ngam-lens-', 'han': 'lens-han-quoc-chinh-hang-'}


def init2():
    """Thêm hàng đợi giai đoạn 2 vào seo-local.json (chạy 1 lần)."""
    queue = json.load(open(Q, encoding='utf-8'))
    if any(not is_local(x) for x in queue):
        sys.exit('Đã có hàng đợi giai đoạn 2')
    S = stores_by_slug()
    loc = [x for x in queue if is_local(x)]

    def reg_stores(r):
        return list(dict.fromkeys(s for x in loc if x['region'] == r for s in x['stores']))
    V = {k: dict(slug=KIND_SLUG['vung'] + k, kind='vung', area=a, full=f, region=r, stores=reg_stores(r), status='todo', date=None) for k, a, f, r in VUNG}
    C = {}
    for k, a, f, r, ss in CITIES:
        ss = ss or reg_stores(r)
        for s in ss:
            assert s in S and os.path.exists(s + '.html'), s
        for kind in ('ngam', 'han'):
            C[kind, k] = dict(slug=KIND_SLUG[kind] + k, kind=kind, city=k, area=a, full=f, region=r, stores=ss, status='todo', date=None)
    order = [V['tp-hcm'], C['ngam', 'tp-hcm'], C['han', 'tp-hcm'], V['mien-tay'], V['binh-duong-dong-nai']]
    for k, *_ in CITIES[1:]:
        order += [C['ngam', k], C['han', k]]
    for x in order:
        assert not os.path.exists(x['slug'] + '.html'), x['slug']
    queue += order
    json.dump(queue, open(Q, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('queue +', len(order))


def region_link(it, queue):
    v = [x for x in queue if x.get('kind') == 'vung' and x['region'] == it['region'] and live(x)]
    return ''.join('<p>Xem thêm bài tổng hợp <a href="%s.html">mua kính áp tròng ở %s</a> với đầy đủ cửa hàng trong vùng.</p>' % (x['slug'], e(x['area'])) for x in v)


def hub2(pub):
    out = ''
    for kind, head, lab in (('vung', 'Bài tổng hợp theo vùng', 'Mua kính áp tròng ở %s'),
                            ('ngam', 'Mua nước ngâm lens theo thành phố', 'Mua nước ngâm lens ở %s'),
                            ('han', 'Lens cận, lens màu Hàn Quốc chính hãng theo thành phố', 'Lens Hàn Quốc chính hãng ở %s')):
        L = [x for x in pub if x.get('kind') == kind]
        if L:
            out += '<h3>%s</h3><ul class="ck">%s</ul>\n' % (head, ''.join('<li><a href="%s.html"><b>%s</b></a></li>' % (x['slug'], lab % e(x['area'])) for x in L))
    return out


def setdate(date_iso):
    import article_base as AB
    AB.DATE_ISO = date_iso
    y, m, d = date_iso.split('-')
    AB.DATE_TXT = '%d/%d/%s' % (int(d), int(m), y)
    return AB


def spec(p, key):
    m = re.search(key + r' (.*?)\.(?:\s|$)', p['ds'])
    return m.group(1) if m else ''


def store_block(st):
    """<= 4 cửa hàng: thẻ lớn; nhiều hơn: danh sách gọn."""
    if len(st) <= 4:
        return '<div class="stores">%s</div>' % ''.join(
            '<div class="sc"><h3><a href="%s.html">%s</a></h3><p class="ad">📍 %s</p><p class="bt"><a class="btn" href="%s" target="_blank" rel="noopener">Chỉ đường Google Maps</a>'
            '<a class="btn o" href="%s.html">Xem mẫu &amp; đặt hàng</a></p></div>' % (s['slug'], e(s['name']), e(s['addr']), maps(s['addr']), s['slug']) for s in st)
    return '<ul class="ck">%s</ul>' % ''.join(
        '<li><a href="%s.html"><b>%s</b></a> – %s (<a href="%s" target="_blank" rel="noopener">chỉ đường</a>)</li>' % (s['slug'], e(s['name']), e(s['addr']), maps(s['addr'])) for s in st)


def lines_table(P):
    """Bảng giá lens màu theo dòng (lấy từ prods.json)."""
    G = {}
    for p in P.values():
        if p['c'] == 'mau':
            G.setdefault(p['tg'], []).append(p)
    rows = ''
    for tg, L in G.items():
        dia = sorted({p['sp'].replace('DIA ', '') for p in L})
        rows += '<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
            e(tg.title()), price(L[0]), ' – '.join([dia[0], dia[-1]]) if len(dia) > 1 else dia[0], e(', '.join(p['n'] for p in L[:3])))
    return '<div class="tbl"><table><tr><th>Dòng lens màu</th><th>Giá/cặp</th><th>Đường kính</th><th>Mẫu tiêu biểu</th></tr>%s</table></div>' % rows


def related(it, queue, kinds):
    """Liên kết tới bài cùng thành phố/vùng đã viết."""
    out = []
    city_stores = set(it['stores'])
    for x in queue:
        if x['slug'] == it['slug'] or not live(x):
            continue
        k = x.get('kind', 'local')
        if k not in kinds:
            continue
        if k == 'local' and set(x['stores']) & city_stores:
            out.append((x['slug'], 'Mua kính áp tròng ' + x['area']))
        elif k == 'vung' and x['region'] == it['region']:
            out.append((x['slug'], 'Mua kính áp tròng ở ' + x['area'] + ' (tổng hợp)'))
        elif k in ('ngam', 'han') and x.get('city') == it.get('city'):
            out.append((x['slug'], ('Mua nước ngâm lens ở ' if k == 'ngam' else 'Lens Hàn Quốc chính hãng ở ') + x['area']))
    return sorted(out, key=lambda u: u[0].startswith('mua-kinh-ap-trong-') and not u[1].endswith('(tổng hợp)'))


def article2(it, queue, date_iso):
    AB = setdate(date_iso)
    S = stores_by_slug()
    P = prods()
    st = [S[s] for s in it['stores']]
    a, full, k, n, first = it['area'], it['full'], it['slug'], len(st), S[it['stores'][0]]
    ngam = [p for p in P.values() if p['c'] == 'ngam']
    pk = [p for p in P.values() if p['c'] == 'phukien']
    off = h(k, len(PICKS))
    picks = [P[PICKS[(off + i) % len(PICKS)]] for i in range(4)]
    tips = list(dict.fromkeys(TIPS[(h(k + 't', len(TIPS)) + i * 3) % len(TIPS)] for i in range(4)))
    more = (' cùng %d cửa hàng khác' % (n - 1)) if n > 1 else ''
    ngam_li = ', '.join('%s %s' % (e(p['n']), price(p)) for p in ngam)

    def card(p, href=None):
        return ('<a href="%s"><div class="ph"><img src="%s" alt="%s - %s" width="500" height="500" loading="lazy"></div>'
                '<small>%s</small><strong>%s</strong><small>%s</small><span>%s</span></a>'
                % (href or (first['slug'] + '.html#' + p['id']), p['img'], e(p['n']), e(a), e(p['tg'].title()), e(p['n']), e(p['sp']), price(p)))

    def links(L):
        return '<ul class="ck">%s</ul>' % ''.join('<li><a href="%s.html">%s</a></li>' % (u, e(t)) for u, t in L) if L else ''

    if it['kind'] == 'vung':
        loc = [x for x in queue if is_local(x) and x['region'] == it['region']]
        unit = 'quận, huyện' if it['region'] == 'hcm' else 'tỉnh, thành phố'
        title = 'Mua kính áp tròng ở %s: %d địa chỉ lens chính hãng theo %s' % (a, n, unit)
        h1 = 'Mua kính áp tròng ở %s: danh sách cửa hàng lens chính hãng theo từng %s' % (a, unit)
        desc = 'Tổng hợp %d địa chỉ mua kính áp tròng, lens màu, lens cận và nước ngâm lens chính hãng Qeye tại %s. Địa chỉ từng %s, chỉ đường Google Maps, bảng giá tham khảo.' % (n, full, unit)
        groups = {}
        for x in loc:
            g = 'TP Hồ Chí Minh' if it['region'] == 'hcm' else x['full'].split(', ')[-1].replace('TP ', '')
            groups.setdefault(g, []).append(x)
        spread = ('%d quận, huyện' % len(loc)) if it['region'] == 'hcm' else ('%d tỉnh, thành phố' % len(groups))
        quick = ('Tại %s có <b>%d cửa hàng đại lý Qeye Lens</b> bán kính áp tròng chính hãng, có mặt ở %s. Chọn khu vực của bạn trong danh sách dưới đây để xem địa chỉ cụ thể và chỉ đường; '
                 'giá ở mọi cửa hàng giống nhau: lens màu từ 280.000đ, lens cận trong suốt từ 80.000đ một cặp.' % (e(full), n, spread))
        lead = ('Bạn ở %s và muốn tìm chỗ mua kính áp tròng gần nhất? Thay vì tìm từng cửa hàng, bài viết này gom toàn bộ đại lý Qeye Lens trong vùng vào một danh sách, '
                'sắp theo %s, kèm đường dẫn tới bài hướng dẫn chi tiết cho từng khu vực.' % (e(a), unit))
        lst = ''
        for g, L in groups.items():
            items = ''.join('<li><b><a href="%s.html">%s</a></b>: %s</li>' % (
                x['slug'], e(x['area']), '; '.join('<a href="%s.html">%s</a>, %s (<a href="%s" target="_blank" rel="noopener">chỉ đường</a>)'
                                                  % (S[s]['slug'], e(S[s]['name']), e(S[s]['addr']), maps(S[s]['addr'])) for s in x['stores'])) for x in L)
            lst += ('<h3>%s</h3>' % e(g) if it['region'] != 'hcm' else '') + '<ul class="ck">%s</ul>\n' % items
        cities = [x for x in queue if x.get('kind') == 'ngam' and x['region'] == it['region'] and live(x)]
        ngam_ref = (' Xem địa chỉ cụ thể theo thành phố: ' + ', '.join('<a href="%s.html">nước ngâm lens %s</a>' % (x['slug'], e(x['area'])) for x in cities) + '.') if cities else ''
        others = [x for x in queue if x.get('kind') == 'vung' and x['slug'] != k and live(x)]
        hint = {'hcm': 'Ở TP HCM, cửa hàng có mặt ở hầu hết các quận nội thành và cả Thủ Đức, Bình Chánh, nên dù ở quận nào bạn cũng thường không phải đi quá xa để tới đại lý gần nhất.',
                'mt': 'Ở Miền Tây, cửa hàng thường nằm ở trung tâm thành phố, thị xã. Nếu bạn ở huyện xa, đặt online qua Zalo sẽ tiện hơn: lens được giao tận nhà trong 1 đến 2 ngày.',
                'dn': 'Ở Bình Dương và Đồng Nai, cửa hàng ở Biên Hòa nằm trên Quốc lộ 1A, cửa hàng ở Bến Cát nằm trên Quốc lộ 13, thuận tiện ghé mua trên đường đi làm về.'}[it['region']]
        body = f'''
<h2 id="dia-chi">Danh sách cửa hàng kính áp tròng tại {e(a)}</h2>
<p>Bấm tên khu vực để đọc bài hướng dẫn chi tiết, bấm tên cửa hàng để xem mẫu và đặt hàng online, hoặc bấm <b>chỉ đường</b> để mở Google Maps.</p>
{lst}
<h2 id="bang-gia">Bảng giá kính áp tròng tại các cửa hàng ở {e(a)}</h2>
<p>Mọi đại lý Qeye Lens dùng chung bảng giá niêm yết, mua ở cửa hàng nào trong vùng cũng có giá như mua online:</p>
{lines_table(P)}
<p>Lens cận trong suốt có giá từ 80.000đ (Clear 1day) đến 300.000đ (Clear New); lens cận loạn từ 450.000đ một cặp. Xem đầy đủ mẫu tại <a href="./#san-pham">danh mục sản phẩm Qeye Lens</a>.</p>
<h2 id="chon-cua-hang">Nên mua ở cửa hàng nào tại {e(a)}?</h2>
<p>Vì giá giống nhau, hãy chọn cửa hàng gần nhà hoặc gần nơi làm việc để tiện quay lại đổi lens, mua thêm nước ngâm khi cần. {hint}</p>
<h2 id="nuoc-ngam">Mua nước ngâm lens ở {e(a)}</h2>
<p>Tất cả cửa hàng trong danh sách đều có sẵn nước ngâm và nước nhỏ mắt dành cho người đeo lens: {ngam_li}.{ngam_ref}</p>
<h2 id="kinh-nghiem">Lưu ý khi mua kính áp tròng</h2>
<ol class="st">{''.join('<li><b>%s.</b> %s</li>' % (e(t), e(x)) for t, x in tips)}</ol>
<p class="note">Lens áp tròng là thiết bị y tế. Nếu mắt đỏ, đau hoặc nhìn mờ kéo dài, hãy tháo lens và đến chuyên viên nhãn khoa &amp; nhãn kính để được kiểm tra.</p>
<h2 id="xem-them">Xem thêm</h2>
{links([(x['slug'], 'Mua kính áp tròng ở ' + x['area']) for x in others])}
<p>Xem toàn bộ <a href="{HUB}.html">địa chỉ mua kính áp tròng gần bạn</a> hoặc <a href="dai-ly-qeye-lens-toan-quoc.html">hệ thống đại lý Qeye Lens toàn quốc</a>.</p>
'''
        faq = [('Mua kính áp tròng ở %s chỗ nào uy tín?' % a, 'Bạn có thể mua tại %d cửa hàng đại lý Qeye Lens ở %s, ví dụ %s, địa chỉ %s. Các cửa hàng bán lens chính hãng nhập khẩu Hàn Quốc.' % (n, full, first['name'], first['addr'])),
               ('Ở %s có bao nhiêu cửa hàng Qeye Lens?' % a, 'Hiện có %d cửa hàng đại lý Qeye Lens tại %s, danh sách đầy đủ ở đầu bài viết.' % (n, full)),
               ('Giá kính áp tròng ở các cửa hàng có khác nhau không?', 'Không. Các đại lý dùng chung bảng giá niêm yết: lens màu 280.000đ đến 350.000đ một cặp, lens trong suốt từ 80.000đ, nước ngâm từ 70.000đ.'),
               ('Không tiện ghé cửa hàng thì mua thế nào?', 'Bạn đặt trên website hoặc nhắn Zalo 0906 629 366, lens được giao tận nơi trong 1 đến 2 ngày.')]
        prod_cards = [card(p) for p in picks[:3]] + [card(ngam[1])]
        cta = ('Cần tìm cửa hàng gần bạn ở %s?' % a, 'Nhắn Zalo khu vực của bạn, Qeye Lens chỉ đường đến đại lý gần nhất và tư vấn chọn lens.')
        crumb, og = 'Mua kính áp tròng %s' % e(a), picks[0]['img']

    elif it['kind'] == 'ngam':
        title = 'Mua nước ngâm lens ở %s: địa chỉ, giá nước ngâm kính áp tròng' % a
        h1 = 'Mua nước ngâm lens ở %s chỗ nào? Địa chỉ, giá và cách chọn nước ngâm kính áp tròng' % a
        desc = ('Địa chỉ mua nước ngâm lens, nước nhỏ mắt cho người đeo kính áp tròng tại %s: %s – %s. Giá Qeye Care 140ml, 360ml, X2 360ml và cách chọn.' % (full, first['name'], first['addr']))[:300]
        quick = ('Ở %s, bạn có thể mua nước ngâm lens chính hãng tại <b>%s</b>, địa chỉ <b>%s</b>%s. Giá tham khảo: %s.' % (e(a), e(first['name']), e(first['addr']), more, ngam_li))
        lead = ['Lens hết nước ngâm giữa tuần, hoặc cần một chai nhỏ để mang đi công tác? Bài viết này giúp bạn tìm nhanh chỗ mua nước ngâm lens chính hãng ở {a}, biết giá từng loại và chọn đúng dung tích cho nhu cầu của mình.',
                'Nước ngâm kính áp tròng là thứ người đeo lens dùng mỗi ngày, nên mua ở đâu cho đúng hàng chính hãng là điều nhiều bạn ở {a} quan tâm. Dưới đây là địa chỉ cửa hàng có sẵn nước ngâm, nước nhỏ mắt, khay đựng lens và cách dùng nước ngâm sao cho an toàn.'][h(k, 2)].format(a=e(a))
        rows = ''.join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (e(p['n']), e(p['sp']), price(p), e(
            {'nuoc-ngam-lens-x2-360ml': 'Dòng cao cấp, ngâm và bảo quản lens hằng ngày',
             'nho-mat-qeye-care-15ml': 'Nhỏ cấp ẩm khi đang đeo lens'}.get(p['id'], 'Rửa, ngâm và bảo quản lens mềm, lens cứng'))) for p in ngam)
        pk_li = ''.join('<li>%s – %s</li>' % (e(p['n']), price(p)) for p in pk)
        rel = related(it, queue, ('local', 'han', 'vung'))
        body = f'''
<h2 id="dia-chi">Địa chỉ mua nước ngâm lens tại {e(a)}</h2>
<p>{'Các cửa hàng' if n > 1 else 'Cửa hàng'} dưới đây là đại lý Qeye Lens, luôn có sẵn nước ngâm, nước nhỏ mắt và phụ kiện lens. Bạn có thể ghé mua trực tiếp hoặc đặt online để được giao tận nơi.</p>
{store_block(st)}
<h2 id="bang-gia">Bảng giá nước ngâm lens, nước nhỏ mắt</h2>
<div class="tbl"><table><tr><th>Sản phẩm</th><th>Dung tích</th><th>Giá</th><th>Dùng để</th></tr>{rows}</table></div>
<p>Qeye Care và X2 Multiplus đều là nước ngâm đa năng xuất xứ Hàn Quốc: một chai dùng được cho cả bước rửa, ngâm và bảo quản lens. So sánh chi tiết trong bài <a href="nuoc-ngam-lens-mua-hang-nao-tot-nhat.html">nước ngâm lens mua hãng nào tốt nhất</a>.</p>
<h2 id="chon-dung-tich">Nên mua chai 140ml hay 360ml?</h2>
<ul class="ck"><li><b>140ml (70.000đ)</b>: gọn nhẹ, hợp mang theo khi đi du lịch, đi công tác hoặc khi mới đeo lens lần đầu.</li>
<li><b>360ml (từ 120.000đ)</b>: hợp đeo lens hằng ngày ở nhà. Tính theo dung tích, Qeye Care 360ml rẻ hơn khoảng một phần ba so với chai 140ml.</li></ul>
<p>Dù chọn loại nào, nên dùng hết trong khoảng 3 tháng sau khi mở nắp và luôn kiểm tra hạn sử dụng in trên bao bì.</p>
<h2 id="cach-ngam">Cách ngâm lens đúng cách</h2>
<ol class="st"><li>Rửa tay bằng xà phòng và lau khô trước khi chạm vào lens.</li>
<li>Tháo lens, đặt vào lòng bàn tay, nhỏ vài giọt nước ngâm rồi xoa nhẹ hai mặt lens.</li>
<li>Đổ bỏ nước cũ trong khay, cho nước ngâm mới vào ngập hoàn toàn lens. Không châm thêm nước mới lên nước cũ.</li>
<li>Đậy kín khay, ngâm tối thiểu 4 đến 6 tiếng (hoặc theo hướng dẫn trên bao bì) trước khi đeo lại.</li>
<li>Tráng khay bằng nước ngâm, úp cho khô tự nhiên; thay khay mới khoảng 1 đến 3 tháng một lần.</li></ol>
<p class="note">Không ngâm lens bằng nước máy, nước lọc hay nước muối tự pha. Những loại nước này không khử khuẩn được và có thể gây viêm giác mạc.</p>
<h2 id="phu-kien">Phụ kiện lens mua kèm</h2>
<p>Khi ghé cửa hàng ở {e(a)} mua nước ngâm, bạn có thể mua thêm phụ kiện vệ sinh lens:</p>
<ul class="ck">{pk_li}</ul>
<p>Người hay bị khô mắt khi ngồi máy lạnh nên có thêm chai <a href="nuoc-nho-mat-deo-lens-giu-am-kinh-ap-trong.html">nước nhỏ mắt cho người đeo lens</a>.</p>
''' + (f'<h2 id="xem-them">Xem thêm ở {e(a)}</h2>\n{links(rel)}\n' if rel else '') + f'<p>Xem toàn bộ <a href="{HUB}.html">địa chỉ mua kính áp tròng, nước ngâm lens gần bạn</a>.</p>\n'
        faq = [('Mua nước ngâm lens ở %s ở đâu?' % a, 'Bạn có thể mua tại %s, địa chỉ %s%s. Cửa hàng có nước ngâm Qeye Care, X2 Multiplus và nước nhỏ mắt dành cho người đeo lens.' % (first['name'], first['addr'], more)),
               ('Giá nước ngâm lens bao nhiêu?', 'Qeye Care 140ml 70.000đ, Qeye Care 360ml 120.000đ, X2 360ml 150.000đ; nước nhỏ mắt Qeye Care 15ml 70.000đ.'),
               ('Có dùng nước muối sinh lý để ngâm lens được không?', 'Không nên. Nước muối sinh lý chỉ dùng để tráng, không có khả năng khử khuẩn và giữ ẩm cho lens như dung dịch ngâm lens chuyên dụng.'),
               ('Có giao nước ngâm lens tận nhà ở %s không?' % a, 'Có. Bạn đặt trên website hoặc nhắn Zalo 0906 629 366, hàng được giao tận nơi; các tỉnh nhận hàng trong 1 đến 2 ngày.')]
        prod_cards = [card(p) for p in ngam]
        cta = ('Cần mua nước ngâm lens ở %s?' % a, 'Nhắn Zalo hoặc gọi để được tư vấn chọn nước ngâm và chỉ đường đến cửa hàng gần bạn nhất.')
        crumb, og = 'Nước ngâm lens %s' % e(a), ngam[1]['img']

    else:  # han
        clear = [p for p in P.values() if p['c'] == 'trong']
        loan = [p for p in P.values() if p['c'] == 'loan']
        title = 'Lens cận, lens màu Hàn Quốc chính hãng ở %s: mua ở đâu, giá bao nhiêu?' % a
        h1 = 'Lens cận, lens màu Hàn Quốc chính hãng ở %s: địa chỉ mua và bảng giá' % a
        desc = ('Mua lens cận, lens màu Hàn Quốc chính hãng Qeye tại %s: %s – %s. Lens màu từ 280.000đ, lens cận trong suốt từ 80.000đ, cách nhận biết lens chính hãng.' % (full, first['name'], first['addr']))[:300]
        quick = ('Ở %s, bạn có thể mua lens Hàn Quốc chính hãng thương hiệu Qeye tại <b>%s</b>, địa chỉ <b>%s</b>%s. Lens màu giá 280.000đ đến 350.000đ một cặp, lens cận trong suốt từ 80.000đ, đáp ứng độ cận đến -10.00 (lens trong suốt Clear New đến -20.00).'
                 % (e(a), e(first['name']), e(first['addr']), more))
        lead = ['Lens Hàn Quốc được ưa chuộng nhờ màu tự nhiên, chất liệu mềm và nhiều lựa chọn độ cận. Nhưng hàng trôi nổi cũng rất nhiều. Nếu bạn ở {a}, bài viết này chỉ bạn chỗ mua lens cận, lens màu Hàn Quốc chính hãng, bảng giá theo từng dòng và cách tự kiểm tra hàng thật.',
                'Bạn ở {a} và đang tìm lens cận hoặc lens màu Hàn Quốc chính hãng để đeo đi học, đi làm? Dưới đây là địa chỉ đại lý Qeye Lens, thương hiệu kính áp tròng Hàn Quốc, cùng bảng giá, thông số độ cận và mẹo chọn lens phù hợp.'][h(k, 2)].format(a=e(a))

        def li(p):
            return '<li><b>%s</b> – %s/cặp: độ cận %s, đường kính %s, dùng %s.</li>' % (e(p['n']), price(p), e(spec(p, 'Đáp ứng độ cận')), e(p['sp'].replace('DIA ', '')), e(spec(p, 'thời gian sử dụng')))
        rel = related(it, queue, ('local', 'ngam', 'vung'))
        body = f'''
<h2 id="dia-chi">Mua lens Hàn Quốc chính hãng ở {e(a)}</h2>
<p>{'Các cửa hàng' if n > 1 else 'Cửa hàng'} dưới đây là đại lý chính thức của Qeye Lens, bán lens nhập khẩu Hàn Quốc qua nhà phân phối <a href="kinh-ap-trong-mat-viet-han-tim-cua-hang.html">Mắt Việt Hàn</a>, có tư vấn chọn độ, chọn màu và hướng dẫn đeo lens cho người mới.</p>
{store_block(st)}
<h2 id="lens-mau">Lens màu Hàn Quốc: các dòng và giá</h2>
<p>Lens màu Qeye chia thành nhiều dòng, mỗi dòng có đường kính và giá khác nhau. Đa số mẫu dùng được 6 tháng và có độ cận từ 0.00 đến khoảng -7.50 hoặc -10.00 tùy mẫu.</p>
{lines_table(P)}
<p>Đường kính (DIA) càng lớn thì mắt trông càng to tròn: 14.0 đến 14.2mm cho hiệu ứng tự nhiên, hợp đi học, đi làm; 14.5 đến 14.8mm giãn tròng rõ hơn, hợp đi chơi, chụp ảnh. Xem tất cả mẫu tại <a href="./#tab-mau" data-tab="mau">lens màu Qeye</a>.</p>
<h2 id="lens-can">Lens cận trong suốt Hàn Quốc</h2>
<p>Nếu bạn chỉ cần nhìn rõ, không muốn đổi màu mắt, có thể chọn lens trong suốt:</p>
<ul class="ck">{''.join(li(p) for p in clear)}</ul>
<p>Mắt vừa cận vừa loạn có thể chọn lens cận loạn:</p>
<ul class="ck">{''.join(li(p) for p in loan)}</ul>
<h2 id="nhan-biet">Cách nhận biết lens Hàn Quốc chính hãng</h2>
<ol class="st"><li><b>Hộp và lọ còn niêm phong.</b> Bao bì in rõ tên mẫu, độ cận, đường kính (DIA), độ cong (BC), số lô và hạn sử dụng.</li>
<li><b>Mua ở đại lý có địa chỉ rõ ràng.</b> Cửa hàng chính hãng có hóa đơn và <a href="chinh-sach-bao-hanh-doi-tra.html">chính sách bảo hành, đổi trả</a> cho lens lỗi do nhà sản xuất.</li>
<li><b>Giá đúng bảng giá niêm yết.</b> Lens rẻ bất thường so với giá trên là dấu hiệu nên cẩn trọng.</li>
<li><b>Có tư vấn độ và hướng dẫn sử dụng.</b> Người bán chính hãng sẽ hỏi độ cận, thói quen đeo và dặn cách vệ sinh lens.</li></ol>
<h2 id="kinh-nghiem">Kinh nghiệm chọn lens khi mua ở {e(a)}</h2>
<ol class="st">{''.join('<li><b>%s.</b> %s</li>' % (e(t), e(x)) for t, x in tips)}</ol>
<p class="note">Lens áp tròng là thiết bị y tế. Nếu mắt đỏ, đau hoặc nhìn mờ kéo dài, hãy tháo lens và đến chuyên viên nhãn khoa &amp; nhãn kính để được kiểm tra.</p>
''' + (f'<h2 id="xem-them">Xem thêm ở {e(a)}</h2>\n{links(rel)}\n' if rel else '') + f'<p>Xem toàn bộ <a href="{HUB}.html">địa chỉ mua kính áp tròng gần bạn</a> hoặc <a href="dai-ly-qeye-lens-toan-quoc.html">hệ thống đại lý Qeye Lens toàn quốc</a>.</p>\n'
        faq = [('Mua lens Hàn Quốc chính hãng ở %s ở đâu?' % a, 'Bạn có thể mua tại %s, địa chỉ %s%s. Đây là đại lý Qeye Lens bán lens nhập khẩu Hàn Quốc chính hãng.' % (first['name'], first['addr'], more)),
               ('Lens màu Hàn Quốc giá bao nhiêu?', 'Lens màu Qeye có giá 280.000đ (Basic Lens), 300.000đ (High Quality) và 350.000đ (Luxury, Premium) một cặp.'),
               ('Lens cận Hàn Quốc dùng được bao lâu?', 'Tùy loại: Clear 1day dùng 1 ngày, Clear Innovation 1 tháng, Clear Oxy 3 tháng, Clear New và đa số lens màu dùng 6 tháng.'),
               ('Cận nặng có đeo được lens Hàn Quốc không?', 'Được. Nhiều mẫu lens màu đáp ứng độ cận đến -10.00, lens trong suốt Clear New đáp ứng đến -20.00.')]
        prod_cards = [card(p) for p in picks[:2]] + [card(clear[0]), card(loan[0])]
        cta = ('Cần tư vấn chọn lens Hàn Quốc ở %s?' % a, 'Nhắn Zalo hoặc gọi để được tư vấn độ, màu lens và chỉ đường đến cửa hàng gần bạn nhất.')
        crumb, og = 'Lens Hàn Quốc %s' % e(a), picks[0]['img']

    AB.page(k, title, desc, crumb, h1, quick, lead, prod_cards, body, faq, cta, og)
    fix_canonical(k)


def main():
    a = sys.argv[1:]
    sys.path.insert(0, T)
    if '--init' in a:
        return init()
    if '--init2' in a:
        return init2()
    queue = json.load(open(Q, encoding='utf-8'))
    date = a[a.index('--date') + 1] if '--date' in a else None
    done = []
    if '--next' in a:
        assert date, '--date YYYY-MM-DD'
        n = int(a[a.index('--next') + 1])
        for it in [x for x in queue if x['status'] == 'todo'][:n]:
            it['status'], it['date'] = 'draft', date
            done.append(it['slug'])
    if '--publish' in a:
        for it in queue:
            if it['status'] == 'draft':
                it['status'] = 'published'
                done.append(it['slug'])
    json.dump(queue, open(Q, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    live = [x for x in queue if x['status'] in ('draft', 'published')]
    for it in live:
        article(it, queue, it['date'])
    if live:
        hub(queue, max(x['date'] for x in live))
    sm = open('sitemap.xml', encoding='utf-8').read()
    for x in [x for x in queue if x['status'] == 'published'] + ([dict(slug=HUB, date=max(x['date'] for x in live))] if any(x['status'] == 'published' for x in queue) else []):
        u = BASE + x['slug']
        if '<loc>%s</loc>' % u not in sm:
            sm = sm.replace('</urlset>', '  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>' % (u, x['date']))
    open('sitemap.xml', 'w', encoding='utf-8').write(sm)
    print(json.dumps(dict(changed=done, total_live=len(live), todo=sum(x['status'] == 'todo' for x in queue)), ensure_ascii=False))


if __name__ == '__main__':
    main()
