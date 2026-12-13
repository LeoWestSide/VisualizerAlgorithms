# Vacuum Cleaner - Tkinter UI

## Chạy chương trình

Yêu cầu Python 3.10+ (Tkinter thường được cài sẵn cùng Python trên Windows).

```bash
python main.py
```

Không cần Flask, Tailwind, JavaScript hoặc cài thêm package bên ngoài.

## Điều khiển
- Chọn một trong các thuật toán, tương ứng với các nhóm thuật toán
- Nhấn **Set Start**, sau đó nhấp một ô trong lưới 6x6.
- Với BFS/UCS, chọn thêm **Set Goal**.
- Dùng **Run**, **Pause**, **Step**, **Replay** để theo dõi từng action.
- **Clear** xóa kết quả mô phỏng 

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
- `algorithms/hill_climbing.py`: Hill Climbing (giữ nguyên thuật toán gốc).
- `algorithms/sa.py`: Simulated Annealing (giữ nguyên thuật toán gốc).
- `algorithms/lbs.py`: Local Beam Search (giữ nguyên thuật toán gốc).
