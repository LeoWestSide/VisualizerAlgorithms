# Vacuum Cleaner - Tkinter UI

## Chạy chương trình

Yêu cầu Python 3.10+ (Tkinter thường được cài sẵn cùng Python trên Windows).

```bash
python main.py
```

Không cần Flask, Tailwind, JavaScript hoặc cài thêm package bên ngoài.

## Điều khiển

- Chọn thuật toán BFS, DFS hoặc UCS.
- Nhấn **Set Start**, sau đó nhấp một ô trong lưới 6x6.
- Với BFS/UCS, chọn thêm **Set Goal**.
- Nhấn **RUN ALGORITHM** để tính toán và tạo danh sách action.
- Dùng **Play**, **Pause**, **Step** để theo dõi từng action.
- **Clear run** xóa kết quả mô phỏng nhưng giữ Start/Goal; **Reset** xóa toàn bộ môi trường.

## Cấu trúc

- `main.py`: giao diện Tkinter, điều khiển mô phỏng.
- `algorithms/bfs.py`: BFS (giữ nguyên thuật toán gốc).
- `algorithms/dfs.py`: DFS clean-all (giữ nguyên thuật toán gốc).
- `algorithms/ucs.py`: UCS (giữ nguyên thuật toán gốc).
- `algorithms/dls.py`: DLS (giữ nguyên thuật toán gốc).
- `algorithms/ids.py`: IDS (giữ nguyên thuật toán gốc).
- `algorithms/gbfs.py`: GBFS (giữ nguyên thuật toán gốc).
- `algorithms/astar.py`: A* (giữ nguyên thuật toán gốc).
- `algorithms/rbfs.py`: RBFS (giữ nguyên thuật toán gốc).
## Quy ước hiển thị

- Xanh lá: Start; cam: Goal; xanh ngọc: ô đã làm sạch.
- Tím: vị trí Agent hiện tại; xanh dương: các ô thuộc đường đi được tìm thấy.
- Action Trace hiển thị tuần tự các hành động mà thuật toán sinh ra.
