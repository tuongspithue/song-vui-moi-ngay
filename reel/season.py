"""Nền, hiệu ứng và trang phục theo các dịp đặc biệt trong năm (dùng chung cho mọi loạt bài của Sống vui mỗi ngày).
Dịp nào đang diễn ra (theo ngày Việt Nam) thì build() trong show.py bật giao diện đó; ngoài dịp thì giữ giao diện thường.
Xem thử một dịp bất kỳ: đặt biến môi trường SEASON=<mã dịp> (hoặc SEASON=off), hoặc SEASON_DATE=YYYY-MM-DD."""
import os, math, time, random, datetime as dt

W, H = 1080, 1920

# ngày mùng 1 Tết Nguyên Đán và ngày Rằm tháng 8 (Trung thu) theo dương lịch
TET = {2026: (2, 17), 2027: (2, 6), 2028: (1, 26), 2029: (2, 13), 2030: (2, 3), 2031: (1, 23), 2032: (2, 11), 2033: (1, 31), 2034: (2, 19), 2035: (2, 8)}
TRUNG_THU = {2026: (9, 25), 2027: (9, 15), 2028: (10, 3), 2029: (9, 22), 2030: (9, 12), 2031: (10, 1), 2032: (9, 19), 2033: (9, 8), 2034: (9, 27), 2035: (9, 16)}

