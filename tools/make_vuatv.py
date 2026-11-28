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

# ---------------------------------------------------------------- Đợt 2 (29/11): thêm vốn từ và câu hỏi
CS.extend([
    ('gọn gàng', 'gọn dàng', '“Gọn gàng” viết với G: gàng.', 'neat and tidy'),
    ('dí dỏm', 'gií dỏm', '“Dí dỏm” viết với D.', 'witty'),
    ('ngoan ngoãn', 'ngoan ngoản', '“Ngoan ngoãn” có dấu ngã ở chữ ngoãn.', 'well-behaved'),
    ('cẩn thận', 'cẫn thận', '“Cẩn thận” có dấu hỏi ở chữ cẩn.', 'careful'),
    ('khoan dung', 'khoang dung', '“Khoan dung” viết với N ở cuối chữ khoan.', 'tolerant'),
    ('vội vàng', 'vội vàn', '“Vội vàng” kết thúc bằng NG ở chữ vàng.', 'hurried'),
    ('thanh thản', 'thanh thãn', '“Thanh thản” có dấu hỏi ở chữ thản.', 'at ease'),
    ('rón rén', 'dón dén', '“Rón rén” viết với R.', 'tiptoeing'),
    ('xoay xở', 'xoay sở', '“Xoay xở” viết với X.', 'to manage somehow'),
    ('sẵn sàng', 'sẳn sàng', '“Sẵn sàng” có dấu ngã ở chữ sẵn.', 'ready'),
    ('lộng lẫy', 'lộng lẩy', '“Lộng lẫy” có dấu ngã ở chữ lẫy.', 'splendid'),
    ('mải mê', 'mãi mê', '“Mải mê” là say sưa làm một việc, dùng dấu hỏi.', 'absorbed'),
    ('hồ hởi', 'hồ hỡi', '“Hồ hởi” có dấu hỏi ở chữ hởi.', 'enthusiastic'),
    ('chuẩn bị', 'chuẫn bị', '“Chuẩn bị” có dấu hỏi ở chữ chuẩn.', 'to prepare'),
    ('bàng hoàng', 'bàn hoàng', '“Bàng hoàng” kết thúc bằng NG ở chữ bàng.', 'stunned'),
    ('xa xỉ', 'xa sỉ', '“Xa xỉ” viết với X.', 'luxurious'),
])
DN.extend([
    ('Bức tường ___ ngang lối đi.', 'chắn', 'chắc', '“Chắn” là ngăn lại; “chắc” là vững bền.', 'to block'),
    ('Mẹ ___ em đi ngủ sớm.', 'bảo', 'bão', '“Bảo” là nói cho biết; “bão” là cơn gió lớn.', 'to tell'),
    ('Em ___ ra một cách giải rất hay.', 'nghĩ', 'nghỉ', '“Nghĩ” là suy nghĩ; “nghỉ” là ngừng làm việc.', 'to think'),
    ('Bạn Nam ___ tranh rất đẹp.', 'vẽ', 'vẻ', '“Vẽ” là tạo hình bằng nét; “vẻ” là dáng bề ngoài.', 'to draw'),
    ('Em ___ cửa sổ cho phòng thoáng.', 'mở', 'mỡ', '“Mở” là làm cho thông ra; “mỡ” là chất béo.', 'to open'),
    ('Chiếc cặp này đã rất ___.', 'cũ', 'củ', '“Cũ” là không còn mới; “củ” là phần rễ, thân phình ra của cây.', 'old'),
    ('Em ___ làm xong bài tập.', 'đã', 'đá', '“Đã” chỉ việc hoàn thành; “đá” là hòn đá hoặc hành động đá.', 'already'),
    ('Em ghi bài vào ___ tay.', 'sổ', 'số', '“Sổ” là vở ghi chép; “số” là con số.', 'notebook'),
])
NG.extend([
    ('mênh mông', 'rộng lớn, bao la, nhìn không thấy bờ', ['chật hẹp', 'nhỏ xíu'], 'vast'),
    ('thanh thản', 'nhẹ nhõm, không còn lo nghĩ', ['bồn chồn', 'giận dữ'], 'at ease'),
    ('chu đáo', 'cẩn thận, quan tâm đến từng việc nhỏ', ['cẩu thả', 'vội vàng'], 'thoughtful'),
    ('bao dung', 'rộng lượng, sẵn sàng tha thứ', ['hay trách móc', 'hẹp hòi'], 'forgiving'),
    ('lanh lợi', 'nhanh nhẹn, thông minh', ['chậm chạp', 'lúng túng'], 'bright and quick'),
    ('ngưỡng mộ', 'kính phục và yêu mến', ['coi thường', 'ghen ghét'], 'to admire'),
    ('trầm tư', 'im lặng suy nghĩ sâu xa', ['cười đùa ầm ĩ', 'la hét'], 'pensive'),
    ('tất bật', 'bận rộn, vội vã', ['rảnh rang', 'thong thả'], 'busy and hurried'),
    ('thân thương', 'gần gũi, đầy tình cảm', ['xa lạ', 'lạnh nhạt'], 'dear'),
    ('mộc mạc', 'giản dị, chân chất, không cầu kỳ', ['cầu kỳ', 'sang trọng'], 'rustic and simple'),
    ('nghị lực', 'sức mạnh tinh thần để vượt khó', ['sự lười biếng', 'nỗi sợ hãi'], 'willpower'),
])
TN.extend([
    ('Đi một ngày đàng, học một sàng ___', 'khôn', 'Đi nhiều, thấy nhiều thì học được nhiều điều hay.', 'Travel a day, learn a basketful of wisdom.'),
    ('Uống nước nhớ ___', 'nguồn', 'Nhớ ơn người đã tạo nên thành quả cho mình.', 'When you drink water, remember its source.'),
    ('Thua keo này bày keo ___', 'khác', 'Thất bại không nản, cố gắng làm lại.', 'Lose this round, try another.'),
    ('Tiên học lễ, hậu học ___', 'văn', 'Học cách làm người trước rồi mới học kiến thức.', 'Manners first, then knowledge.'),
    ('Có mới nới ___', 'cũ', 'Có cái mới thì quên cái cũ.', 'Out with the old when the new arrives.'),
    ('Mật ngọt chết ___', 'ruồi', 'Lời ngon ngọt dễ đưa đến tai hại.', 'Sweet honey kills the fly.'),
    ('Qua cầu rút ___', 'ván', 'Việc xong là quên người đã giúp mình.', 'Pull up the plank after crossing the bridge.'),
    ('Chớ thấy sóng cả mà ngã tay ___', 'chèo', 'Gặp khó khăn lớn cũng đừng nản lòng.', 'Do not drop the oar at the sight of big waves.'),
    ('Công cha như núi Thái ___', 'Sơn', 'Công lao của cha lớn như núi.', 'A father’s merit is like Mount Thai Son.'),
    ('Nói có sách, mách có ___', 'chứng', 'Nói điều gì cũng phải có bằng chứng.', 'Speak with books, report with proof.'),
    ('Ăn bữa nay lo bữa ___', 'mai', 'Phải biết lo xa, tính trước.', 'Eat today, worry about tomorrow.'),
])
LOI.extend([
    ('Anh ấy rất kiên nhẩn chờ đợi.', 'nhẩn', 'nhẫn', '“Kiên nhẫn” có dấu ngã.', 'patient'),
    ('Bạn ấy luôn chia xẻ đồ chơi với em.', 'xẻ', 'sẻ', '“Chia sẻ” viết với S, dấu hỏi.', 'to share'),
    ('Cả lớp rất ngạt nhiên khi nghe tin.', 'ngạt', 'ngạc', '“Ngạc nhiên” kết thúc bằng C.', 'surprised'),
    ('Chúng em nhầm lẩn hai bài toán này.', 'lẩn', 'lẫn', '“Nhầm lẫn” có dấu ngã.', 'to mix up'),
    ('Chị ấy mặc chiếc áo dài rất lộng lẩy.', 'lẩy', 'lẫy', '“Lộng lẫy” có dấu ngã.', 'splendid'),
    ('Cậu bé xoay sở mãi mới mở được hộp.', 'sở', 'xở', '“Xoay xở” viết với X.', 'to manage'),
    ('Bạn Hà cố gắng giành dụm tiền mua sách.', 'giành', 'dành', '“Dành dụm” viết với D.', 'to save up'),
])
NN = [  # (từ, 'trái nghĩa'|'đồng nghĩa', đáp án, [sai1, sai2], English)
    ('siêng năng', 'trái nghĩa', 'lười biếng', ['chăm chỉ', 'cần mẫn'], 'lazy'),
    ('dũng cảm', 'trái nghĩa', 'hèn nhát', ['gan dạ', 'can đảm'], 'cowardly'),
    ('hào phóng', 'trái nghĩa', 'keo kiệt', ['rộng rãi', 'phóng khoáng'], 'stingy'),
    ('thật thà', 'trái nghĩa', 'gian dối', ['ngay thẳng', 'chân thật'], 'dishonest'),
    ('lạc quan', 'trái nghĩa', 'bi quan', ['vui vẻ', 'yêu đời'], 'pessimistic'),
    ('khiêm tốn', 'trái nghĩa', 'kiêu ngạo', ['giản dị', 'nhún nhường'], 'arrogant'),
    ('tiết kiệm', 'trái nghĩa', 'lãng phí', ['dành dụm', 'chắt chiu'], 'wasteful'),
    ('minh bạch', 'trái nghĩa', 'mập mờ', ['rõ ràng', 'công khai'], 'vague, opaque'),
    ('chăm chỉ', 'đồng nghĩa', 'cần cù', ['lười nhác', 'chểnh mảng'], 'hard-working'),
    ('dũng cảm', 'đồng nghĩa', 'gan dạ', ['nhút nhát', 'rụt rè'], 'brave'),
    ('thông minh', 'đồng nghĩa', 'sáng dạ', ['đần độn', 'chậm hiểu'], 'bright'),
    ('quê hương', 'đồng nghĩa', 'cố hương', ['xứ người', 'chân trời'], 'homeland'),
    ('to lớn', 'đồng nghĩa', 'khổng lồ', ['bé xíu', 'nhỏ nhắn'], 'huge'),
    ('tuyệt vời', 'đồng nghĩa', 'tuyệt diệu', ['tồi tệ', 'tầm thường'], 'wonderful'),
    ('nhanh nhẹn', 'đồng nghĩa', 'lanh lẹ', ['chậm rãi', 'ì ạch'], 'agile'),
    ('buồn', 'đồng nghĩa', 'sầu', ['hớn hở', 'phấn khởi'], 'sad'),
]
SX.extend([
    ('thầy cô', 'Trường học', 'teachers'), ('phòng học', 'Trường học', 'classroom'), ('tập đọc', 'Trường học', 'reading practice'),
    ('ngọn núi', 'Thiên nhiên', 'mountain peak'), ('con suối', 'Thiên nhiên', 'stream'), ('đám mây', 'Thiên nhiên', 'cloud'), ('tia nắng', 'Thiên nhiên', 'sunbeam'),
    ('bông hoa', 'Thiên nhiên', 'flower'), ('ánh trăng', 'Thiên nhiên', 'moonlight'), ('cơn bão', 'Thiên nhiên', 'storm'), ('vườn cây', 'Thiên nhiên', 'orchard'),
    ('bờ biển', 'Thiên nhiên', 'coast'), ('rừng xanh', 'Thiên nhiên', 'green forest'),
    ('bún bò', 'Món ăn', 'beef noodle soup'), ('bánh tráng', 'Món ăn', 'rice paper'), ('chè chuối', 'Món ăn', 'banana dessert'), ('cháo gà', 'Món ăn', 'chicken porridge'),
    ('bánh tét', 'Món ăn', 'cylindrical sticky rice cake'), ('nước mía', 'Món ăn', 'sugarcane juice'), ('sinh tố', 'Món ăn', 'smoothie'), ('trà sữa', 'Món ăn', 'milk tea'),
    ('bánh flan', 'Món ăn', 'caramel flan'), ('cơm cháy', 'Món ăn', 'crispy rice'),
    ('niềm vui', 'Cuộc sống', 'joy'), ('tuổi thơ', 'Cuộc sống', 'childhood'), ('kỷ niệm', 'Cuộc sống', 'memory'), ('tình thương', 'Cuộc sống', 'compassion'),
    ('bạn thân', 'Cuộc sống', 'close friend'), ('mái nhà', 'Cuộc sống', 'roof, home'), ('hy vọng', 'Cuộc sống', 'hope'), ('may mắn', 'Cuộc sống', 'luck'), ('sức khoẻ', 'Cuộc sống', 'health'),
    ('thợ xây', 'Nghề nghiệp', 'builder'), ('tài xế', 'Nghề nghiệp', 'driver'), ('nhạc sĩ', 'Nghề nghiệp', 'composer'), ('hoạ sĩ', 'Nghề nghiệp', 'painter'), ('phóng viên', 'Nghề nghiệp', 'reporter'),
    ('Vũng Tàu', 'Địa danh', 'Vung Tau'), ('Quy Nhơn', 'Địa danh', 'Quy Nhon'), ('Lạng Sơn', 'Địa danh', 'Lang Son'), ('Điện Biên', 'Địa danh', 'Dien Bien'),
    ('Hà Giang', 'Địa danh', 'Ha Giang'), ('Gia Lai', 'Địa danh', 'Gia Lai'), ('Tây Ninh', 'Địa danh', 'Tay Ninh'), ('An Giang', 'Địa danh', 'An Giang'),
    ('ổ cứng', 'Công nghệ', 'hard drive'), ('bộ nhớ', 'Công nghệ', 'memory'), ('tệp tin', 'Công nghệ', 'file'), ('thư mục', 'Công nghệ', 'folder'),
    ('tin nhắn', 'Công nghệ', 'message'), ('ứng dụng', 'Công nghệ', 'application'),
])

