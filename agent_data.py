import telebot
import google.generativeai as genai
from vnstock.ui import Market
from datetime import datetime, timedelta

# =====================================================================
# 1. CẤU HÌNH CÁC CHÌA KHÓA API (Thay thông tin của cậu vào đây)
# =====================================================================
TELEGRAM_TOKEN = "8913970:"
GEMINI_API_KEY = "AQ."

# Cấu hình bộ não Gemini AI
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash') # Bản flash chạy cực nhanh và tiết kiệm

# Khởi tạo kết nối Telegram và Thị trường
bot = telebot.TeleBot(TELEGRAM_TOKEN)
mkt = Market()

# =====================================================================
# 2. HÀM XỬ LÝ DỮ LIỆU VÀ GỌI AI PHÂN TÍCH
# =====================================================================
def generate_market_report():
    try:
        # Tự động lấy ngày hiện tại và lùi lại 10 ngày để đảm bảo có đủ phiên giao dịch
        today_str = datetime.now().strftime("%Y-%m-%d")
        start_str = (datetime.now() - timedelta(days=10)).strftime("%Y-%m-%d")
        
        # 1. Kéo dữ liệu VN-Index
        vnindex_df = mkt.index("VNINDEX").ohlcv(start=start_str, end=today_str)
        # Ép bảng dữ liệu thành dạng chữ (Text) để AI có thể đọc được
        vnindex_text = vnindex_df.tail(5).to_string() 
        
        # 2. Kéo thêm dữ liệu một mã trụ cột (ví dụ HPG) để làm mẫu
        hpg_df = mkt.equity("HPG").ohlcv(start=start_str, end=today_str)
        hpg_text = hpg_df.tail(5).to_string()

        # 3. Tạo "Lời gọi" (Prompt) tinh tế cho Gemini
        prompt = f"""
        Bạn là một chuyên gia phân tích chứng khoán cấp cao tại thị trường Việt Nam.
        Dưới đây là dữ liệu OHLCV của chỉ số VN-Index và cổ phiếu quốc dân HPG trong 5 phiên gần nhất:

        --- DỮ LIỆU VN-INDEX ---
        {vnindex_text}

        --- DỮ LIỆU HPG ---
        {hpg_text}

        Nhiệm vụ của bạn:
        1. Phân tích xu hướng ngắn hạn của VN-Index (Điểm số tăng hay giảm, biến động mạnh hay yếu?).
        2. Nhận định về Thanh khoản (Volume) xem dòng tiền đang vào hay rút ra.
        3. Đưa ra nhận định nhanh về mã HPG dựa trên bảng giá.
        4. Đưa ra 3 lời khuyên hành động cho nhà đầu tư trong phiên tiếp theo.

        Yêu cầu trình bày: Viết bằng tiếng Việt. Nội dung ngắn gọn, súc tích, chia nhóm rõ ràng. Dùng các icon (🟢, 🔴, ⚠️) để dễ đọc. Sử dụng định dạng Markdown (bôi đậm, gạch đầu dòng) phù hợp để hiển thị đẹp mắt trên Telegram.
        """
        
        # 4. Gửi cho Gemini suy luận
        print("🧠 Đang nhờ Gemini phân tích dữ liệu...")
        response = model.generate_content(prompt)
        return response.text

    except Exception as e:
        return f"❌ Agent gặp lỗi khi quét thị trường: {str(e)}"

# =====================================================================
# 3. LẬP TRÌNH CÁC LỆNH TƯƠNG TÁC TRÊN TELEGRAM
# =====================================================================

# Phản hồi khi cậu gõ /start hoặc /help
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    welcome_text = (
        "🤖 *Chào mừng cậu đến với VN-Index AI Agent!*\n\n"
        "Tớ là trợ lý ảo chuyên theo dõi thị trường tài chính Việt Nam.\n"
        "👉 Hãy gõ lệnh `/report` để tớ quét dữ liệu và lập báo cáo phân tích thị trường mới nhất cho cậu nhé!"
    )
    bot.reply_to(message, welcome_text, parse_mode="Markdown")

# Phản hồi và xử lý khi cậu gõ /report
@bot.message_handler(commands=['report'])
def send_report(message):
    # Thông báo cho người dùng biết agent đang làm việc
    bot.reply_to(message, "⏳ Chờ tớ quét bảng điện và phân tích tí nhé...")
    
    # Chạy hàm lấy dữ liệu + AI
    report_content = generate_market_report()
    
    # Bắn báo cáo về Telegram cho cậu
    bot.send_message(message.chat.id, report_content, parse_mode="Markdown")

# Đóng lệnh chạy Bot liên tục để lắng nghe tin nhắn từ cậu
print("🚀 Agent đã kích hoạt thành công! Đang lắng nghe lệnh trên Telegram...")
bot.infinity_polling()



adu t làm được rồi hì hì
đèo mẹ đẳng cấp vai lin
