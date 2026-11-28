# -*- coding: utf-8 -*-
"""Sinh data/vuatv.json cho chuyên mục Vua Tiếng Việt.
KT: câu có đáp án (chính tả, từ dễ nhầm, nghĩa từ, thành ngữ, tìm lỗi sai). SX: xếp lại chữ cái thành từ có nghĩa."""
import json, os, unicodedata, random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CS = [  # (đúng, sai, giải thích, English)
    ('bổ sung', 'bổ xung', '“Bổ sung” viết với S: thêm vào cho đủ.', 'to supplement'),
    ('xuất sắc', 'suất sắc', '“Xuất” là ra, nổi bật hẳn lên: xuất sắc, viết với X.', 'outstanding'),
    ('sơ suất', 'sơ xuất', '“Sơ suất” là thiếu cẩn thận, viết với S.', 'a careless mistake'),
    ('tham quan', 'thăm quan', '“Tham quan” gốc Hán Việt, viết là tham, không phải thăm.', 'sightseeing'),
    ('giản dị', 'dản dị', '“Giản dị” viết với GI.', 'simple and modest'),
    ('dành dụm', 'giành dụm', '“Dành dụm” là tiết kiệm từng chút một, viết với D.', 'to save up'),
    ('chắt chiu', 'trắt chiu', '“Chắt chiu” viết với CH.', 'to save carefully'),
    ('xích mích', 'sích mích', '“Xích mích” viết với X.', 'a quarrel'),
    ('mâu thuẫn', 'mâu thuận', '“Mâu thuẫn” có dấu ngã ở chữ thuẫn.', 'contradiction'),
    ('lãng mạn', 'lãng mạng', '“Lãng mạn” kết thúc bằng N.', 'romantic'),
    ('rộng rãi', 'rộng dãi', '“Rộng rãi” viết với R.', 'spacious and generous'),
    ('trình bày', 'trình bầy', '“Trình bày” có dấu huyền ở chữ bày.', 'to present'),
    ('chỉn chu', 'chỉnh chu', '“Chỉn chu” không có H ở cuối.', 'neat and tidy'),
    ('dễ dàng', 'dễ giàng', '“Dễ dàng” viết với D.', 'easy'),
    ('sắc sảo', 'sắc xảo', '“Sắc sảo” viết với S.', 'sharp and astute'),
    ('rạng rỡ', 'rạng rở', '“Rạng rỡ” có dấu ngã ở chữ rỡ.', 'radiant'),
    ('giấu giếm', 'dấu diếm', '“Giấu giếm” viết với GI.', 'to conceal'),
    ('chia sẻ', 'chia xẻ', '“Chia sẻ” viết với S.', 'to share'),
    ('sửa chữa', 'sữa chữa', '“Sửa chữa” có dấu hỏi ở chữ sửa.', 'to repair'),
    ('trân trọng', 'chân trọng', '“Trân trọng” viết với TR.', 'to value respectfully'),
    ('xuýt xoa', 'suýt soa', '“Xuýt xoa” viết với X.', 'to exclaim in sympathy'),
    ('chững chạc', 'chửng chạc', '“Chững chạc” có dấu ngã ở chữ chững.', 'mature and dignified'),
    ('kiên nhẫn', 'kiên nhẩn', '“Kiên nhẫn” có dấu ngã ở chữ nhẫn.', 'patient'),
    ('nhầm lẫn', 'nhầm lẩn', '“Nhầm lẫn” có dấu ngã ở chữ lẫn.', 'to mix up'),
    ('nghỉ ngơi', 'nghĩ ngơi', '“Nghỉ ngơi” dùng dấu hỏi.', 'to rest'),
    ('sáng suốt', 'sáng xuốt', '“Sáng suốt” viết với S: biết nhìn nhận đúng sai.', 'wise and clear-sighted'),
    ('ngạc nhiên', 'ngạt nhiên', '“Ngạc nhiên” kết thúc bằng C.', 'surprised'),
]

