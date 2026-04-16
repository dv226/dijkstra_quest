# Dijkstra Quest — Thoát khỏi Quái Vật

Một game dạng board game trên đồ thị, viết bằng Python + Pygame,
xoay quanh **thuật toán đường đi ngắn nhất Dijkstra**.

---

## Yêu cầu

- Python 3.8+
- pygame 2.x

```bash
pip install pygame
```

---

## Chạy game

```bash
python main.py
```

---

## Cấu trúc file

```
dijkstra_quest/
├── main.py          # Điểm khởi chạy
├── constants.py     # Màu sắc, kích thước, hằng số giao diện
├── graph.py         # Lớp đồ thị + Dijkstra
├── levels.py        # Định nghĩa 10 màn chơi
├── entities.py      # Nhân vật người chơi và quái vật
├── game_state.py    # Trạng thái game, nhập liệu, logic
├── renderer.py      # Toàn bộ phần hiển thị
└── requirements.txt
```

---

## Cách chơi

| Hành động | Phím / Cách làm |
|-----------|------------------|
| Di chuyển | Nhấp vào một đỉnh **kề** và đang được tô sáng |
| Bật/tắt gợi ý | `H` |
| Chơi lại màn | `R` |
| Về menu | `M` (ở màn thua / màn thắng) |
| Chuyển màn | `Enter` hoặc `Space` |

### Mục tiêu
1. Nhặt **tất cả các ngôi sao ★** trên đồ thị.
2. Đi tới đỉnh **LỐI RA**.

### Quái vật
- Mỗi quái vật di chuyển **đúng 1 node sau mỗi lượt của người chơi**.
- Quái vật dùng **Dijkstra** để chọn bước tiếp theo ngắn nhất tới bạn.
- Nếu quái vật đứng cùng node với bạn → **Game Over**.

### Cơ chế chính — Trọng số cạnh
Mỗi cạnh có một **trọng số thời gian** (con số hiển thị trên cạnh).

- Trọng số chỉ ảnh hưởng đến **thời gian của người chơi**.
- Quái vật không còn nhân tốc độ theo trọng số cạnh.

---

## 10 màn chơi

| # | Tên màn | Số đỉnh | Số sao | Quái vật ngủ | Tốc độ quái vật |
|---|---------|--------:|-------:|-------------:|----------------:|
| 1 | Khởi Đầu | 7 | 1 | 5 lượt | 55% |
| 2 | Giao Lộ | 8 | 1 | 4 lượt | 60% |
| 3 | Hai Kho Báu | 10 | 2 | 4 lượt | 65% |
| 4 | Ngã Rẽ | 11 | 2 | 3 lượt | 70% |
| 5 | Ba Di Vật | 12 | 3 | 3 lượt | 73% |
| 6 | Mê Cung | 14 | 3 | 2 lượt | 78% |
| 7 | Bốn Góc | 15 | 4 | 2 lượt | 83% |
| 8 | Mạng Nhện | 16 | 4 | 1 lượt | 88% |
| 9 | Thành Phố Ma | 18 | 5 | 1 lượt | 93% |
|10 | Vùng Chết | 20 | 5 | 1 lượt | 100% |

---

## Ghi chú thuật toán

Đường nét đứt màu xanh là **lộ trình tối ưu** — được tính bằng cách:
1. Chạy Dijkstra giữa các điểm quan trọng.
2. Thử mọi hoán vị thứ tự nhặt sao (tối đa 5 sao → tối đa 120 hoán vị).
3. Chọn phương án có tổng chi phí nhỏ nhất.

Đường nét đứt màu đỏ là đường quái vật dự định đi để đuổi theo bạn.


## Cập nhật
- Mỗi màn có giới hạn thời gian bằng **thời gian tối ưu + 6**.
- Quái vật chỉ ngủ **1 lượt** ở đầu màn.
