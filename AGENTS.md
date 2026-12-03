# Hướng dẫn viết Recipe

Agent tự động hóa Linux bằng recipe, hỗ trợ local và SSH.

## Template

````markdown
# <Tiêu đề>

## Step: <Tên bước>

```precheck
# Prerequisite command
```

```exec
# Execution command
```

```verify
# Verification command
```

```rollback
# Rollback command
```

## Note

<Ghi chú nếu cần>
````

## Quy tắc

- Giữ nguyên template và từ khóa parser, không thụt đầu dòng code fence.
- Mỗi recipe có ít nhất một `Step`; mỗi `Step` có đúng một `exec` không rỗng, các khối còn lại và `Note` là tùy chọn, không lặp loại khối.
- Mỗi khối chứa một command (`shell=False`); logic phức tạp đưa vào `scripts/`.
- Interactive tự nhận diện `sudo` (trừ `sudo -n`), `su`, `passwd`, `visudo`.
- Timeout 30 giây mặc định, ngoại trừ interactive; mã thoát `0` là thành công.
- Tài nguyên `scripts/`, `snippets/` phải được truyền trực tiếp qua tham số command bằng đường dẫn tương đối, không dùng `..` hoặc symlink.
- SSH xác thực không tương tác; workspace là tạm thời.
- Rollback theo thứ tự ngược, an toàn khi thực thi thất bại một phần.
- Sử dụng tiếng Việt, ngoại trừ từ khóa parser, command line, scripts và snippets.
- Recipe đơn nhiệm, tường minh, an toàn, có thể chạy lại và tương thích local/SSH.
- Bỏ khối tùy chọn không sử dụng; không thêm cú pháp mới hoặc sửa Agent core.
- Script cần tương tác phải khai báo `# agent:interactive`.