# Làm sạch: mỗi từ chỉ xuất hiện ở MỘT dạng câu hỏi (tránh hỏi cùng một từ nhiều lần)
LOI[:] = [  # (câu, từ sai, từ đúng, giải thích, English)
    ('Bạn Lan luôn nhiệt tình giúp đở bạn bè.', 'đở', 'đỡ', '“Giúp đỡ” có dấu ngã ở chữ đỡ.', 'to help'),
    ('Trời mưa nên đường rất trơn chượt.', 'chượt', 'trượt', '“Trơn trượt” viết với TR.', 'slippery'),
    ('Cô giáo rất nghiêm khắc nhưng luôn công bàng.', 'bàng', 'bằng', '“Công bằng” kết thúc bằng NG ở chữ bằng.', 'fair'),
    ('Bố mẹ rất hảnh diện về con.', 'hảnh', 'hãnh', '“Hãnh diện” có dấu ngã.', 'proud'),
    ('Dòng sông uốn lượng quanh làng.', 'lượng', 'lượn', '“Uốn lượn” kết thúc bằng N.', 'to wind'),
    ('Cô bé dụt dè đứng sau lưng mẹ.', 'dụt dè', 'rụt rè', '“Rụt rè” viết với R.', 'shy'),
    ('Chúng ta cần giữ dìn vệ sinh chung.', 'dìn', 'gìn', '“Giữ gìn” viết với GI.', 'to preserve'),
    ('Mùa xuân, hoa nở rực rở khắp vườn.', 'rở', 'rỡ', '“Rực rỡ” có dấu ngã ở chữ rỡ.', 'bright'),
    ('Sân trường tràn ngập tiếng cười nói rôm rã.', 'rã', 'rả', '“Rôm rả” có dấu hỏi.', 'lively'),
]
NN[:] = [x for x in NN if x[0] not in ('lạc quan', 'khiêm tốn', 'hào phóng', 'dũng cảm')] + [
    ('vui vẻ', 'trái nghĩa', 'ủ rũ', ['hớn hở', 'tươi tỉnh'], 'gloomy'),
    ('cao thượng', 'trái nghĩa', 'hèn hạ', ['độ lượng', 'cao quý'], 'base, mean'),
    ('gan dạ', 'đồng nghĩa', 'can trường', ['nhút nhát', 'rụt rè'], 'brave'),
]
NG[:] = [x for x in NG if x[0] not in ('thanh thản',)]

