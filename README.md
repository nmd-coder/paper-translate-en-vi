# VietScholar

Skill cho AI agent dịch bài báo khoa học và tài liệu PDF từ tiếng Anh sang tiếng Việt. Dùng cùng một `SKILL.md` với Codex, Claude Code, Gemini CLI và Antigravity.

## Kế thừa từ Luka-Loop

VietScholar phát triển từ Luka-Loop của `kiencang`, dựa trên bản phát hành `v1.1.94`. Luka-Loop đã có các skill theo dự án cho quy trình làm việc trong một workspace dịch riêng. VietScholar kế thừa hướng dẫn dịch học thuật, bản đọc một cột, quy trình dựng lại bố cục qua HTML và bộ công cụ Windows để trích xuất hình, xử lý PDF scan và đóng gói đầu ra. [Repo gốc](https://github.com/kiencang/Luka-Loop) · [Bản phát hành v1.1.94](https://github.com/kiencang/Luka-Loop/releases/tag/v1.1.94)

## Cải tiến trong VietScholar

- **Cài độc lập.** Một skill dùng chung cho nhiều agent, gọi từ workspace đang mở. Mỗi lượt dịch có thư mục tạm riêng.
- **Dàn chữ trực tiếp trên PDF gốc.** Với PDF có lớp chữ, agent dịch theo từng vùng và bộ dàn trang đặt tiếng Việt trong khung gốc. Cách này giữ khổ trang, bố cục cột và vị trí của hình, bảng, công thức đã đánh dấu. PDF xuất ra có thể chọn chữ. Bản HTML xem offline hiển thị ảnh từng trang.
- **Việt hóa có kiểm soát.** Dịch nhãn bảng trong ô gốc khi đủ chỗ, đặt diễn giải tiếng Việt cạnh chú thích hình và giữ nguyên ô số, ký hiệu toán, hình minh họa. Bộ dàn trang từ chối chèn chữ vào vùng đã có nội dung.
- **Kiểm tra bản xuất.** Bộ dàn trang kiểm tra kích thước trang, chữ vừa khung, vùng bảo vệ và đích liên kết. Quy trình soát bản xuất yêu cầu kiểm tra mép phải bảng, số liệu theo hàng và vị trí bấm của các liên kết đã dịch. [Quy trình giữ bố cục PDF](skills/translate-paper-en-vi/references/native-layout.md)

## Cài đặt trên Windows

Cần PowerShell và `uv` trên `PATH`. Ở chế độ giữ bố cục, lần chạy đầu có thể tải Python hoặc PyMuPDF. Script dàn trang chạy tại máy. Bản dịch do agent trong phiên của bạn thực hiện. [Cài uv](https://docs.astral.sh/uv/getting-started/installation/)

Mở PowerShell tại thư mục gốc của repo và chọn lệnh cho agent bạn dùng.

| Agent | Lệnh cài | Thư mục skill cá nhân |
|---|---|---|
| Codex | `.\Install.ps1` | `~/.agents/skills/` |
| Claude Code | `.\Install.ps1 -Agent ClaudeCode` | `~/.claude/skills/` |
| Gemini CLI | `.\Install.ps1 -Agent GeminiCLI` | `~/.gemini/skills/` |
| Antigravity | `.\Install.ps1 -Agent Antigravity` | `~/.gemini/config/skills/` |

Tùy chọn `-Workspace <đường-dẫn-dự-án>` cài skill riêng cho một dự án. Trình cài dùng `.claude/skills` cho Claude Code, `.gemini/skills` cho Gemini CLI và `.agents/skills` cho Codex hoặc Antigravity. Dùng `-SkillsDirectory <thư-mục>` để chỉ đích tùy chỉnh, kể cả với agent khác hỗ trợ chuẩn Agent Skills. Nếu đã có skill cùng tên, trình cài báo vị trí và dừng.

Thêm `-IncludePortableTools` vào lệnh đã chọn để cài công cụ cho chế độ dựng HTML, PDF scan và trích xuất hình. Ví dụ với Antigravity:

```powershell
.\Install.ps1 -Agent Antigravity -IncludePortableTools
```

Tùy chọn này tải gói Windows x64 v1.1.94 từ GitHub và kiểm tra SHA-256. Có thể dùng gói chính thức đã tải bằng `-IncludePortableTools -ArchivePath <đường-dẫn-zip>`. Nếu đã cài skill, gọi `scripts\Install-PortableTools.ps1` trong thư mục skill để bổ sung công cụ. Chế độ dựng HTML có thể dùng Edge hoặc Chrome để xuất PDF.

Tài liệu về vị trí cài đặt và cách agent nạp skill. [Codex](https://developers.openai.com/codex/skills/) · [Claude Code](https://code.claude.com/docs/en/skills) · [Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills.md) · [Antigravity](https://antigravity.google/docs/skills/)

## Dịch bài báo

Mở phiên mới trong agent, cung cấp đường dẫn PDF hoặc tệp đính kèm và gửi yêu cầu.

```text
Dùng skill translate-paper-en-vi để dịch bài báo này sang tiếng Việt.
Giữ khổ trang, bố cục, hình ảnh, bảng biểu và công thức.
Việt hóa nhãn và kiểm tra bản xuất.
```

Codex có thể gọi trực tiếp bằng `$translate-paper-en-vi`. Claude Code dùng `/translate-paper-en-vi`. Trong Gemini CLI, dùng `/skills list` để kiểm tra và `/skills reload` sau khi cài. Trong Antigravity, xem skill đã nạp trong **Customizations**.

Bạn cũng có thể yêu cầu bản đọc một cột, hoặc chỉ dịch một mục cụ thể. Khi giữ bố cục gốc, PDF có lớp chữ là đầu vào phù hợp nhất. Chế độ dựng lại HTML cho PDF scan có thể thay đổi cách chia trang. Bản HTML của chế độ giữ bố cục hiển thị ảnh từng trang và dùng offline.

### Claude hoặc Gemini trên web và các ứng dụng chat

Nếu giao diện hỗ trợ đọc tệp nhưng thiếu quyền chạy script trên máy, dùng prompt dành cho chat để dịch theo đề mục, giữ trích dẫn, số liệu, công thức và bảng ở dạng văn bản. Xuất PDF đúng bố cục cần agent có khả năng chạy bộ dàn trang. [Prompt dịch cho ứng dụng chat](skills/translate-paper-en-vi/references/chat-translation.md)

## Kiểm thử

Chạy từ thư mục gốc trên Windows:

```powershell
uv run --no-project --script tests/test_native_layout.py
```

Bộ kiểm thử tự tạo PDF mẫu để kiểm tra bố cục, ký hiệu toán, số liệu bảng, liên kết, vùng bảo vệ và lỗi tràn chữ hoặc chèn đè nội dung.

### Kiểm thử thực tế với CrashFormer

Một phiên Codex Desktop mới đã nạp `translate-paper-en-vi`, dịch toàn bộ nội dung chính của CrashFormer từ PDF tiếng Anh và xuất PDF cùng HTML. Phiên kiểm thử tạo bản dịch và kế hoạch dàn trang mới từ bài gốc. Thông tin thư mục và 42 mục tài liệu tham khảo được giữ theo nguồn. [Bài báo CrashFormer](https://arxiv.org/abs/2402.05151v1)

| Hạng mục | Kết quả đối chiếu PDF với bản gốc |
|---|---|
| Trang và bố cục | 10 trang Letter, 612 × 792 pt, giữ bố cục hai cột |
| Hình | 3 vùng hình khớp từng pixel khi render ở 216 DPI |
| Bảng | Đủ 3 bảng, 186 ô số khớp giá trị và tọa độ gốc |
| Công thức | 16/16 vùng công thức được đối chiếu ở trang 4 khớp từng pixel ở 216 DPI |
| Liên kết | Giữ 111 đích liên kết PDF |

Lượt dịch đầy đủ này chạy trên Codex Desktop Windows. Claude Code, Gemini CLI và Antigravity đã được kiểm tra đường dẫn cài skill. Lượt dịch đầy đủ trên các agent đó vẫn cần kiểm thử riêng.

## Nguồn và giấy phép

Mã nguồn và hướng dẫn này phân phối theo giấy phép MIT. [Giấy phép](LICENSE)

Quy trình bản đọc một cột và công cụ dựng HTML dựa trên Luka-Loop v1.1.94. Bản phát hành portable và PyMuPDF được tải riêng theo giấy phép tương ứng. [Bản phát hành gốc](https://github.com/kiencang/Luka-Loop/releases/tag/v1.1.94) · [Thông báo giấy phép](skills/translate-paper-en-vi/THIRD_PARTY_LICENSES.md)
