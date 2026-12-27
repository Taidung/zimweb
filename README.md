# ZIM WEB

Nền tảng học IELTS có AI hỗ trợ: thi đầu vào 30 phút, gợi ý khóa học, luyện 4 kỹ năng, trang riêng cho học viên, giảng viên và quản trị.

**Công nghệ:** Next.js 15, FastAPI, Supabase (PostgreSQL), ChromaDB, Google Gemini.

## Chọn cách chạy

| Bạn cần | Cách chạy | File cần xin trưởng nhóm |
|---|---|---|
| Xem và sửa giao diện | [Cách 1](#cách-1-chỉ-chạy-giao-diện) | Khóa public của Supabase |
| Sửa cả backend, AI | [Cách 2](#cách-2-chạy-cả-backend) | `.env.local` và thư mục `data/chroma` |

Các file này không có trên GitHub, nên chỉ clone về thì chưa chạy được.

Lệnh bên dưới dành cho Windows PowerShell.

## Cài đặt chung

```powershell
winget install Git.Git
winget install OpenJS.NodeJS.LTS
```

Đóng rồi mở lại PowerShell, sau đó:

```powershell
git clone https://github.com/Taidung/zimweb.git
cd zimweb\frontend
npm.cmd ci
```

## Cách 1: Chỉ chạy giao diện

Giao diện chạy trên máy bạn, backend dùng bản đã deploy trên Render.

1. Tạo file `frontend\.env.local`:

   ```
   NEXT_PUBLIC_API_URL=https://zimweb-us.onrender.com
   NEXT_PUBLIC_SUPABASE_URL=https://nyljdgkmmfuthfioyscx.supabase.co
   NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=<xin trưởng nhóm>
   ```

2. Chạy trong thư mục `frontend`:

   ```powershell
   npm.cmd run dev
   ```

3. Mở http://localhost:3000

Backend trên Render tự ngủ khi không có người dùng, nên lần tải đầu có thể mất khoảng 30 giây hoặc hơn.

## Cách 2: Chạy cả backend

### Chuẩn bị một lần

1. Chép hai thứ được gửi riêng vào thư mục gốc của project:
   - `.env.local` (các biến cần có: xem `.env.example`)
   - `data\chroma\`
2. Tạo file `frontend\.env.local`:

   ```
   NEXT_PUBLIC_API_URL=http://localhost:8000
   NEXT_PUBLIC_SUPABASE_URL=https://nyljdgkmmfuthfioyscx.supabase.co
   NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=<xin trưởng nhóm>
   ```

3. Cài [uv](https://docs.astral.sh/uv/):

   ```powershell
   winget install astral-sh.uv
   ```

   Mở lại PowerShell, rồi chạy ở thư mục gốc:

   ```powershell
   uv venv --python 3.12
   uv pip install -r services\ai_knowledge\requirements.txt
   ```

### Chạy mỗi lần

Cửa sổ 1, backend, chạy ở **thư mục gốc**:

```powershell
$env:CHROMA_COLLECTION = "zimweb_ielts_knowledge_local"
.venv\Scripts\python.exe -m uvicorn services.ai_knowledge.app:app --port 8000
```

Cửa sổ 2, giao diện, chạy ở thư mục `frontend`:

```powershell
npm.cmd run dev
```

Kiểm tra backend tại http://localhost:8000/healthz, rồi mở http://localhost:3000. Bấm `Ctrl + C` ở từng cửa sổ để dừng.

> **Cẩn thận:** cả hai cách đều dùng database thật trên Supabase. Thêm, sửa, xóa trong trang quản trị sẽ thay đổi dữ liệu thật.

## Lỗi thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| `npm` hoặc `uv` không được nhận diện | Đóng hẳn PowerShell hoặc VS Code rồi mở lại |
| Đăng nhập không được | Kiểm tra khóa Supabase trong `frontend\.env.local`, rồi chạy lại `npm.cmd run dev` |
| Backend báo thiếu cấu hình | Chạy lệnh ở thư mục gốc, nơi có `.env.local` |
| AI không tìm thấy tài liệu | Kiểm tra `data\chroma` và dòng `$env:CHROMA_COLLECTION` |
| Cổng 3000 hoặc 8000 đang bận | Tắt cửa sổ đang chạy bản cũ |

## Cấu trúc thư mục

| Thư mục | Nội dung |
|---|---|
| `frontend/` | Giao diện web |
| `services/ai_knowledge/` | Backend, các AI agent và tìm kiếm tài liệu |
| `knowledge/` | Chính sách, chiến lược làm bài, cấu hình cho AI |
| `data/` | Dữ liệu tìm kiếm của AI |
| `supabase/migrations/` | Cấu trúc database |

## Đóng góp code

Bạn cần được mời làm collaborator để push. Mỗi phần việc làm trên một nhánh riêng:

```powershell
git switch main
git pull
git switch -c ten-nhanh-cua-ban
# sửa code
git add .
git commit -m "Mô tả thay đổi"
git push -u origin ten-nhanh-cua-ban
```

Sau đó mở Pull Request trên GitHub để gộp vào `main`.

**Không đưa khóa, mật khẩu hoặc file `.env.local` lên GitHub.** Repo này công khai.