_keep = ('Gần mực', 'Kiến tha', 'Cái nết', 'Học ăn', 'Ăn cây', 'Treo đầu dê', 'Thương người', 'Trứng khôn', 'Thua keo', 'Tiên học', 'Có mới', 'Nói có sách', 'Ăn bữa nay')
TN[:] = [x for x in TN if x[0].startswith(_keep)] + [
    ('Chó treo mèo ___', 'đậy', 'Phải cất giữ cẩn thận, tránh bị lấy mất.', 'Hang it from the dog, cover it from the cat: keep things safe.'),
    ('Gieo gió gặt ___', 'bão', 'Làm điều xấu sẽ nhận hậu quả nặng nề hơn.', 'Sow the wind, reap the whirlwind.'),
    ('Nhập gia tuỳ ___', 'tục', 'Đến nơi nào thì theo phong tục nơi ấy.', 'When in a new place, follow its customs.'),
    ('Uốn cây từ thuở còn ___', 'non', 'Dạy dỗ con người phải bắt đầu từ nhỏ.', 'Bend the tree while it is young.'),
    ('Thùng rỗng kêu ___', 'to', 'Người ít hiểu biết thường hay nói nhiều.', 'An empty barrel makes the loudest noise.'),
    ('Cháy nhà ra mặt ___', 'chuột', 'Sự thật mới lộ rõ khi xảy ra việc lớn.', 'The fire reveals the rat.'),
    ('Gừng càng già càng ___', 'cay', 'Người càng từng trải càng giỏi dặn.', 'The older the ginger, the spicier.'),
    ('Nước đến chân mới ___', 'nhảy', 'Chỉ lo khi việc đã sát bên mới tìm cách.', 'Jumping only when the water reaches your feet.'),
    ('Chuột sa chĩnh ___', 'gạo', 'Gặp may mắn, được hưởng sung sướng.', 'A mouse falling into a rice jar: a stroke of luck.'),
    ('Lửa thử vàng, gian nan thử ___', 'sức', 'Khó khăn mới thử thách được con người.', 'Fire tests gold, hardship tests strength.'),
    ('Cây ngay không sợ chết ___', 'đứng', 'Người ngay thẳng không sợ điều tiếng.', 'A straight tree fears no standing death.'),
    ('Một điều nhịn, chín điều ___', 'lành', 'Biết nhường nhịn thì mọi việc đều tốt đẹp.', 'One act of patience brings nine good things.'),
    ('Được voi đòi ___', 'tiên', 'Tham lam, không biết thế nào là đủ.', 'Given an elephant, asking for a fairy.'),
    ('Rượu nhạt uống lắm cũng ___', 'say', 'Việc nhỏ lặp lại nhiều lần cũng có tác dụng lớn.', 'Even weak wine intoxicates when drunk a lot.'),
    ('Chim có tổ, người có ___', 'tông', 'Con người phải biết nguồn gốc của mình.', 'Birds have nests, people have ancestors.'),
    ('Ăn nên làm ___', 'ra', 'Làm ăn phát đạt, có kết quả tốt.', 'To prosper in business.'),
    ('Mưa thuận gió ___', 'hoà', 'Thời tiết thuận lợi, mùa màng tốt tươi.', 'Favourable rain and wind.'),
    ('Hữu xạ tự nhiên ___', 'hương', 'Người có tài đức tự khắc được mọi người biết đến.', 'A fragrant flower needs no advertising.'),
]
_dropsx = ('đám mây', 'cháo gà', 'bánh tét', 'nước mía', 'bánh flan', 'niềm vui')
SX[:] = [x for x in SX if x[0] not in _dropsx] + [
    ('ráng chiều', 'Thiên nhiên', 'evening glow'), ('sương mai', 'Thiên nhiên', 'morning dew'), ('bánh bột lọc', 'Món ăn', 'tapioca dumpling'),
    ('xôi lạc', 'Món ăn', 'peanut sticky rice'), ('cá kho', 'Món ăn', 'braised fish'), ('canh bí', 'Món ăn', 'squash soup'),
    ('niềm tin', 'Cuộc sống', 'trust'), ('lòng biết ơn', 'Cuộc sống', 'gratitude'),
]

