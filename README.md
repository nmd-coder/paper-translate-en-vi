# Luka-Loop cho Codex

Skill dịch bài báo và tài liệu PDF tiếng Anh sang tiếng Việt. Dùng `$luka-loop` trong workspace Codex đang mở, đính kèm PDF hoặc cung cấp đường dẫn đến file.

Chế độ giữ bố cục thay văn bản ngay trên các trang PDF gốc. Agent dịch nội dung theo từng vùng, sau đó trình dàn trang dùng tọa độ đã duyệt để xuất PDF có thể chọn chữ và bản xem trước HTML offline. Hình và công thức được bảo vệ theo vùng. Nhãn tiếng Việt cho hình có thể đặt gần chú thích, còn nhãn bảng có thể dịch trong chính ô gốc.

## Cài đặt trên Windows

Cần PowerShell và [uv](https://docs.astral.sh/uv/getting-started/installation/) trên `PATH`. Ở chế độ giữ bố cục, lần chạy đầu có thể tải Python hoặc PyMuPDF qua uv. Nội dung PDF được đọc và xử lý tại máy bởi script. Phần dịch dùng agent trong phiên Codex.

Chạy tại thư mục gốc của repo:

```powershell
.\Install.ps1
```

Script cài skill vào `%USERPROFILE%\.agents\skills\luka-loop`. Nếu đã có skill cùng tên, trình cài báo đường dẫn hiện có và dừng. Để thử riêng trong một dự án, chỉ định thư mục `.agents\skills` của dự án bằng `-SkillsDirectory`.

Để cài thêm công cụ Windows cho chế độ dựng HTML, PDF scan và trích xuất hình của Luka-Loop gốc:

```powershell
.\Install.ps1 -IncludePortableTools
```

Tùy chọn này tải gói Windows x64 v1.1.94 từ GitHub và kiểm tra SHA-256. Có thể dùng gói chính thức đã tải bằng `-IncludePortableTools -ArchivePath <đường-dẫn-zip>`. Nếu đã cài skill, gọi `scripts\Install-PortableTools.ps1` trong thư mục skill để bổ sung công cụ. Chế độ dựng HTML có thể dùng Edge hoặc Chrome để xuất PDF.

## Dùng trong Codex

Mở phiên Codex mới rồi gửi yêu cầu cùng file PDF:

```text
$luka-loop Dịch bài báo này sang tiếng Việt. Giữ khổ trang, bố cục,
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

Mã nguồn và hướng dẫn này phân phối theo [MIT](LICENSE). Quy trình mặc định và công cụ dựng HTML dựa trên [Luka-Loop v1.1.94](https://github.com/kiencang/Luka-Loop/releases/tag/v1.1.94). Bản phát hành portable và PyMuPDF được tải riêng theo giấy phép tương ứng. [Thông báo giấy phép](skills/luka-loop/THIRD_PARTY_LICENSES.md)