# mỗi dịp: key, tên, cửa sổ ngày, nền trên/dưới, màu nhấn, emoji nền trôi, emoji rơi/bay, kiểu hiệu ứng, dây trang trí trên cùng,
# trang trí hai góc dưới, lời chúc, lời chúc tiếng Anh, thẻ bắt đầu bằng #, mũ của Mèo và Robot, cổ của Mèo và Robot
SEASONS = [
    dict(key='tet', name='Tết Nguyên Đán', win=('lunar', TET, -12, 5), bg=('#E03131', '#FFB703'), accent='#A61E1E', ink='#7A1010',
         float='🏮🧧🌸🌼', fx='🌸🌼🧧🏮', mode='fall', garland='🏮🌸🧧🌼', corner='🌸🏮', emoji='🧧',
         greet='Chúc mừng năm mới! Vạn sự như ý', en='Happy Lunar New Year!', tags='TetNguyenDan ChucMungNamMoi', hat=('flower', 'top'), neck=('bowtie', None)),
    dict(key='trungthu', name='Tết Trung thu', win=('lunar', TRUNG_THU, -10, 0), bg=('#1E1B4B', '#5B21B6'), accent='#F59F00', ink='#FFFFFF',
         float='🏮🌕⭐🐰', fx='🏮🌕⭐🐰', mode='rise', garland='🏮⭐🏮🌕', corner='🏮🐰', emoji='🌕',
         greet='Vui Tết Trung thu!', en='Happy Mid-Autumn Festival!', tags='TetTrungThu', hat=('crown', 'flower'), neck=(None, None)),
    dict(key='xmas', name='Giáng sinh', win=('fix', 12, 17, 12, 26), bg=('#1E8E5A', '#0B4F3A'), accent='#C92A2A', ink='#FFFFFF',
         float='🎄🎁⭐🔔', fx='❄️❄️❄️⛄', mode='fall', garland='🎄🎁⭐🔔', corner='🎄🎁', emoji='🎄',
         greet='Giáng sinh vui vẻ!', en='Merry Christmas!', tags='GiangSinh MerryChristmas', hat=('santa', 'beanie'), neck=('scarf_red', None)),
    dict(key='newyear', name='Năm mới dương lịch', win=('fix', 12, 27, 1, 2), bg=('#1B1464', '#6C2BD9'), accent='#F59F00', ink='#FFFFFF',
         float='🎆🎉✨🥂', fx='✨🎉🎊', mode='fire', garland='🎆🎉✨🎊', corner='🎉🥂', emoji='🎆',
         greet='Chúc mừng năm mới!', en='Happy New Year!', tags='NamMoi HappyNewYear', hat=('top', 'birthday'), neck=('bowtie', None)),
    dict(key='valentine', name='Valentine', win=('fix', 2, 10, 2, 14), bg=('#FF8FB1', '#E64980'), accent='#AD1457', ink='#6B0F3A',
         float='💖💗💕🌹', fx='💖💗💕', mode='rise', garland='💖🌹💕💗', corner='🌹💖', emoji='💖',
         greet='Valentine ngọt ngào!', en='Happy Valentine\'s Day!', tags='Valentine', hat=('flower', 'top'), neck=('bowtie', None)),
    dict(key='women83', name='Quốc tế Phụ nữ 8/3', win=('fix', 3, 5, 3, 8), bg=('#FFC1E3', '#B197FC'), accent='#C2255C', ink='#5A1A4F',
         float='🌷🌸💐🌺', fx='🌷🌸💐', mode='rise', garland='🌷🌸💐🌺', corner='💐🌷', emoji='💐',
         greet='Chúc mừng 8/3!', en='Happy Women\'s Day!', tags='QuocTePhuNu 8thang3', hat=('flower', 'crown'), neck=('bowtie', None)),
    dict(key='reunify', name='30/4 và 1/5', win=('fix', 4, 27, 5, 1), bg=('#E03131', '#FFD43B'), accent='#A61E1E', ink='#7A1010',
         float='⭐🎆🌟🎇', fx='⭐🌟🎆', mode='fire', garland='⭐🎆🌟🎇', corner='🎆⭐', emoji='⭐',
         greet='Mừng 30/4 và 1/5!', en='Reunification Day!', tags='30thang4 1thang5', hat=('nonla', 'cap'), neck=(None, None)),
    dict(key='children', name='Quốc tế Thiếu nhi 1/6', win=('fix', 5, 28, 6, 1), bg=('#74C0FC', '#FFD43B'), accent='#E8590C', ink='#0B3C5D',
         float='🎈🎠🍭🧸', fx='🎈🎠🍭', mode='rise', garland='🎈🍭🎈🧸', corner='🎈🧸', emoji='🎈',
         greet='Chúc mừng Quốc tế Thiếu nhi 1/6!', en='Happy Children\'s Day!', tags='QuocTeThieuNhi 1thang6', hat=('birthday', 'beanie'), neck=('bowtie', None)),
    dict(key='national', name='Quốc khánh 2/9', win=('fix', 8, 29, 9, 2), bg=('#E03131', '#FFD43B'), accent='#A61E1E', ink='#7A1010',
         float='⭐🎆🌟🎇', fx='⭐🌟🎆', mode='fire', garland='⭐🎆🌟🎇', corner='🎆⭐', emoji='⭐',
         greet='Mừng Quốc khánh 2/9!', en='Vietnam National Day!', tags='QuocKhanh 2thang9', hat=('nonla', 'cap'), neck=(None, None)),
    dict(key='women2010', name='Phụ nữ Việt Nam 20/10', win=('fix', 10, 17, 10, 20), bg=('#FFB3C6', '#FF6F91'), accent='#AD1457', ink='#6B0F3A',
         float='🌹💐🌷🌸', fx='🌹💐🌷', mode='rise', garland='🌹💐🌷🌸', corner='🌹💐', emoji='🌹',
         greet='Chúc mừng 20/10!', en='Vietnamese Women\'s Day!', tags='20thang10 PhuNuVietNam', hat=('flower', 'crown'), neck=('bowtie', None)),
    dict(key='halloween', name='Halloween', win=('fix', 10, 26, 10, 31), bg=('#2B1B4F', '#E8590C'), accent='#E8590C', ink='#FFFFFF',
         float='🎃👻🦇🕸️', fx='🦇🎃👻', mode='fall', garland='🎃🦇👻🕸️', corner='🎃👻', emoji='🎃',
         greet='Halloween vui vẻ!', en='Happy Halloween!', tags='Halloween', hat=('wizard', 'pirate'), neck=(None, None)),
    dict(key='teacher', name='Nhà giáo Việt Nam 20/11', win=('fix', 11, 15, 11, 20), bg=('#A5D8FF', '#5C7CFA'), accent='#D9480F', ink='#0B2A6B',
         float='🌻📚✏️💐', fx='🌻💐📚✏️', mode='fall', garland='🌻📚💐✏️', corner='🌻📚', emoji='🌻',
         greet='Chúc mừng Ngày Nhà giáo Việt Nam 20/11!', en='Vietnamese Teachers\' Day!', tags='20thang11 NhaGiaoVietNam', hat=('grad', 'top'), neck=('bowtie', None)),
]
BY_KEY = {s['key']: s for s in SEASONS}


