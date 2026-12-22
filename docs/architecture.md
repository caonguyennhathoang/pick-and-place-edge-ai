# Kiến trúc và mô hình

## Pipeline của nguyên mẫu

```mermaid
flowchart LR
    Camera["Camera nhìn xuống bàn"] --> Detect["YOLO26n nhận diện vật"]
    Web["Giao diện chọn loại vật"] --> Detect
    Detect --> Map["Khử méo và quy đổi tọa độ"]
    Map --> IK["Tính động học nghịch"]
    IK --> Plan["Kiểm tra giới hạn và lập lịch"]
    Plan --> ESP["ESP32-S3 điều khiển servo"]
    ESP --> Arm["Tay robot và đầu kẹp"]
```

Camera cấp ảnh cho Raspberry Pi 4B. Pi xử lý thị giác, chọn mục tiêu và tính góc khớp. ESP32-S3 chạy lịch chuyển động và phản hồi tiến trình thực thi. Góc lệnh trong phản hồi là giá trị điều khiển. Để đo góc khớp thật, cần cảm biến hoặc phép đo độc lập.

## Hệ tọa độ

| Hệ | Đơn vị | Quy ước |
| --- | --- | --- |
| Ảnh | px | `u` sang phải, `v` xuống dưới |
| Bàn | mm | Gốc ở tâm marker 40, hai hướng trục lần lượt về marker 41 và marker 42 |
| Đế robot | mm | `X` hướng ra vùng thao tác, `Y` sang trái và `Z` hướng lên |

Trong báo cáo, OpenCV dùng bảng ChArUco 7 × 5 ô để ước lượng thông số nội tại và méo ống kính. Homography ánh xạ điểm ảnh đã khử méo lên một mặt phẳng. Với mặt trên của vật cao 20 mm, thiết kế xét giao của tia nhìn với mặt phẳng ở độ cao đó. Trình diễn trong repo dùng sẵn một phép chiếu giả lập từ pixel vào hệ đế, với độ cao mặt phẳng cố định.

## Mô hình tay robot

| Kích thước | Số đo |
| --- | ---: |
| Vai đến khuỷu | 110 mm |
| Khuỷu đến trục cổ tay | 90 mm |
| Trục cổ tay đến tâm đầu kẹp (TCP) | 75,5 mm |
| Chiều cao tâm vai so với bàn | 117,65 mm |

Mô hình coi TCP thẳng hàng với khâu xa. Với giả định đó, chiều dài khâu từ khuỷu đến TCP là 165,5 mm. Ba góc trong demo là quay đế, vai so với phương ngang và khuỷu tương đối với vai. Xoay cổ tay quanh trục khâu cuối đổi hướng ngàm. Đóng mở kẹp là thao tác riêng. Độ lệch ngang của trục vai đặt bằng 0 trong dữ liệu mẫu.

Demo quy mục tiêu về mặt phẳng gập, giải các nhánh khuỷu theo định luật cosin và đưa từng nghiệm qua động học thuận. Độ lệch giữa tọa độ tính lại và mục tiêu chỉ kiểm chứng tính nhất quán của mô hình toán. Tư thế gắp thực còn phụ thuộc giới hạn cơ khí, hướng ngàm, độ mở kẹp, độ rơ và va chạm trong suốt đường đi.

## Phạm vi kiểm chứng

- Thử nghiệm nhận diện dùng ba loại vật trong vùng làm việc xác định. Kết quả theo lớp của cấu hình 640 có F1 từ 96,30% đến 98,31%.
- Báo cáo có ảnh đầu kẹp tiếp xúc và nâng một khối vuông. Để đánh giá phân loại tự động, cần ghi nhận đúng vật và đúng ô đích qua nhiều lượt bố trí, thời gian chu kỳ và nguyên nhân thất bại.
- Bộ kiểm thử công khai chạy trên dữ liệu mô phỏng. Các ca bao gồm phép chiếu phối cảnh, cả hai nhánh khuỷu, mục tiêu ngoài tầm với và đầu vào thiếu vật phù hợp.