DN = [  # (câu có ___, đúng, sai, giải thích, English)
    ('Cả lớp quyết tâm ___ giải nhất.', 'giành', 'dành', '“Giành” là cố gắng để đạt được; “dành” là để riêng ra.', 'to win'),
    ('Bà ___ chuỗi hạt thành vòng.', 'xâu', 'sâu', '“Xâu” là luồn qua một sợi dây.', 'to string together'),
    ('Mỗi sáng, bé ___ tóc thật gọn.', 'chải', 'trải', '“Chải tóc”; còn “trải chiếu”.', 'to comb'),
    ('Cô giáo ___ tin vui cho cả lớp.', 'truyền', 'chuyền', '“Truyền tin” là đưa tin đi; “chuyền bóng” là đưa qua tay.', 'to pass on news'),
    ('Mèo ___ cá vào góc bếp.', 'giấu', 'dấu', '“Giấu” là cất kín; “dấu” là kí hiệu.', 'to hide'),
    ('Đường về nhà bị ___ vì mưa lớn.', 'tắc', 'tắt', '“Tắc” là nghẽn; “tắt” là ngừng.', 'blocked'),
    ('Buổi sáng, ___ mù phủ kín cánh đồng.', 'sương', 'xương', '“Sương” là hơi nước; “xương” là bộ khung cơ thể.', 'mist'),
    ('Quả xoài trên cây đã ___ vàng.', 'chín', 'chính', '“Chín” là quả đã già; “chính” là quan trọng nhất.', 'ripe'),
    ('Mẹ mua cho em một ___ truyện mới.', 'cuốn', 'cuống', '“Cuốn” dùng cho sách; “cuống” là phần nối quả với cành.', 'a (book) volume'),
    ('Trời đang nắng, ___ nhiên đổ mưa.', 'bỗng', 'bổng', '“Bỗng” nghĩa là đột nhiên.', 'suddenly'),
    ('Bé thích uống ly ___ nóng trước khi ngủ.', 'sữa', 'sửa', '“Sữa” là thức uống; “sửa” là chữa cho đúng.', 'milk'),
    ('Anh ấy thi ___ đại học ngay lần đầu.', 'đỗ', 'đổ', '“Đỗ” là thi đạt; “đổ” là làm rơi, rót ra.', 'to pass an exam'),
    ('Bạn nói rất có ___ phải.', 'lẽ', 'lẻ', '“Có lẽ phải” là có lí; “lẻ” là không chẵn.', 'reason'),
    ('Ông ___ lưng ra ghế nghỉ một lát.', 'ngả', 'ngã', '“Ngả lưng” là nằm xuống nghỉ; “ngã” là bị đổ.', 'to lean back'),
    ('Nước ___ ép mát lạnh ngày hè.', 'mía', 'mỉa', '“Mía” là loại cây ép lấy nước; “mỉa” là nói châm chọc.', 'sugarcane'),
]

NG = [  # (từ, nghĩa đúng, [sai1, sai2], English)
    ('tri ân', 'biết ơn', ['trả thù', 'xin lỗi'], 'to be grateful'),
    ('hiếu thảo', 'kính trọng, chăm sóc cha mẹ', ['thích đi chơi xa', 'hay giận dỗi'], 'filial'),
    ('cần mẫn', 'chăm chỉ, siêng năng', ['chậm chạp', 'hay quên'], 'diligent'),
    ('kiên cường', 'vững vàng, không chịu khuất phục', ['rất dễ nản', 'hay khoe khoang'], 'resilient'),
    ('hào phóng', 'rộng rãi, sẵn lòng cho đi', ['hay so đo', 'khó tính'], 'generous'),
    ('điềm tĩnh', 'bình tĩnh, không nóng vội', ['hay cáu gắt', 'luôn vội vã'], 'calm'),
    ('thao thức', 'trằn trọc, không ngủ được', ['ngủ rất say', 'ngủ gật'], 'to lie awake'),
    ('nao nức', 'háo hức, mong chờ', ['buồn bã', 'sợ hãi'], 'eager'),
    ('bồi hồi', 'xúc động, bâng khuâng trong lòng', ['rất tức giận', 'rất mệt'], 'stirred with emotion'),
    ('đồng cảm', 'cùng chung cảm xúc với người khác', ['thờ ơ', 'ganh tị'], 'empathy'),
    ('tinh tế', 'khéo léo, sâu sắc, nhẹ nhàng', ['thô thiển', 'ồn ào'], 'subtle and refined'),
    ('phồn thịnh', 'đông đúc, giàu có, phát triển', ['nghèo nàn', 'vắng vẻ'], 'prosperous'),
    ('lạc quan', 'luôn nhìn về mặt tốt đẹp', ['hay lo xa', 'hay buồn chán'], 'optimistic'),
    ('tận tuỵ', 'hết lòng vì công việc', ['làm qua loa', 'hay lơ đễnh'], 'devoted'),
    ('thanh bạch', 'trong sạch, giản dị', ['giàu sang', 'hào nhoáng'], 'honest and simple'),
    ('khiêm tốn', 'không khoe khoang, biết mình còn thiếu', ['luôn tự cao', 'hay ba hoa'], 'humble'),
    ('kỳ diệu', 'đẹp lạ lùng, khó tin', ['buồn tẻ', 'tầm thường'], 'marvelous'),
    ('cưu mang', 'đùm bọc, giúp đỡ người khó khăn', ['bỏ rơi', 'trêu chọc'], 'to take in and care for'),
    ('lầm lì', 'ít nói, nét mặt khó đoán', ['rất vui vẻ', 'nói luôn miệng'], 'taciturn'),
]