def chars(s):
    """Tách chuỗi emoji thành từng ký tự, bỏ ký tự chọn kiểu hiển thị (U+FE0F)."""
    return [c for c in s if c != '\ufe0f']


def vn_today():
    ov = os.environ.get('SEASON_DATE')
    if ov:
        try: return dt.date.fromisoformat(ov)
        except Exception: pass
    return dt.datetime.utcfromtimestamp(time.time() + 7 * 3600).date()


def _in(s, today):
    w = s['win']; y = today.year
    if w[0] == 'lunar':
        tab, a, b = w[1], w[2], w[3]
        if y not in tab: return False
        d0 = dt.date(y, *tab[y])
        return d0 + dt.timedelta(days=a) <= today <= d0 + dt.timedelta(days=b)
    _, m1, d1, m2, d2 = w
    start, end = (today.month, today.day), None
    cur = (today.month, today.day)
    if (m1, d1) <= (m2, d2): return (m1, d1) <= cur <= (m2, d2)
    return cur >= (m1, d1) or cur <= (m2, d2)  # dịp vắt qua năm mới


def active(today=None):
    """Trả về dịp đang diễn ra (dict) hoặc None."""
    ov = os.environ.get('SEASON', '').strip().lower()
    if ov in ('off', 'none', '0'): return None
    if ov in BY_KEY: return BY_KEY[ov]
    today = today or vn_today()
    for s in SEASONS:
        if _in(s, today): return s
    return None


# ---------------------------------------------------------------- hiệu ứng
def _ease_out(p): p = min(1, max(0, p)); return 1 - (1 - p) ** 3


def make_particles(S, seed):
    r = random.Random(seed * 31 + 5)
    pool = chars(S['fx'])
    out = []
    for i in range(16):
        out.append(dict(ch=r.choice(pool), x=r.uniform(20, W - 20), y=r.uniform(0, H + 200), sp=r.uniform(70, 150), sz=r.randint(54, 112),
                        ph=r.uniform(0, 6.28), rot=r.uniform(-30, 30), rs=r.uniform(-40, 40)))
    return out


