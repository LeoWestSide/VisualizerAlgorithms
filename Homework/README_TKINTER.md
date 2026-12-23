# Robot hút bụi - Tkinter

Chạy: `python main.py` (Python 3.10+, không cần thư viện ngoài).

Chọn thuật toán bên trái, chọn chế độ đặt trạm/đích/bụi rồi bấm vào sàn, sau đó bấm Chạy.

- And-Or Search: sàn trơn, 30% bị trượt; kế hoạch lặp lại hành động tới khi thành công.
- Fully Observed: robot biết mọi vị trí bụi, đi tới bụi gần nhất.
- Partially Observed: chỉ thấy vùng 3x3, vừa khám phá vừa dọn (phiên bản online, không duy trì tập belief state).
- CSP: gán dung dịch lau cho 8 phòng; 3 dung dịch là vô nghiệm (dễ thấy quay lui), 4 thì giải được.

Giao diện cũ được giữ ở `main_old.py`.
