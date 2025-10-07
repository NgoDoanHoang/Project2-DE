# Project2-DE

Sử dụng code Python,
Tải về thông tin của 200k sản phẩm của Tiki và lưu thành các file .json.
Mỗi file có thông tin của khoảng 1000 sản phẩm.
Các thông in cần lấy bao gồm: id, name, url_key, price, description, images url.
Chuẩn hoá nội dung trong ""description"" và các phương án rút ngắn thời gian lấy dữ liệu.
- List product_id: https://1drv.ms/u/s!AukvlU4z92FZgp4xIlzQ4giHVa5Lpw?e=qDXctn
- API get product detail: https://api.tiki.vn/product-detail/api/v1/products/138083218"


#Update
prj2.py:
    - Kiểm tra tồn tại của path trong config

preprocess_source.py:
    - Đang to_csv rồi read_csv lại ngay → không cần thiết, có thể trả về df sau khi drop duplicates.
    - Chưa có kiểm tra file input có cột id hay không, sẽ lỗi nếu thiếu.

handle_data.py:
    - Sử dụng nhiều biến toàn cục (total_number, failed_number_within_file, …) → dễ sai khi xử lý nhiều block, đặc biệt failed_number_within_file không reset theo block.
                                                        -> dùng class thay cho global var
    - Retry có sleep random nhưng chưa dùng exponential backoff + jitter → dễ bị block nếu nhiều request lỗi.
    - In log trực tiếp bằng print và ghi log thủ công → khó quản lý khi scale. Nên dùng logging module.
    - Với status 404/400/401, đang ghi failed vào kết quả CSV → trộn dữ liệu thành công và thất bại chung một file, gây khó phân tích.
    - Viết log cuối cùng chỉ ghi tổng hợp số lượng, chưa có breakdown theo loại lỗi.

config_loader.py:
    - Đang assume file configs.yaml luôn tồn tại ở base_dir/configs → nếu không có sẽ crash.
    - Nên có fallback giá trị mặc định (batch_size, max_workers, retry_attempts) khi thiếu config.

handle_data.py:
    - Sử dụng nhiều biến toàn cục (total_number, failed_number_within_file, …) → dễ sai khi xử lý nhiều block, đặc biệt failed_number_within_file không reset theo block.
    - Retry có sleep random nhưng chưa dùng exponential backoff + jitter → dễ bị block nếu nhiều request lỗi.
    - In log trực tiếp bằng print và ghi log thủ công → khó quản lý khi scale. Nên dùng logging module.
    - Với status 404/400/401, đang ghi failed vào kết quả CSV → trộn dữ liệu thành công và thất bại chung một file, gây khó phân tích.
    - Viết log cuối cùng chỉ ghi tổng hợp số lượng, chưa có breakdown theo loại lỗi.




#Summerize
Loại bỏ biến toàn cục, truyền state qua object/class.,
Cải thiện retry (exponential backoff, jitter).,
Tách dữ liệu fail và success ra file riêng.,
Dùng logging thay vì print + ghi file thủ công.,
Giảm I/O không cần thiết (không cần đọc lại file cleaned).,
Config nên có kiểm tra và fallback mặc định.