def _fire(im, t, S, M):
    from PIL import ImageDraw
    d = ImageDraw.Draw(im); cols = ['#FFD43B', '#FF6B6B', '#69DB7C', '#74C0FC', '#FFFFFF', '#DA77F2']
    for k in range(6):
        per = 3.4; u = ((t + k * 0.57) % per) / per; idx = int((t + k * 0.57) // per)
        r = random.Random(k * 977 + idx * 131)
        cx, cy = r.uniform(180, W - 180), r.uniform(380, 1050)
        if u > 0.72: continue
        p = u / 0.72; rad = 250 * _ease_out(p); col = cols[(k + idx) % len(cols)]; n = 26
        for i in range(n):
            a = 6.2832 * i / n + k
            px = cx + rad * math.cos(a); py = cy + rad * math.sin(a) + 120 * p * p
            s = 3 + 11 * (1 - p)
            d.ellipse((px - s, py - s, px + s, py + s), fill=col)
            if p < 0.6:
                qx = cx + rad * 0.72 * math.cos(a); qy = cy + rad * 0.72 * math.sin(a) + 120 * (p * 0.8) ** 2
                s2 = s * 0.55; d.ellipse((qx - s2, qy - s2, qx + s2, qy + s2), fill=col)


def draw_fx(im, t, S, P, M):
    """Vẽ hiệu ứng động của dịp lên nền (gọi trong Stage.base)."""
    mode = S['mode']
    if mode == 'fire': _fire(im, t, S, M)
    for p in P:
        if mode == 'rise':
            y = H + 120 - (p['y'] + p['sp'] * t) % (H + 260); x = p['x'] + 34 * math.sin(t * 0.9 + p['ph']); rot = 0
        else:
            y = (p['y'] + p['sp'] * t) % (H + 260) - 130; x = p['x'] + 46 * math.sin(t * 0.8 + p['ph']); rot = p['rot'] + p['rs'] * t
        if mode == 'fire':
            y = H - (p['y'] * 0.7 + p['sp'] * 0.5 * t) % (H + 200); rot = p['rot'] + p['rs'] * t
        M.paste_emoji(im, p['ch'], x, y, int(p['sz'] * (0.7 if mode == 'fire' else 1)), rot=rot, alpha=0.85)


def build_deco(S, M):
    """Hai dải trang trí tĩnh: dây treo trên cùng và hai cụm ở góc dưới. Trả về (dải trên, dải dưới)."""
    from PIL import Image, ImageDraw
    top = Image.new('RGBA', (W, 84), (0, 0, 0, 0)); d = ImageDraw.Draw(top)
    pts = []
    for i in range(0, W + 1, 12): pts.append((i, 14 + 10 * math.sin(i / W * 6.2832 * 3)))
    d.line(pts, fill=(255, 255, 255, 170), width=4)
    g = chars(S['garland']); n = 9
    for i in range(n):
        x = (i + 0.5) * W / n; y = 14 + 10 * math.sin(x / W * 6.2832 * 3)
        M.paste_emoji(top, g[i % len(g)] if len(g) > 0 else '✨', x, y + 34, 62)
    bot = Image.new('RGBA', (W, 230), (0, 0, 0, 0))
    c = chars(S['corner'])
    M.paste_emoji(bot, c[0], 105, 140, 190); M.paste_emoji(bot, c[-1], 235, 185, 110)
    M.paste_emoji(bot, c[0], W - 105, 140, 190); M.paste_emoji(bot, c[-1], W - 235, 185, 110)
    return top, bot


# các phối màu nền thay thế cho từng dịp: (màu trên, màu dưới, màu nhấn). Mỗi video chọn một bộ khác nhau.
ALTS = {
    'xmas': [('#1E8E5A', '#0B4F3A', '#C92A2A'), ('#B3202A', '#6B0F1A', '#1E8E5A'), ('#0B1D4D', '#1C4E9C', '#F59F00'), ('#7DD3FC', '#1E6FD9', '#C92A2A'),
             ('#F59F00', '#B5380F', '#1E8E5A'), ('#3B1C6B', '#C2255C', '#F59F00'), ('#0F766E', '#134E4A', '#F43F5E'), ('#FDE68A', '#16A34A', '#C92A2A')],
    'newyear': [('#1B1464', '#6C2BD9', '#F59F00'), ('#0B1D4D', '#D97706', '#FDE047'), ('#134E4A', '#BE185D', '#FDE047'), ('#111827', '#7C3AED', '#22D3EE')],
    'tet': [('#E03131', '#FFB703', '#A61E1E'), ('#9B1C1C', '#E03131', '#FFB703'), ('#FF8FB1', '#FFB703', '#A61E1E'), ('#FFB703', '#E8590C', '#A61E1E')],
    'trungthu': [('#1E1B4B', '#5B21B6', '#F59F00'), ('#0B1D4D', '#1D4ED8', '#FDE047'), ('#312E81', '#DB2777', '#FDE047')],
    'valentine': [('#FF8FB1', '#E64980', '#AD1457'), ('#9D174D', '#F43F5E', '#FDE68A'), ('#FBCFE8', '#A855F7', '#BE185D')],
    'halloween': [('#2B1B4F', '#E8590C', '#E8590C'), ('#111827', '#7C3AED', '#F97316'), ('#14532D', '#7E22CE', '#F97316')],
    'children': [('#74C0FC', '#FFD43B', '#E8590C'), ('#FF8FB1', '#FFD43B', '#1971C2'), ('#69DB7C', '#4DABF7', '#E8590C')],
}


def pick_bg(s, salt):
    a = ALTS.get(s['key'])
    return a[salt % len(a)] if a else (s['bg'][0], s['bg'][1], s['accent'])
