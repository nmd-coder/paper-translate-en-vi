# VietScholar

Skill cho AI agent dịch bài báo khoa học và tài liệu PDF từ tiếng Anh sang tiếng Việt. Trong Codex, gọi `$translate-paper-en-vi` từ workspace đang mở, rồi đính kèm PDF hoặc cung cấp đường dẫn đến file.

VietScholar phát triển từ Luka-Loop. Luka-Loop gốc hướng dẫn mở bộ công cụ như một workspace dịch riêng và đã có các skill theo dự án. VietScholar đóng gói quy trình thành một skill cài độc lập, tự tạo thư mục tạm cho từng lượt dịch trong workspace hiện tại và bổ sung chế độ sửa văn bản trực tiếp trên PDF gốc.

Chế độ giữ bố cục thay văn bản ngay trên các trang PDF gốc. Agent dịch nội dung theo từng vùng, sau đó trình dàn trang dùng tọa độ đã duyệt để xuất PDF có thể chọn chữ và bản xem trước HTML offline. Hình và công thức được bảo vệ theo vùng. Nhãn tiếng Việt cho hình có thể đặt gần chú thích, còn nhãn bảng có thể dịch trong chính ô gốc.

## Cài đặt trên Windows

Cần PowerShell và [uv](https://docs.astral.sh/uv/getting-started/installation/) trên `PATH`. Ở chế độ giữ bố cục, lần chạy đầu có thể tải Python hoặc PyMuPDF qua uv. Nội dung PDF được đọc và xử lý tại máy bởi script. Phần dịch dùng agent trong phiên Codex.

Chạy tại thư mục gốc của repo:

```powershell
.\Install.ps1
```

Script cài skill vào `%USERPROFILE%\.agents\skills\translate-paper-en-vi`. Nếu đã có skill cùng tên, trình cài báo đường dẫn hiện có và dừng. Để thử riêng trong một dự án, chỉ định thư mục `.agents\skills` của dự án bằng `-SkillsDirectory`.

Để cài thêm công cụ Windows cho chế độ dựng HTML, PDF scan và trích xuất hình của Luka-Loop gốc:

```powershell
.\Install.ps1 -IncludePortableTools
```

Tùy chọn này tải gói Windows x64 v1.1.94 từ GitHub và kiểm tra SHA-256. Có thể dùng gói chính thức đã tải bằng `-IncludePortableTools -ArchivePath <đường-dẫn-zip>`. Nếu đã cài skill, gọi `scripts\Install-PortableTools.ps1` trong thư mục skill để bổ sung công cụ. Chế độ dựng HTML có thể dùng Edge hoặc Chrome để xuất PDF.

## Dùng trong Codex

Mở phiên Codex mới rồi gửi yêu cầu cùng file PDF:

```text
$translate-paper-en-vi Dịch bài báo này sang tiếng Việt. Giữ khổ trang, bố cục,
hình ảnh, bảng biểu và công thức. Việt hóa nhãn và kiểm tra bản xuất.
```

Bạn cũng có thể yêu cầu bản đọc một cột, hoặc chỉ dịch một mục cụ thể. Khi giữ bố cục gốc, PDF có lớp chữ là đầu vào phù hợp nhất. Chế độ dựng lại HTML cho PDF scan có thể thay đổi cách chia trang. Bản HTML của chế độ giữ bố cục hiển thị ảnh từng trang và dùng offline.

## Kiểm thử

Chạy từ thư mục gốc trên Windows:

```powershell
uv run --no-project --script tests/test_native_layout.py
```

Bộ kiểm thử tự tạo PDF mẫu để kiểm tra bố cục, ký hiệu toán, số liệu bảng, liên kết, vùng bảo vệ và lỗi tràn chữ hoặc chèn đè nội dung. Hai bài báo CrashFormer và FEDformer cũng được dùng để kiểm tra bên ngoài repo. Repo không chứa PDF nguồn hoặc bản dịch của chúng.

## Nguồn và giấy phép

Mã nguồn và hướng dẫn này phân phối theo giấy phép MIT. [Giấy phép](LICENSE)

Quy trình bản đọc một cột và công cụ dựng HTML dựa trên Luka-Loop v1.1.94. Bản phát hành portable và PyMuPDF được tải riêng theo giấy phép tương ứng. [Bản phát hành gốc](https://github.com/kiencang/Luka-Loop/releases/tag/v1.1.94) · [Thông báo giấy phép](skills/translate-paper-en-vi/THIRD_PARTY_LICENSES.md)