TN = [  # (vế đầu có ___, từ điền, ý nghĩa, English)
    ('Mưa dầm thấm ___', 'lâu', 'Kiên trì, đều đặn thì hiệu quả sẽ sâu và bền.', 'Steady rain soaks deep: patience pays off.'),
    ('Chân cứng đá ___', 'mềm', 'Kiên trì vượt khó thì việc gì cũng thành.', 'Firm feet make even rock give way.'),
    ('Ếch ngồi đáy ___', 'giếng', 'Hiểu biết hạn hẹp mà tưởng mình giỏi.', 'A frog at the bottom of a well: narrow-minded.'),
    ('Há miệng chờ ___', 'sung', 'Ngồi chờ may mắn mà không chịu làm.', 'Waiting with an open mouth for a fig to fall.'),
    ('Đứng núi này trông núi ___', 'nọ', 'Không biết hài lòng với cái mình đang có.', 'Never satisfied with what you have.'),
    ('Cá không ăn muối cá ___', 'ươn', 'Không nghe lời khuyên thì sẽ hỏng việc.', 'Ignore advice and things go bad.'),
    ('Nuôi ong tay ___', 'áo', 'Giúp đỡ kẻ vô ơn rồi bị hại lại.', 'Raising bees in your sleeve: helping the ungrateful.'),
    ('Đẽo cày giữa ___', 'đường', 'Làm theo mọi ý kiến mà không có chính kiến.', 'Carving a plough by the roadside: following everyone.'),
    ('Chị ngã em ___', 'nâng', 'Anh chị em thương yêu, đỡ đần nhau.', 'When sister falls, little brother lifts her.'),
    ('Lá lành đùm lá ___', 'rách', 'Người khá giả giúp đỡ người khó khăn.', 'Good leaves wrap torn leaves.'),
    ('Gần mực thì đen, gần đèn thì ___', 'rạng', 'Môi trường ảnh hưởng đến con người.', 'Near ink you turn black, near a lamp you shine.'),
    ('Tốt gỗ hơn tốt nước ___', 'sơn', 'Phẩm chất bên trong quan trọng hơn vẻ ngoài.', 'Good wood beats good paint.'),
    ('Không thầy đố mày làm ___', 'nên', 'Nói về vai trò quan trọng của người thầy.', 'Without a teacher you will not succeed.'),
    ('Một con ngựa đau cả tàu bỏ ___', 'cỏ', 'Một người gặp nạn, cả tập thể cùng chia sẻ.', 'When one horse is sick, the whole stable stops eating.'),
    ('Kiến tha lâu cũng đầy ___', 'tổ', 'Chăm chỉ tích góp thì sẽ có nhiều.', 'Ants carrying little by little fill the nest.'),
    ('Cái nết đánh chết cái ___', 'đẹp', 'Tính nết quan trọng hơn nhan sắc.', 'Good character beats good looks.'),
    ('Học ăn, học nói, học gói, học ___', 'mở', 'Phải học cách cư xử và làm việc từ những điều nhỏ.', 'Learn to eat, speak, wrap and open: learn good manners.'),
    ('Ăn cây nào rào cây ___', 'nấy', 'Sống nhờ ai thì biết ơn và bảo vệ người đó.', 'Protect the tree whose fruit you eat.'),
    ('Treo đầu dê bán thịt ___', 'chó', 'Bề ngoài một đằng, bên trong một nẻo.', 'Hang a goat head, sell dog meat: false advertising.'),
    ('Thương người như thể thương ___', 'thân', 'Yêu thương người khác như chính bản thân mình.', 'Love others as you love yourself.'),
    ('Nước chảy đá ___', 'mòn', 'Bền bỉ, kiên trì thì việc khó cũng thành.', 'Flowing water wears down stone.'),
    ('Trứng khôn hơn ___', 'vịt', 'Dùng khi người nhỏ tuổi tỏ vẻ dạy dỗ người lớn.', 'The egg teaching the duck: a youngster lecturing elders.'),
]

