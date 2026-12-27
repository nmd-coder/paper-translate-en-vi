# VietScholar text translation

Use this prompt with a chat interface that can read the source PDF or with excerpts pasted by the user.

> Dịch bài báo này từ tiếng Anh sang tiếng Việt theo văn phong học thuật. Giữ cấu trúc đề mục, thứ tự đoạn, số hình, số bảng và trích dẫn. Dùng thuật ngữ nhất quán và giữ tên riêng, tên phương pháp, DOI và thông tin thư mục. Giữ nguyên số liệu, đơn vị, chỉ số trên dưới và công thức. Đặt công thức trong LaTeX khi đọc được ký hiệu chính xác. Đánh dấu vị trí khó đọc để mình đối chiếu. Dịch chú thích và nhãn hình bằng tiếng Việt, đồng thời giữ nguyên tên mô hình và ký hiệu trục. Giữ các hàng và cột của bảng khi chuyển sang Markdown. Nếu phát hiện số liệu có vẻ sai trong bản gốc, giữ giá trị đó và ghi chú riêng. Xuất bản dịch theo từng phần có thể ghép lại và báo rõ những phần đã hoàn thành.

If the source is long, work in contiguous page ranges and maintain a glossary and a list of unfinished sections. If a table or formula is unreadable, keep its reference and flag the affected page. Offer Markdown with the available sections and captions when page-faithful PDF export is unavailable.
