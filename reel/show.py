"""Bản mới 'gameshow tí hon': Mèo Vui (tiếng Việt) + Robot Tây (tiếng Anh).
Ba loạt: KIND=meo (Mèo đố, Robot đoán sai) | odd (Tìm emoji khác biệt) | emoji (Đuổi hình bắt chữ).
Hiện chỉ DỰNG video xem thử (không đăng). Dùng lại phông, emoji, âm thanh của make.py."""
import subprocess, os, sys, json, math, random, subprocess, asyncio, time
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make as M
import music
import season

W, H, FPS, SR, WORK = 1080, 1920, 30, M.SR, M.WORK
KIND = os.environ.get('KIND', 'meo')
C = int(os.environ.get('COUNTER', '0'))
KC = C  # số tin ĐÃ ĐĂNG của riêng loạt này (make.py truyền vào) - dùng để chọn nội dung lần lượt, không trùng khi đăng nhiều tin/ngày
CAT_VOICES = ['vi-VN-HoaiMyNeural', 'vi-VN-NamMinhNeural']
BOT_VOICES = ['en-US-GuyNeural', 'en-US-AndrewNeural', 'en-GB-SoniaNeural']
BOT_FONT = 'ChakraPetch-Bold.ttf'
BOT_FILL, BOT_FG, BOT_SUB = '#10243E', '#E6FBFF', '#7FE9FF'

IS_LONG = False  # True = khung ngang 1920x1080 (video dài), False = khung dọc 1080x1920 (Reel/Shorts)
SEASON = None  # dịp đặc biệt đang bật (do build() đặt); None = giao diện thường
THINK = 8.0  # số giây cho người xem suy nghĩ (Apps Script có thể gửi data.think để đổi)
GUESS_DEFAULT = ('Hmm... is it a banana?', 'Hừm… là quả chuối hả?')
KINDS = {  # mã: (tên Việt, tên Anh, câu Mèo hỏi)
    'TN': ('Thành ngữ', 'Vietnamese idiom', 'Đây là thành ngữ gì?'), 'TU': ('Tục ngữ', 'Vietnamese proverb', 'Đây là câu tục ngữ nào?'),
    'MA': ('Món ăn', 'Vietnamese food', 'Đây là món gì?'), 'DD': ('Địa danh', 'Place in Vietnam', 'Đây là nơi nào?'),
    'VH': ('Văn hoá', 'Vietnamese culture', 'Đây là gì?'), 'GC': ('Ghép chữ', 'Word puzzle', 'Ghép lại thành từ gì?'),
    # bộ cho trẻ em
    'CV': ('Con vật', 'Animal', 'Đây là con gì nhỉ?'), 'QU': ('Trái cây & rau củ', 'Fruit and veggie', 'Đây là quả hay củ gì nhỉ?'),
    'DV': ('Đồ vật', 'Everyday object', 'Đây là đồ vật gì nhỉ?'), 'NN': ('Nghề nghiệp', 'Job', 'Đây là nghề gì nhỉ?'),
    'PT': ('Phương tiện', 'Vehicle', 'Đây là phương tiện gì nhỉ?'), 'AT': ('Tiếng kêu', 'Animal sound', 'Con vật này kêu thế nào nhỉ?'),
    'MS': ('Màu sắc', 'Color', 'Đây là màu gì nhỉ?'), 'PM': ('Pha màu', 'Mixing colors', 'Trộn hai màu này ra màu gì nhỉ?'),
    'DE': ('Đếm số', 'Counting', 'Có bao nhiêu nào? Đếm cùng Mèo nhé!'), 'CX': ('Cảm xúc', 'Feeling', 'Bạn nhỏ này đang thế nào nhỉ?'),
    'HD': ('Hoạt động', 'Action', 'Bạn nhỏ đang làm gì nhỉ?'), 'TT': ('Thiên nhiên', 'Nature', 'Đây là gì nhỉ?'),
    'AV': ('Đồ ăn vặt', 'Snack', 'Đây là món gì nhỉ?'), 'CT': ('Cơ thể', 'Body part', 'Đây là bộ phận nào nhỉ?'),
    'DC': ('Đồ chơi', 'Toy', 'Đây là đồ chơi gì nhỉ?'),
}
KIND_BY_NAME = {v[0].lower(): k for k, v in KINDS.items()}
ODD_PAIRS = [
    [('🍎', '🍅'), ('🌕', '🌝'), ('🍊', '🍑'), ('🐶', '🐺'), ('🐱', '🐯'), ('⚽', '🏐'), ('🌹', '🌷'), ('🍓', '🍒'), ('🐸', '🐢'), ('🌞', '🌻'),
     ('🐰', '🐭'), ('🦁', '🐯'), ('🍩', '🍪'), ('⭐', '🌟'), ('🐔', '🐤'), ('🍉', '🍈'), ('🚗', '🚕'), ('🎈', '🍎')],
    [('😄', '😁'), ('🙂', '🙃'), ('🐵', '🙈'), ('😉', '😜'), ('😎', '🤓'), ('😺', '😸'), ('🙈', '🙉'), ('😇', '😊'), ('😋', '😛'), ('😴', '😪'),
     ('🌛', '🌜'), ('🐼', '🐨'), ('😻', '😽'), ('😢', '😥'), ('🤗', '😊'), ('🐻', '🐹'), ('🍋', '🍐'), ('🌼', '🌻')],
    [('😮', '😯'), ('😀', '😃'), ('🕐', '🕑'), ('😃', '😄'), ('🌑', '🌚'), ('😐', '😑'), ('🙁', '😕'), ('😦', '😧'), ('🕒', '🕓'), ('😬', '😁'),
     ('😌', '😔'), ('😆', '😝'), ('🌓', '🌔'), ('😲', '😮'), ('🕕', '🕖'), ('😗', '😙'), ('🌖', '🌕'), ('😊', '☺')],
]


# Lịch tuần 30 bài (từ 9/12): Thứ 2-6 mỗi ngày 4 bài (6:30, 11:45, 16:30, 19:30), Thứ 7 và Chủ nhật mỗi ngày 5 bài (thêm 7:30). Mỗi tuần (theo lượt xem YouTube 9/12): Tìm khác biệt 6, Đuổi hình 5, Vua Tiếng Việt 4, Mèo đố 4, Quy luật 4, 10 giây tiếng Anh 4, Đúng hay Sai 3.
# Đuổi hình, Tìm khác biệt, tiếng Anh ưu tiên khung 16:30-21:00 (tốt nhất theo thống kê). PHẢI khớp CFG trong Apps Script (appscript/Code.gs).
WEEK_PLAN = [
    ['tienganh', 'thi', 'quyluat', 'odd', 'emoji', 'vuatv'],  # Thứ 2
    ['dungsai', 'lop', 'tienganh', 'meo', 'emoji', 'nhip'],  # Thứ 3
    ['quyluat', 'thi', 'vuatv', 'odd', 'emoji', 'dungsai'],  # Thứ 4
    ['tienganh', 'lop', 'cups', 'meo', 'emoji', 'nhip'],  # Thứ 5
    ['vuatv', 'thi', 'dungsai', 'odd', 'emoji', 'tienganh'],  # Thứ 6
    ['cups', 'lop', 'quyluat', 'odd', 'emoji', 'nhip'],  # Thứ 7
    ['vuatv', 'thi', 'dungsai', 'meo', 'emoji', 'cups'],  # Chủ nhật
]
WEEK_EPOCH = '2026-11-23'  # một ngày Thứ Hai
DAY_TIMES = [[(7, 30), (11, 45), (14, 0), (16, 30), (19, 30), (21, 0)]] * 7  # giờ Việt Nam; 7:30, 14:00, 21:00 là mốc dự phòng cho loạt đang tắt (bỏ qua khi tắt)
KIND_VI = {'thu': 'Thử thách mới', 'odd': 'Tìm emoji khác biệt', 'meo': 'Mèo đố', 'emoji': 'Đuổi hình bắt chữ', 'tienganh': '10 giây tiếng Anh', 'quyluat': 'Quy luật nào đây', 'dungsai': 'Đúng hay sai', 'vuatv': 'Vua Tiếng Việt', 'cups': 'Tìm mèo dưới ly', 'thi': 'Hội thi AI nhất', 'lop': 'Lớp học nhí nhố', 'nhip': 'Đọc theo nhịp'}


def slot_kind(day, idx):
    """Loạt của bài thứ idx (từ 0) trong ngày `day` (số ngày kể từ WEEK_EPOCH)."""
    return WEEK_PLAN[day % 7][idx]


def _epoch_day():
    import calendar
    return calendar.timegm(time.strptime(WEEK_EPOCH, '%Y-%m-%d')) // 86400


def teaser():
    """Hẹn bài kế tiếp theo lịch thật: (giờ, tên loạt)."""
    t = time.gmtime(time.time() + 7 * 3600); now = t.tm_hour * 60 + t.tm_min
    day = int((time.time() + 7 * 3600) // 86400) - _epoch_day()
    off = _cfg_get('disabled', []) or []  # loạt đang tắt ở bảng điều khiển thì không hẹn
    for i, (h, m) in enumerate(DAY_TIMES[day % 7]):
        if h * 60 + m > now + 20 and slot_kind(day, i) not in off: return f"{h}:{m:02d}", KIND_VI[slot_kind(day, i)]
    i = next((k for k in range(len(DAY_TIMES[(day + 1) % 7])) if slot_kind(day + 1, k) not in off), 0)
    h, m = DAY_TIMES[(day + 1) % 7][i]; return f"{h}:{m:02d} mai", KIND_VI[slot_kind(day + 1, i)]


def load_v2(): return json.load(open(os.path.join(M.ROOT, 'data', 'content_v2.json'), encoding='utf8'))


def truthy(v): return str(v).strip().lower() in ('1', 'true', 'yes', 'x', 'có')


# ------------------------------------------------------------------ âm thanh
def norm(x, peak=0.85):
    m = float(np.max(np.abs(x))) if len(x) else 0
    return x / m * peak if m > 1e-6 else x


def trim(x, thr=0.012):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0: return x
    return x[max(0, idx[0] - 400):min(len(x), idx[-1] + 2500)]


def _cfg_get(key, default):
    try: return json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'config.json'), encoding='utf8')).get(key, default)
    except Exception: return default


def say(text, voices, tag, rate='+0%', pitch='+0Hz', robot=False):
    """Đọc bằng edge-tts; lỗi thì thử giọng dự phòng (không bỏ tin)."""
    text = ' '.join(text.replace('…', '...').split())
    if voices is CAT_VOICES:  # tốc độ giọng Mèo chỉnh ở bảng điều khiển (config.json: cat_speed, % cộng thêm; mặc định +10)
        try: rate = '%+d%%' % max(-30, min(60, int(rate.rstrip('%')) + int(_cfg_get('cat_speed', 10))))
        except Exception: pass
    def _adj(v, d, unit):  # cộng d vào chuỗi như '+6%' / '+22Hz'
        try: return '%+d%s' % (int(v.replace(unit, '')) + d, unit)
        except Exception: return v
    # nhí nhảnh hơn: giọng Mèo cao hơn chút (config.json: cat_pitch, mặc định +12Hz); Robot và các bạn nhỏ cũng tươi hơn
    if voices is CAT_VOICES: pitch = _adj(pitch, max(0, min(40, int(_cfg_get('cat_pitch', 12)))), 'Hz')
    elif robot: rate = _adj(rate, 6, '%'); pitch = _adj(pitch, 5, 'Hz')
    elif voices is not BOT_VOICES: rate = _adj(rate, 4, '%'); pitch = _adj(pitch, 8, 'Hz')
    if M.DRY_TTS:
        return np.zeros(int(SR * max(0.9, len(text) / 15.0)))
    import edge_tts
    mp3, wav, last = f'{WORK}/{tag}.mp3', f'{WORK}/{tag}.wav', None
    waits = (2, 4, 8, 15, 30, 45, 60, 75)  # dịch vụ giọng đọc hay nghẽn vài phút: chờ dài dần thay vì bỏ tin
    for k in range(len(waits) + 1):
        v = voices[(k // 3) % len(voices)]
        try:
            asyncio.run(edge_tts.Communicate(text, v, rate=rate, pitch=pitch).save(mp3))
            if os.path.getsize(mp3) > 1000:
                M.to_wav(mp3, wav); x = trim(M.read_wav(wav)); break
        except Exception as e:
            last = e; print('TTS lỗi', tag, v, str(e)[:120]); time.sleep(waits[min(k, len(waits) - 1)])
    else:
        raise RuntimeError(f'TTS thất bại ({tag}): {last}')
    if robot:  # giọng hơi "máy"
        t = np.arange(len(x)) / SR
        x = 0.62 * x + 0.38 * x * np.sin(2 * np.pi * 72 * t)
    return norm(x)


def _t(d): return np.arange(int(SR * d)) / SR


def sfx_pop():
    t = _t(0.09); f = 420 + 5200 * t
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 38) * 0.5


def sfx_ting():
    t = _t(1.0)
    return sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1318.5, .5), (1975.5, .3), (2637, .2))) * np.exp(-t * 5) * 0.55


def sfx_win():
    out = np.zeros(int(SR * 0.9))
    for i, f in enumerate((523.25, 659.25, 783.99, 1046.5)):
        t = _t(0.5); n = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) * 0.32
        s = int(SR * 0.085 * i); out[s:s + len(n)] += n[:len(out) - s]
    return out


def sfx_buzz():
    t = _t(0.42)
    x = sum(np.sin(2 * np.pi * 138 * k * t) / k for k in (1, 3, 5, 7))
    return x * np.minimum(1, (0.42 - t) * 30) * np.minimum(1, t * 60) * 0.22


def sfx_bonk():
    """Tiếng gõ BỐP: cú thịch trầm + tiếng click + tiếng lò xo boing."""
    t = _t(0.5); thump = np.sin(2 * np.pi * (170 * np.exp(-t * 9) + 45) * t) * np.exp(-t * 11)
    click = np.random.default_rng(5).standard_normal(len(t)) * np.exp(-t * 90) * 0.5
    boing = np.sin(2 * np.pi * (330 + 90 * np.sin(2 * np.pi * 11 * t)) * t) * np.exp(-t * 6) * np.minimum(1, t * 25) * 0.28
    return (thump * 0.95 + click + boing) * 0.85


def sfx_riser(d=0.45):
    t = _t(d); return np.sin(2 * np.pi * (260 + 900 * (t / d) ** 2) * t) * (t / d) * 0.13


def sfx_whoosh():
    t = _t(0.3); n = np.random.default_rng(3).standard_normal(len(t))
    n = np.convolve(n, np.ones(24) / 24, 'same')
    return n * np.sin(np.pi * t / 0.3) ** 2 * 0.9


def get_laugh(k, maxsec):
    d = os.path.join(M.ROOT, 'assets', 'laugh'); M.fetch_laughs(d)
    fs = [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith(('.mp3', '.wav', '.m4a', '.ogg'))] if os.path.isdir(d) else []
    if fs:
        M.to_wav(fs[k % len(fs)], f'{WORK}/laugh.wav'); lg = M.read_wav(f'{WORK}/laugh.wav')[:int(SR * maxsec)].copy()
        n = min(len(lg), int(SR * 0.2)); lg[-n:] *= np.linspace(1, 0, n)
        print('Tiếng cười: tệp thật', os.path.basename(fs[k % len(fs)])); return norm(lg, 0.75)
    print('Tiếng cười: tổng hợp (không tải được tệp thật)')
    return M.synth_laugh(k + 5)[:int(SR * maxsec)]


class Track:
    def __init__(self): self.items, self.speak = [], {'cat': [], 'bot': []}
    def put(self, x, at, who=None):
        self.items.append((at, x, who))
        if who: self.speak[who].append((at, at + len(x) / SR))
        return at + len(x) / SR
    def mix(self, total):
        out = np.zeros(int(SR * total) + SR); env = {}
        for who in ('cat', 'bot'):
            tr = np.zeros_like(out)
            for at, x, w in self.items:
                if w == who: s = int(at * SR); tr[s:s + len(x)] += x[:len(tr) - s]
            n = int(total * FPS) + 2; step = SR // FPS
            e = np.array([np.sqrt(np.mean(tr[i * step:(i + 1) * step] ** 2) + 1e-12) for i in range(n)])
            e = e / e.max() if e.max() > 1e-4 else None
            env[who] = e
        for at, x, w in self.items:
            s = int(at * SR); out[s:s + len(x)] += x[:len(out) - s]
        return np.clip(out[:int(SR * total)], -1, 1), env


# ------------------------------------------------------------------ hình
def ease_back(p):
    p = min(1, max(0, p)); return 1 + 2.70158 * (p - 1) ** 3 + 1.70158 * (p - 1) ** 2


def ease(p): p = min(1, max(0, p)); return 1 - (1 - p) ** 3


def set_format(long):
    """Đổi khung hình: video dài (ngang 1920x1080) hoặc Reel/Shorts (dọc 1080x1920). Gọi trước khi dựng."""
    global W, H, IS_LONG
    IS_LONG = bool(long); W, H = (1920, 1080) if long else (1080, 1920)
    season.W, season.H = W, H


def gradient(c1, c2):
    a, b = np.array(M.hexrgb(c1), float), np.array(M.hexrgb(c2), float)
    t = np.linspace(0, 1, H)[:, None]
    col = (a * (1 - t) + b * t).astype(np.uint8)
    arr = np.repeat(col[:, None, :], W, axis=1)
    return Image.fromarray(np.dstack([arr, np.full((H, W), 255, np.uint8)]), 'RGBA')


def paste_c(canvas, im, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.02 or alpha <= 0.02: return
    if abs(scale - 1) > 0.004:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if alpha < 0.995:
        im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)),
                           ) if 0 <= cx - im.width / 2 and cx + im.width / 2 <= W and 0 <= cy - im.height / 2 and cy + im.height / 2 <= H else _paste_clip(canvas, im, cx, cy)


def _paste_clip(canvas, im, cx, cy):
    x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    tmp = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); tmp.paste(im, (x, y)); canvas.alpha_composite(tmp)