LOI = [  # (câu, từ sai, từ đúng, giải thích, English)
    ('Bạn Lan rất sáng xuốt trong mọi việc.', 'xuốt', 'suốt', '“Sáng suốt” viết với S.', 'wise'),
    ('Chúng ta cần bổ xung ý kiến của các bạn.', 'xung', 'sung', '“Bổ sung” viết với S.', 'to supplement'),
    ('Cả nhà thăm quan Văn Miếu vào cuối tuần.', 'thăm', 'tham', '“Tham quan” là đi xem, tìm hiểu.', 'to go sightseeing'),
    ('Cô ấy trình bầy rất tự tin.', 'bầy', 'bày', '“Trình bày” có chữ bày.', 'to present'),
    ('Em phải sữa lại bài làm cho đúng.', 'sữa', 'sửa', '“Sửa” nghĩa là chữa lại cho đúng.', 'to correct'),
    ('Anh ấy luôn chân trọng tình bạn.', 'chân', 'trân', '“Trân trọng” viết với TR.', 'to cherish'),
    ('Bố mẹ sơ xuất để quên chìa khoá.', 'xuất', 'suất', '“Sơ suất” là thiếu cẩn thận.', 'a careless mistake'),
    ('Cuộc sống ở quê thật dản dị.', 'dản', 'giản', '“Giản dị” viết với GI.', 'simple'),
]

SX = [  # (đáp án, chủ đề, English)
    ('thư viện', 'Trường học', 'library'), ('bài tập', 'Trường học', 'homework'), ('sân trường', 'Trường học', 'schoolyard'),
    ('cặp sách', 'Trường học', 'schoolbag'), ('thước kẻ', 'Trường học', 'ruler'), ('bàn học', 'Trường học', 'desk'),
    ('bình minh', 'Thiên nhiên', 'sunrise'), ('hoàng hôn', 'Thiên nhiên', 'sunset'),
    ('thác nước', 'Thiên nhiên', 'waterfall'), 
    ('đại dương', 'Thiên nhiên', 'ocean'), ('bầu trời', 'Thiên nhiên', 'sky'), ('hoa sen', 'Thiên nhiên', 'lotus'),
    
    ('nem rán', 'Món ăn', 'fried spring rolls'),
    
    ('gia đình', 'Cuộc sống', 'family'), ('quê hương', 'Cuộc sống', 'homeland'), ('tình yêu', 'Cuộc sống', 'love'),
    ('hạnh phúc', 'Cuộc sống', 'happiness'), ('nụ cười', 'Cuộc sống', 'smile'), ('ước mơ', 'Cuộc sống', 'dream'), ('bình yên', 'Cuộc sống', 'peace'),
    ('kỹ sư', 'Nghề nghiệp', 'engineer'), ('nông dân', 'Nghề nghiệp', 'farmer'), ('ca sĩ', 'Nghề nghiệp', 'singer'),
    ('phi công', 'Nghề nghiệp', 'pilot'), ('cảnh sát', 'Nghề nghiệp', 'police officer'), ('đầu bếp', 'Nghề nghiệp', 'chef'),
    ('thợ may', 'Nghề nghiệp', 'tailor'), ('giáo viên', 'Nghề nghiệp', 'teacher'),
    ('Hà Nội', 'Địa danh', 'Hanoi'), ('Sài Gòn', 'Địa danh', 'Saigon'), 
    
    ('bàn phím', 'Công nghệ', 'keyboard'),
    ('phần mềm', 'Công nghệ', 'software'), ('màn hình', 'Công nghệ', 'screen'),
    ('phấn trắng', 'Trường học', 'white chalk'), ('lớp học', 'Trường học', 'classroom'), ('sách vở', 'Trường học', 'books and notebooks'),
    ('ánh nắng', 'Thiên nhiên', 'sunlight'), ('bãi biển', 'Thiên nhiên', 'beach'),
    ('hoa đào', 'Thiên nhiên', 'peach blossom'), ('thung lũng', 'Thiên nhiên', 'valley'), ('hạt sương', 'Thiên nhiên', 'dewdrop'), ('mùa thu', 'Thiên nhiên', 'autumn'), ('đồi núi', 'Thiên nhiên', 'hills and mountains'),
    ('bánh bao', 'Món ăn', 'steamed bun'), ('bún riêu', 'Món ăn', 'crab noodle soup'), ('xôi gấc', 'Món ăn', 'red sticky rice'), ('bánh cam', 'Món ăn', 'sesame ball'), ('chè thái', 'Món ăn', 'Thai-style dessert'),
    ('bò kho', 'Món ăn', 'beef stew'), 
    ('luật sư', 'Nghề nghiệp', 'lawyer'), ('thợ điện', 'Nghề nghiệp', 'electrician'), ('nhà báo', 'Nghề nghiệp', 'journalist'), ('diễn viên', 'Nghề nghiệp', 'actor'),
    ('Ninh Bình', 'Địa danh', 'Ninh Binh'), ('Mộc Châu', 'Địa danh', 'Moc Chau'), ('Côn Đảo', 'Địa danh', 'Con Dao islands'), ('Bến Tre', 'Địa danh', 'Ben Tre'),
    ('mật khẩu', 'Công nghệ', 'password'), ('trình duyệt', 'Công nghệ', 'web browser'), ('tải xuống', 'Công nghệ', 'download'), ('đường truyền', 'Công nghệ', 'connection'),
]


