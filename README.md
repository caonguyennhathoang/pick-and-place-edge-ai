# Pick & Place Robot · Edge AI Vision

Nguyên mẫu robot gắp và phân loại ba loại vật thể bằng camera trên bàn thao tác. Khi vật đổi chỗ giữa các lượt gắp, hệ thống có thể xác định lại vị trí mục tiêu từ ảnh. Thiết kế dùng Raspberry Pi 4B để xử lý ảnh và tính góc khớp, còn ESP32-S3 thực thi chuyển động servo.

[![Poster nghiên cứu robot gắp và phân loại bằng thị giác máy tính tại biên](docs/media/research-poster.jpg)](docs/media/research-poster.jpg)

## Từ ảnh đến góc khớp

1. **Nhận diện vật.** Camera nhìn từ trên xuống. YOLO26n tìm khối vuông, trụ tròn và tam giác trong vùng thao tác.
2. **Quy đổi tọa độ.** OpenCV dùng thông số hiệu chuẩn ChArUco để khử méo. Các mốc ArUco liên kết tọa độ ảnh với mặt bàn và hệ tọa độ đế robot.
3. **Tính tư thế.** Động học nghịch cho các góc quay đế, vai và khuỷu để đưa tâm đầu kẹp tới mục tiêu.
4. **Thực thi.** Trong thiết kế nguyên mẫu, ESP32-S3 nhận lịch chuyển động và điều khiển servo. Camera có thể quan sát lại vùng nguồn và vùng đích để đối chiếu kết quả.

[Sơ đồ hệ thống, mô hình cơ khí và phạm vi triển khai](docs/architecture.md)

## Kết quả được báo cáo

| Phép thử | Kết quả | Điều kiện |
| --- | --- | --- |
| Nhận diện ba lớp | F1 **97,11%**, precision 97,67%, recall 96,55% | 33 ảnh test, 87 vật thể có nhãn, IoU ≥ 0,5, đầu vào 640 × 640, confidence 0,35 |
| Thời gian xử lý ảnh | Trung vị **121,6 ms** | Pipeline trên Windows với một luồng CPU |
| Hiệu chuẩn camera | RMS chiếu lại **0,2141 px** | 35 ảnh ChArUco chụp bằng OPPO F11 |
| Đối chiếu tọa độ trên bàn | Lệch phẳng **khoảng 5,1 mm** | Một vị trí đo bằng thước và ê ke |

Các số liệu trên lấy từ báo cáo nghiên cứu. Chúng mô tả nhận diện, hiệu chuẩn và phép đo tại một điểm. Tỷ lệ gắp–đặt thành công và thời gian chu kỳ trên robot cần phép thử riêng.

## Chạy demo ngoại tuyến

Cần **Python 3.10 trở lên**. Mở terminal ở thư mục repo và chạy:

```bash
python demo.py examples/scene.json --class cylinder
python -m unittest discover -s tests -v
```

Thay `cylinder` bằng `square` hoặc `triangle` để chọn lớp khác. Demo lấy tâm khung bao từ [dữ liệu giả lập](examples/scene.json), tính mục tiêu theo mm, in các nghiệm góc theo độ và tính lại vị trí bằng động học thuận để đối chiếu. Ví dụ với `cylinder`, mục tiêu là `[140, 43, 20]` mm trong hệ đế.

Repo này lưu hồ sơ kỹ thuật công khai và mã demo Python bổ sung. Demo chạy độc lập với camera, model YOLO và robot. Bộ mã triển khai trên Pi, firmware ESP32-S3, dataset và trọng số mô hình nằm ngoài bản công khai này.

## Nguồn và ghi nhận

Đề tài nghiên cứu nhóm tại Khoa Điện – Điện tử, Trường Đại học Công nghệ Kỹ thuật TP.HCM. Poster và số liệu thực nghiệm thuộc hồ sơ nghiên cứu của nhóm. [Thông tin về nội dung và quyền sử dụng](NOTICE.md)