def card(main, sub, fname, weight, fill, fg, subfg, w=940, maxh=620, tail=None, header=None, accent='#D6336C', top=None, max_size=88, sub_ratio=0.6):
    """Thẻ chữ bo góc (có bóng, có 'đuôi' chỉ về nhân vật đang nói). Trả về ảnh RGBA, tâm thẻ = tâm ảnh."""
    try:  # chữ phụ màu vàng/nhạt trên thẻ sáng khó đọc: đổi sang cam đậm
        if KIND not in ('odd', 'meo', 'emoji') and isinstance(fill, str) and isinstance(subfg, str) and M.lum(M.hexrgb(fill)) > 200 and M.lum(M.hexrgb(subfg)) > 150: subfg = '#C2410C'
    except Exception: pass
    pad = 52; inner = w - 2 * pad
    hh = 70 if header else 0
    ft = M.font(M.TAGFONT, 34) if top else None
    lt = M.wrap(top, ft, inner) if top else []
    th_ = len(lt) * M.lh(ft) + 18 if top else 0
    for s in range(max_size, 30, -3):
        fm, fs = M.font(fname, s, weight), M.font(fname, max(26, int(s * sub_ratio)), weight)
        lm = M.wrap(main, fm, inner); ls = M.wrap(sub, fs, inner) if sub else []
        body = len(lm) * M.lh(fm) + ((20 + len(ls) * M.lh(fs)) if ls else 0)
        if body + hh + th_ + 2 * pad <= maxh and max(fm.getlength(x) for x in lm) <= inner: break
    h = body + hh + th_ + 2 * pad
    m, tl = 40, 56
    im = Image.new('RGBA', (w + 2 * m, h + 2 * (m + tl)), (0, 0, 0, 0))
    x0, y0 = m, m + tl
    def shape(d, dx, dy, col):
        d.rounded_rectangle((x0 + dx, y0 + dy, x0 + w + dx, y0 + h + dy), 54, fill=col)
        if tail:
            tx = x0 + (170 if tail == 'left' else w - 170) + dx
            d.polygon([(tx - 44, y0 + h + dy - 2), (tx + 44, y0 + h + dy - 2), (tx + (-60 if tail == 'left' else 60), y0 + h + tl + dy)], fill=col)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); shape(ImageDraw.Draw(sh), 0, 14, (0, 0, 0, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im); shape(d, 0, 0, fill)
    y = y0 + pad
    if header:
        fh = M.font(M.TAGFONT, 36); tw = fh.getlength(header)
        d.rounded_rectangle((x0 + w / 2 - tw / 2 - 30, y - 8, x0 + w / 2 + tw / 2 + 30, y + 50), 29, fill=accent)
        d.text((x0 + w / 2 - tw / 2, y - 2), header, font=fh, fill='#FFFFFF'); y += hh
    if top:
        y = M.draw_lines(d, lt, ft, x0 + w / 2, y, subfg) + 18
    y = M.draw_lines(d, lm, fm, x0 + w / 2, y, fg)
    if ls: M.draw_lines(d, ls, fs, x0 + w / 2, y + 20, subfg)
    return im


def pill(text, size, fill, fg, emoji=None, fname=None, weight=None):
    try:  # chữ trắng trên nền sáng (vàng, cam nhạt) khó đọc: tự đổi sang chữ đậm
        if KIND not in ('odd', 'meo', 'emoji') and str(fg).upper() == '#FFFFFF' and isinstance(fill, str) and M.lum(M.hexrgb(fill)) > 165: fg = '#1B1B2F'
    except Exception: pass
    f = M.font(fname or M.TAGFONT, size, weight); tw = int(f.getlength(text)); e = int(size * 1.25) if emoji else 0
    w, h = tw + e + (16 if emoji else 0) + 2 * int(size * 0.8), int(size * 1.9)
    im = Image.new('RGBA', (w + 24, h + 28), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((12, 16, 12 + w, 16 + h), h // 2, fill=(0, 0, 0, 80))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im); d.rounded_rectangle((12, 8, 12 + w, 8 + h), h // 2, fill=fill)
    x = 12 + int(size * 0.8)
    if emoji: M.paste_emoji(im, emoji, x + e / 2, 8 + h / 2, e); x += e + 16
    a, dsc = f.getmetrics(); d.text((x, 8 + (h - a - dsc) / 2), text, font=f, fill=fg)
    return im


def ring(p, num, fg, bg, r=108):
    """Vòng đếm ngược: p = phần còn lại (1→0), num = số đang hiện."""
    S = 2; R = r * S; size = (R + 16 * S) * 2
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = size // 2
    d.ellipse((c - R, c - R, c + R, c + R), fill=bg)
    d.arc((c - R, c - R, c + R, c + R), -90, -90 + 360 * p, fill=fg, width=22 * S)
    im = im.resize((size // S, size // S), Image.LANCZOS)
    f = M.font(M.TAGFONT, 120); d = ImageDraw.Draw(im); t = str(num); tw = f.getlength(t); a, ds = f.getmetrics()
    d.text((im.width / 2 - tw / 2, im.height / 2 - (a + ds) / 2 - 4), t, font=f, fill='#1B1B2F' if KIND not in ('odd', 'meo', 'emoji') and isinstance(fg, str) and M.lum(M.hexrgb(fg)) > 150 else fg)
    return im


_MC = {}


def outfit_of(who):
    """Bộ đồ theo ngày (giờ Việt Nam): Mèo và Robot mỗi ngày một kiểu, hai bạn không bao giờ trùng nhau."""
    import mascot
    if SEASON:  # dịp đặc biệt: Mèo và Robot mặc đồ theo dịp
        i = 0 if who == 'cat' else 1
        return (SEASON['hat'][i], None, SEASON['neck'][i])
    n = len(mascot.OUTFITS)
    ov = os.environ.get('OUTFIT')
    day = int(ov) if ov not in (None, '') else _vn_days()
    return day % n if who == 'cat' else (day * 5 + 7) % n


def _mascot(who, ch, k, size):
    """Linh vật vẽ riêng (reel/mascot.py), lưu đệm theo cảm xúc, độ mở miệng và bộ đồ."""
    import mascot
    of = outfit_of(who)
    key = (who, ch, int(min(1.0, k) * 6), size, of)
    if key not in _MC: _MC[key] = mascot.draw(who, ch, int(min(1.0, k) * 6) / 6.0, size, of)
    return _MC[key]


class Stage:
    """Nền chuyển động + thanh tiến độ + tên loạt + hai nhân vật."""
    def __init__(self, th, title, title_emoji, total, env, speak, chars=True, char_y=1330, char_size=270):
        self.th, self.total, self.env, self.speak = th, total, env, speak
        self.bg = gradient(th[2], th[3])
        rng = random.Random(C * 7 + 1)
        pool = list(th[7]) + list(M.EXTRA_EMOJI)
        self.S = SEASON; self.fxp = None
        if self.S:  # nền và hiệu ứng theo dịp đặc biệt
            pool = season.chars(self.S['float']); self.fxp = season.make_particles(self.S, KC * 7 + C)
            self.deco_top, self.deco_bot = season.build_deco(self.S, M)
            self.greet = pill(self.S['greet'], 30, '#FFFFFF', self.S['accent'], self.S['emoji'])
        self.float = [(rng.choice(pool), rng.uniform(0, W), rng.uniform(0, H), rng.uniform(40, 110), rng.uniform(70, 130), rng.uniform(0, 6.28)) for _ in range(12)]
        dark = M.lum(M.hexrgb(th[2])) < 110
        self.ink = '#FFFFFF' if dark else th[5]
        self.title = pill(title, 44, th[6], '#FFFFFF', title_emoji)
        self.chars, self.cy, self.cs = chars, char_y, char_size
        self.tag_cat = pill('Mèo Vui', 30, '#FFFFFF', th[5]); self.tag_bot = pill('Robot Tây', 30, BOT_FILL, BOT_FG)

    def talk(self, who, t):
        e = self.env.get(who); f = int(t * FPS)
        if e is not None: return float(e[min(f, len(e) - 1)])
        return abs(math.sin(t * 11)) if any(s <= t <= x for s, x in self.speak[who]) else 0.0

    def base(self, t):
        im = self.bg.copy()
        for ch, x, y, sp, sz, ph in self.float:  # emoji trôi nhẹ lên trên
            yy = (y - sp * t) % (H + 200) - 100; xx = x + 26 * math.sin(t * 0.9 + ph)
            M.paste_emoji(im, ch, xx, yy, int(sz), alpha=0.28)
        if self.S:
            season.draw_fx(im, t, self.S, self.fxp, M)
            im.alpha_composite(self.deco_top, (0, 0)); im.alpha_composite(self.deco_bot, (0, H - 230)) if not IS_LONG else im.alpha_composite(self.deco_bot, (0, H - 230))
            paste_c(im, self.greet, 330 if IS_LONG else W / 2, (74 if IS_LONG else 112) + 4 * math.sin(t * 2.4), 0.8 + 0.2 * ease_back(t / 0.5))
        d = ImageDraw.Draw(im); by = 12 if IS_LONG else 150
        d.rounded_rectangle((100, by, W - 100, by + 14), 7, fill=(255, 255, 255, 110))
        d.rounded_rectangle((100, by, 100 + (W - 200) * min(1, t / self.total), by + 14), 7, fill=self.th[6])
        paste_c(im, self.title, W / 2, 84 if IS_LONG else 240, 0.7 + 0.3 * ease_back(t / 0.3))
        return im

    def char(self, im, who, ch, t, over=None, x=None, y=None, size=None, boost=1.0):
        x = x if x is not None else (250 if who == 'cat' else 830); y = y or self.cy; size = size or self.cs
        k = self.talk(who, t) * boost
        bob = 6 * math.sin(t * 2.2 + (0 if who == 'cat' else 1.7))
        d = ImageDraw.Draw(im); d.ellipse((x - size * 0.38, y + size * 0.47, x + size * 0.38, y + size * 0.57), fill=(0, 0, 0, 45))
        e = _mascot(who, ch, k, size)
        if e is not None:
            sx, sy = 1 + 0.05 * k, 1 + 0.13 * k
            e2 = e.resize((int(e.width * sx), int(e.height * sy)), Image.BILINEAR) if k > 0.03 else e
            im.alpha_composite(e2, (int(x - e2.width / 2), int(y + e.height / 2 - e2.height + bob - 10 * k)))
        if over:
            M.paste_emoji(im, over, x + size * 0.36, y - size * 0.55 + 8 * math.sin(t * 5), int(size * 0.42), rot=10 * math.sin(t * 4))
        paste_c(im, self.tag_cat if who == 'cat' else self.tag_bot, x, y + size * 0.72)


def confetti(im, t, seed=1, n=55):
    if t < 0 or t > 3: return
    rng = random.Random(seed); d = ImageDraw.Draw(im)
    cols = ['#FF5252', '#FFD740', '#40C4FF', '#69F0AE', '#E040FB', '#FF9100']
    for _ in range(n):
        x0 = rng.uniform(100, W - 100); vx = rng.uniform(-260, 260); vy = rng.uniform(-1300, -500); s = rng.uniform(12, 26); col = rng.choice(cols)
        x = x0 + vx * t; y = 760 + vy * t + 0.5 * 1900 * t * t
        if 0 < y < H:
            w = s * abs(math.cos(t * rng.uniform(5, 11))) + 3
            d.rectangle((x - w / 2, y - s / 2, x + w / 2, y + s / 2), fill=col)


def encode(draw, total, audio, out, shots=()):
    M.write_wav(f'{WORK}/a.wav', audio)
    if os.environ.get('SAVE_FRAMES'):
        os.makedirs(os.environ['SAVE_FRAMES'], exist_ok=True)
        for i, t in enumerate(shots): draw(t).convert('RGB').save(os.path.join(os.environ['SAVE_FRAMES'], f'{KIND}_{i}.jpg'), quality=85)
        if os.environ.get('FRAMES_ONLY'): return
    tmp = f'{WORK}/v_tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for f in range(int(total * FPS)):
        p.stdin.write(draw(f / FPS).convert('RGB').tobytes())
    p.stdin.close()
    if p.wait() != 0: sys.exit('ffmpeg lỗi')
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-i', f'{WORK}/a.wav', '-map', '0:v', '-map', '1:a',
                           '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', out])
    print('Đã dựng', out, round(total, 1), 'giây', os.path.getsize(out) // 1024, 'KB')


# ------------------------------------------------------------------ Loạt 1: Mèo đố, Robot đoán sai
def make_meo(th, out, D):
    if D.get('vq'):
        r = dict(id=D.get('id', 'sheet'), vi_q=str(D['vq']).strip(), vi_a=str(D.get('va', '')).strip(), en_q=str(D.get('eq', '')).strip(),
                 en_a=str(D.get('ea', '')).strip(), g_en=str(D.get('g_en', '')).strip(), g_vi=str(D.get('g_vi', '')).strip(), vi_only=truthy(D.get('vi_only', '')))
    else:
        data = load_v2()['riddles']; rid = os.environ.get('RID')
        r = next((x for x in data if x['id'] == rid), None) or M.pick(data, C, 29)
    g_en, g_vi = (r['g_en'], r.get('g_vi', '')) if r.get('g_en') else GUESS_DEFAULT
    vo = bool(r.get('vi_only')) or not r.get('en_q')  # câu chơi chữ: chỉ hỏi bằng tiếng Việt
    ans_vi, ans_en = r['vi_a'].rstrip('.'), r['en_a'].rstrip('.')
    tr = Track()
    ask = say(hook('meo') + ' ' + r['vi_q'], CAT_VOICES, 'ask', '+6%', '+22Hz')
    gs = say(g_en, BOT_VOICES, 'guess', '+0%', '-6Hz', robot=True)
    a1 = say('Sai rồi! Đáp án là: ' + ans_vi + '.', CAT_VOICES, 'a1', '+6%', '+22Hz')
    a2 = say('Oh! Vietnamese is so tricky!' if vo else 'Oh! ' + ans_en + '!', BOT_VOICES, 'a2', '+0%', '-6Hz', robot=True)
    lg = get_laugh(C, 2.4)
    t_ask = 0.25; tr.put(sfx_pop(), 0.0); e = tr.put(ask, t_ask, 'cat')
    t_cd = e + 0.15; tr.put(M.synth_ticks(THINK), t_cd)
    t_g = t_cd + THINK; tr.put(sfx_whoosh(), t_g - 0.05); e = tr.put(gs, t_g + 0.15, 'bot')
    t_bz = e + 0.05; tr.put(sfx_buzz(), t_bz)
    t_rv = t_bz + 0.5; tr.put(sfx_ting(), t_rv); tr.put(sfx_win(), t_rv + 0.05)
    e = tr.put(a1, t_rv - 0.35, 'cat'); e = tr.put(a2, max(e, t_rv + 0.6) + 0.1, 'bot')
    t_end = e + 0.1; tr.put(lg * 0.9, t_end, 'cat'); total = t_end + 2.5
    tr.put(music.calm_bgm(total, tr.speak, seed=4), 0.0)  # nhạc nền nhẹ, đổi theo từng video
    audio, env = tr.mix(total)
    st = Stage(th, f'MÈO ĐỐ · TẬP {C + 1}', '😺', total, env, tr.speak)
    q_card = card(r['vi_q'], '' if vo else r['en_q'], th[0], th[1], th[4], th[5], th[6], tail='left')
    g_card = card(g_en, g_vi, BOT_FONT, None, BOT_FILL, BOT_FG, BOT_SUB, tail='right', maxh=480)
    a_card = card(ans_vi, ans_en, th[0], th[1], '#FFFFFF', '#0B6B3A', '#1971C2', header='ĐÁP ÁN · ANSWER', accent='#2BAE66', top=r['vi_q'], maxh=600, max_size=110)
    B = D.get('board') or {}
    if B.get('total'):  # Bảng vàng: số liệu thật từ bình luận của câu đố trước
        end_p = pill(f"Câu trước: {B['total']} bạn đoán, {B.get('correct', 0)} bạn đúng", 38, th[6], '#FFFFFF', '🏆')
        end_e = pill('Đến lượt bạn! · Your turn!', 32, '#FFFFFF', th[5])
    else:
        end_p = pill('Bạn đoán mất mấy giây?', 44, th[6], '#FFFFFF', '⏱️')
        end_e = pill(f'Tiếp theo {teaser()[0]} · {teaser()[1]}', 32, '#FFFFFF', th[5], '⏰')
    cdl = pill('Gõ đáp án vào bình luận!', 32, '#FFFFFF', th[5])
    CY = 660

    def draw(t):
        im = st.base(t)
        if t < t_g:
            paste_c(im, q_card, W / 2, CY, 0.93 + 0.07 * ease_back((t) / 0.32))
        elif t < t_rv:
            u = t - t_g; sh = 16 * math.sin((t - t_bz) * 55) * max(0, 1 - (t - t_bz) / 0.4) if t >= t_bz else 0
            paste_c(im, g_card, W / 2 + sh, CY, 0.55 + 0.45 * ease_back(u / 0.28))
            if t >= t_bz: M.paste_emoji(im, '❌', W / 2 + 350, CY - 120, int(210 * (1.6 - 0.6 * ease((t - t_bz) / 0.18))), rot=-10)
        else:
            u = t - t_rv
            paste_c(im, a_card, W / 2, CY, 0.5 + 0.5 * ease_back(u / 0.32))
            confetti(im, u, C + 3)
        if t_cd <= t < t_g:
            u = t - t_cd; n = max(1, int(math.ceil(THINK - u))); frac = u - int(u)
            rg = ring(1 - u / THINK, n, st.th[6], '#FFFFFF')
            paste_c(im, rg, W / 2, 1330, 1 + 0.16 * max(0, 1 - frac / 0.22))
            paste_c(im, cdl, W / 2, 1150)
        if t >= t_end:
            u = t - t_end
            paste_c(im, end_p, W / 2, 1050, ease_back(u / 0.3)); paste_c(im, end_e, W / 2, 1135, ease_back((u - 0.15) / 0.3))
        cat = '😺' if t < t_cd else '😼' if t < t_g else '🙀' if t < t_bz else '😸' if t < t_end else '😹'
        over = '🤔' if t_cd <= t < t_g else '💡' if t_g <= t < t_bz else '💦' if t_bz <= t < t_rv else '👏' if t >= t_rv else None
        st.char(im, 'cat', cat, t, boost=1.5 if t >= t_end else 1.0); st.char(im, 'bot', '🤖', t, over=over)
        return im

    encode(draw, total, audio, out, shots=(0.15, t_ask + 1.0, t_cd + 2.4, t_g + 0.8, t_bz + 0.25, t_rv + 0.5, t_end + 1.2))
    return (f"😺 Mèo đố: {r['vi_q']}\n🤖 Robot Tây đoán sai mất rồi. Còn bạn thì sao?\n\n" + ('' if vo else f"🧩 {r['en_q']}\n") +
            f"\n⏱️ Bạn đoán mất mấy giây? / How fast were you?\n\n#SongVuiMoiNgay #MeoDo #CauDoVui #Riddle #HocTiengAnh"), r['id']


# ------------------------------------------------------------------ Loạt 2: Tìm emoji khác biệt (4 màn, khó dần; màn 4 để khán giả tự tìm)
_ODD_N = (5, 6, 7, 8)  # kích thước lưới từng màn


def _odd_levels(kc):
    """4 cặp emoji (mỗi bậc khó một cặp), duyệt lần lượt từng bậc theo một thứ tự xáo riêng cho từng vòng nên không lặp cho tới khi hết kho;
    trong một video không có emoji nào xuất hiện ở hai màn."""
    from odd_pairs import TIERS
    used, out = set(), []
    for li, T in enumerate(TIERS):
        cyc, i = divmod(kc, len(T)); order = list(range(len(T))); random.Random(9100 + li * 17 + cyc).shuffle(order)
        if cyc and i == 0:  # đầu vòng mới: tránh trùng cặp cuối vòng trước
            prev = list(range(len(T))); random.Random(9100 + li * 17 + cyc - 1).shuffle(prev)
            if order[0] == prev[-1]: order[0], order[1] = order[1], order[0]
        for k in range(len(T)):
            a, b = T[order[(i + k) % len(T)]]
            if a not in used and b not in used: break
        used |= {a, b}
        r = random.Random(kc * 131 + li * 7 + 3)
        if r.random() < 0.5: a, b = b, a  # lúc nào cũng hoán đổi vai: emoji nào là "nền", emoji nào là "khác biệt"
        n = _ODD_N[li]; out.append({'n': n, 'a': a, 'b': b, 'pos': (r.randrange(n), r.randrange(n))})
    return out


def make_odd(th, out, D):
    levels = _odd_levels(int(os.environ.get('RID') or KC))
    for lv, d in zip(levels, (THINK - 3.0, THINK - 1.5, THINK, THINK + 3.0)): lv['dur'] = d
    tr = Track(); t = 0.0
    lines = [hook('odd') + ' Màn một.', 'Màn hai!', 'Màn ba. Khó đấy!', 'Màn cuối, siêu khó! Hãy tự tìm nhé. Tìm ra thì bình luận hàng và cột!']
    for li, lv in enumerate(levels):
        v = say(lines[li], CAT_VOICES, f'l{li}', '+8%', '+22Hz')
        lv['t0'] = t; tr.put(sfx_whoosh(), t); e = tr.put(v, t + 0.1, 'cat')
        if li == 3: lv['t0'] = t; lv['cdstart'] = e + 0.1  # màn cuối: đồng hồ chạy sau khi Mèo nói xong
        else: lv['cdstart'] = t
        tr.put(music.acc_ticks(lv['dur'], final=(li == 3)), lv['cdstart'])
        lv['t1'] = lv['cdstart'] + lv['dur']
        if li < 3: tr.put(sfx_ting(), lv['t1']); t = lv['t1'] + 1.3
        else: tr.put(music.timeup(), lv['t1']); t = lv['t1'] + 0.3
    v = say('Bạn tìm được mấy màn?', CAT_VOICES, 'end', '+6%', '+22Hz'); b = say('Comment the row and column of the odd emoji!', BOT_VOICES, 'endb', '+0%', '-6Hz', robot=True)
    t_end = t; e = tr.put(v, t_end + 0.1, 'cat'); e = tr.put(b, e + 0.1, 'bot'); tr.put(get_laugh(C, 1.6) * 0.7, e, 'cat'); total = e + 1.7
    tr.put(music.odd_bgm(levels, t_end, total, tr.speak), 0.0)  # nhạc nền nhanh dần, hạ nhỏ khi có người nói
    audio, env = tr.mix(total)
    st = Stage(th, f'TÌM EMOJI KHÁC BIỆT · TẬP {C + 1}', '🔍', total, env, tr.speak, char_y=1460, char_size=190)
    sub = pill('Bạn tìm ra trong vài giây?  Can you spot it?', 28, '#FFFFFF', th[5])
    GX, GY, GS = 70, 385, 940
    panel = Image.new('RGBA', (GS + 60, GS + 60), (0, 0, 0, 0)); ImageDraw.Draw(panel).rounded_rectangle((0, 0, GS + 59, GS + 59), 50, fill=(255, 255, 255, 215))
    lab = M.font(th[0], 26, th[1])
    for li, lv in enumerate(levels):
        n = lv['n']; cs = GS / n; sz = int(cs * 0.94)
        lv['cs'], lv['sz'] = cs, sz
        full = Image.new('RGBA', (GS, GS), (0, 0, 0, 0))
        for r in range(n):
            for c in range(n):
                M.paste_emoji(full, lv['b'] if (c, r) == lv['pos'] else lv['a'], c * cs + cs / 2, r * cs + cs / 2, sz)
        lv['full'] = full
        dim = full.copy(); dim.putalpha(dim.getchannel('A').point(lambda v: int(v * 0.25))); lv['dim'] = dim
        lv['tag'] = pill(f"MÀN {li + 1}/4" + ('  ·  TỰ TÌM' if li == 3 else ''), 40, th[6], '#FFFFFF')
    # màn cuối: số hàng, cột chạy dọc/ngang mép lưới để khán giả bình luận vị trí
    cs4 = levels[3]['cs']; lay = Image.new('RGBA', (GS + 60, GS + 60), (0, 0, 0, 0)); d4 = ImageDraw.Draw(lay)
    for k in range(levels[3]['n']):
        d4.text((30 + k * cs4 + cs4 / 2, 15), str(k + 1), font=lab, fill=th[6], anchor='mm')
        d4.text((15, 30 + k * cs4 + cs4 / 2), str(k + 1), font=lab, fill=th[6], anchor='mm')
    levels[3]['labels'] = lay
    endc = card('Bạn tìm được mấy màn?', 'Màn 4: bình luận hàng và cột nhé!', th[0], th[1], th[4], th[5], th[6], maxh=420)
    tz = pill(f'Tiếp theo {teaser()[0]} · {teaser()[1]}', 32, '#FFFFFF', th[5], '⏰'); fz = pill(CTA_PILLS[C % len(CTA_PILLS)], 36, th[6], '#FFFFFF', '🔔')
    hint4 = pill('Gõ hàng, cột vào bình luận!', 26, '#FFFFFF', th[5], '💬')

    def draw(t):
        im = st.base(t)
        paste_c(im, sub, W / 2, 322)
        if t < t_end:
            li = max(i for i, lv in enumerate(levels) if t >= lv['t0']); lv = levels[li]; u = t - lv['t0']
            im.alpha_composite(panel, (GX - 30, GY - 30))
            n, cs, sz = lv['n'], lv['cs'], lv['sz']; ox, oy = lv['pos']
            if u < 0.34 and li > 0:  # ô bật ra theo làn sóng (màn 1 hiện sẵn để khung đầu có hình)
                for r in range(n):
                    for c in range(n):
                        p = (u - (r + c) * 0.16 / (2 * n)) / 0.16
                        if p > 0: M.paste_emoji(im, lv['b'] if (c, r) == lv['pos'] else lv['a'], GX + c * cs + cs / 2, GY + r * cs + cs / 2, max(4, int(sz * ease_back(p))))
            elif t < lv['t1'] or li == 3:  # màn cuối không bao giờ lộ đáp án
                im.alpha_composite(lv['full'], (GX, GY))
                if li == 3: im.alpha_composite(lv['labels'], (GX - 30, GY - 30))
            else:
                v = t - lv['t1']; im.alpha_composite(lv['dim'], (GX, GY))
                cx, cy = GX + ox * cs + cs / 2, GY + oy * cs + cs / 2
                d = ImageDraw.Draw(im); rr = cs * (0.62 + 0.08 * math.sin(v * 12)); d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline='#FF3B30', width=10)
                M.paste_emoji(im, lv['b'], cx, cy, int(sz * (1 + 0.35 * ease_back(v / 0.25))))
            d = ImageDraw.Draw(im); left = max(0, 1 - max(0, t - lv['cdstart']) / lv['dur'])  # thanh thời gian
            d.rounded_rectangle((GX, 1337, GX + GS, 1359), 12, fill=(255, 255, 255, 150))
            if left > 0: d.rounded_rectangle((GX, 1337, GX + max(24, GS * left), 1359), 12, fill='#FF3B30' if left < 0.3 else th[6])
            paste_c(im, lv['tag'], W / 2, 1460 if li < 3 else 1385, 0.6 + 0.4 * ease_back(u / 0.3))
            if li == 3: paste_c(im, hint4, W / 2, 1460, ease_back((u - 0.5) / 0.3))
        else:
            paste_c(im, endc, W / 2, 800, 0.5 + 0.5 * ease_back((t - t_end) / 0.3))
            paste_c(im, tz, W / 2, 1090, ease_back((t - t_end - 0.4) / 0.3)); paste_c(im, fz, W / 2, 1175, ease_back((t - t_end - 0.6) / 0.3))
        rev = any(lv['t1'] <= t < lv['t1'] + 1.3 for lv in levels[:3])
        st.char(im, 'cat', '😹' if t >= t_end + 2 else '😸' if rev else '😺', t, x=200); st.char(im, 'bot', '🤖', t, over='👏' if rev else '🤔', x=880)
        return im

    L = levels
    encode(draw, total, audio, out, shots=(0.2, L[0]['t0'] + 2, L[0]['t1'] + 0.6, L[1]['t0'] + 2, L[2]['t0'] + 2, L[3]['t0'] + 3, L[3]['t1'] - 0.5, t_end + 1.5))
    bs = lambda x: x.split('|')[0]
    return (f"🔍 Tìm emoji khác biệt: {' · '.join(bs(lv['a']) + bs(lv['b']) if bs(lv['a']) != bs(lv['b']) else bs(lv['a']) for lv in levels)} (4 màn khó dần)\n4 màn khó dần, màn cuối dành cho bạn tự tìm. Tìm ra thì bình luận hàng và cột nhé!\n"
            "Spot the odd emoji! 4 levels, the last one is all yours. Comment the row and column when you find it!\n\n#SongVuiMoiNgay #TimDiemKhacBiet #OddOneOut #EmojiChallenge #BrainTeaser"), 'odd-' + '-'.join(lv['a'] + '+' + lv['b'] for lv in levels) + '@%d,%d,%d' % (levels[3]['pos'][1] + 1, levels[3]['pos'][0] + 1, levels[3]['n'])

# ------------------------------------------------------------------ Câu hỏi của tuần: công bố lời giải màn 4 "Tìm emoji khác biệt" và câu 2 "Vua Tiếng Việt" trong tuần
def _tuan_items(D):
    """Các câu trong tuần: màn 4 emoji khác biệt, Vua Tiếng Việt câu 2, Quy luật nào đây, Đúng hay sai. Xen kẽ, mới nhất trước, tối đa 10 câu."""
    odd, vtv, ql, ds = [], [], [], []
    for e in (D.get('recap') or []):
        cid = str(e.get('id') or '').replace('+cta', ''); k = e.get('kind')
        try:
            if k == 'odd' and '@' in cid:
                segs, pos = cid[4:].split('@'); a, b = segs.split('-')[-1].split('+'); pp = pos.split(','); r, c = pp[0], pp[1]
                odd.append({'k': 'odd', 'a': a, 'b': b, 'row': int(r), 'col': int(c), 'n': int(pp[2]) if len(pp) > 2 else 8})
            elif k == 'vuatv' and cid.startswith('vtv-'):
                q = next((x for x in _vtv_data()['sx'] if x['id'] == cid.split('-')[-1]), None)
                if q: vtv.append({'k': 'card', 'tag': 'VUA TIẾNG VIỆT', 'emo': '👑', 'ask': f"Vua Tiếng Việt! Chủ đề {q['topic']}.", 'qmain': ' '.join(q['letters']),
                                  'qsub': f"Chủ đề: {q['topic']}  ·  {q['n_letters']} chữ cái  ·  {q['n_words']} tiếng", 'qtop': 'Xếp lại các chữ cái thành từ có nghĩa',
                                  'amain': q['a'], 'asub': q.get('en', ''), 'say_a': q['a'] + '.', 'en': q.get('en'), 'think': 6.0, 'cap': f"👑 Vua Tiếng Việt: {q['a']}"})
            elif k == 'quyluat' and cid.startswith('ql-'):
                _, a0, an = cid.split('-'); hit = next((p for kk in range(5) for p in _ql_pool(kk) if str(p[0][0]) == a0 and str(p[1]) == an), None)
                if hit:
                    seq_, ans_, rule_, lv_ = hit; shown = ',  '.join(str(x) for x in seq_) + ',  ?'
                    ql.append({'k': 'card', 'tag': 'QUY LUẬT NÀO ĐÂY', 'emo': '🔢', 'ask': 'Quy luật nào đây? Số tiếp theo là gì?', 'qmain': shown, 'qsub': f'Level {lv_}/5 · What comes next?', 'qtop': 'Số tiếp theo?',
                               'amain': str(ans_), 'asub': f'Quy luật: {rule_}', 'say_a': f'{ans_}. {rule_}.', 'en': None, 'think': 8.0, 'cap': f'🔢 Quy luật nào đây: {shown} → {ans_}'})
            elif k == 'dungsai' and cid.startswith('ds-'):
                vi, en, ok, ev, ee = DUNGSAI[int(cid[3:]) % len(DUNGSAI)]; ans = 'ĐÚNG' if ok else 'SAI'
                ds.append({'k': 'card', 'tag': 'ĐÚNG HAY SAI', 'emo': '🤔', 'ask': 'Đúng hay sai? ' + vi, 'qmain': vi, 'qsub': en, 'qtop': None,
                           'amain': ans, 'asub': ev, 'say_a': f'{ans}. {ev}', 'en': f"{'TRUE' if ok else 'FALSE'}!", 'think': 5.0, 'cap': f'🤔 Đúng hay sai: {vi} → {ans}'})
        except Exception as ex: print('Bỏ qua câu tuần', cid, ex)
    odd, vtv, ql, ds = odd[:4], vtv[:3], ql[:2], ds[:2]
    out = []
    for i in range(4):
        for L in (odd, vtv, ql, ds):
            if i < len(L): out.append(L[i])
    out = out[:10]
    if not out:  # tuần chưa có dữ liệu: lấy mẫu để video vẫn chạy được
        q = _vtv_data()['sx']
        for i in range(2):
            x = q[(KC + i) % len(q)]
            out.append({'k': 'card', 'tag': 'VUA TIẾNG VIỆT', 'emo': '👑', 'ask': f"Vua Tiếng Việt! Chủ đề {x['topic']}.", 'qmain': ' '.join(x['letters']), 'qsub': f"Chủ đề: {x['topic']}  ·  {x['n_letters']} chữ cái  ·  {x['n_words']} tiếng",
                        'qtop': 'Xếp lại các chữ cái thành từ có nghĩa', 'amain': x['a'], 'asub': x.get('en', ''), 'say_a': x['a'] + '.', 'en': x.get('en'), 'think': 6.0, 'cap': f"👑 Vua Tiếng Việt: {x['a']}"})
    return out


def make_tuan(th, out, D):
    items = _tuan_items(D); n_ = len(items); L = IS_LONG
    GX, GY, GS = (960, 150, 830) if L else (70, 385, 940)
    TAGP, CARDP, RINGP, RESP = ((410, 200), (1380, 560), (410, 470), (410, 650)) if L else ((W / 2, 330), (W / 2, 760), (W / 2, 1230), (W / 2, 1385))
    tr = Track()
    intro = say(hook('tuan').replace('IQ siêu khó', f'IQ {n_} câu siêu khó'), CAT_VOICES, 'in', '+6%', '+22Hz')
    tr.put(sfx_pop(), 0.0); e = tr.put(intro, 0.25, 'cat'); t = e + 0.5; segs = []
    for i, it in enumerate(items):
        sg = dict(it=it, t0=t); tr.put(sfx_whoosh(), t)
        if it['k'] == 'odd':
            ask = say('Emoji khác biệt, màn bốn!', CAT_VOICES, f'qo{i}', '+6%', '+22Hz'); v = say(f"Hàng {it['row']}, cột {it['col']}.", CAT_VOICES, f'o{i}', '+6%', '+22Hz'); NT = 8.0
        else:
            ask = say(it['ask'], CAT_VOICES, f'qc{i}', '+6%', '+22Hz'); v = say(it['say_a'], CAT_VOICES, f'ac{i}', '+6%', '+22Hz'); NT = it['think']
        e = tr.put(ask, t + 0.2, 'cat'); sg['cd'] = e + 0.15; sg['NT'] = NT; tr.put(M.synth_ticks(NT), sg['cd'])
        sg['rv'] = sg['cd'] + NT; tr.put(sfx_ting(), sg['rv'])
        if it['k'] != 'odd': tr.put(sfx_win(), sg['rv'] + 0.05)
        e = tr.put(v, sg['rv'] + 0.1, 'cat')
        if it['k'] != 'odd' and it.get('en'): e = tr.put(say(it['en'], BOT_VOICES, f'e{i}', '+0%', '-6Hz', robot=True), e + 0.1, 'bot')
        sg['t1'] = e + 1.0; t = sg['t1']; segs.append(sg)
    t_end = t
    outv = say('Hẹn gặp lại nhé!', CAT_VOICES, 'out', '+6%', '+22Hz')
    e = tr.put(outv, t_end + 0.1, 'cat'); tr.put(get_laugh(C, 1.6) * 0.8, e, 'cat'); total = e + 1.9
    tr.put(music.tuan_bgm(total, tr.speak), 0.0)  # nhạc nền vui vẻ
    audio, env = tr.mix(total)
    st = Stage(th, f'THỬ THÁCH IQ · {n_} CÂU SIÊU KHÓ', '🧠', total, env, tr.speak, char_y=840 if L else 1460, char_size=250 if L else 190)
    panel = Image.new('RGBA', (GS + 60, GS + 60), (0, 0, 0, 0)); ImageDraw.Draw(panel).rounded_rectangle((0, 0, GS + 59, GS + 59), 50, fill=(255, 255, 255, 215))
    lab = M.font(th[0], 26, th[1])
    for i, sg in enumerate(segs):
        it = sg['it']
        if it['k'] == 'odd':
            G = it.get('n', 8); cs = GS / G; sz = int(cs * 0.94); sg['cs'], sg['sz'] = cs, sz
            lay = Image.new('RGBA', (GS + 60, GS + 60), (0, 0, 0, 0)); d4 = ImageDraw.Draw(lay); sg['lay'] = lay
            for k in range(G):
                d4.text((30 + k * cs + cs / 2, 15), str(k + 1), font=lab, fill=th[6], anchor='mm'); d4.text((15, 30 + k * cs + cs / 2), str(k + 1), font=lab, fill=th[6], anchor='mm')
            full = Image.new('RGBA', (GS, GS), (0, 0, 0, 0))
            for r in range(G):
                for c in range(G): M.paste_emoji(full, it['b'] if (c, r) == (it['col'] - 1, it['row'] - 1) else it['a'], c * cs + cs / 2, r * cs + cs / 2, sz)
            dim = full.copy(); dim.putalpha(dim.getchannel('A').point(lambda v: int(v * 0.25))); sg['full'], sg['dim'] = full, dim
            sg['tag'] = pill(f'CÂU {i + 1}/{n_} · TÌM EMOJI KHÁC BIỆT', 30, th[6], '#FFFFFF', '🔍')
            sg['res'] = pill(f"Hàng {it['row']}  ·  Cột {it['col']}", 52, '#2BAE66', '#FFFFFF', '✅')
        else:
            sg['tag'] = pill(f"CÂU {i + 1}/{n_} · {it['tag']}", 30, th[6], '#FFFFFF', it['emo'])
            sg['q'] = card(it['qmain'], it['qsub'], th[0], th[1], th[4], th[5], th[6], top=it['qtop'], maxh=820 if L else 700, max_size=96, sub_ratio=0.45, w=900 if L else 940)
            sg['a'] = card(it['amain'], it['asub'], th[0], th[1], '#FFFFFF', '#0B6B3A' if it['amain'] != 'SAI' else '#C92A2A', '#1971C2', header='ĐÁP ÁN · ANSWER', accent='#2BAE66', maxh=820 if L else 700, max_size=110, w=900 if L else 940)
    ic = card(f'Thử thách IQ {n_} câu siêu khó', f'IQ challenge · {n_} super hard questions', th[0], th[1], th[4], th[5], th[6], maxh=520, w=1100 if L else 940)
    end_p = pill(f'Bạn giải được mấy/{n_} câu?', 44, th[6], '#FFFFFF', '🧠'); end_e = pill(f'Tiếp theo {teaser()[0]} · {teaser()[1]}', 32, '#FFFFFF', th[5], '⏰'); CY = CARDP[1]; BARY = GY + GS + 14 if L else 1337

    def draw(t):
        im = st.base(t); cat = '😺'; over = None
        if t < segs[0]['t0']:
            paste_c(im, ic, W / 2, 520 if L else 760, 0.93 + 0.07 * ease_back(t / 0.32))
        elif t < t_end:
            sg = max((s_ for s_ in segs if t >= s_['t0']), key=lambda s_: s_['t0']); u = t - sg['t0']; it = sg['it']
            paste_c(im, sg['tag'], TAGP[0], TAGP[1], ease_back(u / 0.3))
            if it['k'] == 'odd':
                im.alpha_composite(panel, (GX - 30, GY - 30))
                if t < sg['rv']:
                    im.alpha_composite(sg['full'], (GX, GY)); im.alpha_composite(sg['lay'], (GX - 30, GY - 30))
                    if t >= sg['cd']:
                        left = max(0, 1 - (t - sg['cd']) / sg['NT']); d = ImageDraw.Draw(im); d.rounded_rectangle((GX, BARY, GX + GS, BARY + 22), 12, fill=(255, 255, 255, 150))
                        if left > 0: d.rounded_rectangle((GX, BARY, GX + max(24, GS * left), BARY + 22), 12, fill='#FF3B30' if left < 0.3 else th[6])
                        if L:
                            fr_ = (t - sg['cd']) % 1.0; paste_c(im, ring(left, max(1, int(math.ceil(sg['NT'] * left))), st.th[6], '#FFFFFF'), RINGP[0], RINGP[1], 1 + 0.16 * max(0, 1 - fr_ / 0.22))
                        over = '🤔'; cat = '😼'
                else:
                    v = t - sg['rv']; im.alpha_composite(sg['dim'], (GX, GY)); im.alpha_composite(sg['lay'], (GX - 30, GY - 30))
                    cs, sz = sg['cs'], sg['sz']; cx, cy = GX + (it['col'] - 1) * cs + cs / 2, GY + (it['row'] - 1) * cs + cs / 2
                    d = ImageDraw.Draw(im); rr = cs * (0.62 + 0.08 * math.sin(v * 12)); d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline='#FF3B30', width=10)
                    M.paste_emoji(im, it['b'], cx, cy, int(sz * (1 + 0.35 * ease_back(v / 0.25))))
                    paste_c(im, sg['res'], RESP[0], RESP[1], ease_back((v - 0.3) / 0.3)); cat = '😸'; over = '👏'
            elif t < sg['rv']:
                paste_c(im, sg['q'], CARDP[0], CY, 0.93 + 0.07 * ease_back(u / 0.32)); over = '🤔'
                if t >= sg['cd']:
                    v_ = t - sg['cd']; fr = v_ - int(v_)
                    paste_c(im, ring(1 - v_ / sg['NT'], max(1, int(math.ceil(sg['NT'] - v_))), st.th[6], '#FFFFFF'), RINGP[0], RINGP[1], 1 + 0.16 * max(0, 1 - fr / 0.22)); cat = '😼'
            else:
                paste_c(im, sg['a'], CARDP[0], CY, 0.5 + 0.5 * ease_back((t - sg['rv']) / 0.32)); confetti(im, t - sg['rv'], C + 3); cat = '😸'; over = '👏'
        else:
            u = t - t_end
            paste_c(im, end_p, W / 2, 440 if L else 1050, ease_back(u / 0.3)); paste_c(im, end_e, W / 2, 540 if L else 1135, ease_back((u - 0.15) / 0.3)); cat = '😹'
        st.char(im, 'cat', cat, t, boost=1.5 if t >= t_end else 1.0, x=250 if L else 200); st.char(im, 'bot', '🤖', t, over=over, x=640 if L else 880)
        return im

    s0 = segs[0]; sl = segs[-1]
    encode(draw, total, audio, out, shots=(0.2, s0['rv'] + 0.8, segs[min(1, n_ - 1)]['rv'] + 0.8, sl['rv'] + 0.8, t_end + 1.0))
    lines = [f"🔍 Tìm emoji khác biệt (màn 4): hàng {sg['it']['row']}, cột {sg['it']['col']}" if sg['it']['k'] == 'odd' else sg['it']['cap'] for sg in segs]
    d = time.strftime('%d/%m', time.gmtime(time.time() + 7 * 3600))
    return (f"🧠 Thử thách IQ {n_} câu siêu khó · tuần {d}! Bạn giải được mấy câu?\n\n" + '\n'.join(lines) + "\n\nBạn giải được mấy câu? / How many did you get?\n\n"
            "#SongVuiMoiNgay #ThuThachIQ #IQChallenge #TimDiemKhacBiet #VuaTiengViet #HocTiengAnh"), 'tuan-' + time.strftime('%Y%m%d', time.gmtime(time.time() + 7 * 3600))


# ------------------------------------------------------------------ Loạt thử nghiệm: Đúng hay Sai / Quy luật nào đây / 10 giây tiếng Anh
# Mỗi câu Đúng/Sai đều là kiến thức phổ thông đã được xác nhận; (câu VI, câu EN, đúng?, giải thích VI, giải thích EN)
DUNGSAI = [
    ("Cá heo thở bằng mang.", "Dolphins breathe with gills.", False, "Cá heo thở bằng phổi và phải nổi lên mặt nước để hít thở.", "Dolphins are mammals and breathe air with lungs."),
    ("Mật ong bảo quản kín có thể để rất lâu mà không hỏng.", "Properly sealed honey can last a very long time without spoiling.", True, "Mật ong rất ít nước và có tính axit nên vi khuẩn khó phát triển.", "Honey has little water and is acidic, so bacteria struggle to grow."),
    ("Quả chuối là một loại quả mọng theo thực vật học.", "Bananas are berries in botany.", True, "Theo thực vật học, chuối là quả mọng.", "Botanically, a banana is a berry."),
    ("Dâu tây là quả mọng theo thực vật học.", "Strawberries are berries in botany.", False, "Dâu tây không phải quả mọng thực sự theo thực vật học.", "Botanically, strawberries are not true berries."),
    ("Sét không bao giờ đánh hai lần vào cùng một chỗ.", "Lightning never strikes the same place twice.", False, "Sét có thể đánh nhiều lần vào cùng một nơi, nhất là chỗ cao.", "Lightning often strikes the same place again, especially tall objects."),
    ("Con người chỉ dùng 10% bộ não.", "Humans only use 10% of their brain.", False, "Đây là lầm tưởng: gần như mọi vùng não đều được sử dụng.", "It is a myth: nearly all brain regions are used."),
    ("Lạc đà trữ nước trong bướu.", "Camels store water in their humps.", False, "Bướu lạc đà chứa mỡ, không chứa nước.", "A camel's hump stores fat, not water."),
    ("Bạch tuộc có ba trái tim.", "An octopus has three hearts.", True, "Hai tim bơm máu qua mang, một tim bơm máu đi khắp cơ thể.", "Two hearts pump blood to the gills, one to the body."),
    ("Nước luôn sôi ở 100 độ C dù ở độ cao nào.", "Water always boils at 100°C at any altitude.", False, "Càng lên cao áp suất càng thấp nên nước sôi ở nhiệt độ thấp hơn.", "At higher altitude pressure drops, so water boils at a lower temperature."),
    ("Thủ đô của Úc là Sydney.", "The capital of Australia is Sydney.", False, "Thủ đô của Úc là Canberra.", "The capital of Australia is Canberra."),
    ("Thủ đô của Thổ Nhĩ Kỳ là Istanbul.", "The capital of Turkey is Istanbul.", False, "Thủ đô của Thổ Nhĩ Kỳ là Ankara.", "The capital of Turkey is Ankara."),
    ("Cá vàng chỉ nhớ được trong 3 giây.", "Goldfish only remember things for 3 seconds.", False, "Cá vàng có thể nhớ trong nhiều tháng.", "Goldfish can remember things for months."),
    ("Dơi bị mù.", "Bats are blind.", False, "Dơi nhìn được, và nhiều loài còn dùng siêu âm để định hướng.", "Bats can see, and many also use echolocation."),
    ("Mặt Trăng tự phát ra ánh sáng.", "The Moon makes its own light.", False, "Mặt Trăng chỉ phản chiếu ánh sáng Mặt Trời.", "The Moon only reflects sunlight."),
    ("Sao Kim là hành tinh gần Mặt Trời nhất.", "Venus is the closest planet to the Sun.", False, "Hành tinh gần Mặt Trời nhất là Sao Thủy.", "The closest planet to the Sun is Mercury."),
    ("Gấu trúc thuộc bộ Ăn thịt dù chủ yếu ăn tre.", "Giant pandas belong to the order Carnivora even though they mostly eat bamboo.", True, "Gấu trúc thuộc họ Gấu, bộ Ăn thịt, nhưng ăn tre là chính.", "Pandas are bears, in the order Carnivora, but mostly eat bamboo."),
    ("Mèo luôn rơi xuống bằng bốn chân an toàn từ mọi độ cao.", "Cats always land safely on their feet from any height.", False, "Mèo biết xoay người khi rơi nhưng vẫn có thể bị thương nặng.", "Cats can twist in the air but can still be badly hurt."),
    ("Vàng là kim loại dẫn điện tốt nhất.", "Gold is the best electrical conductor among metals.", False, "Bạc dẫn điện tốt nhất trong các kim loại.", "Silver is the best electrical conductor among metals."),
    ("Cá voi là loài cá.", "Whales are fish.", False, "Cá voi là động vật có vú, thở bằng phổi và nuôi con bằng sữa.", "Whales are mammals: they breathe air and nurse their young."),
    ("Cá mập là một loài cá.", "Sharks are fish.", True, "Cá mập là cá sụn, thở bằng mang.", "Sharks are cartilaginous fish and breathe with gills."),
    ("Số 0 là số chẵn.", "Zero is an even number.", True, "Số 0 chia hết cho 2 nên là số chẵn.", "Zero is divisible by 2, so it is even."),
    ("Chim cánh cụt sống ở Bắc Cực.", "Penguins live at the North Pole.", False, "Chim cánh cụt sống chủ yếu ở Nam bán cầu, không phải Bắc Cực.", "Penguins live mostly in the Southern Hemisphere, not the Arctic."),
    ("Nhện là côn trùng.", "Spiders are insects.", False, "Nhện có 8 chân, còn côn trùng có 6 chân.", "Spiders have 8 legs, insects have 6."),
    ("Ngày Nhà giáo Việt Nam là ngày 20 tháng 11.", "Vietnamese Teachers' Day is on November 20.", True, "Ngày 20/11 hằng năm là Ngày Nhà giáo Việt Nam.", "November 20 each year is Teachers' Day in Vietnam."),
    ("Ếch có thể hấp thụ nước qua da.", "Frogs can absorb water through their skin.", True, "Ếch hấp thụ nước qua da nên ít khi cần uống như chúng ta.", "Frogs take in water through their skin."),
    ("Ánh sáng đi nhanh hơn âm thanh.", "Light travels faster than sound.", True, "Vì vậy ta thấy tia chớp trước khi nghe tiếng sấm.", "That is why we see lightning before we hear thunder."),
    ("Cà chua là một loại quả theo thực vật học.", "A tomato is a fruit in botany.", True, "Cà chua có hạt và phát triển từ hoa nên là quả.", "A tomato develops from a flower and holds seeds, so it is a fruit."),
    ("Cá heo ngủ khi chỉ một nửa bộ não nghỉ.", "Dolphins sleep with only half of their brain resting.", True, "Nhờ vậy cá heo vẫn nổi lên thở khi ngủ.", "That lets them keep surfacing to breathe while asleep."),
    ('Đỉnh Everest là ngọn núi cao nhất trên mực nước biển.', 'Mount Everest is the highest mountain above sea level.', True, 'Everest cao khoảng 8.849 mét so với mực nước biển.', 'Everest rises about 8,849 meters above sea level.'),
    ('Mặt Trời là một hành tinh.', 'The Sun is a planet.', False, 'Mặt Trời là một ngôi sao.', 'The Sun is a star.'),
    ('Sao Hỏa còn được gọi là Hành tinh Đỏ.', 'Mars is called the Red Planet.', True, 'Bề mặt Sao Hỏa có nhiều oxit sắt nên có màu đỏ.', 'Iron oxide on its surface gives Mars a red color.'),
    ('Sao Mộc là hành tinh lớn nhất Hệ Mặt Trời.', 'Jupiter is the largest planet in the Solar System.', True, 'Sao Mộc lớn hơn mọi hành tinh khác trong Hệ Mặt Trời.', 'Jupiter is bigger than every other planet in our Solar System.'),
    ('Sao Thổ là hành tinh duy nhất có vành đai.', 'Saturn is the only planet with rings.', False, 'Sao Mộc, Sao Thiên Vương và Sao Hải Vương cũng có vành đai.', 'Jupiter, Uranus and Neptune also have rings.'),
    ('Mùa hè xảy ra vì Trái Đất ở gần Mặt Trời hơn.', 'Summer happens because Earth is closer to the Sun.', False, 'Các mùa do trục Trái Đất nghiêng, không phải do khoảng cách.', "Seasons come from Earth's tilted axis, not its distance."),
    ('Nhật thực xảy ra khi Mặt Trăng nằm giữa Trái Đất và Mặt Trời.', 'A solar eclipse happens when the Moon is between Earth and the Sun.', True, 'Mặt Trăng che khuất ánh sáng Mặt Trời một phần hoặc toàn phần.', 'The Moon blocks some or all of the sunlight.'),
    ('Cơ thể người trưởng thành có 206 chiếc xương.', 'An adult human body has 206 bones.', True, 'Em bé có nhiều xương hơn vì một số xương sẽ dính lại khi lớn.', 'Babies have more bones because some fuse as they grow.'),
    ('Tim người có hai ngăn.', 'The human heart has two chambers.', False, 'Tim người có bốn ngăn: hai tâm nhĩ và hai tâm thất.', 'The human heart has four chambers: two atria and two ventricles.'),
    ('Máu trong tĩnh mạch có màu xanh.', 'Blood in your veins is blue.', False, 'Máu luôn có màu đỏ, chỉ là đỏ sẫm khi ít oxy.', 'Blood is always red, just darker when it has less oxygen.'),
    ('Mỗi vùng trên lưỡi chỉ nếm được một vị riêng.', 'Each area of the tongue tastes only one flavor.', False, 'Đây là lầm tưởng: mọi vùng của lưỡi đều nếm được các vị.', 'It is a myth: all areas of the tongue can taste all flavors.'),
    ('Gan có khả năng tự tái tạo.', 'The liver can regenerate itself.', True, 'Gan có thể mọc lại phần đã mất nếu còn khỏe mạnh.', 'A healthy liver can regrow lost parts.'),
    ('Ăn cà rốt giúp bạn nhìn rõ trong bóng tối.', 'Eating carrots lets you see in the dark.', False, 'Cà rốt tốt cho mắt nhờ vitamin A nhưng không giúp nhìn trong bóng tối.', 'Carrots help your eyes with vitamin A but do not give night vision.'),
    ('Móng tay mọc nhanh hơn móng chân.', 'Fingernails grow faster than toenails.', True, 'Móng tay mọc nhanh gấp khoảng ba lần móng chân.', 'Fingernails grow about three times faster than toenails.'),
    ('Cơ thể người trưởng thành có khoảng 60% là nước.', 'An adult body is about 60% water.', True, 'Nước giúp cơ thể điều hoà nhiệt và vận chuyển chất dinh dưỡng.', 'Water helps regulate heat and carry nutrients.'),
    ('Sấm do sét gây ra.', 'Thunder is caused by lightning.', True, 'Tia sét làm không khí nóng lên đột ngột và nổ thành tiếng sấm.', 'Lightning heats the air so fast that it booms.'),
    ('Âm thanh truyền được trong chân không.', 'Sound can travel through a vacuum.', False, 'Âm thanh cần môi trường như không khí hay nước để truyền đi.', 'Sound needs a medium such as air or water to travel.'),
    ('Nước đá nặng hơn nước lỏng.', 'Ice is heavier than liquid water.', False, 'Nước đá nhẹ hơn nên nổi trên mặt nước.', 'Ice is less dense, so it floats.'),
    ('Kim cương được tạo thành từ cacbon.', 'Diamonds are made of carbon.', True, 'Kim cương và than chì đều là các dạng của cacbon.', 'Diamond and graphite are both forms of carbon.'),
    ('Ký hiệu hoá học của sắt là Fe.', 'The chemical symbol for iron is Fe.', True, 'Fe đến từ tên Latin của sắt là ferrum.', 'Fe comes from the Latin word ferrum.'),
    ('Ký hiệu hoá học của vàng là Go.', 'The chemical symbol for gold is Go.', False, 'Ký hiệu hoá học của vàng là Au.', 'The chemical symbol for gold is Au.'),
    ('Thủ đô của Nhật Bản là Tokyo.', 'The capital of Japan is Tokyo.', True, 'Tokyo là thủ đô và là thành phố lớn nhất Nhật Bản.', 'Tokyo is the capital and largest city of Japan.'),
    ('Thủ đô của Canada là Toronto.', 'The capital of Canada is Toronto.', False, 'Thủ đô của Canada là Ottawa.', 'The capital of Canada is Ottawa.'),
    ('Thủ đô của Brazil là Rio de Janeiro.', 'The capital of Brazil is Rio de Janeiro.', False, 'Thủ đô của Brazil là Brasília.', 'The capital of Brazil is Brasília.'),
    ('Vạn Lý Trường Thành có thể nhìn rõ bằng mắt thường từ Mặt Trăng.', 'The Great Wall of China can be clearly seen from the Moon with the naked eye.', False, 'Từ Mặt Trăng không thể nhìn thấy Vạn Lý Trường Thành bằng mắt thường.', 'You cannot see the Great Wall from the Moon with the naked eye.'),
    ('Vịnh Hạ Long là Di sản thiên nhiên thế giới của UNESCO.', 'Ha Long Bay is a UNESCO World Natural Heritage site.', True, 'Vịnh Hạ Long được UNESCO ghi danh lần đầu năm 1994.', 'UNESCO first listed Ha Long Bay in 1994.'),
    ('Hang Sơn Đoòng là một trong những hang động lớn nhất thế giới.', 'Son Doong Cave is one of the largest caves in the world.', True, 'Hang Sơn Đoòng nằm trong Vườn quốc gia Phong Nha - Kẻ Bàng.', 'Son Doong lies in Phong Nha - Ke Bang National Park.'),
    ('Quần thể di tích Cố đô Huế là Di sản văn hoá thế giới.', 'The Complex of Hue Monuments is a World Cultural Heritage site.', True, 'UNESCO công nhận Cố đô Huế năm 1993.', 'UNESCO recognized the Hue Monuments in 1993.'),
    ('Phố cổ Hội An là Di sản văn hoá thế giới.', 'Hoi An Ancient Town is a World Cultural Heritage site.', True, 'UNESCO công nhận Phố cổ Hội An năm 1999.', 'UNESCO recognized Hoi An Ancient Town in 1999.'),
    ('Thành cổ Quảng Trị nổi tiếng với cuộc chiến đấu kéo dài 81 ngày đêm năm 1972.', 'The Quang Tri Citadel is famous for the 81-day-and-night battle in 1972.', True, 'Đây là nơi tưởng nhớ các chiến sĩ đã hy sinh năm 1972.', 'It is a place to remember the soldiers who gave their lives in 1972.'),
    ('Cầu Hiền Lương bắc qua sông Bến Hải.', 'Hien Luong Bridge crosses the Ben Hai River.', True, 'Cầu Hiền Lương nằm ở Quảng Trị, từng là cầu nối giữa hai bờ sông.', 'Hien Luong Bridge is in Quang Tri, once a link between the two riverbanks.'),
    ('Địa đạo Vịnh Mốc nằm ở Quảng Trị.', 'The Vinh Moc Tunnels are in Quang Tri.', True, 'Đây là làng hầm dưới lòng đất ven biển ở Vĩnh Linh.', 'It is an underground village by the coast in Vinh Linh.'),
    ('Ngày Quốc khánh Việt Nam là ngày 2 tháng 9.', "Vietnam's National Day is on September 2.", True, 'Ngày 2/9/1945 Chủ tịch Hồ Chí Minh đọc Tuyên ngôn Độc lập.', 'On September 2, 1945, President Ho Chi Minh read the Declaration of Independence.'),
    ('Ngày Quốc tế Lao động là ngày 1 tháng 6.', "International Workers' Day is on June 1.", False, 'Ngày Quốc tế Lao động là ngày 1 tháng 5.', "International Workers' Day is on May 1."),
    ('Ngày Phụ nữ Việt Nam là ngày 20 tháng 10.', "Vietnamese Women's Day is on October 20.", True, 'Ngày 20/10 hằng năm là Ngày Phụ nữ Việt Nam.', "October 20 each year is Vietnamese Women's Day."),
    ('Tết Trung thu rơi vào rằm tháng Tám âm lịch.', 'Mid-Autumn Festival falls on the 15th of the 8th lunar month.', True, 'Đêm rằm tháng Tám trăng thường rất tròn và sáng.', 'The moon is usually round and bright that night.'),
    ('Bảng chữ cái tiếng Việt có 29 chữ cái.', 'The Vietnamese alphabet has 29 letters.', True, 'Gồm cả các chữ có dấu như ă, â, đ, ê, ô, ơ, ư.', 'It includes letters like ă, â, đ, ê, ô, ơ, ư.'),
    ('Tiếng Việt có 6 thanh điệu.', 'Vietnamese has 6 tones.', True, 'Sáu thanh là ngang, huyền, sắc, hỏi, ngã, nặng.', 'The six tones are level, grave, acute, hook, tilde and heavy.'),
    ('Bảng chữ cái tiếng Anh có 26 chữ cái.', 'The English alphabet has 26 letters.', True, 'Từ A đến Z gồm 26 chữ cái.', 'From A to Z there are 26 letters.'),
    ('Trong tiếng Anh, từ library có nghĩa là hiệu sách.', 'In English, the word library means a bookstore.', False, 'Library nghĩa là thư viện, hiệu sách là bookstore.', 'Library means a place to borrow books; a bookstore is where you buy them.'),
    ('Trong tiếng Anh, từ actually có nghĩa là hiện tại.', 'In English, the word actually means currently.', False, 'Actually nghĩa là thực ra, còn hiện tại là currently.', 'Actually means in fact; currently means at present.'),
    ('Trong tiếng Anh, từ sensible có nghĩa là nhạy cảm.', 'In English, the word sensible means sensitive.', False, 'Sensible nghĩa là hợp lý, nhạy cảm là sensitive.', 'Sensible means reasonable; sensitive means easily affected.'),
    ('Bit là đơn vị nhỏ nhất của thông tin trong máy tính.', 'A bit is the smallest unit of information in a computer.', True, 'Một bit chỉ có hai giá trị là 0 hoặc 1.', 'A bit has only two values: 0 or 1.'),
    ('Một byte gồm 8 bit.', 'One byte has 8 bits.', True, 'Byte là đơn vị thường dùng để đo dung lượng.', 'A byte is the common unit for measuring storage.'),
    ('Ngôn ngữ lập trình Python được đặt tên theo loài rắn.', 'The Python programming language is named after the snake.', False, 'Python được đặt tên theo nhóm hài Monty Python, biểu tượng rắn đến sau.', 'Python was named after the comedy group Monty Python.'),
    ('Internet và World Wide Web là một.', 'The Internet and the World Wide Web are the same thing.', False, 'Internet là mạng lưới toàn cầu, Web chỉ là một dịch vụ chạy trên Internet.', 'The Internet is the global network; the Web is one service running on it.'),
    ('Wi-Fi là viết tắt chính thức của Wireless Fidelity.', 'Wi-Fi is the official abbreviation of Wireless Fidelity.', False, 'Wi-Fi là tên thương mại, không phải từ viết tắt chính thức.', 'Wi-Fi is a brand name, not an official abbreviation.'),
    ('Thư điện tử ra đời trước World Wide Web.', 'Email was invented before the World Wide Web.', True, 'Email xuất hiện từ năm 1971, còn Web ra đời cuối thập niên 1980.', 'Email appeared in 1971; the Web came in the late 1980s.'),
    ('Hươu cao cổ có 7 đốt sống cổ, giống con người.', 'A giraffe has 7 neck bones, just like a human.', True, 'Đốt sống cổ của hươu cao cổ rất dài nhưng số lượng vẫn là 7.', "A giraffe's neck bones are very long but there are still 7."),
    ('Cá ngựa đực là con mang thai và sinh con.', 'The male seahorse gets pregnant and gives birth.', True, 'Cá ngựa cái đẻ trứng vào túi của cá ngựa đực.', "The female lays eggs in the male's pouch."),
    ('Rùa có thể chui ra khỏi mai của mình.', 'A turtle can climb out of its shell.', False, 'Mai là một phần của xương sống và xương sườn của rùa.', "The shell is part of the turtle's spine and ribs."),
    ('Chim đà điểu vùi đầu xuống cát khi sợ hãi.', 'Ostriches bury their heads in the sand when scared.', False, 'Đây là lầm tưởng: đà điểu chạy rất nhanh hoặc nằm sát đất.', 'It is a myth: ostriches run fast or lie low on the ground.'),
    ('Dơi là loài thú duy nhất có thể bay thực sự.', 'Bats are the only mammals that can truly fly.', True, 'Các loài thú khác chỉ lượn, riêng dơi vỗ cánh để bay.', 'Other mammals only glide; bats flap their wings to fly.'),
    ('Bọ cạp là côn trùng.', 'Scorpions are insects.', False, 'Bọ cạp thuộc lớp hình nhện, giống nhện.', 'Scorpions are arachnids, like spiders.'),
    ('Voi là động vật trên cạn lớn nhất hiện nay.', 'The elephant is the largest land animal today.', True, 'Voi châu Phi nặng tới vài tấn.', 'African elephants weigh several tons.'),
    ('Hạt điều mọc ở bên ngoài quả điều.', 'A cashew nut grows outside the cashew fruit.', True, 'Hạt điều treo lủng lẳng ở đầu quả điều.', 'The nut hangs from the end of the cashew apple.'),
    ('Dưa hấu chủ yếu là nước.', 'Watermelon is mostly water.', True, 'Dưa hấu chứa khoảng 90% là nước.', 'Watermelon is about 90% water.'),
    ('Quả táo có thể nổi trên mặt nước.', 'An apple can float on water.', True, 'Khoảng một phần tư quả táo là không khí nên nó nổi.', 'About a quarter of an apple is air, so it floats.'),
    ('Một năm nhuận có 366 ngày.', 'A leap year has 366 days.', True, 'Năm nhuận có thêm ngày 29 tháng 2.', 'A leap year has an extra day on February 29.'),
    ('Một giờ có 3.600 giây.', 'One hour has 3,600 seconds.', True, 'Một giờ có 60 phút, mỗi phút 60 giây.', 'One hour has 60 minutes of 60 seconds each.'),
    ('Một đội bóng đá có 11 cầu thủ trên sân.', 'A football team has 11 players on the field.', True, 'Mỗi đội có 11 cầu thủ, trong đó một thủ môn.', 'Each team has 11 players, including one goalkeeper.'),
    ('Cá sấu có thể thè lưỡi ra ngoài.', 'Crocodiles can stick their tongues out.', False, 'Lưỡi cá sấu dính chặt vào đáy miệng nên không thè ra được.', "A crocodile's tongue is attached to the floor of its mouth."),
    ('Trứng nổi trong nước muối đậm đặc.', 'An egg floats in very salty water.', True, 'Nước muối đậm đặc nặng hơn nên đẩy quả trứng nổi lên.', 'Salty water is denser, so it pushes the egg up.'),
    ('Trái Đất có hình cầu hơi dẹt ở hai cực.', 'Earth is a sphere slightly flattened at the poles.', True, 'Trái Đất tự quay nên phình ra một chút ở xích đạo.', "Earth's spin makes it bulge slightly at the equator."),
    ('Đường bờ biển Việt Nam dài hơn 3.200 km.', "Vietnam's coastline is longer than 3,200 km.", True, 'Bờ biển Việt Nam dài khoảng 3.260 km.', "Vietnam's coastline is about 3,260 km long."),
    ('Quốc kỳ Việt Nam có ngôi sao vàng năm cánh trên nền đỏ.', 'The Vietnamese flag has a five-pointed yellow star on a red background.', True, 'Đó là cờ đỏ sao vàng.', 'It is the red flag with a yellow star.'),
    ('Sông Mê Kông chảy qua Việt Nam.', 'The Mekong River flows through Vietnam.', True, 'Sông Mê Kông đổ ra biển ở đồng bằng sông Cửu Long.', 'The Mekong reaches the sea in the Mekong Delta.'),
    ('Kim tự tháp Giza nằm ở Ai Cập.', 'The Pyramids of Giza are in Egypt.', True, 'Các kim tự tháp Giza nằm gần thủ đô Cairo của Ai Cập.', 'The Giza pyramids stand near Cairo, Egypt.'),
    ('Tháp nghiêng Pisa nằm ở Pháp.', 'The Leaning Tower of Pisa is in France.', False, 'Tháp nghiêng Pisa nằm ở Ý.', 'The Leaning Tower of Pisa is in Italy.'),
    ('Thủ đô của Thụy Sĩ là Zurich.', 'The capital of Switzerland is Zurich.', False, 'Thủ đô của Thụy Sĩ là Bern.', 'The capital of Switzerland is Bern.'),
    ('Thủ đô của New Zealand là Auckland.', 'The capital of New Zealand is Auckland.', False, 'Thủ đô của New Zealand là Wellington.', 'The capital of New Zealand is Wellington.'),
    ('Thủ đô của Myanmar là Yangon.', 'The capital of Myanmar is Yangon.', False, 'Thủ đô của Myanmar là Naypyidaw.', 'The capital of Myanmar is Naypyidaw.'),
    ('Thủ đô của Lào là Viêng Chăn.', 'The capital of Laos is Vientiane.', True, 'Viêng Chăn là thủ đô của nước Lào.', 'Vientiane is the capital of Laos.'),
    ('Nước biển mặn vì chứa nhiều muối hoà tan.', 'Seawater is salty because it contains lots of dissolved salt.', True, 'Muối từ đá và đất được sông đưa ra biển qua hàng triệu năm.', 'Rivers carried salts from rocks to the sea over millions of years.'),
    ('Cây chuối là một loại cây thân thảo.', 'The banana plant is a giant herb.', True, 'Phần trông như thân cây chuối thực ra là các bẹ lá cuộn chặt.', "The 'trunk' is really tightly rolled leaf sheaths."),
    ('Kiến có thể mang vật nặng gấp nhiều lần cơ thể chúng.', 'Ants can carry objects many times heavier than their own bodies.', True, 'Nhiều loài kiến nâng được vật nặng gấp 10 đến 50 lần cơ thể.', 'Many ants lift 10 to 50 times their own weight.'),
    ('Trái Đất quay một vòng quanh Mặt Trời mất khoảng 365 ngày.', 'Earth takes about 365 days to orbit the Sun.', True, 'Đó là lý do một năm có khoảng 365 ngày, cộng thêm một ngày mỗi 4 năm.', 'That is why a year has about 365 days, plus a leap day every four years.'),
    ('Đỉnh Fansipan là đỉnh núi cao nhất Việt Nam.', 'Fansipan is the highest mountain in Vietnam.', True, 'Fansipan cao khoảng 3.143 mét, được gọi là Nóc nhà Đông Dương.', 'Fansipan is about 3,143 meters tall, called the Roof of Indochina.'),
    ('Thăng Long là tên cũ của Hà Nội.', 'Thang Long is an old name of Hanoi.', True, 'Kinh thành Thăng Long được đặt tên từ năm 1010.', 'The capital was named Thang Long in 1010.'),
    ('Bạch tuộc có máu màu xanh.', 'Octopus blood is blue.', True, 'Máu bạch tuộc chứa đồng nên có màu xanh.', 'Octopus blood contains copper, which makes it blue.'),
    ('Ngày Thương binh Liệt sĩ của Việt Nam là ngày 27 tháng 7.', "Vietnam's War Invalids and Martyrs Day is on July 27.", True, 'Đây là dịp tri ân những người có công với đất nước.', 'It honors people who sacrificed for the country.'),
    ('Ngày thành lập Quân đội nhân dân Việt Nam là ngày 22 tháng 12.', "The founding day of the Vietnam People's Army is December 22.", True, 'Quân đội được thành lập năm 1944.', 'The army was founded in 1944.'),
    ('Tết Đoan Ngọ diễn ra vào mùng 5 tháng 5 âm lịch.', 'Doan Ngo Festival is on the 5th day of the 5th lunar month.', True, 'Còn gọi là Tết diệt sâu bọ.', 'It is also called the festival to kill pests.'),
    ('Tết Nguyên đán luôn rơi vào cùng một ngày dương lịch mỗi năm.', 'Lunar New Year always falls on the same date every year.', False, 'Tết tính theo âm lịch nên ngày dương lịch thay đổi mỗi năm.', 'It follows the lunar calendar, so the date changes every year.'),
    ('HTML là một ngôn ngữ lập trình.', 'HTML is a programming language.', False, 'HTML là ngôn ngữ đánh dấu dùng để mô tả cấu trúc trang web.', 'HTML is a markup language that describes web page structure.'),
    ('Máy tính biểu diễn dữ liệu bằng hệ nhị phân chỉ gồm 0 và 1.', 'Computers represent data in binary using only 0 and 1.', True, 'Mỗi chữ số 0 hoặc 1 được gọi là một bit.', 'Each 0 or 1 is called a bit.'),
    ('Máy tính ENIAC đời đầu nặng hơn 27 tấn.', 'The early ENIAC computer weighed over 27 tons.', True, 'ENIAC ra đời năm 1945 và chiếm cả một căn phòng lớn.', 'ENIAC was built in 1945 and filled a large room.'),
    ('Tổ hợp phím Ctrl+X dùng để dán.', 'The shortcut Ctrl+X is used to paste.', False, 'Ctrl+X là cắt, còn Ctrl+V mới là dán.', 'Ctrl+X cuts; Ctrl+V pastes.'),
    ('Thái Bình Dương là đại dương lớn nhất thế giới.', 'The Pacific is the largest ocean in the world.', True, 'Thái Bình Dương chiếm khoảng một phần ba bề mặt Trái Đất.', "The Pacific covers about a third of Earth's surface."),
    ('Sahara là sa mạc lớn nhất thế giới.', 'The Sahara is the largest desert in the world.', False, 'Sa mạc lớn nhất là Nam Cực, Sahara chỉ là sa mạc nóng lớn nhất.', 'Antarctica is the largest desert; the Sahara is the largest hot desert.'),
    ('Mặt Trăng quay quanh Trái Đất hết khoảng một tháng.', 'The Moon takes about a month to orbit Earth.', True, 'Một vòng mất khoảng 27 đến 29 ngày.', 'One orbit takes about 27 to 29 days.'),
    ('Bộ xương cá mập làm bằng sụn.', "A shark's skeleton is made of cartilage.", True, 'Cá mập không có xương cứng mà có xương sụn nhẹ và dẻo.', 'Sharks have light, flexible cartilage instead of hard bone.'),
    ('Chuột túi con mới sinh chỉ nhỏ cỡ một hạt đậu.', 'A newborn kangaroo is only about the size of a bean.', True, 'Chuột túi con mới sinh dài khoảng 2 cm rồi bò vào túi mẹ.', "A newborn is about 2 cm long and crawls into its mother's pouch."),
    ('Trống đồng Đông Sơn là biểu tượng của nền văn hoá Đông Sơn.', 'The Dong Son bronze drum is a symbol of the Dong Son culture.', True, 'Trống đồng có hoa văn mặt trời, chim Lạc và cảnh sinh hoạt.', 'The drums show a sun pattern, Lac birds and scenes of daily life.'),
    ('Một ngày trên Sao Kim dài hơn một năm trên Sao Kim.', 'A day on Venus is longer than a year on Venus.', True, 'Sao Kim tự quay rất chậm, mất khoảng 243 ngày Trái Đất cho một vòng.', 'Venus spins so slowly that one turn takes about 243 Earth days.'),
    ('Sao Hải Vương có gió thổi nhanh hơn tốc độ âm thanh trên Trái Đất.', 'Neptune has winds faster than the speed of sound on Earth.', True, 'Gió trên Sao Hải Vương có thể gần 2.000 km mỗi giờ.', "Neptune's winds can approach 2,000 km per hour."),
    ('Mặt Trời chiếm hơn 99% khối lượng của cả Hệ Mặt Trời.', "The Sun makes up over 99% of the Solar System's mass.", True, 'Tất cả các hành tinh cộng lại chưa đến 1%.', 'All the planets together make up less than 1%.'),
    ('Mặt Trăng đang xa dần Trái Đất mỗi năm khoảng bốn xăng-ti-mét.', 'The Moon moves about four centimetres further from Earth each year.', True, 'Nó đang rất chậm rãi rời xa chúng ta.', 'It is drifting away slowly but surely.'),
    ('Dấu chân phi hành gia trên Mặt Trăng có thể còn nguyên hàng triệu năm.', "Astronauts' footprints on the Moon could last millions of years.", True, 'Trên Mặt Trăng không có gió hay mưa để xóa chúng.', 'There is no wind or rain on the Moon to wipe them away.'),
    ('Sét nóng hơn bề mặt Mặt Trời.', 'Lightning is hotter than the surface of the Sun.', True, 'Tia sét có thể lên tới khoảng 30.000 độ C.', 'A lightning bolt can reach about 30,000 degrees Celsius.'),
    ('Bông tuyết thường có sáu cạnh.', 'Snowflakes usually have six sides.', True, 'Cách các phân tử nước xếp khi đóng băng tạo ra hình sáu cạnh.', 'The way water molecules freeze together makes six-sided shapes.'),
    ('Cầu vồng thật ra là một vòng tròn đầy đủ.', 'A rainbow is really a full circle.', True, 'Từ mặt đất ta chỉ thấy được nửa vòng tròn.', 'From the ground we see only half of it.'),
    ('Ngày thời khủng long ngắn hơn 24 giờ.', 'A day in the time of the dinosaurs was shorter than 24 hours.', True, 'Trái Đất quay chậm dần nên ngày dài dần ra.', 'Earth keeps slowing down, so days grow longer.'),
    ('Nhật thực toàn phần xảy ra được vì Mặt Trời và Mặt Trăng trông to gần bằng nhau trên bầu trời.', 'Total solar eclipses happen because the Sun and Moon look about the same size in the sky.', True, 'Mặt Trời to gấp ~400 lần nhưng cũng xa gấp ~400 lần.', 'The Sun is ~400 times bigger but also ~400 times further.'),
    ('Gấu Bắc Cực có bộ lông trong suốt, không phải màu trắng.', 'Polar bear fur is actually clear, not white.', True, 'Lông rỗng phản chiếu ánh sáng nên trông trắng, còn da gấu màu đen.', 'Hollow hairs scatter light so they look white; the skin is black.'),
    ('Hà mã tiết ra chất màu đỏ cam giúp chống nắng cho da.', 'Hippos make a red-orange liquid that helps protect their skin from the sun.', True, 'Chất này còn giúp ngăn vi khuẩn.', 'It also helps block germs.'),
    ('Hươu cao cổ có lưỡi màu xanh đen.', "A giraffe's tongue is bluish-black.", True, 'Màu sẫm giúp lưỡi không bị cháy nắng khi ăn lá trên cao.', 'The dark colour protects it from sunburn.'),
    ('Dấu vân tay của gấu túi koala gần giống dấu vân tay người.', 'Koala fingerprints look almost like human ones.', True, 'Chúng giống đến mức khó phân biệt dưới kính hiển vi.', 'They are hard to tell apart under a microscope.'),
    ('Ong mật nhảy múa để chỉ cho đồng bọn chỗ có hoa.', 'Honeybees dance to show friends where the flowers are.', True, 'Điệu nhảy cho biết cả hướng lẫn khoảng cách.', 'The dance shows both direction and distance.'),
    ('Sao biển không có bộ não.', 'Starfish have no brain.', True, 'Chúng chỉ có mạng lưới dây thần kinh chạy khắp cơ thể.', 'They have a network of nerves instead.'),
    ('Cá voi xanh lớn hơn cả khủng long lớn nhất từng biết.', 'The blue whale is bigger than any dinosaur we know of.', True, 'Nó là loài vật lớn nhất từng sống trên Trái Đất.', 'It is the largest animal ever to have lived.'),
    ('Con quạ có thể nhận ra khuôn mặt người.', 'Crows can recognise human faces.', True, 'Quạ còn nhớ mặt người trêu chọc chúng trong nhiều năm.', 'They remember people who were unkind to them for years.'),
    ('Rùa biển tìm về bãi biển nơi mình nở nhờ từ trường của Trái Đất.', "Sea turtles find their birth beach using Earth's magnetic field.", True, 'Chúng như mang theo một chiếc la bàn trong người.', 'They carry a kind of built-in compass.'),
    ('Cá mập xuất hiện trước cả những cái cây đầu tiên trên Trái Đất.', 'Sharks appeared before the first trees on Earth.', True, 'Tổ tiên cá mập có mặt từ hơn 400 triệu năm trước.', 'Their ancestors date back over 400 million years.'),
    ('Gián có thể sống thêm nhiều ngày sau khi mất đầu.', 'A cockroach can live for days after losing its head.', True, 'Nó thở qua các lỗ nhỏ trên thân nên chưa chết ngay.', 'It breathes through tiny holes in its body.'),
    ('Chuồn chuồn đã bay lượn từ trước thời khủng long.', 'Dragonflies were flying before the dinosaurs.', True, 'Tổ tiên của chuồn chuồn có hơn 300 triệu năm tuổi.', 'Their ancestors are over 300 million years old.'),
    ('Sâu bướm gần như tan thành chất lỏng bên trong kén trước khi thành bướm.', 'A caterpillar almost melts into liquid inside its cocoon before becoming a butterfly.', True, 'Sau đó cơ thể mới được tạo lại từ chất lỏng ấy.', 'Then a new body is built from it.'),
    ('Cá ngựa đực là bên mang thai.', 'The male seahorse is the one that gets pregnant.', True, 'Cá ngựa cái đẻ trứng vào túi của cá đực.', "The female lays her eggs in the male's pouch."),
    ('Mắt của mực khổng lồ to bằng cái đĩa ăn cơm.', "A giant squid's eye is as big as a dinner plate.", True, 'Đó là một trong những đôi mắt lớn nhất của mọi loài vật.', 'It is one of the largest eyes in the animal world.'),
    ('Dâu tây có hạt nằm ở bên ngoài quả.', 'A strawberry has its seeds on the outside.', True, 'Những chấm nhỏ trên vỏ dâu chính là các hạt.', 'Those little dots are the seeds.'),
    ('Ban đầu cà rốt thường có màu tím hoặc vàng.', 'Carrots were originally often purple or yellow.', True, 'Màu cam trở nên phổ biến về sau này.', 'Orange became popular later.'),
    ('Người Maya và Aztec từng dùng hạt ca cao làm tiền.', 'The Maya and Aztecs used cacao beans as money.', True, 'Hạt ca cao là nguyên liệu làm sô-cô-la.', 'Cacao beans are what chocolate is made from.'),
    ('Quả dứa mọc trên một cây cao như cây dừa.', 'Pineapples grow on tall trees like coconuts.', False, 'Dứa mọc sát mặt đất, trên một bụi cây thấp.', 'Pineapples grow close to the ground on a low plant.'),
    ('Nải chuối mọc chúc xuống đất.', 'Banana bunches hang pointing down at the ground.', False, 'Buồng chuối quay ngược lên trời, vòng cong hướng lên.', 'Banana fingers curve upward toward the sky.'),
    ('Bàn phím QWERTY sinh ra để người ta gõ nhanh nhất có thể.', 'The QWERTY keyboard was made so people could type as fast as possible.', False, 'Nó được thiết kế để các thanh chữ của máy đánh chữ ít bị kẹt.', 'It was designed to stop typewriter bars jamming.'),
    ('Chiếc chuột máy tính đầu tiên có vỏ bằng gỗ.', 'The first computer mouse had a wooden shell.', True, 'Nó ra đời từ những năm 1960 và chỉ có một nút bấm.', 'It appeared in the 1960s with just one button.'),
    ('Công ty Google lúc mới ra đời có tên là BackRub.', 'Google was originally called BackRub.', True, 'Cái tên Google được đổi ngay sau đó.', 'The name was changed soon afterwards.'),
    ('Từ robot trong tiếng Anh bắt nguồn từ tiếng Séc, nghĩa là lao động cưỡng bức.', 'The word robot comes from a Czech word meaning forced labour.', True, 'Nó xuất hiện lần đầu trong một vở kịch thế kỷ 20.', 'It first appeared in a 20th-century play.'),
    ('Hang Sơn Đoòng đủ lớn để chứa cả một dãy phố nhà cao tầng.', 'Son Doong Cave is big enough to hold a whole city block of tall buildings.', True, 'Bên trong hang còn có sông ngầm và cả rừng cây.', 'Inside there is an underground river and even a jungle.'),
    ('Địa đạo Vịnh Mốc từng có em bé chào đời dưới lòng đất.', 'Babies were born inside the Vinh Moc Tunnels.', True, 'Cả làng từng sống dưới lòng đất, có cả phòng sinh.', 'A whole village lived underground, even with a birthing room.'),
    ('Bãi biển Cửa Tùng ở Quảng Trị được mệnh danh là nữ hoàng của các bãi tắm.', 'Cua Tung Beach in Quang Tri is called the queen of beaches.', True, 'Nơi đây nổi tiếng với nước trong xanh và cát vàng mịn.', 'It is known for clear blue water and fine golden sand.'),
    ('Cái tên Việt Nam chính thức xuất hiện từ thời vua Gia Long.', 'The name Viet Nam became official under Emperor Gia Long.', True, 'Đó là vào năm 1804.', 'That was in 1804.'),
    ('Việt Nam là nước xuất khẩu cà phê lớn thứ hai thế giới.', "Vietnam is the world's second-largest coffee exporter.", True, 'Cà phê là một trong những nông sản nổi tiếng của nước ta.', 'Coffee is one of our best-known crops.'),
    ('Tim người đập khoảng một trăm nghìn lần mỗi ngày.', 'The human heart beats about a hundred thousand times a day.', True, 'Nó không nghỉ ngay cả khi bạn ngủ.', 'It never rests, even while you sleep.'),
    ('Bộ não chỉ nặng khoảng 2% cơ thể nhưng dùng tới 20% năng lượng.', 'The brain is only about 2% of your weight but uses about 20% of your energy.', True, 'Nó làm việc suốt ngày đêm.', 'It works around the clock.'),
    ('Mỗi người có một dấu lưỡi riêng, giống như dấu vân tay.', 'Everyone has a unique tongue print, just like a fingerprint.', True, 'Hình dạng và hoa văn lưỡi của mỗi người đều khác nhau.', "Each tongue's shape and pattern is different."),
    ('Da là cơ quan lớn nhất trên cơ thể người.', 'Skin is the largest organ of the human body.', True, 'Da nặng vài ký và bao phủ khắp cơ thể.', 'It weighs a few kilos and covers the whole body.'),
    ('Có thể có mưa kim cương trên Sao Thiên Vương và Sao Hải Vương.', 'It may rain diamonds on Uranus and Neptune.', True, 'Các nhà khoa học cho rằng áp suất khổng lồ ép cacbon thành kim cương.', 'Scientists think huge pressure squeezes carbon into diamonds.'),
    ('Hoa hướng dương non quay theo Mặt Trời suốt ngày.', 'Young sunflowers turn to follow the Sun all day.', True, 'Chúng xoay từ hướng đông sang tây rồi lại quay về.', 'They swing from east to west, then reset overnight.'),
    ('Chuối chứa một chút chất phóng xạ tự nhiên, hoàn toàn vô hại.', 'Bananas contain a tiny amount of natural radioactivity, completely harmless.', True, 'Là do trong chuối có kali, một nguyên tố rất cần cho cơ thể.', 'It comes from potassium, which our bodies need.'),
    ('Cây tre là loài cây mọc nhanh nhất thế giới, có loài cao thêm gần một mét mỗi ngày.', 'Some bamboo grows almost a metre in a single day.', True, 'Một số loài tre có tốc độ mọc nhanh kỷ lục.', 'Some bamboo species hold growth records.')
]
ANH10 = [  # (nghĩa tiếng Việt, câu tiếng Anh, ghi chú)
    ("Bạn khỏe không?", "How are you?", ""), ("Cảm ơn bạn rất nhiều", "Thank you very much", ""), ("Xin lỗi, tôi đến muộn", "Sorry, I am late", ""),
    ("Bạn có thể giúp tôi không?", "Can you help me?", ""), ("Tôi không hiểu", "I do not understand", ""), ("Bạn có thể nói chậm hơn không?", "Can you speak more slowly?", ""),
    ("Cái này giá bao nhiêu?", "How much is this?", ""), ("Tôi muốn một ly nước", "I would like a glass of water", ""), ("Nhà vệ sinh ở đâu?", "Where is the bathroom?", ""),
    ("Rất vui được gặp bạn", "Nice to meet you", ""), ("Hẹn gặp lại bạn", "See you later", ""), ("Chúc một ngày tốt lành", "Have a nice day", ""),
    ("Tôi đang học tiếng Anh", "I am learning English", ""), ("Bạn tên là gì?", "What is your name?", ""), ("Tôi đến từ Việt Nam", "I am from Vietnam", ""),
    ("Bạn làm nghề gì?", "What do you do?", ""), ("Tôi đói rồi", "I am hungry", ""), ("Làm ơn cho tôi hoá đơn", "Could I have the bill, please?", ""),
    ("Chúc mừng sinh nhật", "Happy birthday", ""), ("Chúc may mắn", "Good luck", ""), ("Đừng lo lắng", "Do not worry", ""),
    ("Tôi nghĩ vậy", "I think so", ""), ("Tôi đồng ý", "I agree", ""), ("Không sao đâu", "It is okay", ""),
    ("Bạn đang ở đâu?", "Where are you?", ""), ("Mấy giờ rồi?", "What time is it?", ""), ("Tôi bị lạc đường", "I am lost", ""),
    ("Chúc ngủ ngon", "Sleep well", ""), ("Hôm nay trời đẹp quá", "The weather is lovely today", ""),
    ('Bạn có thể nhắc lại không?', 'Can you repeat that?', ''),
    ('Xin chào, tôi là học sinh', 'Hello, I am a student', ''),
    ('Tôi thích âm nhạc', 'I like music', ''),
    ('Tôi có một người anh trai', 'I have an older brother', ''),
    ('Gia đình tôi có bốn người', 'There are four people in my family', ''),
    ('Hôm nay bạn thế nào?', 'How is your day?', ''),
    ('Tôi hơi mệt', 'I am a little tired', ''),
    ('Tôi đang vui lắm', 'I am very happy', ''),
    ('Chúng ta đi ăn nhé', 'Let us go eat', ''),
    ('Bạn thích món gì nhất?', 'What is your favorite food?', ''),
    ('Món này ngon quá', 'This dish is delicious', ''),
    ('Cho tôi xin thực đơn', 'Could I see the menu, please?', ''),
    ('Tôi muốn gọi món', 'I would like to order', ''),
    ('Làm ơn tính tiền', 'Check, please', ''),
    ('Bạn có nói được tiếng Anh không?', 'Do you speak English?', ''),
    ('Tôi nói được một chút', 'I speak a little', ''),
    ('Xin hãy giúp tôi', 'Please help me', ''),
    ('Tôi cần một chiếc taxi', 'I need a taxi', ''),
    ('Đến sân bay mất bao lâu?', 'How long does it take to get to the airport?', ''),
    ('Nhà ga ở đâu?', 'Where is the train station?', ''),
    ('Hãy rẽ trái ở ngã tư', 'Turn left at the intersection', ''),
    ('Đi thẳng rồi rẽ phải', 'Go straight and then turn right', ''),
    ('Tôi muốn đặt một phòng', 'I would like to book a room', ''),
    ('Phòng có điều hoà không?', 'Does the room have air conditioning?', ''),
    ('Mật khẩu Wi-Fi là gì?', 'What is the Wi-Fi password?', ''),
    ('Cho tôi mượn cây bút', 'Can I borrow your pen?', ''),
    ('Bạn học lớp mấy?', 'What grade are you in?', ''),
    ('Môn học yêu thích của bạn là gì?', 'What is your favorite subject?', ''),
    ('Tôi thích môn Tin học', 'I like computer science', ''),
    ('Bài tập này khó quá', 'This homework is too hard', ''),
    ('Tôi quên mang sách rồi', 'I forgot to bring my book', ''),
    ('Thầy cô có thể giải thích lại không?', 'Could you explain it again, teacher?', ''),
    ('Tôi đã hoàn thành bài tập', 'I have finished my homework', ''),
    ('Hôm nay trời mưa', 'It is raining today', ''),
    ('Trời nóng quá', 'It is so hot', ''),
    ('Trời lạnh quá', 'It is so cold', ''),
    ('Tôi thức dậy lúc sáu giờ', "I wake up at six o'clock", ''),
    ('Tôi đi ngủ lúc mười giờ', "I go to bed at ten o'clock", ''),
    ('Cuối tuần bạn làm gì?', 'What do you do on weekends?', ''),
    ('Tôi thích đọc sách', 'I like reading books', ''),
    ('Tôi thích chơi bóng đá', 'I like playing football', ''),
    ('Bạn có thích xem phim không?', 'Do you like watching movies?', ''),
    ('Tôi sẽ gọi lại cho bạn', 'I will call you back', ''),
    ('Đợi tôi một chút', 'Wait for me a moment', ''),
    ('Tôi đang trên đường tới', 'I am on my way', ''),
    ('Tôi xin lỗi vì đã làm phiền', 'I am sorry to bother you', ''),
    ('Cảm ơn bạn đã giúp đỡ', 'Thank you for your help', ''),
    ('Không có gì', 'You are welcome', ''),
    ('Chúc mừng năm mới', 'Happy New Year', ''),
    ('Chúc bạn thành công', 'I wish you success', ''),
    ('Hãy giữ gìn sức khỏe', 'Take care of your health', ''),
    ('Chúc bạn một chuyến đi vui vẻ', 'Have a nice trip', ''),
    ('Tôi rất tự hào về bạn', 'I am very proud of you', ''),
    ('Bạn làm tốt lắm', 'You did a great job', ''),
    ('Đừng bỏ cuộc', 'Do not give up', ''),
    ('Cố lên nhé', 'Keep going', ''),
    ('Tôi tin ở bạn', 'I believe in you', ''),
    ('Mọi chuyện sẽ ổn thôi', 'Everything will be fine', ''),
    ('Chúc bạn học tốt', 'Study well', ''),
    ('Hẹn gặp bạn ngày mai', 'See you tomorrow', ''),
    ('Tôi đang ăn kiêng', 'I am on a diet', ''),
    ('Cuối tuần này bạn rảnh không?', 'Are you free this weekend?', ''),
    ('Để tôi suy nghĩ đã', 'Let me think about it', ''),
    ('Không có vấn đề gì', 'No problem at all', ''),
    ('Tôi sẽ cố gắng hết sức', 'I will do my best', ''),
    ('Bạn nói đúng', 'You are right', ''),
    ('Tôi hoàn toàn đồng ý', 'I totally agree', ''),
    ('Thật là bất ngờ!', 'What a surprise!', ''),
    ('Tôi nhớ bạn rất nhiều', 'I miss you so much', ''),
    ('Chúc bạn cuối tuần vui vẻ', 'Have a great weekend', ''),
    ('Bạn chụp giúp tôi tấm ảnh được không?', 'Could you take a photo for me?', ''),
    ('Tôi muốn đổi phòng', 'I would like to change my room', ''),
    ('Xe buýt này có đi qua trung tâm không?', 'Does this bus go downtown?', ''),
    ('Tôi bị dị ứng đậu phộng', 'I am allergic to peanuts', ''),
    ('Bạn nói to hơn một chút được không?', 'Could you speak up a little?', ''),
    ('Tôi quay lại ngay', 'I will be right back', ''),
    ('Cứ thong thả', 'Take your time', ''),
    ('Tôi chưa quyết định', 'I have not decided yet', ''),
    ('Mình cùng thử nhé', "Let's give it a try", ''),
    ('Nghe có vẻ thú vị đấy', 'That sounds interesting', ''),
    ('Tôi đang hơi bận', 'I am a bit busy right now', ''),
    ('Đừng quên nhé', 'Do not forget', ''),
    ('Thật nhẹ nhõm!', 'What a relief!', ''),
]


def _norm_txt(s):
    import unicodedata, re
    s = unicodedata.normalize('NFD', s.lower()); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn').replace('đ', 'd')
    return re.sub(r'[^a-z0-9 ]', ' ', s)


_SPREAD = {}


def fresh_idx(name, items, kc, ids, D, gap=4):
    """Như spread_idx nhưng bỏ qua kịch bản đã đăng (D['posted'], cũ -> mới); hết kho thì lấy bài đăng lâu nhất."""
    posted = [str(x).split('+cta')[0].split('+long')[0] for x in (D.get('posted') or [])]; n = len(items)
    last = lambda i: max([k for k, x in enumerate(posted) if x == ids[i] or x.startswith(ids[i] + '-')] or [-1])
    for j in range(n):
        i = spread_idx(name, items, kc + j, gap)
        if last(i) < 0: return i
    return min(range(n), key=last)


def spread_idx(name, items, kc, gap=12):
    """Thứ tự đăng: xáo theo vòng, các câu na ná nhau (cùng chủ đề/mẫu câu) cách nhau ít nhất `gap` lượt. Trả về chỉ số mục cho lượt kc."""
    import difflib
    n = len(items); cyc, i = divmod(kc, n)
    if (name, cyc) not in _SPREAD:
        txt = [' '.join(_norm_txt(x[0]).split()) for x in items]
        order = list(range(n)); random.Random(97 * 1000003 + cyc).shuffle(order)
        out = []; left = order[:]
        if cyc > 0:  # nối vòng: tránh na ná với 'gap' câu cuối vòng trước
            out = [spread_idx(name, items, (cyc - 1) * n + j, gap) for j in range(max(0, n - gap), n)]
        base = len(out)
        while left:
            pick = None
            for c in left:
                if all(difflib.SequenceMatcher(None, txt[c], txt[o]).ratio() < 0.6 and o != c for o in out[-gap:]): pick = c; break
            if pick is None: pick = left[0]
            out.append(pick); left.remove(pick)
        _SPREAD[(name, cyc)] = out[base:]
    return _SPREAD[(name, cyc)][i]


def _ql_pool(k):
    """Kho dãy mức k (0..4), xem reel/ql_pool.py."""
    import ql_pool
    return ql_pool.pool(k)


def quyluat(seed):
    """Dãy theo quy luật, tự tính đáp án: (dãy hiển thị, đáp án, mô tả quy luật, mức khó). Mức theo PATTERN (mức 1 ít, mức 3-4 nhiều); mỗi mức duyệt hết kho rồi mới lặp."""
    import ql_pool
    k = ql_pool.PATTERN[seed % len(ql_pool.PATTERN)] - 1; P = _ql_pool(k)
    n_k = sum(1 for x in ql_pool.PATTERN if x - 1 == k)
    c = sum(1 for j in range(seed % len(ql_pool.PATTERN)) if ql_pool.PATTERN[j] - 1 == k)
    return P[((seed // len(ql_pool.PATTERN)) * n_k + c) % len(P)]


def _single(th, out, title, emoji, ask_text, qmain, qsub, amain, asub, a_vi, a_en, think, caption, cid, afg='#0B6B3A', header='ĐÁP ÁN · ANSWER', top=None, bot_slow=False):
    tr = Track()
    ask = say(hook(_HK) + ' ' + ask_text, CAT_VOICES, 'ask', '+4%', '+22Hz')
    a1 = say(a_vi, CAT_VOICES, 'a1', '+6%', '+22Hz')
    a2 = say(a_en, BOT_VOICES, 'a2', '-12%' if bot_slow else '+0%', '-6Hz', robot=not bot_slow)
    lg = get_laugh(C, 2.4)
    tr.put(sfx_pop(), 0.0); e = tr.put(ask, 0.25, 'cat')
    t_cd = e + 0.15; tr.put(M.synth_ticks(think), t_cd)
    t_rv = t_cd + think; tr.put(sfx_ting(), t_rv); tr.put(sfx_win(), t_rv + 0.05)
    e = tr.put(a1, t_rv + 0.1, 'cat'); e = tr.put(a2, e + 0.1, 'bot')
    t_end = e + 0.1; tr.put(lg * 0.9, t_end, 'cat'); total = t_end + 2.5
    tr.put(music.calm_bgm(total, tr.speak, seed=3), 0.0)  # nhạc nền nhẹ, đổi theo từng video
    audio, env = tr.mix(total)
    st = Stage(th, f'{title} · TẬP {C + 1}', emoji, total, env, tr.speak)
    q_card = card(qmain, qsub, th[0], th[1], th[4], th[5], th[6], tail='left')
    a_card = card(amain, asub, th[0], th[1], '#FFFFFF', afg, '#1971C2', header=header, accent='#2BAE66', top=top, maxh=600, max_size=110)
    end_p = pill('Bạn đoán đúng không?', 44, th[6], '#FFFFFF', '⏱️')
    end_e = pill(f'Tiếp theo {teaser()[0]} · {teaser()[1]}', 32, '#FFFFFF', th[5], '⏰')
    cdl = pill('Đáp án của bạn là gì?', 32, '#FFFFFF', th[5]); CY = 660

    def draw(t):
        im = st.base(t)
        if t < t_rv: paste_c(im, q_card, W / 2, CY, 0.93 + 0.07 * ease_back(t / 0.32))
        else:
            u = t - t_rv; paste_c(im, a_card, W / 2, CY, 0.5 + 0.5 * ease_back(u / 0.32)); confetti(im, u, C + 3)
        if t_cd <= t < t_rv:
            u = t - t_cd; frac = u - int(u)
            paste_c(im, ring(1 - u / think, max(1, int(math.ceil(think - u))), st.th[6], '#FFFFFF'), W / 2, 1330, 1 + 0.16 * max(0, 1 - frac / 0.22))
            paste_c(im, cdl, W / 2, 1150)
        if t >= t_end:
            u = t - t_end; paste_c(im, end_p, W / 2, 1050, ease_back(u / 0.3)); paste_c(im, end_e, W / 2, 1135, ease_back((u - 0.15) / 0.3))
        cat = '😺' if t < t_cd else '😼' if t < t_rv else '😸' if t < t_end else '😹'
        st.char(im, 'cat', cat, t, boost=1.5 if t >= t_end else 1.0)
        st.char(im, 'bot', '🤖', t, over='🤔' if t_cd <= t < t_rv else '👏' if t >= t_rv else None)
        return im

    encode(draw, total, audio, out, shots=(0.15, t_cd + 2.0, t_rv + 0.6, t_end + 1.2))
    return caption, cid


HOOKS = {
    'odd': ['Mắt bạn tinh cỡ nào? Thử ngay!', 'Chỉ có một emoji lạc loài, bạn tìm ra không?', 'Nhìn kỹ nhé, thủ phạm đang trốn đâu đó!', 'Bốn màn, càng về cuối càng khó. Sẵn sàng chưa?',
            'Đừng chớp mắt, kẻo lỡ mất!', 'Ai mắt tinh thì thử nào!', 'Một giây lơ là là tìm không ra đâu!', 'Thử thách mắt cú vọ bắt đầu!'],
    'vuatv': ['Tiếng Việt của bạn giỏi cỡ nào?', 'Dám thử tiếng Việt cùng mình không?', 'Nghe quen mà dễ nhầm lắm đấy!', 'Câu này nhiều người viết sai đó!',
              'Cô giáo Ngữ văn nhìn thấy là mỉm cười ngay!', 'Thử xem bạn có làm Vua Tiếng Việt được không!', 'Hai câu thôi, nhưng không dễ đâu!', 'Đừng vội, nghĩ kỹ rồi hãy trả lời!'],
    'meo': ['Câu đố này làm Robot Tây vò đầu bứt tai!', 'Bạn nhanh hơn Robot Tây không?', 'Nghe thì dễ, nghĩ mới khó!', 'Đố bạn đấy, đừng nhìn đáp án nhé!',
            'Robot Tây đoán sai mất rồi, còn bạn thì sao?', 'Thử vận may đầu óc nào!', 'Mèo Vui đố, bạn dám thử không?', 'Đoán đúng thì bạn cực kỳ nhanh trí!'],
    'cups': ['Mèo Vui vừa giấu một bí mật dưới cái ly. Bạn đoán ra không?', 'Ba, hai, một, xáo ly! Bạn có bắt kịp không?', 'Mèo Vui thách bạn: mắt bạn nhanh hơn tay mèo không?', 'Có một bạn nhỏ đang trốn. Ly nào giấu bạn ấy đây?', 'Chỉ cần nhìn thật kỹ là bạn thắng. Sẵn sàng chưa?', 'Robot Tây tự tin lắm, nhưng bạn thì sao nhỉ?', 'Ly chạy nhanh lắm đó, đừng rời mắt nhé!', 'Ai theo dõi giỏi, giơ tay lên! Thử nhé!', 'Năm màn chơi, càng lúc càng nhanh. Bạn trụ được mấy màn?', 'Bí mật nằm dưới một cái ly. Chọn đúng là thắng!', 'Thử xem trí nhớ mắt của bạn cỡ nào nào!', 'Mèo Vui xáo ly đây, nhìn kỹ nha!'],
    'dungsai': ['Bạn có chắc mình biết điều này?', 'Nhiều người tin sai điều này đấy!', 'Đúng hay sai? Phải suy nghĩ nhanh nhé!', 'Kiến thức quen mà dễ nhầm!',
                'Thử xem trực giác của bạn chuẩn không!', 'Đừng tin vội, hãy suy nghĩ!', 'Ai cũng tưởng biết, nhưng chưa chắc!', 'Một câu nhanh, đúng hay sai?'],
    'quyluat': ['Bạn nhìn ra quy luật trong mấy giây?', 'Dãy số này giấu một bí mật!', 'Thử thách IQ trong tích tắc!', 'Giỏi toán mới nhìn ra nhanh được!',
                'Số tiếp theo là gì? Nghĩ nhanh nào!', 'Não bạn có nhạy với con số không?', 'Nhìn kỹ, quy luật nằm ngay đó!', 'Thử sức với dãy số này nhé!'],
    'tienganh': ['Bạn nói câu này bằng tiếng Anh được không?', 'Mười giây để nhớ một câu tiếng Anh hay!', 'Câu này dùng hằng ngày, bạn biết chưa?', 'Học một câu, dùng cả đời!',
                 'Thử nói tiếng Anh cùng Robot Tây nhé!', 'Nghĩ nhanh, nói tiếng Anh nào!', 'Câu giao tiếp cực hữu ích đây!', 'Bạn có nhớ câu này không?'],
    'emoji': ['Đoán nhanh nào, bạn giỏi đuổi hình bắt chữ không?', 'Nhìn emoji, đoán ra gì?', 'Câu này nhiều người đoán không ra!', 'Thử tài đoán chữ của bạn nhé!',
              'Chỉ vài emoji thôi, nghĩ xem là gì?', 'Đố bạn đoán ra ngay!', 'Ai nhanh mắt nhanh trí thì thử nhé!', 'Emoji này giấu một câu đấy!'],
    'tuan': ['Thử thách IQ siêu khó của tuần đây!', 'Bạn dám thử hết cả loạt thử thách này không?', 'Hôm nay tổng hợp những câu hóc búa nhất tuần!', 'Giải được bao nhiêu câu, hãy bình luận nhé!'],
}


_HK = 'dungsai'


def hook(kind):
    h = HOOKS.get(kind) or ['']; return h[random.Random(KC * 7 + len(kind)).randrange(len(h))]


def _vn_days():
    return int((time.time() + 7 * 3600) // 86400) - int(time.mktime(time.strptime('2026-11-18', '%Y-%m-%d')) // 86400)


DS_OFF = set([9, 10, 20, 23, 34, 47, 48, 49, 50, 51, 60, 61, 62, 63, 64, 65, 66, 70, 71, 86, 87, 88, 92, 93, 94, 95, 96, 97, 98, 99, 100, 104, 108, 109, 110, 115, 116, 118])  # câu khô khan, không còn được chọn (giữ chỉ số để lịch sử cũ không lệch)
DS_ON = [i for i in range(len(DUNGSAI)) if i not in DS_OFF]


def make_dungsai(th, out, D):
    _k = int(os.environ.get('RID') or (_vn_days() // 3 if os.environ.get('ROT') else KC)); i = DS_ON[spread_idx('ds', [DUNGSAI[j] for j in DS_ON], _k)] if not os.environ.get('RID') else _k % len(DUNGSAI)
    vi, en, ok, ev, ee = DUNGSAI[i]
    ans = 'ĐÚNG' if ok else 'SAI'; ae = 'TRUE' if ok else 'FALSE'
    cap = (f"🤔 Đúng hay Sai? {vi}\n🤔 True or False? {en}\n\n⏱️ Bạn đoán mấy giây? Gõ ĐÚNG hoặc SAI trong bình luận!\n\n"
           "#SongVuiMoiNgay #DungHaySai #TrueOrFalse #KienThucVui #HocTiengAnh")
    global _HK; _HK = 'dungsai'
    return _single(th, out, 'ĐÚNG HAY SAI?', '🤔', 'Đúng hay sai? ' + vi, vi, en, ans, f'{ae} · {ev}', f'Đáp án là: {ans}. {ev}', f'{ae}! {ee}', min(THINK, 6.0), cap, f'ds-{i}',
                   afg='#0B6B3A' if ok else '#C92A2A', header='ĐÁP ÁN · ANSWER')


def make_quyluat(th, out, D):
    seq, ans, rule, lv = quyluat(int(os.environ.get('RID') or (_vn_days() // 3 if os.environ.get('ROT') else KC)))
    isnum = all(isinstance(x, int) for x in seq); nd, nx = ('Dãy số', 'Số') if isnum else ('Dãy chữ cái và ký hiệu', 'Phần tử')
    shown = ',  '.join(str(x) for x in seq) + ',  ?'
    spoken = ', '.join(str(x) for x in seq)
    cap = (f"🔢 Quy luật nào đây? {shown} (mức {lv}/5)\n\n⏱️ {nx} tiếp theo là gì? Gõ đáp án trong bình luận!\n\n"
           "#SongVuiMoiNgay #QuyLuat #IQ #BrainTeaser #DoVui")
    global _HK; _HK = 'quyluat'
    return _single(th, out, 'QUY LUẬT NÀO ĐÂY?', '🔢', f'Quy luật nào đây? Mức {lv} trên 5. {nd}: {spoken}. {nx} tiếp theo là gì?', shown, f'Level {lv}/5 · What comes next?', str(ans), f'Quy luật: {rule}', f'{nx} tiếp theo là {ans}. Quy luật: {rule}.',
                   f'The next one is {ans}!', min(THINK + 2, 10.0), cap, f'ql-{seq[0]}-{ans}', afg='#0B6B3A', header='ĐÁP ÁN · QUY LUẬT', top=f'{nx} tiếp theo?')


def make_tienganh(th, out, D):
    _k = int(os.environ.get('RID') or (_vn_days() // 3 if os.environ.get('ROT') else KC)); i = spread_idx('en', ANH10, _k) if not os.environ.get('RID') else _k % len(ANH10)
    vi, en, _ = ANH10[i]
    cap = (f"🗣️ 10 giây tiếng Anh: \"{vi}\" nói thế nào?\n\nĐáp án trong video, nói theo Robot Tây nhé! Bạn nhớ được câu này không?\n\n"
           "#SongVuiMoiNgay #TiengAnhMoiNgay #HocTiengAnh #EnglishInUse #Shorts")
    global _HK; _HK = 'tienganh'
    return _single(th, out, '10 GIÂY TIẾNG ANH', '💬', f'Nói câu này bằng tiếng Anh: {vi}', vi, 'Say it in English!', en, vi, f'Tiếng Anh là: {en}. Nói theo Robot nhé!', f'{en}. Repeat after me: {en}.', 5.0, cap, f'en-{i}', afg='#0B6B3A',
                   header='TIẾNG ANH · ENGLISH', top=vi, bot_slow=True)


def make_thu(th, out, D):
    """Khung giờ thử nghiệm: xoay vòng 3 loạt mới theo ngày."""
    os.environ['ROT'] = '1'
    return [make_dungsai, make_quyluat, make_tienganh][_vn_days() % 3](th, out, D)


# ------------------------------------------------------------------ Vua Tiếng Việt: 2 câu / video (câu 1 có đáp án, câu 2 mời bình luận)
_VTV = {}


def _vtv_data():
    if not _VTV:
        d = json.load(open(os.path.join(M.ROOT, 'data', 'vuatv.json'), encoding='utf8'))
        kt = d['kt']; by = {}
        for x in kt: by.setdefault(x['t'], []).append(x)
        for k, v in by.items(): random.Random(31).shuffle(v)
        # xen kẽ các dạng câu theo tỉ lệ (chính tả, từ dễ nhầm, nghĩa từ, thành ngữ, tìm lỗi sai không đứng cạnh nhau)
        _VTV['kt'] = [x for *_, x in sorted((round((i + 0.5) / len(v), 6), ['cs', 'dn', 'ng', 'tn', 'nn', 'loi'].index(k), x['id'], x) for k, v in by.items() for i, x in enumerate(v))]
        sx = d['sx']; random.Random(53).shuffle(sx); _VTV['sx'] = sx
    return _VTV


def _vtv_pick(kc):
    d = _vtv_data(); return d['kt'][kc % len(d['kt'])], d['sx'][kc % len(d['sx'])]


def _vtv_opts(q, kc):
    o = list(q['opts']); random.Random(kc * 31 + len(q['id']) + sum(map(ord, q['id']))).shuffle(o); return o


def make_vuatv(th, out, D):
    q1, q2 = _vtv_pick(int(os.environ.get('RID') or KC))
    o1 = _vtv_opts(q1, KC); L = 'ABC'
    ans1 = q1['a']
    letter = L[o1.index(ans1)] if o1 else ''
    # --- lời Mèo đọc và chữ trên thẻ cho câu 1
    spoken_q = q1['q'].replace('___', 'chỗ trống')
    if o1: spoken_q += ' ' + ' Hay '.join(f'{L[i]}, {x}.' for i, x in enumerate(o1)).replace('. Hay', '? Hay')
    shown_opts = '   |   '.join(f'{L[i]}. {x}' for i, x in enumerate(o1))
    q_main = q1['q'].replace('Điền từ thích hợp: ', '').replace('Điền từ còn thiếu vào thành ngữ: ', '').replace('Tìm từ viết SAI trong câu: ', '')
    q_top = {'cs': None, 'dn': 'Điền từ thích hợp', 'ng': None, 'tn': 'Điền từ còn thiếu vào thành ngữ', 'nn': None, 'loi': 'Tìm từ viết SAI trong câu'}[q1['t']]
    q_sub = shown_opts
    ans_say = (f'Đáp án là {letter}: {ans1}. ' if o1 else f'Đáp án là: {ans1}. ') + q1['ex']
    ans_card = (f'{letter}. {ans1}' if o1 else ans1)
    en_say = {'cs': f"{ans1}. It means: {q1['en']}.", 'dn': f"{ans1}. It means: {q1['en']}.", 'ng': q1['en'] + '.', 'nn': q1['en'] + '.', 'tn': q1['en'], 'loi': f"The right word means: {q1['en']}."}[q1['t']]
    # --- câu 2: xếp chữ
    lt = ' '.join(q2['letters']); hint = f"Chủ đề: {q2['topic']}  ·  {q2['n_letters']} chữ cái  ·  {q2['n_words']} tiếng"
    T1, T2 = 6.0, 8.0
    tr = Track(); tr.put(sfx_pop(), 0.0)
    intro = say(hook('vuatv'), CAT_VOICES, 'in', '+6%', '+22Hz'); e = tr.put(intro, 0.25, 'cat'); t = e + 0.4
    k1 = say('Câu một. ' + spoken_q, CAT_VOICES, 'q1', '+4%', '+22Hz'); a1 = say(ans_say, CAT_VOICES, 'a1', '+4%', '+22Hz'); b1 = say(en_say, BOT_VOICES, 'b1', '+0%', '-6Hz', robot=True)
    s1 = dict(t0=t); tr.put(sfx_whoosh(), t); e = tr.put(k1, t + 0.2, 'cat'); s1['cd'] = e + 0.15; tr.put(M.synth_ticks(T1), s1['cd'])
    s1['rv'] = s1['cd'] + T1; tr.put(sfx_ting(), s1['rv']); tr.put(sfx_win(), s1['rv'] + 0.05)
    e = tr.put(a1, s1['rv'] + 0.1, 'cat'); e = tr.put(b1, e + 0.1, 'bot'); s1['t1'] = e + 0.8
    k2 = say('Câu hai. Sắp xếp lại các chữ cái này thành một từ có nghĩa. ' + f"Chủ đề: {q2['topic']}.", CAT_VOICES, 'q2', '+4%', '+22Hz')
    s2 = dict(t0=s1['t1']); tr.put(sfx_whoosh(), s2['t0']); e = tr.put(k2, s2['t0'] + 0.2, 'cat'); s2['cd'] = e + 0.15; tr.put(M.synth_ticks(T2), s2['cd'])
    s2['rv'] = s2['cd'] + T2; tr.put(sfx_ting(), s2['rv'])
    outv = say('Ai giải được, gõ đáp án vào bình luận nhé!', CAT_VOICES, 'out', '+6%', '+22Hz')
    e = tr.put(outv, s2['rv'] + 0.2, 'cat'); tr.put(get_laugh(C, 1.6) * 0.8, e, 'cat'); t_end = s2['rv'] + 0.1; total = e + 1.9
    tr.put(music.calm_bgm(total, tr.speak, seed=2), 0.0)  # nhạc nền nhẹ, đổi theo từng video
    audio, env = tr.mix(total)
    st = Stage(th, 'VUA TIẾNG VIỆT', '👑', total, env, tr.speak)
    c1 = card(q_main, q_sub, th[0], th[1], th[4], th[5], th[6], tail='left', top=q_top, maxh=700, max_size=76)
    r1 = card(ans_card, q1['ex'], th[0], th[1], '#FFFFFF', '#0B6B3A', '#1971C2', header='ĐÁP ÁN · ANSWER', accent='#2BAE66', maxh=700, max_size=90, sub_ratio=0.4)
    c2 = card(lt, hint, th[0], th[1], th[4], th[5], th[6], tail='left', top='Xếp lại các chữ cái thành từ có nghĩa', maxh=700, max_size=96, sub_ratio=0.45)
    tag1, tag2 = pill('CÂU 1/2', 40, th[6], '#FFFFFF'), pill('CÂU 2/2', 40, th[6], '#FFFFFF'); tag2c = pill('THỬ THÁCH: ĐOÁN TỪ', 40, th[6], '#FFFFFF')
    cdl = pill('Đáp án của bạn là gì?', 32, '#FFFFFF', th[5]); end_p = pill('Gõ đáp án câu 2 vào bình luận!', 36, th[6], '#FFFFFF', '💬')
    end_e = pill(f'Tiếp theo {teaser()[0]} · {teaser()[1]}', 32, '#FFFFFF', th[5], '⏰'); CY = 700

    def draw(t):
        im = st.base(t); cat = '😺'; over = None
        if t < s1['t0']:
            paste_c(im, tag2c, W / 2, 330); paste_c(im, c2, W / 2, CY)  # khung đầu (ảnh bìa) = câu 2 để người xem tò mò
        elif t < s2['t0']:
            u = t - s1['t0']; paste_c(im, tag1, W / 2, 330, ease_back(u / 0.3))
            if t < s1['rv']:
                paste_c(im, c1, W / 2, CY, 0.93 + 0.07 * ease_back(u / 0.32))
                if t >= s1['cd']:
                    v = t - s1['cd']; frac = v - int(v)
                    paste_c(im, ring(1 - v / T1, max(1, int(math.ceil(T1 - v))), st.th[6], '#FFFFFF'), W / 2, 1330, 1 + 0.16 * max(0, 1 - frac / 0.22)); cat = '😼'; over = '🤔'
            else:
                paste_c(im, r1, W / 2, CY, 0.5 + 0.5 * ease_back((t - s1['rv']) / 0.32)); confetti(im, t - s1['rv'], C + 3); cat = '😸'; over = '👏'
        else:
            u = t - s2['t0']; paste_c(im, tag2, W / 2, 330, ease_back(u / 0.3)); paste_c(im, c2, W / 2, CY, 0.93 + 0.07 * ease_back(u / 0.32))
            if t < s2['rv'] and t >= s2['cd']:
                v = t - s2['cd']; frac = v - int(v)
                paste_c(im, ring(1 - v / T2, max(1, int(math.ceil(T2 - v))), st.th[6], '#FFFFFF'), W / 2, 1330, 1 + 0.16 * max(0, 1 - frac / 0.22))
                paste_c(im, cdl, W / 2, 1150); cat = '😼'; over = '🤔'
            if t >= s2['rv']:
                w2 = t - s2['rv']; paste_c(im, end_p, W / 2, 1090, ease_back(w2 / 0.3)); paste_c(im, end_e, W / 2, 1175, ease_back((w2 - 0.15) / 0.3)); cat = '😹'
        st.char(im, 'cat', cat, t, boost=1.5 if t >= s2['rv'] else 1.0); st.char(im, 'bot', '🤖', t, over=over)
        return im

    encode(draw, total, audio, out, shots=(0.7, s1['cd'] + 2.0, s1['rv'] + 0.8, s2['cd'] + 3.0, s2['rv'] + 0.8))
    cap = (f"👑 Vua Tiếng Việt: {q_main.replace(chr(95) * 3, chr(95) * 5)[:46]} · xếp chữ chủ đề {q2['topic']}\n\n1️⃣ {q1['q'].replace('___', '_____')}" + (f"\n{shown_opts}" if shown_opts else '') +
           f"\n\n2️⃣ Sắp xếp lại các chữ cái thành từ có nghĩa:\n🔤 {lt}\n({hint})\n\n💬 Gõ đáp án câu 2 vào bình luận nhé!\n\n"
           "#SongVuiMoiNgay #VuaTiengViet #TiengViet #ChinhTa #DoVui")
    return cap, f'vtv-{q1["id"]}-{q2["id"]}'


# ------------------------------------------------------------------ Loạt 3: Đuổi hình bắt chữ bằng emoji
def make_emoji(th, out, D):
    if D.get('emoji'):
        q = dict(id=D.get('id', 'sheet'), emoji=str(D['emoji']), kind=str(D.get('kind', 'VH')), vi=str(D.get('vi', '')).strip(), en=str(D.get('en', '')).strip(),
                 mean=str(D.get('mean', '')).strip(), g_en=str(D.get('g_en', '')).strip(), g_vi=str(D.get('g_vi', '')).strip())
    else:
        data = load_v2()['emoji']; eid = os.environ.get('EID')
        q = next((x for x in data if x['id'] == eid), None) or M.pick(data, C, 41)
    kc = q['kind'].strip(); kc = kc if kc in KINDS else KIND_BY_NAME.get(kc.lower(), 'VH')
    kv, ke, ask_line = KINDS[kc]
    ems = [e for e in q['emoji'].split() if M.emoji_img(e, 64) is not None][:5]
    words = q['vi'].split()
    g_en, g_vi = (q['g_en'], q.get('g_vi', '')) if q.get('g_en') else GUESS_DEFAULT
    tr = Track()
    ask = say(hook('emoji') + ' ' + ask_line, CAT_VOICES, 'ask', '+8%', '+22Hz')
    gs = say(g_en, BOT_VOICES, 'guess', '+0%', '-6Hz', robot=True)
    a1 = say(q['vi'] + '!', CAT_VOICES, 'a1', '+0%', '+22Hz')
    a2 = say('. '.join(x for x in (q['en'].rstrip('.'), q['mean'].rstrip('.')) if x) + '.', BOT_VOICES, 'a2', '+6%', '-6Hz', robot=True)
    for i in range(len(ems)): tr.put(sfx_pop(), 0.05 + i * 0.3)
    e = tr.put(ask, 0.2, 'cat'); t_cd = e + 0.1; tr.put(M.synth_ticks(THINK), t_cd)
    t_gs = t_cd + 0.5; tr.put(gs, t_gs, 'bot'); t_hint = t_cd + THINK * 0.62; tr.put(sfx_pop(), t_hint)
    t_rv = t_cd + THINK; tr.put(sfx_ting(), t_rv); tr.put(sfx_win(), t_rv + 0.05)
    e = tr.put(a1, t_rv + 0.25, 'cat'); e = tr.put(a2, e + 0.15, 'bot')
    t_end = e; tr.put(get_laugh(C, 1.8) * 0.8, t_end, 'cat'); total = t_end + 1.9
    tr.put(music.calm_bgm(total, tr.speak, seed=1), 0.0)  # nhạc nền nhẹ, đổi theo từng video
    audio, env = tr.mix(total)
    st = Stage(th, f'ĐUỔI HÌNH BẮT CHỮ · TẬP {C + 1}', '🧩', total, env, tr.speak)
    chip = pill(f"{kv} · {len(words)} tiếng  ·  {ke}", 30, '#FFFFFF', th[5])
    PH = 290
    panel = Image.new('RGBA', (940, PH), (0, 0, 0, 0)); ImageDraw.Draw(panel).rounded_rectangle((0, 0, 939, PH - 1), 54, fill=(255, 255, 255, 225))
    n = max(1, len(ems)); gap = 940 / n; ES = int(min(200, gap * 0.86))
    # ô chữ: tự xuống dòng (tối đa 2 dòng), tự thu nhỏ
    for fs in (58, 50, 44, 38):
        fw = M.font(th[0], fs, th[1]); bh = int(fs * 1.85); padx = int(fs * 0.48); sp = 16
        bw = [max(int(fs * 1.7), int(fw.getlength(w)) + 2 * padx) for w in words]
        lines, cur, cw = [], [], 0
        for i, w_ in enumerate(bw):
            if cur and cw + sp + w_ > 920: lines.append(cur); cur, cw = [], 0
            cw += (sp if cur else 0) + w_; cur.append(i)
        lines.append(cur)
        if len(lines) <= 2: break
    BH = len(lines) * bh + (len(lines) - 1) * 14 + 26
    hint_n = 0 if len(words) <= 1 else max(1, len(words) // 4)  # đáp án 1 tiếng thì không gợi ý (tránh lộ đáp án)

    def boxes(reveal):  # reveal: số tiếng đã mở
        im = Image.new('RGBA', (960, BH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 8
        for ln in lines:
            lw = sum(bw[i] for i in ln) + sp * (len(ln) - 1); x = (960 - lw) / 2
            for i in ln:
                on = i < reveal
                d.rounded_rectangle((x, y + 7, x + bw[i], y + bh + 7), 26, fill=(0, 0, 0, 50))
                d.rounded_rectangle((x, y, x + bw[i], y + bh), 26, fill='#2BAE66' if on else '#FFFFFF', outline=th[6], width=5)
                if on:
                    a, ds = fw.getmetrics(); d.text((x + bw[i] / 2 - fw.getlength(words[i]) / 2, y + (bh - a - ds) / 2), words[i], font=fw, fill='#FFFFFF')
                else:
                    d.rounded_rectangle((x + 24, y + bh - 30, x + bw[i] - 24, y + bh - 23), 4, fill=th[6])
                x += bw[i] + sp
            y += bh + 14
        return im
    B0, B1, BA = boxes(0), boxes(hint_n), boxes(len(words))
    BY = 712 + BH / 2; top = 712 + BH + 4
    g_card = card(g_en, g_vi, BOT_FONT, None, BOT_FILL, BOT_FG, BOT_SUB, w=600, maxh=250, tail='right', max_size=48, sub_ratio=0.74)
    m_card = card(q['en'], q['mean'], M.TAGFONT, None, '#FFFFFF', '#0B6B3A', '#1971C2', maxh=max(170, 1196 - top), max_size=46, sub_ratio=0.8)
    MY = top + (m_card.height - 192) / 2; GY2 = min(1090, top + 16 + (g_card.height - 192) / 2)
    end_p = pill(CTA_PILLS[C % len(CTA_PILLS)], 29, th[6], '#FFFFFF', '🔔')

    def draw(t):
        im = st.base(t)
        paste_c(im, chip, W / 2, 335)
        im.alpha_composite(panel, (70, 400))
        for i, ch in enumerate(ems):
            p = (t + 1.5 - i * 0.3) / 0.25  # hiện sẵn ngay khung đầu
            if p > 0: M.paste_emoji(im, ch, 70 + gap * i + gap / 2, 400 + PH / 2 + 8 * math.sin(t * 3 + i), max(4, int(ES * ease_back(p))))
        bx = BA if t >= t_rv else B1 if t >= t_hint else B0
        k = 1 + 0.10 * max(0, 1 - (t - t_rv) / 0.25) if t >= t_rv else 1 + 0.06 * max(0, 1 - (t - t_hint) / 0.2) if t >= t_hint else 1
        paste_c(im, bx, W / 2, BY, k)
        if t_cd <= t < t_rv:
            u = t - t_cd; frac = u - int(u)
            paste_c(im, ring(1 - u / THINK, max(1, int(math.ceil(THINK - u))), st.th[6], '#FFFFFF'), W / 2, 1330, 1 + 0.16 * max(0, 1 - frac / 0.22))
            if t_gs <= t < t_gs + len(gs) / SR + 0.9:
                paste_c(im, g_card, 640, GY2, 0.5 + 0.5 * ease_back((t - t_gs) / 0.25))
        if t >= t_rv:
            u = t - t_rv
            paste_c(im, m_card, W / 2, MY, 0.5 + 0.5 * ease_back((u - 0.2) / 0.3)); confetti(im, u, C + 9)
        if t >= t_end:
            paste_c(im, end_p, W / 2, 1330, ease_back((t - t_end) / 0.3))
        cat = '😺' if t < t_cd else '😼' if t < t_rv else '😸' if t < t_end else '😹'
        st.char(im, 'cat', cat, t, boost=1.5 if t >= t_end else 1); st.char(im, 'bot', '🤖', t, over='🤔' if t_cd <= t < t_rv else '👏' if t >= t_rv else None)
        return im

    encode(draw, total, audio, out, shots=(0.3, 1.5, t_gs + 1.0, t_hint + 0.5, t_rv + 0.6, t_rv + 2.5, t_end + 1.0))
    return (f"🧩 Đuổi hình bắt chữ: {' '.join(ems)}\n{ask_line} ({len(words)} tiếng)\nCan you guess it from the emojis? ({ke})\n\n"
            f"👇 Bạn đoán ra không?\n\n#SongVuiMoiNgay #DuoiHinhBatChu #EmojiQuiz #TiengViet #HocTiengAnh"), q['id']


# ------------------------------------------------------------------ Tìm mèo dưới ly (Cup Shuffle): 5 màn, đảo nhanh dần, Robot Tây đoán sai bị búa bong bóng
# Ly kiểu cốc tròn có quai nhỏ + dải sọc (khác bản gốc hình thang); bảng màu kẹo ngọt.
_CUPC = ['#FF6B6B', '#20C5B5', '#FFB020', '#8E6CF0', '#FF7EB6', '#5BC236', '#3B8BEB', '#FF8A3D', '#E85BD0', '#14B8A6']
_CUPS = {}
_ITEMS = [('chú mèo', '😺', 'MÈO'), ('chú cún', '🐶', 'CÚN'), ('chú thỏ', '🐰', 'THỎ'), ('chú gấu trúc', '🐼', 'GẤU TRÚC'), ('chú cáo', '🦊', 'CÁO'),
          ('chú gà con', '🐥', 'GÀ CON'), ('chú khỉ', '🐵', 'KHỈ'), ('chú ếch', '🐸', 'ẾCH'), ('chú cánh cụt', '🐧', 'CÁNH CỤT'),
          ('chú kỳ lân', '🦄', 'KỲ LÂN'), ('chú vịt', '🦆', 'VỊT'), ('chú chuột hamster', '🐹', 'HAMSTER'),
          ('viên kim cương', '💎', 'KIM CƯƠNG'), ('túi tiền', '💰', 'TÚI TIỀN'), ('tờ tiền', '💵', 'TỜ TIỀN'), ('hộp quà', '🎁', 'HỘP QUÀ'),
          ('chiếc vương miện', '👑', 'VƯƠNG MIỆN'), ('chiếc cúp vàng', '🏆', 'CÚP VÀNG'), ('chiếc nhẫn', '💍', 'NHẪN'), ('chìa khóa vàng', '🔑', 'CHÌA KHÓA'),
          ('ngôi sao', '⭐', 'NGÔI SAO'), ('quả táo', '🍎', 'QUẢ TÁO'), ('chiếc bánh vòng', '🍩', 'BÁNH VÒNG'), ('quả bóng bay', '🎈', 'BÓNG BAY'),
          ('viên ngọc', '🔮', 'VIÊN NGỌC'), ('miếng pizza', '🍕', 'PIZZA')]
_SAME = ['#20C5B5', '#FF7EB6', '#FFB020']
_NUMW = ['một', 'hai', 'ba', 'bốn', 'năm', 'sáu']


def _cup_img(w, col):
    if (w, col) in _CUPS: return _CUPS[(w, col)]
    h = int(w * 1.1); pad = int(w * 0.32); im = Image.new('RGBA', (w + 2 * pad, h + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rgb = M.hexrgb(col); dark = tuple(int(c * 0.72) for c in rgb); light = tuple(min(255, int(c * 1.22) + 22) for c in rgb)
    x0, y0 = pad, 12
    d.ellipse((x0 + w * 0.80, y0 + h * 0.22, x0 + w * 1.28, y0 + h * 0.66), outline=dark, width=max(8, int(w * 0.07)))  # quai cốc
    d.rounded_rectangle((x0 + w * 0.04, y0 + h * 0.18, x0 + w * 0.96, y0 + h), int(w * 0.30), fill=rgb)                    # thân tròn đáy
    d.rectangle((x0 + w * 0.04, y0 + h * 0.18, x0 + w * 0.96, y0 + h * 0.52), fill=rgb)
    d.polygon([(x0 + w * 0.04, y0 + h * 0.52), (x0 + w * 0.96, y0 + h * 0.52), (x0 + w * 0.90, y0 + h * 0.62), (x0 + w * 0.10, y0 + h * 0.62)], fill=rgb)
    d.rectangle((x0 + w * 0.02, y0 + h * 0.60, x0 + w * 0.98, y0 + h * 0.70), fill=(255, 255, 255, 235))                     # dải sọc trắng
    d.rectangle((x0 + w * 0.02, y0 + h * 0.70, x0 + w * 0.98, y0 + h * 0.76), fill=light)
    d.ellipse((x0 + w * 0.02, y0 + h * 0.10, x0 + w * 0.98, y0 + h * 0.27), fill=dark)                                       # miệng ly
    d.ellipse((x0 + w * 0.10, y0 + h * 0.135, x0 + w * 0.90, y0 + h * 0.24), fill=tuple(int(c * 0.5) for c in rgb))
    d.rounded_rectangle((x0 + w * 0.12, y0 + h * 0.32, x0 + w * 0.24, y0 + h * 0.56), int(w * 0.06), fill=light)             # vệt sáng
    im = im.transpose(Image.FLIP_TOP_BOTTOM)  # úp ly xuống
    _CUPS[(w, col)] = im
    return im


def _hammer(phi, alpha=1.0):
    """Búa bong bóng. phi = độ so với phương ngang (0 = đầu búa ngang trục, hướng sang trái)."""
    L = 360; a = math.radians(phi); hx, hy = -L * math.cos(a), -L * math.sin(a)
    S = 900; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S // 2
    d.line((c, c, c + hx, c + hy), fill='#A0612B', width=30)
    r = 95; cx, cy = c + hx, c + hy
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill='#74C0FC', outline='#1C7ED6', width=8)
    d.ellipse((cx - r * 0.55, cy - r * 0.6, cx - r * 0.15, cy - r * 0.2), fill=(255, 255, 255, 200))
    if alpha < 1: im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    return im


def make_cups(th, out, D):
    rg = random.Random(KC * 53 + 7)
    kinds_ = [x for x in range(len(_ITEMS))]; pick_ = rg.sample(kinds_, 5)
    if not any(k < 12 for k in pick_[:3]): pick_[0] = rg.randrange(12)  # luôn có ít nhất một bạn thú trong ba màn đầu
    if not any(k >= 12 for k in pick_): pick_[rg.randrange(1, 5)] = rg.randrange(12, len(_ITEMS))  # và ít nhất một báu vật
    names = [_ITEMS[k] for k in pick_]
    extra = KC % 3
    pal = rg.sample(_CUPC, 6); sm = rg.sample(_CUPC, 3)  # màu ly đổi theo từng video
    base = [dict(n=3, m=3, d0=0.70, think=3.0, same=False, gag=False), dict(n=4, m=5, d0=0.55, think=3.0, same=False, gag=False),
            dict(n=4, m=7, d0=0.45, think=3.5, same=True, gag=True), dict(n=5, m=8, d0=0.36, think=3.5, same=True, gag=False),
            dict(n=6, m=11, d0=0.27, think=4.0, same=True, gag=True)]
    CR, CP = '+6%', '+22Hz'
    tr = Track(); HOOK = 2.1  # 2 giây đầu: Robot đoán sai rồi bị gõ, để gây chú ý
    HG = dict(ws=1, g0=0.0, fly=0.3, back=0.35, open=0.35, hs=0.62, hit=1.27, ret=1.85, end=1.95)
    tr.put(sfx_whoosh(), 0.0); tr.put(say('This one!', BOT_VOICES, 'h0', '+8%', '-6Hz', robot=True), 0.12, 'bot')
    tr.put(sfx_riser(0.5), HG['hs'] + 0.05); tr.put(sfx_whoosh() * 0.8, HG['hit'] - 0.12); tr.put(sfx_bonk(), HG['hit']); tr.put(sfx_buzz(), HG['hit'] + 0.05)
    tr.put(say('Ouch!', BOT_VOICES, 'h1', '+0%', '-8Hz', robot=True), HG['hit'] + 0.1, 'bot')
    tr.put(sfx_pop(), HOOK)
    e = tr.put(say(hook('cups'), CAT_VOICES, 'in', CR, CP), HOOK + 0.25, 'cat'); t = e + 0.2
    R = []
    for r, B in enumerate(base):
        n, m, d0, think = B['n'], B['m'] + (extra if r else 0), B['d0'], B['think']; nm, em, up = names[r]
        while True:
            cat0 = rg.randrange(n); occ = list(range(n)); sw = []
            for k in range(m):
                i = occ.index(cat0) if rg.random() < 0.65 else rg.randrange(n)
                j = rg.choice([x for x in range(n) if x != i]); sw.append((i, j)); occ[i], occ[j] = occ[j], occ[i]
            fs = occ.index(cat0)
            if fs != cat0: break
        line = [f'Màn một. Tìm {nm} nào!', f'Màn hai. Tìm {nm}. Nhanh hơn nhé!', f'Màn ba. Các ly giờ giống hệt nhau. Tìm {nm} nào!',
                f'Màn bốn. Tìm {nm}. Nhanh hơn nữa!', f'Màn cuối. Tìm {nm}. Siêu nhanh!'][r]
        t0 = t; tr.put(sfx_whoosh(), t); e = tr.put(say(line, CAT_VOICES, f'r{r}', CR, CP), t + 0.1, 'cat'); t_lift = e + 0.2
        tr.put(sfx_pop(), t_lift); tr.put(sfx_pop(), t_lift + 1.3)
        tt = t_lift + 1.7; swl = []
        for k, (i, j) in enumerate(sw):
            d = d0 * (1 - 0.4 * k / max(1, m - 1)); swl.append((tt, d, i, j)); tr.put(sfx_whoosh() * 0.45, tt); tt += d + 0.04
        t_th = tt + 0.25; tr.put(M.synth_ticks(think), t_th); t_rv = t_th + think; G = None
        if B['gag']:
            ws = rg.choice([x for x in range(n) if x != fs]); g0 = t_rv + 0.1
            tr.put(say('Is it this one? Beep!', BOT_VOICES, f'g{r}', '+0%', '-6Hz', robot=True), g0 + 0.5, 'bot')
            G = dict(ws=ws, g0=g0, open=g0 + 0.6, hs=g0 + 1.6, hit=g0 + 2.25, ret=g0 + 3.3, end=g0 + 3.8)
            tr.put(sfx_riser(0.5), G['hs'] + 0.05); tr.put(sfx_whoosh() * 0.8, G['hit'] - 0.12); tr.put(sfx_bonk(), G['hit']); tr.put(sfx_buzz(), G['hit'] + 0.05)
            tr.put(say('Ouch! My circuits!', BOT_VOICES, f'o{r}', '+0%', '-6Hz', robot=True), G['hit'] + 0.15, 'bot')
            t_rv = G['end'] + 0.1
        tr.put(sfx_ting(), t_rv); tr.put(sfx_win(), t_rv + 0.05)
        e = tr.put(say(f'Ly số {_NUMW[fs]}! Là {nm}!', CAT_VOICES, f'a{r}', CR, CP), t_rv + 0.1, 'cat')
        if r == 4: e = tr.put(say('Beep boop, I lost track of everything!', BOT_VOICES, 'a5', '+0%', '-6Hz', robot=True), e + 0.1, 'bot')
        R.append(dict(n=n, cat0=cat0, fs=fs, sw=swl, t0=t0, t_lift=t_lift, t_th=t_th, t_rv=t_rv, think=think, t_end=e + 0.9, G=G, same=B['same'], nm=nm, em=em, up=up,
                      col=sm[(r - 2) % 3] if B['same'] else None)); t = e + 0.9
    lg = get_laugh(C, 2.4); t_end = t; tr.put(lg * 0.9, t_end, 'cat'); total = t_end + 2.7
    R[-1]['t_end'] = total + 1
    tr.put(music.calm_bgm(total, tr.speak, seed=3), 0.0)
    audio, env = tr.mix(total)
    L = IS_LONG
    st = Stage(th, f'TÌM MÈO DƯỚI LY · #{KC + 1}', '🥤', total, env, tr.speak, char_y=850 if L else 1330, char_size=230 if L else 270)
    SPC = 1500 if L else 940; BANY = 165 if L else 330; CX0, BX0 = (200, 1720) if L else (250, 830); SPM, CWM = (380, 270) if L else (300, 210)
    labels = [pill(str(k + 1), 44, '#FFFFFF', th[5]) for k in range(6)]
    tags = ['', ' · NHANH HƠN', ' · LY GIỐNG HỆT!', ' · NHANH NỮA!', ' · SIÊU NHANH!']
    banners = [pill(f'MÀN {i + 1}/5 · TÌM {q["up"]}{tags[i]}', 34, th[6], '#FFFFFF', q['em']) for i, q in enumerate(R)]
    revp = [pill(f'LY SỐ {q["fs"] + 1}!', 54, '#2BAE66', '#FFFFFF', q['em']) for q in R]
    cdl = pill('Bình luận số ly bạn chọn!', 32, '#FFFFFF', th[5]); bonk = pill('BỐP!', 92, '#F03E3E', '#FFFFFF').rotate(8, expand=True, resample=Image.BICUBIC); hookp = pill('ĐOÁN SAI LÀ BỊ GÕ!', 44, '#F03E3E', '#FFFFFF', '🔨')
    end_p = pill('Bạn tìm ra hết chưa?', 44, th[6], '#FFFFFF', '⏱️'); nxt = teaser(); end_e = pill(f'{nxt[0]} · {nxt[1]}', 32, '#FFFFFF', th[5], '⏰')
    YT = 700 if L else 850
    QH = dict(n=4, cat0=3, fs=3, sw=[(-5.0, 0.1, 0, 0)], t0=0.0, t_lift=1e9, t_th=1e9, t_rv=1e9, think=3.0, t_end=1e9, G=HG, same=False, nm='', em='😺', up='', col=None)

    def sx(n, s): sp = min(SPM, SPC / n); return W / 2 + (s - (n - 1) / 2) * sp

    def draw(t):
        im = st.base(t)
        r = 0
        for k, q in enumerate(R):
            if t >= q['t0']: r = k
        q = QH if t < HOOK else R[r]; n = q['n']; sp = min(SPM, SPC / n); cw = int(min(CWM, sp * 0.74)); chh = int(cw * 1.1); G = q['G']
        occ = list(range(n)); cur = None
        for (s0, d, i, j) in q['sw']:
            if t >= s0 + d: occ[i], occ[j] = occ[j], occ[i]
            else:
                if t >= s0: cur = (s0, d, i, j)
                break
        pos = {c: [sx(n, s), 0.0] for s, c in enumerate(occ)}
        if cur:
            s0, d, i, j = cur; p = ease((t - s0) / d); a, b = occ[i], occ[j]; arc = min(90, abs(i - j) * 42 + 30) * math.sin(math.pi * p)
            pos[a] = [sx(n, i) + (sx(n, j) - sx(n, i)) * p, arc]; pos[b] = [sx(n, j) + (sx(n, i) - sx(n, j)) * p, -arc * 0.6]
        lift = 0.0; tl = q['t_lift']
        if tl <= t < tl + 0.35: lift = ease((t - tl) / 0.35)
        elif tl + 0.35 <= t < tl + 1.15: lift = 1.0
        elif tl + 1.15 <= t < tl + 1.5: lift = 1 - ease((t - tl - 1.15) / 0.35)
        elif t >= q['t_rv']: lift = ease_back((t - q['t_rv']) / 0.4)
        wl = 0.0; wc = None
        if G:
            wc = occ[G['ws']] if t >= q['sw'][-1][0] else None
            if G['open'] <= t < G['ret']: wl = 0.8 * ease((t - G['open']) / 0.3)
            elif G['ret'] <= t < G['ret'] + 0.35: wl = 0.8 * (1 - ease((t - G['ret']) / 0.35))
        for c in sorted(pos, key=lambda c: pos[c][1]):
            x, arc = pos[c]; lf = min(1.0, lift) if c == q['cat0'] else 0.0
            if c == q['cat0'] and lf > 0.02: M.paste_emoji(im, q['em'], x, YT - cw * 0.42, int(cw * 0.85))
            if c == wc and wl > 0.02: M.paste_emoji(im, '💨', x, YT - cw * 0.35, int(cw * 0.6))
            col = q['col'] or pal[c]
            paste_c(im, _cup_img(cw, col), x, YT - chh / 2 - (lf if c != wc else wl) * chh * 1.1 - arc)
            ImageDraw.Draw(im).ellipse((x - cw * 0.5, YT + 2, x + cw * 0.5, YT + 18), fill=(0, 0, 0, 50))
        if q['t_th'] <= t:
            for s in range(n): paste_c(im, labels[s], sx(n, s), YT + 80, 1.0)
        if t >= q['t_rv'] and t < q['t_end']: paste_c(im, revp[r], W / 2, BANY, ease_back((t - q['t_rv']) / 0.3)); confetti(im, t - q['t_rv'], C + r)
        elif t < HOOK: paste_c(im, hookp, W / 2, BANY, 0.9 + 0.1 * ease_back(t / 0.25) + 0.04 * math.sin(t * 14))
        else: paste_c(im, banners[r], W / 2, BANY, 0.8 + 0.2 * ease_back((t - q['t0']) / 0.3))
        hamr = None; shake = None; flash = 0.0; side = 1; botx = boty = None; over = '🤔' if q['t_th'] <= t < q['t_rv'] else '👏' if t >= q['t_rv'] else None; bsize = None
        if G and G['g0'] <= t < G['ret'] + G.get('back', 0.5):
            xt = sx(n, G['ws']); yt = YT - chh - 130; hx0, hy0 = BX0, (850 if L else 1330)
            fl = G.get('fly', 0.55); bk = G.get('back', 0.5)
            if t < G['g0'] + fl: p = ease((t - G['g0']) / fl); botx = hx0 + (xt - hx0) * p; boty = hy0 + (yt - hy0) * p - 160 * math.sin(math.pi * p)
            elif t < G['ret']: botx, boty = xt, yt + 8 * math.sin(t * 9)
            else: p = ease((t - G['ret']) / bk); botx = xt + (hx0 - xt) * p; boty = yt + (hy0 - yt) * p - 120 * math.sin(math.pi * p)
            bsize = 230
            over = '❓' if G['open'] <= t < G['hit'] else '💫' if G['hit'] <= t < G['ret'] else None
            if G['hs'] - 0.25 <= t < G['ret']:
                hs, hit = G['hs'], G['hit']
                if t < hs: phi = 60 + 40 * ease((t - (hs - 0.25)) / 0.25)
                elif t < hs + 0.35: phi = 100 + 20 * ease((t - hs) / 0.35)
                elif t < hit - 0.1: phi = 120 + 2.5 * math.sin(t * 70)  # giơ cao, run run chờ giáng xuống
                elif t < hit: phi = 120 * (1 - ((t - (hit - 0.1)) / 0.1) ** 2)
                else: phi = 0
                hm = _hammer(phi); side = 1 if xt < W / 2 else -1
                if side < 0: hm = hm.transpose(Image.FLIP_LEFT_RIGHT)
                pvx, pvy = xt + side * 360, boty - 20
                if t >= G['hit']: botx += 16 * math.sin((t - G['hit']) * 55) * max(0, 1 - (t - G['hit']) / 0.7)
                hamr = (hm, pvx, pvy)
            if G['hit'] <= t < G['ret']:
                u = t - G['hit']; shake = (22 * math.exp(-u * 7) * math.sin(u * 95), 16 * math.exp(-u * 7) * math.cos(u * 80)) if u < 0.6 else None
                if u < 0.5: M.paste_emoji(im, '💥', xt + side * 40, boty - 20, int(150 + 260 * ease_back(u / 0.18)), rot=12 * math.sin(u * 30))
                for k_ in range(5):
                    if u < 0.55:
                        ang = k_ * 1.257 + 0.4; rr = 90 + 520 * ease(u / 0.55)
                        M.paste_emoji(im, '⭐' if k_ % 2 else '✨', xt + math.cos(ang) * rr, boty - 20 + math.sin(ang) * rr * 0.8, 70, rot=k_ * 40 + u * 400)
                paste_c(im, bonk, W / 2, YT + (190 if L else 250), (0.9 + 0.45 * ease_back(u / 0.2)) * (1 + 0.05 * math.sin(u * 40)))
                flash = max(0.0, 1 - u / 0.12) * 0.7
        if q['t_th'] <= t < (G['g0'] if G else q['t_rv']):
            u = t - q['t_th']; frac = u - int(u)
            paste_c(im, ring(1 - u / q['think'], max(1, int(math.ceil(q['think'] - u))), st.th[6], '#FFFFFF'), W / 2, 985 if L else 1330, (0.75 if L else 1) * (1 + 0.16 * max(0, 1 - frac / 0.22)))
            paste_c(im, cdl, W / 2, 855 if L else 1150)
        if t >= t_end:
            u = t - t_end; paste_c(im, end_p, W / 2, 880 if L else 1050, ease_back(u / 0.3)); paste_c(im, end_e, W / 2, 970 if L else 1135, ease_back((u - 0.15) / 0.3))
        cat = ('😱' if t < HG['hit'] else '😹') if t < HOOK else '😺' if t < q['t_th'] else '😼' if t < q['t_rv'] else '😹' if t >= t_end else '😸'
        st.char(im, 'cat', cat, t, boost=1.5 if t >= t_end else 1.0, x=CX0)
        if botx is None: st.char(im, 'bot', '🤖', t, over=over, x=BX0)
        else: st.char(im, 'bot', '🤖', t, over=over, x=botx, y=boty, size=bsize)
        if hamr: _paste_clip(im, hamr[0], hamr[1], hamr[2])
        if flash > 0.02: im = Image.blend(im, Image.new('RGBA', im.size, (255, 255, 255, 255)), flash)
        if shake: im = im.transform(im.size, Image.AFFINE, (1, 0, shake[0], 0, 1, shake[1]), resample=Image.BILINEAR)
        return im

    g1, g3 = R[2]['G'], R[4]['G']
    encode(draw, total, audio, out, shots=(HG['hs'] + 0.3, HG['hit'] + 0.04, HG['hit'] + 0.3, R[0]['t_lift'] + 0.7, R[1]['sw'][1][0] + 0.15, g1['open'] + 0.5, g1['hit'] + 0.3, R[2]['sw'][2][0] + 0.1, g3['hit'] + 0.3, R[4]['sw'][3][0] + 0.1, R[4]['t_rv'] + 0.6))
    cap = ("🥤 Tìm mèo dưới ly! Nhìn thật kỹ, theo dõi xem ly nào đang giấu báu vật, rồi bình luận số ly nhé.\n"
           "🥤 Cup Shuffle! Watch the cups and tell us which one hides the treasure.\n\n"
           "⏱️ 5 màn, nhanh dần và khó dần! Mỗi màn bình luận số ly bạn chọn nhé.\n\n"
           "#SongVuiMoiNgay #TimMeoDuoiLy #CupShuffle #ThuThachMat #BrainTeaser")
    return cap, f'cups-{KC % 9}-' + ''.join(str(q['fs']) for q in R)



# Lời kêu gọi theo dõi/đăng ký, xoay vòng theo từng video. Mỗi câu đánh một tâm lý: báo đáp (vui thì tiếp sức cho mèo),
# việc nhỏ ai cũng làm được, sợ lỡ mất (FOMO), khen người xem rồi mời thử sức khó hơn, thói quen mỗi ngày, cùng chia sẻ với bạn bè.
CTAS = [
    dict(vi='Thấy vui thì bấm theo dõi nha, mèo có thêm động lực nghĩ ra trò mới cho bạn, meo meo!',
         en='Had fun? Tap follow, and our cat will invent even better games for you!',
         title='Vui thì theo dõi Mèo nha!', sub='Had fun? Follow our cat!',
         cap='😻 Bạn thấy vui thì theo dõi Trang nha, Mèo có thêm động lực nghĩ ra những trò mới hay hơn cho bạn, meo meo!'),
    dict(vi='Chỉ một cú bấm theo dõi nhỏ xíu thôi, mà mèo vui cả ngày luôn đó, meo!',
         en='One tiny tap on follow, and this cat purrs all day!',
         title='Một cú bấm, Mèo vui cả ngày!', sub='One tap, one happy cat!',
         cap='🐾 Chỉ một cú bấm Theo dõi thôi mà Mèo vui cả ngày luôn đó. Cảm ơn bạn nhiều nhé!'),
    dict(vi='Mai mèo lại có thử thách mới. Theo dõi để gặp mèo sớm nhất, kẻo mèo giấu đáp án đó nha!',
         en='New challenge tomorrow! Follow, or the cat will hide the answer!',
         title='Mai có thử thách mới nè!', sub='Follow, or the cat hides the answer!',
         cap='🔔 Mai Mèo lại có thử thách mới! Theo dõi Trang để gặp Mèo sớm nhất, kẻo Mèo giấu đáp án đó nha 😼'),
    dict(vi='Dù đúng hay sai, não bạn cũng vừa tập thể dục xong rồi đó! Theo dõi để tập thêm mỗi ngày nhé!',
         en='Right or wrong, your brain just got stronger! Follow for a daily workout!',
         title='Não bạn vừa tập thể dục xong!', sub='Your brain just got stronger!',
         cap='🧠 Dù đúng hay sai thì não bạn cũng vừa tập thể dục xong rồi! Theo dõi Trang để tập thêm mỗi ngày nhé!'),
    dict(vi='Mỗi ngày chơi một chút cho vui, não khỏe, tinh thần thoải mái. Theo dõi mèo để giữ thói quen đẹp này nhé!',
         en='A little play every day keeps the brain happy. Follow to keep the habit!',
         title='Mỗi ngày chơi một chút cho vui', sub='A little play every day',
         cap='🌟 Mỗi ngày chơi một chút cho vui, não khỏe, tinh thần thoải mái. Theo dõi Trang để giữ thói quen đẹp này cùng Mèo nhé!'),
    dict(vi='Chơi một mình thì vui, rủ bạn bè chơi cùng còn vui hơn! Theo dõi mèo và gửi thử thách này cho bạn nhé, meo!',
         en='Fun alone, funnier with friends! Follow and send this challenge to a buddy!',
         title='Rủ bạn bè chơi cùng nhé!', sub='Send it to a buddy!',
         cap='💞 Chơi một mình thì vui, rủ bạn bè chơi cùng còn vui hơn! Theo dõi Trang và gửi thử thách này cho bạn nhé!'),
]
CTA_PILLS = ['Theo dõi Mèo nhé!', 'Mai có thử thách mới!', 'Vui thì theo dõi nha!']


# ------------------------------------------------------------------ Hội thi "AI ... NHẤT": hai thí sinh hoành tráng, thí sinh cuối là cú twist đời thường
_THI = []


def _thi_data():
    if not _THI: _THI.extend(json.load(open(os.path.join(M.ROOT, 'data', 'thi.json'), encoding='utf8')))
    return _THI


def sfx_scratch():
    t = _t(0.6); f = 950 * np.exp(-t * 5.5) + 70; ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sign(np.sin(ph)) * 0.45 + np.random.default_rng(9).standard_normal(len(t)) * 0.35) * np.exp(-t * 3.5) * 0.5


def sfx_siren(d=1.6):
    t = _t(d); ph = 2 * np.pi * np.cumsum(720 + 260 * np.sin(2 * np.pi * 2.0 * t)) / SR
    return np.sin(ph) * np.minimum(1, t * 30) * np.minimum(1, (d - t) * 6) * 0.3


def sfx_ring(d=1.5):
    t = _t(d); env = ((t % 0.75) < 0.4).astype(float) * np.minimum(1, (d - t) * 8)
    return (np.sin(2 * np.pi * 1400 * t) + np.sin(2 * np.pi * 1750 * t)) * np.sign(np.sin(2 * np.pi * 20 * t) + 0.3) * env * 0.16


def sfx_clap(d=1.8, seed=1):
    rng = np.random.default_rng(seed); out = np.zeros(int(SR * d))
    for _ in range(70):
        s = int(rng.uniform(0, d - 0.1) * SR); n = int(SR * 0.05); tt = np.arange(n) / SR
        out[s:s + n] += rng.standard_normal(n) * np.exp(-tt * 110) * rng.uniform(0.15, 0.5)
    return out * np.minimum(1, (d - np.arange(len(out)) / SR) * 2.5) * 0.7


_THI_MODES = {
    'stage': dict(card=(255, 255, 255, 235), ink='#1B1B2F', crowd='😀😮😄🤩😎🥳😃', judges=[('🧐','🎩'),('😎','🎧'),('🤨','🎀'),('🤓','👑'),('🥸',''),('🤠',''),('👩','🎀'),('👨','🎩'),('👵','👓'),('👴','🧢'),('🧔','')], frame=None, label='SÂN KHẤU'),
    'class': dict(card=(31, 93, 58, 255), ink='#FFFFFF', crowd='👦👧🧒👦👧🧒👶', judges=[('👩','🎓'),('👨','👓'),('🧔','🎓'),('👵','👓'),('👴','🎩'),('🤓','🎓'),('🧐','🎓'),('👩','🎀')], frame='#8B5A2B', label='LỚP HỌC'),
    'family': dict(card=(255, 244, 224, 255), ink='#5B3A1A', crowd='👶🐶🐱👦👧🐰🐥', judges=[('👴','🧢'),('👵','👓'),('👩','🎀'),('👨','🎩'),('👧','🎀'),('👦','🧢'),('🧔',''),('👱','')], frame=None, label='GIA ĐÌNH'),
    'live': dict(card=(11, 29, 77, 255), ink='#FFFFFF', crowd='🥳😮🤩😄😎😃🙌', judges=[('😎','🎧'),('🤩','🎧'),('🧐','🎩'),('🤓','👓'),('😏','🧢'),('🥸',''),('🤠','')], frame='#FFD43B', label='TRỰC TIẾP'),
}


def _thi_prop(mode):
    """Lớp trang trí tĩnh theo kiểu hiển thị: rèm sân khấu, bàn giám khảo, ghế, khán đài..."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((90, 1185, W - 90, 1345), 36, fill='#7A4B21'); d.rounded_rectangle((90, 1185, W - 90, 1215), 16, fill='#A8692F')
    if mode == 'stage':
        for x0, x1 in ((0, 96), (W - 96, W)):
            d.rectangle((x0, 300, x1, 1100), fill='#B0182B')
            for xx in range(x0 + 10, x1, 22): d.rectangle((xx, 300, xx + 8, 1100), fill='#C92A3D')
            d.rectangle((x1 - 8 if x0 == 0 else x0, 300, x1 if x0 == 0 else x0 + 8, 1100), fill='#F2C94C')
        for xx in range(0, W + 90, 90): d.ellipse((xx - 52, 262, xx + 52, 352), fill='#B0182B', outline='#F2C94C', width=4)
        d.polygon([(250, 300), (100, 1060), (420, 1060)], fill=(255, 255, 255, 30)); d.polygon([(W - 250, 300), (W - 100, 1060), (W - 420, 1060)], fill=(255, 255, 255, 30))
    elif mode == 'class':
        d.rounded_rectangle((50, 1490, W - 50, 1545), 20, fill='#9C6B3A'); d.rectangle((120, 1545, 150, 1600), fill='#6B4423'); d.rectangle((W - 150, 1545, W - 120, 1600), fill='#6B4423')
    elif mode == 'family':
        d.rounded_rectangle((40, 1465, W - 40, 1580), 50, fill='#8E3B46'); d.rounded_rectangle((20, 1430, 130, 1590), 40, fill='#7A2F3A'); d.rounded_rectangle((W - 130, 1430, W - 20, 1590), 40, fill='#7A2F3A')
    else:
        for k in range(3): d.rectangle((0, 1385 + k * 55, W, 1385 + k * 55 + 50), fill=(70 + k * 25, 80 + k * 25, 100 + k * 25, 255))
    return im


def _thi_card(mode, text_lines=None):
    cfg = _THI_MODES[mode]; im = Image.new('RGBA', (940, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if cfg['frame']: d.rounded_rectangle((0, 0, 939, 599), 46, fill=cfg['frame']); d.rounded_rectangle((16, 16, 923, 583), 34, fill=cfg['card'])
    else: d.rounded_rectangle((0, 0, 939, 599), 46, fill=cfg['card'])
    return im


def _wrap_img(text, size, fg, maxw=860, lines=3, weight=None):
    f = M.font(M.TAGFONT, size, weight); words = text.split(); rows, cur = [], ''
    for w_ in words:
        if cur and f.getlength(cur + ' ' + w_) > maxw: rows.append(cur); cur = w_
        else: cur = (cur + ' ' + w_).strip()
    rows.append(cur)
    if len(rows) > lines: return _wrap_img(text, size - 6, fg, maxw, lines, weight)
    a, ds = f.getmetrics(); lh = int((a + ds) * 1.08); im = Image.new('RGBA', (maxw + 40, lh * len(rows) + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, r_ in enumerate(rows): d.text(((im.width - f.getlength(r_)) / 2, 8 + k * lh), r_, font=f, fill=fg)
    return im


def _karaoke(text, size, maxw=860, lines=4, weight=None, dark=False):
    """Phụ đề từng từ (karaoke): trả về (danh sách ảnh, mốc thời gian tương đối 0..1 của từng từ). Từ đang đọc màu vàng, từ chưa đọc mờ hơn."""
    f = M.font(M.TAGFONT, size, weight); words = text.split(); rows, cur = [], []
    for w_ in words:
        t_ = ' '.join(cur + [w_])
        if cur and f.getlength(t_) > maxw: rows.append(cur); cur = [w_]
        else: cur.append(w_)
    rows.append(cur)
    if len(rows) > lines: return _karaoke(text, size - 6, maxw, lines, weight, dark)
    a, ds = f.getmetrics(); lh = int((a + ds) * 1.1); W_, H_ = maxw + 40, lh * len(rows) + 24; sp = f.getlength(' ')
    pos = []
    for ri, r_ in enumerate(rows):
        tw = sum(f.getlength(w_) for w_ in r_) + sp * (len(r_) - 1); x = (W_ - tw) / 2
        for w_ in r_: pos.append((w_, x, 8 + ri * lh)); x += f.getlength(w_) + sp
    imgs = []
    for cur_i in range(len(pos)):
        im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for i, (w_, x, y) in enumerate(pos):
            col = (255, 224, 102, 255) if i == cur_i else (255, 255, 255, 255) if i < cur_i else (255, 255, 255, 165)
            if dark: d.text((x, y), w_, font=f, fill=(224, 49, 49, 255) if i == cur_i else (27, 27, 47, 255 if i < cur_i else 90))  # trên thẻ trắng
            else: d.text((x, y), w_, font=f, fill=col, stroke_width=4, stroke_fill=(20, 20, 40, 255))
        imgs.append(im)
    wt = [len(w_) + 1 for w_, _, _ in pos]; tot = float(sum(wt)); acc = 0; marks = []
    for x in wt: marks.append(acc / tot); acc += x
    return imgs, marks


_JCOL = ['#E03131', '#1C7ED6', '#2F9E44', '#F59F00', '#AE3EC9', '#0CA678', '#F06595']
_JBG = ['#FFE3E3', '#D0EBFF', '#D3F9D8', '#FFF3BF', '#F3D9FA', '#C3FAE8', '#FFDEEB']


def _paddle(n, col='#E03131'):
    im = Image.new('RGBA', (150, 180), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, 144, 174), 22, fill='#FFFFFF', outline=col, width=7)
    f = M.font(M.TAGFONT, 96 if n < 10 else 80); t = str(n); a, ds = f.getmetrics(); d.text((75 - f.getlength(t) / 2, 90 - (a + ds) / 2), t, font=f, fill=col)
    return im


def make_thi(th, out, D):
    data = _thi_data()
    rid = os.environ.get('RID') or D.get('rid')
    if rid and str(rid).strip():
        r_ = str(rid).strip(); ep = next((e for e in data if e['id'] == r_), None) or data[int(r_) % len(data) if r_.isdigit() else 0]
    else:
        ep = data[fresh_idx('thi', [(e['id'] + ' ' + e['title'],) for e in data], KC, ['thi-%s' % e['id'] for e in data], D)]
    mode = (os.environ.get('MODE') or D.get('mode') or ep['mode']).strip().lower(); mode = mode if mode in _THI_MODES else ep['mode']
    cfg = _THI_MODES[mode]; cs = ep['c']; n = len(cs); rng = random.Random(KC * 7 + 3)
    # ---- âm thanh và mốc thời gian
    tr = Track(); tr.put(sfx_whoosh(), 0.0)
    _hk = ep['title'].capitalize() + '?'  # vào thẳng câu hỏi, không giới thiệu (số liệu: mất nửa người xem trong 5 giây đầu)
    e = tr.put(say(_hk, CAT_VOICES, 'hk', '+8%', '+22Hz'), 0.1, 'cat'); t_h = e
    tr.put(sfx_bonk(), t_h)
    segs = []; t = t_h + 0.2
    for i, cn in enumerate(cs):
        tw = i == n - 1; s = dict(i=i, tw=tw, t0=t, cn=cn)
        if tw: tr.put(sfx_scratch(), t - 0.05)
        tr.put(sfx_whoosh(), t)
        _ln = cn['line'] if tw else cn['label'].capitalize() + ': ' + cn['show']  # hai thí sinh đầu nói một câu ngắn, dành thời gian cho cú bất ngờ cuối
        e = tr.put(say(_ln, CAT_VOICES, f'c{i}', '+8%', '+22Hz'), t + 0.2, 'cat'); s['t_line'] = e; s['t_say'] = t + 0.2
        if cn.get('popup'): s['t_pop'] = t + 0.3 + 0.55 * (e - t - 0.3); tr.put(sfx_ring(1.4), s['t_pop'])
        ts = e + 0.12; s['t_sc'] = ts; s['scores'] = [10, 10, 10] if tw else [rng.choice([8, 9, 9, 10]) for _ in range(3)]
        for k in range(3): tr.put(sfx_ting(), ts + k * 0.2)
        if not tw:
            tr.put(sfx_clap(1.0, i + KC) * 0.8, ts)
            t = ts + 1.05; s['cheer'] = (ts, t)
        else: t = ts + 0.9
        s['t_end'] = t; segs.append(s)
    t_run = t; tr.put(sfx_siren(1.7), t_run)
    e = tr.put(say(ep['final'], CAT_VOICES, 'fin', '+8%', '+22Hz'), t_run + 0.2, 'cat')
    eb = tr.put(say(ep['bot_end'], BOT_VOICES, 'bfin', '+0%', '-6Hz', robot=True), e + 0.15, 'bot')
    t_win = max(eb, t_run + 2.2); tr.put(sfx_win(), t_win - 0.8)
    ask = ep.get('ask', ''); t_ask = t_win + 0.3; total = t_win + (2.2 if ask else 1.0)  # câu hỏi cuối chỉ hiện chữ, không đọc
    bg = music.calm_bgm(total, tr.speak, seed=KC + 5).copy(); i0, i1 = int((segs[-1]['t0'] - 0.05) * SR), int(t_run * SR); bg[i0:i1] = 0  # nhạc tắt cái rụp ở cú twist
    tr.put(bg * 0.7, 0.0)
    audio, env = tr.mix(total)
    # ---- hình
    st = Stage(th, ep['title'], '🏆', total, env, tr.speak, char_y=1690, char_size=230)
    prop = _thi_prop(mode); card0 = _thi_card(mode); ink = cfg['ink']
    title_img = _wrap_img('HỘI THI ' + ep['title'], 92, ink, 820, 4, 900)
    banners = [pill(f"THÍ SINH {s['i'] + 1}: {s['cn']['label']}", 46, '#E8590C' if s['tw'] else th[6], '#FFFFFF') for s in segs]
    texts = [_wrap_img(s['cn']['show'], 60, ink, 840, 3, 800) for s in segs]
    kar, kmk = _karaoke(cs[-1]['line'], 48, 860, 4, 800, True)  # thí sinh cuối: chữ chạy theo lời, không lộ câu chốt
    win_pill = pill(ep['winner'], 58, '#E8590C', '#FFFFFF', '🥇')
    pops = [(pill(s['cn']['popup'], 62, '#262626', '#FFFFFF', s['cn'].get('popup_emoji', '📞')), pill('ĐANG GỌI...', 34, '#2F9E44', '#FFFFFF')) if s['cn'].get('popup') else None for s in segs]
    ask_img = _wrap_img(ep.get('ask', ' '), 56, '#FFFFFF', 860, 3, 900); ask_bg = Image.new('RGBA', (ask_img.width + 30, ask_img.height + 20), (0, 0, 0, 0)); ImageDraw.Draw(ask_bg).rounded_rectangle((0, 0, ask_bg.width - 1, ask_bg.height - 1), 40, fill='#E8590C'); ask_bg.alpha_composite(ask_img, (15, 10))
    rej = pill('TỪ CHỐI', 52, '#E03131', '#FFFFFF', '❌')
    _jr = random.Random(KC * 31 + sum(map(ord, ep['id']))); _pool = list(cfg['judges']); _jr.shuffle(_pool); jud = _pool[:3]
    _ci = _jr.sample(range(len(_JCOL)), 3); paddles = [{k: _paddle(k, _JCOL[c]) for k in range(5, 11)} for c in _ci]
    jbg = []
    for c in _ci:
        b = Image.new('RGBA', (190, 190), (0, 0, 0, 0)); ImageDraw.Draw(b).ellipse((6, 6, 184, 184), fill=_JBG[c], outline=_JCOL[c], width=8); jbg.append(b)
    JX = [260, 540, 820]; crowd = list(cfg['crowd'])
    live_p = pill('TRỰC TIẾP', 30, '#E03131', '#FFFFFF', '🔴'); cardy = 700; run_dir = [-1, 1, 1]

    def draw(t):
        im = st.base(t); im.alpha_composite(prop)
        shake = None
        if t_run <= t < t_run + 0.6: u_ = t - t_run; shake = (16 * math.exp(-u_ * 4) * math.sin(u_ * 70), 12 * math.exp(-u_ * 4) * math.cos(u_ * 60))
        if t < segs[0]['t0']:  # ----- mở đầu: tên hội thi
            paste_c(im, card0, W / 2, cardy, 0.9 + 0.1 * ease_back(t / 0.4))
            paste_c(im, title_img, W / 2, cardy + 50, 0.85 + 0.15 * ease_back((t - 0.2) / 0.4) + 0.02 * math.sin(t * 9))
            M.paste_emoji(im, '🏆', W / 2, cardy - 200, int(120 + 14 * math.sin(t * 6)))
            if mode == 'live': paste_c(im, live_p, 215, 445)
            st.char(im, 'cat', '😺', t, x=W / 2, y=1500, size=400, boost=1.3)
            cheer = False; ru = -1
        else:
            s = [x for x in segs if t >= x['t0']][-1]; u = t - s['t0']; fin = t >= t_run + 0.6
            paste_c(im, card0, W / 2, cardy, 1.0)
            if mode == 'live': paste_c(im, live_p, 215, 445)
            if fin:  # kết: huy chương vàng
                uu = t - (t_run + 0.6); paste_c(im, win_pill, W / 2, 345, ease_back(uu / 0.3))
                M.paste_emoji(im, '🥇', W / 2, cardy - 40, int(300 * max(0.05, ease_back(uu / 0.4))), rot=8 * math.sin(t * 5)); M.paste_emoji(im, '🎉', W / 2 - 300, cardy + 120, 120, rot=-12); M.paste_emoji(im, '🎉', W / 2 + 300, cardy + 120, 120, rot=12)
            else:
                paste_c(im, banners[s['i']], W / 2, 345, ease_back(u / 0.3))
                ems = s['cn']['scene'].split(); k = len(ems)
                for j, ch in enumerate(ems):
                    p = ease_back((u - 0.08 * j) / 0.25); sz = 300 if k == 1 else 235 if k == 2 else 200
                    M.paste_emoji(im, ch, W / 2 + (j - (k - 1) / 2) * (310 if k == 2 else 270), cardy - 80 + 8 * math.sin(t * 3 + j), int(sz * max(0.05, p)), rot=7 * math.sin(t * 5 + j), alpha=min(1.0, max(0.0, p * 3)))
                if s['tw'] and t < s['t_line']:
                    if t >= s['t_say']:
                        pr = min(0.999, (t - s['t_say']) / max(0.3, s['t_line'] - s['t_say'])); paste_c(im, kar[max(q for q, m_ in enumerate(kmk) if m_ <= pr)], W / 2, cardy + 165)
                else: paste_c(im, texts[s['i']], W / 2, cardy + 185, ease_back((t - s['t_line']) / 0.2 if s['tw'] else (u - 0.1) / 0.25))
                pp = pops[s['i']]
                if pp and s['t_pop'] <= t < s['t_sc']:
                    uu = t - s['t_pop']; py = 520 + 12 * math.sin(t * 38) * (1 if t < s['t_sc'] - 0.1 else 0); paste_c(im, pp[1], W / 2, py - 85, ease_back(uu / 0.2)); paste_c(im, pp[0], W / 2, py, ease_back(uu / 0.25))
                elif pp and s['t_sc'] <= t: paste_c(im, rej, W / 2, 520, ease_back((t - s['t_sc']) / 0.2))
            # ----- ban giám khảo
            ru = t - t_run if t >= t_run else -1
            for k in range(3):
                jx = JX[k]; jy = 1115; face = jud[k][0]
                if ru >= 0:
                    face = '😱'; jx += run_dir[k] * (ru * 260 + ru ** 2 * 1500) * (1.0 if k != 1 else 0.7); jy -= abs(math.sin(ru * 18 + k)) * 60
                elif t >= s['t_sc'] + k * 0.2 and s['tw']: face = '😳'
                if -150 < jx < W + 150:
                    paste_c(im, jbg[k], jx, jy + 4)
                    M.paste_emoji(im, face, jx, jy, 120)
                    if jud[k][1]: M.paste_emoji(im, jud[k][1], jx + 6, jy - 82, 72, rot=-8 if k != 1 else 6)
                if t >= s['t_sc'] + k * 0.2 and -150 < jx < W + 150:
                    paste_c(im, paddles[k][s['scores'][k]], jx, 1275 - (jy - 1115) * 0, ease_back((t - s['t_sc'] - k * 0.2) / 0.25))
            # ----- khán giả
            cheer = 'cheer' in s and s['cheer'][0] <= t < s['cheer'][1]; frozen = s['tw'] and u > 0.3
            for q, ch in enumerate(crowd):
                x = 140 + q * 133; y = 1445 - (36 * abs(math.sin(t * 9 + q)) if cheer else (0 if frozen else 6 * math.sin(t * 2 + q)))
                face = '😱' if t >= t_run else '😶' if frozen else ch
                M.paste_emoji(im, face, x + (6 * math.sin(t * 40 + q) if t >= t_run else 0), y, 112)
                if cheer and q % 2 == 0: M.paste_emoji(im, '👏', x, y - 85 - 30 * abs(math.sin(t * 7 + q)), 56, alpha=0.9)
            cat = '🙀' if t >= t_run else '😸' if cheer else '😺'
            st.char(im, 'cat', cat, t, boost=1.2); st.char(im, 'bot', '🤖', t, over='😱' if t >= t_run else '👏' if cheer else '🤨')
            if fin and ep.get('ask') and t >= t_ask: paste_c(im, ask_bg, W / 2, 1040, ease_back((t - t_ask) / 0.35)); M.paste_emoji(im, '💬', W / 2 + ask_bg.width / 2 - 30, 1040 - ask_bg.height / 2 - 10, 80, rot=10)
            if fin: confetti(im, t - (t_run + 0.6), seed=KC + 3)
        if shake: im = im.transform(im.size, Image.AFFINE, (1, 0, shake[0], 0, 1, shake[1]), resample=Image.BILINEAR)
        return im

    encode(draw, total, audio, out, shots=(t_h * 0.6, segs[0]['t0'] + 1.6, segs[0]['t_sc'] + 1.0, segs[-1]['t0'] + 1.2, segs[-1].get('t_pop', segs[-1]['t0'] + 1) + 0.6, segs[-1]['t_sc'] + 0.3, t_run + 0.5, t_win))
    rows = '\n'.join(f"{['1️⃣', '2️⃣', '3️⃣'][i]} {c['label']}: {c['show']}" for i, c in enumerate(cs[:-1]))
    cap = (f"🏆 HỘI THI {ep['title']}! Thí sinh nào sẽ thắng?\n\n{rows}\n3️⃣ ...và thí sinh cuối khiến ban giám khảo bỏ chạy! 😂\n\n"
           "👇 " + ep.get('ask', 'Bạn nghĩ ai thắng?') + " \n\n#SongVuiMoiNgay #HoiThi #VuiMoiNgay " + ep.get('tags', ''))
    return cap, f"thi-{ep['id']}-{mode}"


# ------------------------------------------------------------------ Loạt "Đọc theo nhịp": 4 hình có tên gần âm, đọc to đúng phách, nhanh dần (nhạc tự tổng hợp)
NHIP = [('dua', 'dưa 🍉 dừa 🥥 dứa 🍍 ngựa 🐴'), ('keo', 'kẹo 🍬 kéo ✂️ heo 🐷 mèo 🐱'), ('ca', 'cá 🐟 cà 🍅 gà 🐔 quà 🎁'), ('de', 'dê 🐐 dế 🦗 lê 🍐 ghế 🪑'),
        ('cua', 'cua 🦀 rùa 🐢 vua 👑 mưa 🌧️'), ('may', 'mây ☁️ cây 🌳 giày 👟 váy 👗'), ('bo', 'bò 🐄 bơ 🥑 nơ 🎀 cờ 🚩'), ('khi', 'khỉ 🐒 bí 🎃 ví 👛 chỉ 🧵'),
        ('tao', 'táo 🍎 áo 👕 pháo 🧨 sao ⭐'), ('den', 'đèn 💡 kèn 🎺 sen 🪷 kem 🍦'), ('voi', 'voi 🐘 vòi 🚰 môi 👄 nồi 🍲'), ('tho', 'thỏ 🐰 chó 🐶 nho 🍇 cỏ 🌿'),
        ('chuoi', 'chuối 🍌 muối 🧂 suối 🏞️ núi ⛰️'), ('rang', 'răng 🦷 trăng 🌙 rắn 🐍 trứng 🥚'), ('banh', 'bánh 🍰 chanh 🍋 tranh 🖼️ canh 🥣'), ('ho', 'hổ 🐯 ngô 🌽 tô 🍜 ô ☂️'),
        ('tim', 'tim ❤️ kim 🪡 chim 🐦 phim 🎬'), ('song', 'sóng 🌊 bóng ⚽ hồng 🌹 trống 🥁'),
        # bổ sung 1/1/2027
        ('ma', 'ma 👻 má 👩 mã 🐴 mạ 🌱'), ('boo', 'bò 🐄 bố 👨 bó 💐 bơ 🥑'), ('co', 'cò 🦩 cỏ 🌿 cọ 🌴 có ✅'),
        ('nam', 'nấm 🍄 nằm 🛌 tắm 🛁 cắm 🔌'), ('cuoi', 'cười 😄 mười 🔟 lười 🦥 người 🧍'), ('khoc', 'khóc 😭 ốc 🐚 tóc 💇 cóc 🐸'),
        ('cau', 'câu 🎣 trâu 🐃 sâu 🐛 dâu 🍓'), ('gau', 'gấu 🐻 cầu 🌉 lẩu 🍲 dầu 🛢️'), ('guong', 'giường 🛏️ đường 🛣️ gương 🪞 xương 🦴'),
        ('kien', 'kiến 🐜 tiền 💵 điện ⚡ thuyền 🛶'), ('cua2', 'cửa 🚪 cưa 🪚 sữa 🥛 mưa ☔'), ('bua', 'búa 🔨 múa 💃 lúa 🌾 vua 👑'),
        ('dua2', 'đũa 🥢 cua 🦀 chùa 🛕 rùa 🐢'), ('bay', 'bay ✈️ cày 🚜 váy 👗 chạy 🏃'), ('cao', 'cáo 🦊 báo 🐆 bão 🌀 pháo 🎆'),
        ('hoa', 'hoa 🌸 khóa 🔒 loa 📢 tòa 🏢'), ('tuyet', 'tuyết ❄️ viết ✍️ tiệc 🎉 việc 💼'), ('nha', 'nhà 🏠 gà 🐔 trà 🍵 cà 🍆'),
        ('kinh', 'kính 👓 lính 💂 bình 🏺 hình 🖼️'), ('xe', 'xe 🚗 tre 🎋 chè 🍧 bé 👶'), ('tai', 'tai 👂 tay ✋ chai 🍾 khoai 🍠'),
        ('mat', 'mắt 👁️ mặt 😀 mật 🍯 đất 🌍'), ('ngu', 'ngủ 😴 cú 🦉 mũ 🎩 dù 🪂'), ('vit', 'vịt 🦆 thịt 🥩 quýt 🍊 xịt 🧴'),
        ('nhan', 'nhẫn 💍 khăn 🧣 chân 🦶 sân 🏟️'), ('dep', 'dép 🩴 bếp 🍳 kẹp 📎 đẹp 💅'), ('com', 'cơm 🍚 cam 🍊 tôm 🦐 nấm 🍄'),
        ('pin', 'pin 🔋 tin 📰 xin 🙏 nhìn 👀'), ('la', 'lá 🍃 đá 🪨 phà ⛴️ quà 🎁'), ('ong', 'ong 🐝 vòng 📿 rồng 🐉 chuông 🔔'),
        ('ot', 'ớt 🌶️ vợt 🎾 ngọt 🍭 hót 🐦'), ('loc', 'lốc 🌪️ cốc ☕ sóc 🐿️ dốc ⛰️')]
# Câu hỏi cuối riêng cho từng bộ từ (chữ Việt, phụ đề Anh): hỏi thật, vui, không xin bình luận
NHIP_ASK = {'dua': ('Miệng bạn thế nào rồi, còn thẳng không?', 'How is your mouth doing?'), 'keo': ('Lưỡi bạn đã thắt nơ chưa?', 'Is your tongue tied in a bow yet?'),
            'ca': ('Bạn vừa gọi con gà là con gì thế?', 'What did you just call the chicken?'), 'de': ('Bạn có vừa mời con dê ngồi ghế không?', 'Did you just offer the goat a chair?'),
            'cua': ('Ai vừa phong con rùa làm vua đấy?', 'Who just crowned the turtle?'), 'may': ('Hàm bạn còn đủ ốc vít không?', 'Any screws loose in your jaw?'),
            'bo': ('Bạn vừa đeo nơ cho bò hay cho bơ?', 'Did the cow get the bow, or the avocado?'), 'khi': ('Lưỡi bạn xin nghỉ phép chưa?', 'Has your tongue asked for a day off?'),
            'tao': ('Người ngồi cạnh bạn đang nhìn bạn kiểu gì?', 'How is the person next to you looking at you?'), 'den': ('Miệng bạn cần bảo hành chưa?', 'Does your mouth need a repair?'),
            'voi': ('Lưỡi bạn đang ở đâu, có còn trong miệng không?', 'Where is your tongue now?'), 'tho': ('Con chó vừa ăn nho hay ăn cỏ vậy?', 'Did the dog eat grapes or grass?'),
            'chuoi': ('Bạn vừa chấm chuối với muối à?', 'Did you just dip a banana in salt?'), 'rang': ('Răng với lưỡi bạn đã làm hòa chưa?', 'Have your teeth and tongue made up?'),
            'banh': ('Bạn vừa đọc hay vừa nhai thế?', 'Were you reading or chewing?'), 'ho': ('Hổ nghe bạn đọc xong có còn sợ bạn không?', 'Is the tiger scared of you now?'),
            'tim': ('Tim bạn đập nhanh hơn hay lưỡi bạn nhanh hơn?', 'Which is faster, your heart or your tongue?'), 'song': ('Ai trong nhà vừa chạy ra xem bạn có sao không?', 'Did anyone come to check on you?'),
            'ma': ('Bạn vừa gọi má hay gọi ma thế?', 'Did you call mom, or a ghost?'),
            'boo': ('Bố bạn có nghe thấy bạn gọi bố là bò không?', 'Did you just call dad a cow?'),
            'co': ('Lưỡi bạn còn nhận ra bạn không?', 'Does your tongue still know you?'),
            'nam': ('Bạn đang nằm hay đang tắm đấy?', 'Are you in bed or in the bath?'),
            'cuoi': ('Lưỡi bạn lười hay bạn lười?', 'Who is lazy, you or your tongue?'),
            'khoc': ('Bạn đang cười hay khóc ròng rồi?', 'Laughing or crying now?'),
            'cau': ('Bạn vừa câu được con trâu à?', 'Did you just fish up a buffalo?'),
            'gau': ('Ai cho con gấu vào nồi lẩu thế?', 'Who put the bear in the hotpot?'),
            'guong': ('Bạn có cần về giường nằm nghỉ không?', 'Need to go lie down?'),
            'kien': ('Tiền điện tháng này bạn đọc có trôi chảy không?', 'Can you read your power bill this fast?'),
            'cua2': ('Miệng bạn đóng cửa chưa?', 'Is your mouth closed for today?'),
            'bua': ('Lưỡi bạn vừa múa bài gì vậy?', 'What dance did your tongue just do?'),
            'dua2': ('Bạn đọc nhanh bằng rùa hay bằng cua?', 'Are you as fast as a turtle or a crab?'),
            'bay': ('Lưỡi bạn bỏ chạy tới đâu rồi?', 'How far did your tongue run away?'),
            'cao': ('Trong miệng bạn đang có bão cấp mấy?', 'How strong is the storm in your mouth?'),
            'hoa': ('Hàng xóm có sang hỏi thăm chưa?', 'Have the neighbours come to ask yet?'),
            'tuyet': ('Bạn có định xin nghỉ việc để luyện đọc không?', 'Quitting your job to practise this?'),
            'nha': ('Uống ngụm trà cho lưỡi nghỉ không?', 'A sip of tea for your tongue?'),
            'kinh': ('Bạn có bình tĩnh nổi không?', 'Can you stay calm?'),
            'xe': ('Lưỡi bạn vừa tông xe vào đâu thế?', 'Where did your tongue crash?'),
            'tai': ('Tai bạn có tin miệng bạn vừa nói gì không?', 'Can your ears believe your mouth?'),
            'mat': ('Mặt bạn lúc đọc trông thế nào?', 'What did your face look like?'),
            'ngu': ('Tối nay ngủ bạn có đọc mớ không?', 'Will you read this in your sleep?'),
            'vit': ('Con vịt đọc còn tròn vành hơn bạn không?', 'Would a duck do better?'),
            'nhan': ('Bạn kiên nhẫn đọc lại được mấy lần?', 'How many retries do you have left?'),
            'dep': ('Có ai cầm dép đuổi bạn vì ồn chưa?', 'Anyone chasing you with a slipper yet?'),
            'com': ('Bạn đói bụng hay líu lưỡi trước?', 'Hungry first or tongue-tied first?'),
            'pin': ('Miệng bạn còn bao nhiêu phần trăm pin?', 'How much battery is left in your mouth?'),
            'la': ('Lưỡi bạn hóa đá chưa?', 'Has your tongue turned to stone?'),
            'ong': ('Có phải ong vừa chích lưỡi bạn không?', 'Did a bee sting your tongue?'),
            'ot': ('Bạn đọc hay chim đang hót vậy?', 'Was that you or a bird singing?'),
            'loc': ('Lưỡi bạn đang leo dốc hay tuột dốc?', 'Is your tongue going uphill or downhill?')}
_NHIP_BPM = (104, 122, 142, 164)


def _nhip_rounds(rng):
    out = [[0, 0, 1, 1, 2, 2, 3, 3], [0, 1, 2, 3, 0, 1, 2, 3]]
    for _ in range(2):  # hai màn cuối xáo trộn, không có hai hình giống nhau đứng liền
        while True:
            o = [0, 0, 1, 1, 2, 2, 3, 3]; rng.shuffle(o)
            if all(a != b for a, b in zip(o, o[1:])) and o not in out: out.append(o); break
    return out


def make_nhip(th, out, D):
    import unicodedata
    rid = str(os.environ.get('RID') or D.get('rid') or '').strip()
    st_ = next((x for x in NHIP if x[0] == rid), None) or NHIP[fresh_idx('nhip', [(x[1],) for x in NHIP], KC, ['nhip-' + x[0] for x in NHIP], D)]
    tk = st_[1].split(); ws, em = tk[0::2], tk[1::2]; rounds = _nhip_rounds(random.Random(KC * 53 + sum(map(ord, st_[0]))))
    tr = Track(); vw = [say(w_ + '!', CAT_VOICES, f'w{i}', '+0%', '+22Hz') for i, w_ in enumerate(ws)]
    fool = (KC // 2) % 2 == 1  # xen kẽ: màn 3 mất chữ / màn 3 chữ lừa (chữ sai, phải đọc theo hình)
    intro = ['Đọc to đúng nhịp, líu lưỡi là thua!', 'Đến lượt bạn!', 'Chữ lừa đấy! Đọc theo hình!' if fool else 'Mất chữ rồi! Nhanh hơn!', 'Siêu tốc!']
    aq, aq_en = NHIP_ASK[st_[0]]; t = 0.0; R = []
    for i, order in enumerate(rounds):
        b = 60.0 / _NHIP_BPM[i]; x = say(intro[i], CAT_VOICES, f'in{i}', '+12%', '+22Hz')
        lead = max(4, int(math.ceil((len(x) / SR + 0.1) / b))) if i == 0 else 4  # nhịp lấy đà
        r = dict(t0=t, b=b, go=t + lead * b, order=order); r['t1'] = r['go'] + 8 * b
        tr.put(x if i == 0 else x[:int(SR * lead * b)], t + 0.02, 'cat'); tr.put(music.beat_loop(lead, 8, b, i), t)
        if i == 0:
            for k, o in enumerate(order): v = vw[o][:int(SR * b * 1.05)].copy(); m = min(len(v), 600); v[-m:] *= np.linspace(1, 0, m); tr.put(v, r['go'] + k * b, 'cat')
        R.append(r); t = r['t1']
    flat = unicodedata.normalize('NFD', ws[0].replace('đ', 'd')).encode('ascii', 'ignore').decode()
    t_e = t; tr.put(sfx_scratch(), t_e); e = tr.put(say(f'{flat}, {flat}, {flat}... Oh no, my tongue!', BOT_VOICES, 'rb', '+10%', '-6Hz', robot=True), t_e + 0.15, 'bot')
    e = tr.put(say(aq, CAT_VOICES, 'ask', '+10%', '+22Hz'), e + 0.05, 'cat'); total = e + 0.5
    audio, env = tr.mix(total)
    st = Stage(th, 'ĐỌC THEO NHỊP', '🥁', total, env, tr.speak, char_y=1440, char_size=290)
    CW, CHH, X0, Y0 = 240, 330, 60, 480; f = M.font(M.TAGFONT, 58, 800)
    def cell(i, on, word):
        im = Image.new('RGBA', (CW, CHH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((8, 8, CW - 8, CHH - 8), 36, fill='#FFE066' if on else '#FFFFFF', outline='#E8590C' if on else th[6], width=12 if on else 5)
        M.paste_emoji(im, em[i], CW / 2, 128 if word else CHH / 2, 168 if word else 186)
        if word: d.text((CW / 2, 268), ws[i] if word == 1 else ws[(i + 1) % 4], font=f, fill='#1B1B2F' if word == 1 else '#E03131', anchor='mm')
        return im
    cells = {(i, on, w_): cell(i, on, w_) for i in range(4) for on in (0, 1) for w_ in (0, 1, 2)}
    tags = [pill(x, 46, c, '#FFFFFF') for x, c in (('MÀN 1 · NGHE MÈO ĐỌC', '#2F9E44'), ('MÀN 2 · ĐẾN LƯỢT BẠN', '#1C7ED6'), ('MÀN 3 · CHỮ LỪA, ĐỌC THEO HÌNH' if fool else 'MÀN 3 · KHÔNG CÓ CHỮ', '#E8590C'), ('MÀN 4 · SIÊU TỐC', '#E03131'))]
    endc = card(aq, aq_en, th[0], th[1], th[4], th[5], th[6], maxh=460)

    def draw(t):
        im = st.base(t)
        if t < t_e:
            ri = max(i for i, r in enumerate(R) if t >= r['t0']); r = R[ri]; u = t - r['t0']; b = r['b']; wd = 1 if ri < 2 else 2 if (ri == 2 and fool) else 0
            k = int((t - r['go']) / b) if t >= r['go'] else -1; ph = ((t - r['t0']) % b) / b
            paste_c(im, tags[ri], W / 2, 395, 1 + 0.06 * (1 - ph))
            for q in range(8):
                p = 1.0 if ri == 0 else ease_back((u - q * b * 0.3) / 0.18)  # hình bật ra dần trong nhịp lấy đà
                if q == k: p = 1.13 - 0.10 * ph
                if q != k and p > 0.02: paste_c(im, cells[(r['order'][q], 0, wd)], X0 + (q % 4) * CW + CW / 2, Y0 + (q // 4) * (CHH + 10) + CHH / 2, p)
            if 0 <= k < 8: paste_c(im, cells[(r['order'][k], 1, wd)], X0 + (k % 4) * CW + CW / 2, Y0 + (k // 4) * (CHH + 10) + CHH / 2, 1.13 - 0.10 * ph)
            y = 1440 - 34 * abs(math.sin(math.pi * u / b))  # hai nhân vật nhún đúng phách
            st.char(im, 'cat', '😸' if ri < 2 else '🙀', t, y=y); st.char(im, 'bot', '🤖', t, y=1440 - 34 * abs(math.cos(math.pi * u / b)), over='💦' if ri > 1 else '🎵')
        else:
            u = t - t_e; paste_c(im, endc, W / 2, 780, 0.6 + 0.4 * ease_back(u / 0.3))
            st.char(im, 'cat', '😹', t); st.char(im, 'bot', '🤖', t, over='😵')
        return im

    encode(draw, total, audio, out, shots=(0.1, R[0]['go'] + R[0]['b'] * 2.3, R[1]['go'] + 1, R[2]['go'] + 0.9, R[3]['go'] + 0.7, t_e + 0.8))
    return (f"🥁 Đọc to theo nhịp: {', '.join(a + ' ' + b for a, b in zip(ws, em))}\n{'Bốn màn nhanh dần, màn 3 chữ lừa bạn đấy, phải đọc theo hình!' if fool else 'Bốn màn nhanh dần, từ màn 3 là mất chữ.'} Líu lưỡi là thua! 😂\nSay the word on the beat, Vietnamese edition!\n\n"
            f"👇 {aq}\n\n#SongVuiMoiNgay"), 'nhip-' + st_[0]


# ------------------------------------------------------------------ Chuyên mục "Lớp học nhí nhố": nhiều tình huống, nhân vật cố định có chiêu lặp lại
_LOP = []
_KID = ['vi-VN-NamMinhNeural']; _GIRL = ['vi-VN-HoaiMyNeural']
_LSP = {  # who: (emoji, tên, giọng, rate, pitch, robot)
    'co': ('😺', 'CÔ MÈO', CAT_VOICES, '+8%', '+0Hz', False),
    'ti': ('🧒', 'TÍ MÁCH', _KID, '+14%', '+50Hz', False),
    'bin': ('😏', 'BIN XOÁY', _KID, '+6%', '+28Hz', False),
    'teo': ('😴', 'TÈO NGỦ', _KID, '-12%', '+12Hz', False),
    'na': ('🤓', 'NA HỌC GIỎI', _GIRL, '+20%', '+45Hz', False),
    'cuoi': ('😎', 'BẠN CUỐI LỚP', _KID, '+2%', '+18Hz', False),
    'rb': ('🤖', 'ROBOT TÂY', BOT_VOICES, '+0%', '-6Hz', True)}
_LSEAT = [('ti', 165, 1170), ('bin', 405, 1170), ('teo', 675, 1170), ('na', 915, 1170), ('cuoi', 165, 1530), ('x1', 405, 1530), ('x2', 675, 1530), ('rb', 915, 1530)]
_LBG = {'ti': '#FFA8A8', 'bin': '#74C0FC', 'teo': '#B2F2BB', 'na': '#FFD8A8', 'cuoi': '#D0BFFF', 'x1': '#FCC2D7', 'x2': '#99E9F2', 'rb': '#99E9F2'}
_LEXTRA = {'x1': '👧', 'x2': '👦'}
_SPC = {'co': '#7048E8', 'ti': '#E03131', 'bin': '#1C7ED6', 'teo': '#2F9E44', 'na': '#F76707', 'cuoi': '#7950F2', 'rb': '#1098AD'}


_AV = {}
_AVS = {
    'co': dict(skin='#FFA94D', cat=True, shirt='#7048E8', glasses='#343A40'),
    'ti': dict(skin='#FFD8A8', hair='#2B2B2B', style='tuft', shirt='#E03131'),
    'bin': dict(skin='#FFD8A8', hair='#3B2A20', style='cap', cap='#1971C2', shirt='#1C7ED6'),
    'teo': dict(skin='#F1C99B', hair='#5C3B22', style='nightcap', cap='#51CF66', shirt='#2F9E44'),
    'na': dict(skin='#FFD8A8', hair='#1B1B1B', style='bob', shirt='#F76707', glasses='#1B1B1B'),
    'cuoi': dict(skin='#E8B98A', hair='#222222', style='buzz', shirt='#9775FA', shades=True, phones=True),
    'x1': dict(skin='#FFD8A8', hair='#8B4513', style='pig', shirt='#F06595'),
    'x2': dict(skin='#E8B98A', hair='#111111', style='buzz', shirt='#15AABF'),
    'x3': dict(skin='#FFD8A8', hair='#C2255C', style='bob', shirt='#FCC419'),
    'rb': dict(robot=True),
}


def _shade(h, f):
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02X%02X%02X' % (min(255, int(r * f)), min(255, int(g * f)), min(255, int(b * f)))


def _avatar(who, mood='n', mouth=0, hand=0):
    """Nhân vật hoạt hình vẽ bằng nét vector (bán thân 300x340). mood: n|laugh|sleep|wow|smirk; mouth: 0 khép, 1 mở."""
    key = (who, mood, mouth, hand)
    if key in _AV: return _AV[key]
    S = 2; w0, h0 = 300, 340
    im = Image.new('RGBA', (w0 * S, h0 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R = lambda b: [v * S for v in b]
    P = lambda pts: [v * S for v in pts]
    sp = _AVS[who]; INK = '#2B2B2B'
    if sp.get('robot'):
        d.rounded_rectangle(R((55, 248, 245, 345)), 40 * S, fill='#4DABF7', outline='#1864AB', width=6 * S)
        d.ellipse(R((128, 270, 172, 314)), fill='#FFE066', outline='#E67700', width=5 * S)
        d.line(P((150, 52, 150, 16)), fill='#495057', width=8 * S); d.ellipse(R((134, 0, 166, 32)), fill='#FA5252', outline='#C92A2A', width=4 * S)
        d.ellipse(R((28, 120, 68, 170)), fill='#868E96'); d.ellipse(R((232, 120, 272, 170)), fill='#868E96')
        d.rounded_rectangle(R((52, 50, 248, 232)), 46 * S, fill='#DEE2E6', outline='#495057', width=8 * S)
        d.rounded_rectangle(R((80, 82, 220, 198)), 30 * S, fill='#212529')
        for cx in (118, 182):
            if mood == 'laugh': d.arc(R((cx - 22, 108, cx + 22, 150)), 200, 340, fill='#22B8CF', width=9 * S)
            else: d.ellipse(R((cx - 20, 104, cx + 20, 146)), fill='#22B8CF'); d.ellipse(R((cx - 9, 112, cx + 1, 124)), fill='#E3FAFC')
        if mouth or mood == 'laugh': d.rounded_rectangle(R((112, 164, 188, 188)), 10 * S, fill='#22B8CF'); [d.line(P((x, 166, x, 186)), fill='#212529', width=3 * S) for x in (131, 150, 169)]
        else: d.rounded_rectangle(R((120, 172, 180, 182)), 5 * S, fill='#22B8CF')
        out = im.resize((w0, h0), Image.LANCZOS); _AV[key] = out; return out
    skin = sp['skin']; hair = sp.get('hair', '#2B2B2B'); sh = sp['shirt']; style = sp.get('style'); cat = sp.get('cat')
    if style == 'bob': d.ellipse(R((38, 48, 262, 318)), fill=hair)
    if style == 'pig':
        for cx in (38, 262): d.ellipse(R((cx - 34, 190, cx + 34, 262)), fill=hair)
    d.rounded_rectangle(R((38, 250, 262, 350)), 56 * S, fill=sh)
    if hand: d.line(P((236, 290, 272, 190)), fill=skin, width=40 * S); d.ellipse(R((250, 140, 298, 196)), fill=skin, outline=_shade(skin, 0.8), width=3 * S); [d.line(P((x, 150, x + 2, 132)), fill=skin, width=12 * S) for x in (258, 272, 286)]
    if who == 'na': d.rounded_rectangle(R((70, 292, 230, 346)), 8 * S, fill='#1971C2', outline='#0B3D75', width=4 * S); d.rectangle(R((78, 300, 222, 306)), fill='#FFFFFF'); d.rectangle(R((78, 312, 190, 318)), fill='#A5D8FF')
    if cat: d.rounded_rectangle(R((176, 282, 252, 346)), 8 * S, fill='#E03131', outline='#8F1D1D', width=4 * S); [d.line(P((186, y, 242, y)), fill='#FFE3E3', width=3 * S) for y in (296, 308, 320)]
    if cat: d.polygon(P((112, 250, 150, 300, 188, 250)), fill='#FFFFFF'); d.polygon(P((140, 285, 150, 318, 160, 285)), fill='#F03E3E')
    d.rectangle(R((126, 212, 174, 262)), fill=_shade(skin, 0.86))
    if cat:
        for pts, inn in (((60, 100, 66, 6, 140, 52), (72, 82, 74, 28, 120, 56)), ((240, 100, 234, 6, 160, 52), (228, 82, 226, 28, 180, 56))):
            d.polygon(P(pts), fill=skin); d.polygon(P(inn), fill='#FFA8A8')
    else:
        for cx in (56, 244): d.ellipse(R((cx - 24, 128, cx + 24, 178)), fill=skin, outline=_shade(skin, 0.8), width=3 * S)
    d.ellipse(R((54, 40, 246, 240)), fill=skin)
    if cat: d.polygon(P((218, 112, 262, 60, 270, 70, 228, 124)), fill='#FFD43B', outline='#E67700'); d.polygon(P((262, 60, 270, 70, 276, 52)), fill='#343A40')
    if who == 'ti': [d.ellipse(R((x - 3, y - 3, x + 3, y + 3)), fill='#C68642') for x, y in ((92, 176), (104, 184), (98, 190), (196, 176), (208, 184), (202, 190))]
    if who == 'bin': d.rectangle(R((196, 170, 226, 182)), fill='#FFE8CC', outline='#C68642', width=2 * S); d.line(P((205, 170, 205, 182)), fill='#C68642', width=2 * S)
    if who == 'teo': [d.arc(R((cx - 20, 150, cx + 20, 176)), 20, 160, fill='#9C6B4E', width=4 * S) for cx in (112, 188)]
    # tóc / mũ
    if style in ('tuft', 'buzz', 'bob', 'pig'):
        d.pieslice(R((50, 34, 250, 236)), 180, 360, fill=hair)
        d.ellipse(R((74, 100 if style == 'buzz' else 108, 226, 236)), fill=skin)
        if style in ('bob', 'pig'):
            for x in range(92, 216, 26): d.ellipse(R((x - 20, 78, x + 20, 128)), fill=hair)
        if style == 'tuft':
            for pts in ((100, 52, 118, 4, 140, 42), (132, 40, 156, -4, 178, 42), (166, 46, 192, 8, 206, 62)): d.polygon(P(pts), fill=hair)
    if style == 'cap':
        d.pieslice(R((50, 30, 250, 240)), 180, 360, fill=sp['cap']); d.ellipse(R((72, 120, 228, 240)), fill=skin)
        d.rectangle(R((54, 112, 246, 126)), fill=_shade(sp['cap'], 0.8)); d.ellipse(R((8, 104, 128, 134)), fill=_shade(sp['cap'], 0.8))
    if style == 'nightcap':
        d.pieslice(R((50, 30, 250, 240)), 180, 360, fill=sp['cap']); d.rectangle(R((54, 96, 246, 118)), fill='#FFFFFF'); d.ellipse(R((72, 116, 228, 240)), fill=skin)
        d.line(P((196, 46, 262, 96, 276, 170)), fill=sp['cap'], width=34 * S, joint='curve'); d.ellipse(R((256, 160, 300, 204)), fill='#FFFFFF')
    if cat:
        for x in (150, 120, 180): d.line(P((x, 48, x + (0 if x == 150 else (-6 if x < 150 else 6)), 76 if x == 150 else 68)), fill='#E8590C', width=8 * S)
    # mắt
    ec = INK if not cat else '#2B2B2B'
    for cx in (112, 188):
        cy = 140
        if sp.get('shades'): continue
        if mood == 'laugh': d.arc(R((cx - 20, cy - 14, cx + 20, cy + 22)), 200, 340, fill=ec, width=8 * S)
        elif mood == 'sleep': d.arc(R((cx - 20, cy - 16, cx + 20, cy + 14)), 20, 160, fill=ec, width=7 * S)
        else:
            rx, ry = (21, 27) if mood == 'wow' else (19, 24)
            d.ellipse(R((cx - rx, cy - ry, cx + rx, cy + ry)), fill='#FFFFFF', outline=ec, width=3 * S)
            pr = 7 if mood == 'wow' else 11
            d.ellipse(R((cx - pr, cy - pr + 2, cx + pr, cy + pr + 6)), fill=ec); d.ellipse(R((cx - 5, cy - 7, cx + 1, cy - 1)), fill='#FFFFFF')
            if mood == 'smirk': d.rectangle(R((cx - rx - 2, cy - ry - 2, cx + rx + 2, cy - 4)), fill=skin); d.line(P((cx - rx, cy - 4, cx + rx, cy - 4)), fill=ec, width=5 * S)
        bc = '#E8590C' if cat else hair
        if not sp.get('shades') and not (style in ('cap', 'nightcap') and False):
            if mood == 'smirk' and cx == 188: d.line(P((cx - 22, cy - 44, cx + 20, cy - 52)), fill=bc, width=6 * S)
            elif mood != 'sleep': d.line(P((cx - 20, cy - 40, cx + 20, cy - 44) if cx == 112 else (cx - 20, cy - 44, cx + 20, cy - 40)), fill=bc, width=6 * S)
    if sp.get('shades'):
        for x0 in (78, 156): d.rounded_rectangle(R((x0, 114, x0 + 66, 164)), 18 * S, fill='#212529')
        d.line(P((142, 128, 158, 128)), fill='#212529', width=6 * S); d.ellipse(R((88, 122, 100, 134)), fill='#495057')
    if sp.get('glasses'):
        gc = sp['glasses']; big = who == 'na'; r = 33 if big else 29
        for cx in (112, 188): d.ellipse(R((cx - r, 140 - r, cx + r, 140 + r)), outline=gc, width=7 * S)
        d.line(P((112 + r, 138, 188 - r, 138)), fill=gc, width=6 * S)
    if sp.get('phones'):
        d.arc(R((44, 28, 256, 240)), 195, 345, fill='#FA5252', width=14 * S)
        for cx in (44, 256): d.rounded_rectangle(R((cx - 18, 118, cx + 18, 176)), 14 * S, fill='#FA5252', outline='#C92A2A', width=4 * S)
    for cx in (84, 216): d.ellipse(R((cx - 16, 172, cx + 16, 198)), fill='#FFA8A8' if not cat else '#FFC9A8')
    # mũi miệng
    if cat:
        d.ellipse(R((104, 162, 196, 226)), fill='#FFF4E6'); d.polygon(P((138, 164, 162, 164, 150, 180)), fill='#F06595')
        for y2, dy in ((182, -8), (192, 6)): d.line(P((100, y2, 44, y2 + dy)), fill='#868E96', width=3 * S); d.line(P((200, y2, 256, y2 + dy)), fill='#868E96', width=3 * S)
        if mouth or mood == 'laugh': d.pieslice(R((126, 180, 174, 230)), 0, 180, fill='#C92A2A'); d.ellipse(R((138, 206, 162, 224)), fill='#FF8787')
        else: d.arc(R((124, 176, 150, 204)), 10, 170, fill=INK, width=4 * S); d.arc(R((150, 176, 176, 204)), 10, 170, fill=INK, width=4 * S)
    else:
        if mood == 'laugh' or (mouth and mood != 'sleep'): d.pieslice(R((124, 174, 176, 228)), 0, 180, fill='#C92A2A', outline=INK, width=3 * S); d.ellipse(R((136, 204, 164, 222)), fill='#FF8787')
        elif mood == 'wow': d.ellipse(R((136, 184, 164, 226)), fill='#C92A2A', outline=INK, width=3 * S)
        elif mood == 'sleep': d.ellipse(R((138, 192, 162, 212)), fill='#C92A2A', outline=INK, width=3 * S)
        elif mood == 'smirk': d.arc(R((128, 176, 190, 212)), 10, 150, fill=INK, width=5 * S)
        else: d.arc(R((122, 170, 178, 210)), 20, 160, fill=INK, width=5 * S)
    out = im.resize((w0, h0), Image.LANCZOS); _AV[key] = out; return out


_LOP_DONE = {'kiemtra', 'chiabai', 'daotriet', 'giotoan', 'thuhai'}  # đã đăng trọn các cảnh trước 30/12, không tách phần 2


def make_lop(th, out, D):
    if not _LOP: _LOP.extend(json.load(open(os.path.join(M.ROOT, 'data', 'lop.json'), encoding='utf8')))
    rid = str(os.environ.get('RID') or D.get('rid') or '').strip()
    # mỗi tập tách thành 2 video ngắn: phần 1 = hai cảnh đầu, phần 2 (_b) = cảnh ba + cảnh Cuối Lớp
    parts = []
    for e in _LOP:
        parts.append((e, e['skits'][:2], e['id']))
        if len(e['skits']) >= 4 and e['id'] not in _LOP_DONE: parts.append((e, [e['skits'][2], e['skits'][-1]], e['id'] + '_b'))
    pt = next((p for p in parts if rid and p[2] == rid), None) or parts[fresh_idx('lop', [(p[2] + ' ' + ' '.join(k['tag'] for k in p[1]),) for p in parts], KC, ['lop-' + p[2] for p in parts], D)]
    ep = dict(pt[0]); ep['skits'] = pt[1]; pid = pt[2]
    tr = Track(); tr.put(sfx_whoosh(), 0.0)
    segs = []  # (t0, t1, who, text, skit)

    def speak(who, text, at, tag):
        em, nm, vs, rt, pt, rob = _LSP[who]
        x = say(text, vs, tag, rt, pt, rob)
        e = tr.put(x, at, 'cat' if who == 'co' else 'bot' if who == 'rb' else None)
        return e

    t = 0.0  # vào thẳng cảnh 1, không lời dẫn
    skit_t = []; n = 0
    for si, sk in enumerate(ep['skits']):
        st0 = t; tr.put(sfx_ting(), t); tr.put(sfx_whoosh() * 0.7, max(0.0, t - 0.12)); t += 0.12 if si == 0 else 0.35
        for who, text in sk['lines']:
            if who == 'teo' and 'Dạ có' in text: tr.put(sfx_pop(), t)
            e = speak(who, text, t, f'l{n}'); n += 1; segs.append((t, e, who, text, si)); t = e + 0.16
        skit_t.append((st0, t)); tr.put(get_laugh(KC + si, 1.2) * 0.8, t); tr.put(sfx_clap(1.1, si + KC) * 0.6, t); t += 0.9
    tq = t; segs.append((tq, tq + 2.0, 'co', ep['ask'], 99)); tr.put(sfx_win(), tq); total = tq + 2.2  # câu hỏi cuối chỉ hiện chữ
    tr.put(music.calm_bgm(total, tr.speak, seed=KC + 9) * 0.7, 0.0)  # nhạc nền nhỏ lại để lời thoại và hiệu ứng nổi
    audio, env = tr.mix(total)
    st = Stage(th, ep['title'].split(': ', 1)[-1], '🏫', total, env, tr.speak, char_y=1700, char_size=230)  # thanh tiêu đề chỉ ghi tên tập, tên loạt đã có ở nhãn bên dưới
    card = _thi_card('class'); tags = [pill(sk['tag'], 46, '#E8590C', '#FFFFFF') for sk in ep['skits']] + [pill('LỚP HỌC NHÍ NHỐ', 50, '#E03131', '#FFFFFF', '🏫')]
    names = {k: pill(v[1], 36, '#FFFFFF', '#1B1B2F') for k, v in _LSP.items()}
    sdim = {k: pill(v[1], 34, _SPC[k], '#FFFFFF') for k, v in _LSP.items()}
    nsm = {k: pill(v[1], 28, '#FFFFFF', '#1B1B2F') for k, v in _LSP.items()}
    imgs = {id(s): _karaoke(s[3], 54, 860, 4, 800) for s in segs}
    cardy = 650; desk = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(desk)
    for yy in (1290, 1650):
        dd.rounded_rectangle((50, yy, W - 50, yy + 70), 22, fill='#B07A42'); dd.rounded_rectangle((50, yy, W - 50, yy + 18), 12, fill='#C99560'); dd.rectangle((120, yy + 70, 156, yy + 150), fill='#6B4423'); dd.rectangle((W - 156, yy + 70, W - 120, yy + 150), fill='#6B4423')
    for key, x, y in _LSEAT:
        if key != 'cuoi': dd.ellipse((x - 120, y - 120, x + 120, y + 120), fill=_LBG[key])

    def draw(t):
        im = st.base(t); im.alpha_composite(desk)
        cur = next((s for s in segs if s[0] <= t < s[1] + 0.15), None); last = [s for s in segs if s[0] <= t]; sg = last[-1] if last else segs[0]
        si = sg[4]; tg = tags[-1] if si < 0 else tags[min(si, len(tags) - 2)]
        paste_c(im, card, W / 2, cardy, 1.0); paste_c(im, tg, W / 2, 345, ease_back((t - (skit_t[si][0] if 0 <= si < len(skit_t) else 0)) / 0.3) if si >= 0 else 1.0)
        who = sg[2]; em, nm, *_ = _LSP[who]; u = t - sg[0]
        talking = cur is not None and cur[2] == who and sg[4] != 99
        bob = 10 * abs(math.sin(t * 11)) if talking else 0
        lg = 0 <= si < len(skit_t) and skit_t[si][1] <= t < skit_t[si][1] + 0.9
        paste_c(im, _avatar(who, 'laugh' if lg else 'wow' if who == 'teo' else 'smirk' if who in ('co', 'bin') else 'n', 1 if (talking and int(t * 9) % 2 == 0) else 0), W / 2, cardy - 142 - (8 * abs(math.sin(t * 11)) if talking else 0), 0.76 * (0.85 + 0.15 * ease_back(u / 0.2)))  # bảng hiện đúng mặt người đang nói
        paste_c(im, sdim[who], W / 2, cardy - 20); _ki, _km = imgs[id(sg)]; _pr = 0.999 if sg[4] == 99 else max(0.0, min(0.999, (t - sg[0]) / max(0.3, sg[1] - sg[0]))); _wi = max(i for i, m_ in enumerate(_km) if m_ <= _pr)
        paste_c(im, _ki[_wi], W / 2, cardy + 140, 0.75 + 0.25 * ease_back(u / 0.2))
        if 'sổ' in sg[3] and who == 'co' and u > 0.4: M.paste_emoji(im, '📒', W - 210, cardy + 235, 90, rot=-10 + 8 * math.sin(t * 12))
        if si >= 0 and si < len(skit_t) and skit_t[si][1] <= t < skit_t[si][1] + 0.9: laugh = True
        else: laugh = False
        for key, x, y in _LSEAT:
            if key in names and key != 'co' and not (key == 'cuoi' and not (si == len(ep['skits']) - 1 and any(s[2] == 'cuoi' and t >= s[0] for s in segs))): paste_c(im, nsm[key], x, y + 150)
            if key == 'cuoi' and not (si == len(ep['skits']) - 1 and any(s[2] == 'cuoi' and t >= s[0] for s in segs)): continue
            if key == 'cuoi': ImageDraw.Draw(im).ellipse((x - 120, y - 120, x + 120, y + 120), fill=_LBG[key])
            face = _LEXTRA.get(key, _LSP.get(key, ('🙂',))[0])
            act = talking and who == key
            if laugh: face = '😂'
            elif key == 'teo': face = '😴' if not act else '😲'
            yy = y - (28 * abs(math.sin(t * 9)) if (act or laugh) else 4 * math.sin(t * 2 + x))
            mo = 'laugh' if laugh else ('sleep' if key == 'teo' and not act else 'wow' if key == 'teo' else 'smirk' if key == 'bin' and not act else 'n')
            paste_c(im, _avatar(key, mo, 1 if (act and int(t * 9) % 2 == 0) else 0, 1 if (act and key in ('ti', 'na')) else 0), x, yy - 12, 0.78 * (1.12 if act else 1.0))
            if key == 'teo' and not act: M.paste_emoji(im, '💤', x + 100, yy - 110 - 18 * math.sin(t * 3), 80)
            if act: M.paste_emoji(im, '💬', x + 110, yy - 120, 86)
        if laugh: confetti(im, t - skit_t[si][1], seed=KC + si, n=22)
        return im
    encode(draw, total, audio, out, shots=tuple([0.6] + [skit_t[i][0] + 2.5 for i in range(len(skit_t))] + [total - 1.0]))
    cap = (f"🏫 {ep['title']}! Cô Mèo, Tí Mách, Bin Xoáy, Tèo Ngủ, Na Học Giỏi và Robot Tây lại gây náo loạn cả lớp! 😂\n\n"
           f"👇 {ep['ask']}\n\n#SongVuiMoiNgay " + ep.get('tags', ''))
    return cap, 'lop-' + pid


def _cta_pick():
    return CTAS[(KC * 7 + C) % len(CTAS)]


def _append_cta(out, th):
    """Màn kêu gọi theo dõi/đăng ký (mỗi tuần một lần ở mỗi loạt) nối vào cuối video."""
    tr = Track(); V = _cta_pick()
    a = say(V['vi'], CAT_VOICES, 'cta', '+6%', '+22Hz')
    b = say(V['en'], BOT_VOICES, 'ctab', '+0%', '-6Hz', robot=True)
    tr.put(sfx_pop(), 0.0); e = tr.put(a, 0.2, 'cat'); e = tr.put(b, e + 0.1, 'bot'); total = e + 1.3
    tr.put(music.calm_bgm(total, tr.speak, seed=2), 0.0)  # nhạc nền nhẹ, đổi theo từng video
    audio, env = tr.mix(total)
    L = IS_LONG
    st = Stage(th, 'SỐNG VUI MỖI NGÀY', '🔔', total, env, tr.speak, char_y=840 if L else 1330, char_size=250 if L else 270)
    c = card(V['title'], V['sub'], th[0], th[1], th[4], th[5], th[6], maxh=520, w=1100 if L else 940)
    p1 = pill('Bấm Theo dõi Trang Sống vui mỗi ngày', 34, th[6], '#FFFFFF', '🔔'); p2 = pill('Đăng ký kênh YouTube Tin Tường TV', 32, '#FFFFFF', th[5], '▶️')

    def draw(t):
        im = st.base(t)
        paste_c(im, c, W / 2, 420 if L else 700, 0.93 + 0.07 * ease_back(t / 0.32)); paste_c(im, p1, W / 2, 700 if L else 1010, ease_back((t - 0.3) / 0.3)); paste_c(im, p2, W / 2, 790 if L else 1100, ease_back((t - 0.5) / 0.3))
        st.char(im, 'cat', '😹', t, boost=1.5, x=300 if L else 250); st.char(im, 'bot', '🤖', t, over='👏', x=1620 if L else 830)
        return im

    cp = f'{WORK}/cta.mp4'; encode(draw, total, audio, cp, shots=())
    j = f'{WORK}/joined.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out, '-i', cp, '-filter_complex',
                    '[0:a]aresample=44100[a0];[1:a]aresample=44100[a1];[0:v][a0][1:v][a1]concat=n=2:v=1:a=1[v][a]', '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', j], check=True)
    os.replace(j, out)
    return V


LONG_KINDS = ('tuan', 'cups')  # các loạt đã có khung ngang (video dài)


def want_long(kind, D):
    """Loạt này lần này dựng video dài (ngang) hay Reel/Shorts (dọc)? Ép bằng data.long hoặc biến LONG; tuần luôn là video dài;
    Tìm mèo dưới ly đăng xen kẽ: lần chẵn là bản short, lần lẻ là bản dài."""
    if kind not in LONG_KINDS: return False
    v = D.get('long', os.environ.get('LONG', ''))
    if str(v).strip() != '': return truthy(v)
    try:  # công tắc "Video dài" ở bảng điều khiển (config.json): tắt thì mọi loạt đăng bản dọc (Shorts)
        if json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'config.json'), encoding='utf8')).get('long') is False: return False
    except Exception: pass
    if kind == 'tuan': return True
    return KC % 2 == 1


_HT_NICHE = {'nhip': ['#DocTheoNhip', '#SayTheWord'], 'lop': ['#LopHocNhiNho', '#HaiHocDuong'], 'thi': ['#HoiThiAI', '#AiLieuNhat'], 'emoji': ['#DuoiHinhBatChu', '#DoVui'], 'odd': ['#TimDiemKhacBiet', '#BrainTeaser'],
             'meo': ['#CauDoVui', '#Riddle'], 'dungsai': ['#DungHaySai', '#KienThucVui'], 'quyluat': ['#QuyLuat', '#IQ'], 'tienganh': ['#HocTiengAnh', '#TiengAnhMoiNgay'],
             'vuatv': ['#VuaTiengViet', '#DoVui'], 'cups': ['#TimMeoDuoiLy', '#ThuThachMat'], 'tuan': ['#ThuThachIQ', '#DoVui']}
_HT_BROAD = ['#FBReels', '#XuHuong', '#Reels', '#ViralReels']   # 1 thẻ phủ rộng, xoay vòng
_HT_MOOD = ['#HaiHuoc', '#GiaiTri', '#VuiMoiNgay', '#Funny']    # 1 thẻ cảm xúc, xoay vòng


def _hashtags(kind):
    """Facebook Reels 2026: 3-5 thẻ là tối ưu (1 thẻ thương hiệu + 2 thẻ chủ đề + 1 thẻ rộng + 1 thẻ cảm xúc); nhồi nhiều thẻ bị coi là spam."""
    n = _HT_NICHE.get(kind, ['#DoVui'])
    return ' '.join(['#SongVuiMoiNgay'] + n + [_HT_BROAD[KC % len(_HT_BROAD)], _HT_MOOD[(KC // 2 + len(kind)) % len(_HT_MOOD)]])


def build(kind, c, D):
    """Dựng video cho một loạt. Trả về (đường dẫn video, chú thích, mã nội dung)."""
    global C, THINK, KC, SEASON
    C = int(c); D = D or {}
    SEASON = season.active(); _MC.clear()
    if SEASON: print('Dịp đặc biệt:', SEASON['name'])
    try: KC = int(D.get('kcount'))
    except Exception: KC = C
    try: THINK = float(min(12, max(4, float(D.get('think') or THINK))))
    except Exception: pass
    os.makedirs(WORK, exist_ok=True); M.ensure_fonts()
    set_format(want_long(kind, D)); print('Khung hình:', 'ngang (video dài)' if IS_LONG else 'dọc (Reel/Shorts)')
    music.STYLE = KC * 13 + sum(map(ord, kind)) * 7  # mỗi video một cách phối nhạc nền khác nhau
    th = list(M.THEMES[(C * 5) % len(M.THEMES)])
    if th[0] in ('Pacifico.ttf', 'DancingScript.ttf', 'Lobster.ttf', 'Pattaya.ttf'): th[0], th[1] = 'Baloo2.ttf', 700  # chữ đố cần dễ đọc
    if SEASON:  # đổi màu nền, màu nhấn theo dịp
        th[2], th[3], th[6] = season.pick_bg(SEASON, KC * 5 + sum(map(ord, kind)) * 3 + _vn_days())
    out = f'{WORK}/final.mp4'
    cap, cid = {'meo': make_meo, 'odd': make_odd, 'emoji': make_emoji, 'tuan': make_tuan, 'dungsai': make_dungsai, 'quyluat': make_quyluat, 'cups': make_cups, 'thi': make_thi, 'lop': make_lop, 'nhip': make_nhip, 'tienganh': make_tienganh, 'vuatv': make_vuatv, 'thu': make_thu}[kind](th, out, D)
    try: cap = cap.rsplit('\n\n#', 1)[0] + '\n\n' + _hashtags(kind)
    except Exception as e: print('Thẻ lỗi', e)
    if D.get('cta') or kind == 'tuan':  # mỗi tuần một lần ở mỗi loạt: thêm màn kêu gọi theo dõi
        try:
            V = _append_cta(out, th); cid = str(cid) + '+cta'
            head, tags = cap.rsplit('\n\n#', 1); cap = f"{head}\n\n{V['cap']}\n▶️ Đăng ký kênh YouTube Tin Tường TV để xem thêm nhé!\n\n#{tags}"
        except Exception as e: print('CTA lỗi', e)
    if IS_LONG: cid = str(cid) + '+long'
    if SEASON:  # lời chúc theo dịp trong chú thích
        try:
            head, tags = cap.rsplit('\n\n#', 1)
            _st = ['#' + x for x in SEASON['tags'].split()][:2]; tags = ' '.join(('#' + tags).split()[:5 - len(_st)] + _st)[1:]  # dịp lễ: vẫn tối đa 5 thẻ
            cap = f"{head}\n\n{SEASON['emoji']} {SEASON['greet'].rstrip('!')}! · {SEASON['en']}\n\n#{tags}"
        except Exception as e: print('Lời chúc lỗi', e)
    if D.get('q_vi'):  # câu nói vui của ngày đưa vào chú thích
        qs = f"😹 Mèo Vui: “{str(D['q_vi']).strip()}”" + (f"\n🤖 Robot Tây: “{str(D['q_en']).strip()}”" if D.get('q_en') else '')
        head, tags = cap.rsplit('\n\n#', 1); cap = f"{head}\n\n{qs}\n\n#{tags}"
    return out, cap, cid


def main():
    out, cap, cid = build(KIND, C, {'cta': os.environ.get('CTA') == '1'})
    if os.path.exists(out): os.replace(out, f'{WORK}/{KIND}.mp4')
    open(f'{WORK}/{KIND}_caption.txt', 'w', encoding='utf8').write(cap)
    print(cid); print(cap)


if __name__ == '__main__':
    main()