def letters(s): return [c for c in unicodedata.normalize('NFC', s.replace(' ', '')).upper()]


def scramble(ans, seed):
    L = letters(ans); r = random.Random(seed)
    for _ in range(200):
        r.shuffle(L)
        if L != letters(ans) and sum(a != b for a, b in zip(L, letters(ans))) >= max(3, len(L) * 0.6): break
    return L


def build():
    kt = []
    for i, (a, w, ex, en) in enumerate(CS): kt.append(dict(id=f'CS{i + 1:02d}', t='cs', q='Từ nào viết ĐÚNG chính tả?', opts=[a, w], a=a, ex=ex, en=en))
    for i, (q, a, w, ex, en) in enumerate(DN): kt.append(dict(id=f'DN{i + 1:02d}', t='dn', q='Điền từ thích hợp: ' + q, opts=[a, w], a=a, ex=ex, en=en))
    for i, (wd, a, ws, en) in enumerate(NG): kt.append(dict(id=f'NG{i + 1:02d}', t='ng', q=f'“{wd}” nghĩa là gì?', opts=[a] + ws, a=a, ex=f'“{wd.capitalize()}” nghĩa là {a}.', en=f'{wd}: {en}'))
    for i, (q, a, ex, en) in enumerate(TN): kt.append(dict(id=f'TN{i + 1:02d}', t='tn', q='Điền từ còn thiếu vào thành ngữ: ' + q, opts=[], a=a, ex=ex, en=en))
    for i, (q, w, a, ex, en) in enumerate(LOI): kt.append(dict(id=f'LS{i + 1:02d}', t='loi', q='Tìm từ viết SAI trong câu: ' + q, opts=[], a=f'{w} → {a}', ex=ex, en=en))
    sx = []
    for i, (a, topic, en) in enumerate(SX):
        sx.append(dict(id=f'SX{i + 1:02d}', t='sx', q='Sắp xếp lại các chữ cái thành từ có nghĩa', topic=topic, n_words=len(a.split()), n_letters=len(letters(a)),
                       letters=scramble(a, 777 + i), a=a, en=en))
    return dict(kt=kt, sx=sx)


if __name__ == '__main__':
    d = build()
    seen = set()
    for x in d['kt']:
        assert x['a'] not in seen or x['t'] == 'tn', x['a']; seen.add(x['a'])
    p = os.path.join(ROOT, 'data', 'vuatv.json')
    json.dump(d, open(p, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print({k: len(v) for k, v in d.items()})