_drop_tn = ('Chó treo', 'Gieo gió', 'Nhập gia', 'Thùng rỗng', 'Cháy nhà', 'Nước đến chân', 'Chuột sa', 'Cây ngay', 'Mưa thuận')
TN[:] = [x for x in TN if not x[0].startswith(_drop_tn)] + [
    ('Cá lớn nuốt cá ___', 'bé', 'Kẻ mạnh hiếp đáp kẻ yếu.', 'Big fish eat small fish.'),
    ('Ăn ốc nói ___', 'mò', 'Nói điều không có căn cứ.', 'To speak without evidence.'),
    ('Tay làm hàm ___', 'nhai', 'Có làm việc thì mới có ăn.', 'The hand works, the jaw chews: no work, no food.'),
    ('Sông có khúc, người có ___', 'lúc', 'Ai cũng có lúc thăng, lúc trầm.', 'Rivers have bends, people have ups and downs.'),
    ('Nhiều thầy thối ___', 'ma', 'Nhiều người cùng can thiệp thì dễ hỏng việc.', 'Too many masters spoil the funeral.'),
    ('Bán anh em xa, mua láng giềng ___', 'gần', 'Hàng xóm gần gũi quan trọng hơn họ hàng ở xa.', 'Trade distant kin for a near neighbour.'),
    ('Thắt lưng buộc ___', 'bụng', 'Sống tiết kiệm, chi tiêu chặt chẽ.', 'To tighten the belt.'),
    ('Mèo khen mèo dài ___', 'đuôi', 'Người hay tự khen mình.', 'The cat praises its own long tail.'),
    ('Mất bò mới lo làm ___', 'chuồng', 'Việc xảy ra rồi mới lo phòng ngừa.', 'Building the stable after the ox is lost.'),
    ('Cái khó ló cái ___', 'khôn', 'Khó khăn khiến con người nghĩ ra cách hay.', 'Hardship sharpens the mind.'),
    ('Đi đêm lắm có ngày gặp ___', 'ma', 'Làm điều xấu lâu ngày sẽ bị lộ.', 'Walk at night often enough and you meet a ghost.'),
    ('Nói ngọt lọt tận ___', 'xương', 'Lời nói dịu dàng có sức thuyết phục lớn.', 'Sweet words reach to the bone.'),
    ('Ở bầu thì tròn, ở ống thì ___', 'dài', 'Con người dễ thích nghi theo hoàn cảnh sống.', 'In a gourd it is round, in a tube it is long.'),
    ('Nồi nào úp vung ___', 'nấy', 'Người nào thường hợp với người ấy.', 'Every pot finds its lid.'),
    ('Máu chảy ruột ___', 'mềm', 'Người ruột thịt luôn thương xót nhau.', 'Blood flows, the heart softens.'),
]

