/** Sống vui mỗi ngày - Apps Script (bản 2: gameshow Mèo Vui + Robot Tây).
 *  Lấy nội dung từ Google Sheet, mỗi ngày 4 tin theo giờ, gọi GitHub Actions dựng và đăng Reel.
 *  Script Properties: GH_TOKEN (thầy tự nhập), PAGE_ID. Script gắn trực tiếp trong Google Sheet dữ liệu.
 *  Các tab: CAU_DO (câu đố + câu Robot đoán sai), EMOJI (đuổi hình bắt chữ), CAU_NOI (câu nói vui, đưa vào chú thích).
 *  Thêm/sửa/xoá dòng thoải mái; bỏ tích cột "Dùng" = tạm không đăng; bot luôn chọn dòng có "Số lần đã đăng" thấp nhất.
 *  Cột "Mùa" (dd/MM-dd/MM, ví dụ 19/11-20/11): dòng đó chỉ đăng trong khoảng ngày ấy và được ưu tiên đăng trước.
 *  Lịch tuần 30 tin: Thứ 2-6 mỗi ngày 4 tin, Thứ 7 và Chủ nhật mỗi ngày 5 tin. 7 loạt (Tìm emoji khác biệt, 10 giây tiếng Anh, Mèo đố, Quy luật nào đây, Đúng hay sai, Đuổi hình bắt chữ, Vua Tiếng Việt) xoay vòng liên tục theo thứ tự tin. Mỗi tin cũng được đăng vào Tin (Story). */
var CFG = {
  GH_REPO: 'tuongspithue/song-vui-moi-ngay',
  WEEKDAY_TIMES: [[7, 30], [11, 45], [14, 0], [16, 30], [19, 30], [21, 0]],   // 3 mốc chính (11:45, 16:30, 19:30) + 3 mốc dự phòng 7:30, 14:00, 21:00 cho loạt đang tắt
  WEEKEND_TIMES: [[7, 30], [11, 45], [14, 0], [16, 30], [19, 30], [21, 0]],
  WEEK_PLAN: [
    ['tienganh', 'thi', 'quyluat', 'odd', 'emoji', 'vuatv'],
    ['dungsai', 'lop', 'tienganh', 'meo', 'emoji', 'cups'],
    ['quyluat', 'thi', 'vuatv', 'odd', 'emoji', 'dungsai'],
    ['tienganh', 'lop', 'cups', 'meo', 'emoji', 'quyluat'],
    ['vuatv', 'thi', 'dungsai', 'odd', 'emoji', 'tienganh'],
    ['cups', 'lop', 'quyluat', 'odd', 'emoji', 'tienganh'],
    ['vuatv', 'thi', 'dungsai', 'meo', 'emoji', 'cups']
  ],   // mốc 7:30/14:00/21:00 dành cho loạt đang tắt: bật ở bảng điều khiển là tự đăng, không đụng 3 mốc chính (khớp reel/show.py)
