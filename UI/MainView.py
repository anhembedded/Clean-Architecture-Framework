from LazyFrameWork.ui.views.base_qt_view import BaseQtView
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLineEdit, QListWidget,
    QListWidgetItem, QLabel, QSplitter
)
from typing import Callable


# ─────────────────── Interface ────────────────────────────────
class IMainView(BaseQtView):
    def on_scan_clicked(self, handler: Callable[[str], None]) -> None:
        """Đăng ký callback khi user nhấn Scan, truyền vào đường dẫn thư mục."""
        pass

    def on_open_file_clicked(self, handler: Callable[[str], None]) -> None:
        """Đăng ký callback khi user muốn mở một file từ danh sách."""
        pass

    def show_files(self, files: list[dict]) -> None:
        """Hiển thị danh sách file lên giao diện."""
        pass

    def show_log(self, message: str) -> None:
        """In thông báo trạng thái xuống khu vực log."""
        pass


# ─────────────────── Concrete View ───────────────────────────
class MainView(IMainView):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("File Runner — Clean Architecture Demo")
        self.resize(720, 480)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)

        # ── Top bar: nhập đường dẫn + nút Scan ──
        top = QHBoxLayout()
        self._path_input = QLineEdit()
        self._path_input.setPlaceholderText("Nhập đường dẫn thư mục cần quét …")
        self._scan_btn = QPushButton("Scan")
        top.addWidget(QLabel("Thư mục:"))
        top.addWidget(self._path_input)
        top.addWidget(self._scan_btn)
        root.addLayout(top)

        # ── File list ──
        splitter = QSplitter()
        self._file_list = QListWidget()
        self._open_btn = QPushButton("Mở file đã chọn")

        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.addWidget(QLabel("Danh sách file:"))
        left_layout.addWidget(self._file_list)
        left_layout.addWidget(self._open_btn)

        # ── Log panel ──
        right = QWidget()
        right_layout = QVBoxLayout(right)
        self._log_box = QListWidget()
        right_layout.addWidget(QLabel("Log:"))
        right_layout.addWidget(self._log_box)

        splitter.addWidget(left)
        splitter.addWidget(right)
        splitter.setSizes([400, 320])
        root.addWidget(splitter)

    # ── IMainView implementation ──────────────────────────────
    def on_scan_clicked(self, handler: Callable[[str], None]) -> None:
        self._scan_btn.clicked.connect(
            lambda: handler(self._path_input.text().strip())
        )

    def on_open_file_clicked(self, handler: Callable[[str], None]) -> None:
        self._open_btn.clicked.connect(
            lambda: self._emit_open_selected(handler)
        )

    def _emit_open_selected(self, handler: Callable[[str], None]):
        item = self._file_list.currentItem()
        if item:
            handler(item.data(32))   # Qt.UserRole = 32

    def show_files(self, files: list[dict]) -> None:
        self._file_list.clear()
        for f in files:
            item = QListWidgetItem(f["name"])
            item.setData(32, f["fullpath"])  # lưu đường dẫn đầy đủ
            self._file_list.addItem(item)

    def show_log(self, message: str) -> None:
        self._log_box.addItem(message)
        self._log_box.scrollToBottom()