TN[:] = [x for x in TN if not x[0].startswith(('Cá lớn', 'Tay làm', 'Mất bò'))]
SX[:] = [x for x in SX if x[0] != 'cá kho']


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
    for i, (wd, k, a, ws, en) in enumerate(NN): kt.append(dict(id=f'NN{i + 1:02d}', t='nn', q=f'Từ nào {k} với “{wd}”?', opts=[a] + ws, a=a, ex=f'“{wd.capitalize()}” {k} với “{a}”.', en=f'{a}: {en}'))
    for i, (q, w, a, ex, en) in enumerate(LOI): kt.append(dict(id=f'LS{i + 1:02d}', t='loi', q='Tìm từ viết SAI trong câu: ' + q, opts=[], a=f'{w} → {a}', ex=ex, en=en))
    sx = []
    for i, (a, topic, en) in enumerate(SX):
        sx.append(dict(id=f'SX{i + 1:02d}', t='sx', q='Sắp xếp lại các chữ cái thành từ có nghĩa', topic=topic, n_words=len(a.split()), n_letters=len(letters(a)),
                       letters=scramble(a, 777 + i), a=a, en=en))
    return dict(kt=kt, sx=sx)


if __name__ == '__main__':
    d = build()
    import collections
    dup = [k for k, v in collections.Counter(x['a'] for x in d['kt'] if x['t'] != 'tn').items() if v > 1]
    assert not dup, dup
    p = os.path.join(ROOT, 'data', 'vuatv.json')
    json.dump(d, open(p, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print({k: len(v) for k, v in d.items()})
