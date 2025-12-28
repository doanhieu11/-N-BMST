# HỆ THỐNG ĐÁNH GIÁ BẢO MẬT FACE UNLOCK

**Đồ án nghiên cứu và mô phỏng lỗ hổng bảo mật của tính năng mở khóa bằng khuôn mặt trên điện thoại thông minh**

## Mô tả 

Hệ thống cho phép:
- Đăng ký và nhận dạng khuôn mặt real-time
- Phát hiện liveness (phân biệt khuôn mặt thật/giả)
- Mô phỏng 3 loại tấn công phổ biến: **Print Attack** (ảnh in), **Replay Attack** (video), **Mask Attack** (mặt nạ/ảnh che)
- Đánh giá bảo mật định lượng: Accuracy, FAR (False Acceptance Rate), FRR (False Rejection Rate), thời gian xác thực
- Xuất báo cáo chi tiết dưới dạng console, JSON và CSV

## Yêu cầu hệ thống

- **Hệ điều hành**: Windows 10/11
- **Python**: phiên bản **3.11.x**
**Không dùng Python 3.12+** vì OpenCV-contrib chưa hỗ trợ đầy đủ
- **Webcam**: camera laptop hoặc camera ngoài


## Cài đặt và thiết lập 

### Bước 1: Tải và cài Python 3.11

1. Truy cập: https://www.python.org/downloads/release/python-3119/
2. Tải **Windows installer (64-bit)**: `python-3.11.9-amd64.exe`
3. Chạy file cài đặt:
   - **Bắt buộc tick** “Add python.exe to PATH”
   - Chọn “Install for all users” nếu có thể
4. Sau khi cài xong, mở **Command Prompt** hoặc **PowerShell** mới → gõ:
   ```bash
   python --version
   
### Bước 2: Tải source code dự án

Tải toàn bộ thư mục dự án (zip hoặc clone từ Git).
Giải nén vào một thư mục, ví dụ:
C:\DO_AN_BAO_MAT_NHAN_DANG_KHUON_MAT

### Bước 3: Tạo Virtual Environment (venv) 

Mở PowerShell/Command Prompt, di chuyển đến thư mục dự án:
cd "C:\DO_AN_BAO_MAT_NHAN_DANG_KHUON_MAT"
Tạo venv:
python -m venv venv
Kích hoạt venv:

Windows (PowerShell):Bash.\venv\Scripts\Activate.ps1(Nếu lỗi Execution Policy, chạy trước: Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser)
Windows (Command Prompt):Bashvenv\Scripts\activate.bat
Linux/macOS:Bash 
source venv/bin/activate

→ Khi kích hoạt thành công, dòng lệnh sẽ hiện (venv) ở đầu:
text(venv) PS C:\DO_AN_BAO_MAT_NHAN_DANG_KHUON_MAT>
### Bước 4: Cài đặt các thư viện cần thiết (trong venv)
Khi đang ở trạng thái (venv), chạy:
Bash pip install --upgrade pip
pip install -r requirements.txt
Hoặc cài thủ công:
Bash pip install opencv-python opencv-contrib-python numpy pandas
### Bước 5: Kiểm tra cài đặt thành công
Trong cùng terminal (đang có (venv)), chạy:
Bash python -c "import cv2; print('OpenCV version:', cv2.__version__)"
Nếu hiện ra phiên bản (→ Thành công!

