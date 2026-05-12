from LazyFrameWork.ui.presenters.base_presenter import BasePresenter
from ApplicationCore.IAppController import IAppController
from ApplicationCore.Command import RunFileCommand, GetAllRunableFilesCommand
from Domain.Event import FileOpenedEvent, RunnableFilesListedEvent, TaskProgressEvent
from UI.MainView import IMainView


class MainPresenter(BasePresenter):
    def __init__(self, app_controller: IAppController) -> None:
        super().__init__()
        self.app_controller = app_controller
        # Lắng nghe các Domain Event từ EventBus
        self.app_controller.subscribe(FileOpenedEvent, self._on_file_opened)
        self.app_controller.subscribe(RunnableFilesListedEvent, self._on_files_listed)
        self.app_controller.subscribe(TaskProgressEvent, self._on_progress)

    def bind(self, view: IMainView) -> None:
        super().bind(view)
        self.view: IMainView = view
        self.view.on_scan_clicked(self._on_scan)
        self.view.on_open_file_clicked(self._on_open_file)

    # ── Handlers từ View ────────────────────────────────────
    def _on_scan(self, folder_path: str) -> None:
        if not folder_path:
            self.view.show_log("⚠ Hãy nhập đường dẫn thư mục trước khi quét.")
            return
        self.view.show_log(f"🔍 Đang quét: {folder_path}")
        self.app_controller.execute(GetAllRunableFilesCommand(folder_path))

    def _on_open_file(self, file_path: str) -> None:
        if not file_path:
            self.view.show_log("⚠ Hãy chọn một file trong danh sách.")
            return
        self.view.show_log(f"▶ Đang mở: {file_path}")
        self.app_controller.execute(RunFileCommand(file_path))

    # ── Event handlers từ ApplicationCore ──────────────────
    def _on_files_listed(self, event: RunnableFilesListedEvent) -> None:
        if not self.is_alive:
            return
        # Lấy data từ ApplicationService thông qua result.data
        # Ở đây ta re-query từ event; thực tế nên qua callback/signal
        self.view.show_log(f"✅ Tìm thấy {event.files_count} file trong '{event.folder_path}'")

    def _on_file_opened(self, event: FileOpenedEvent) -> None:
        if not self.is_alive:
            return
        if event.success:
            self.view.show_log(f"✅ Đã mở: {event.file_path}")
        else:
            self.view.show_log(f"❌ Lỗi khi mở: {event.file_path} — {event.message}")

    def _on_progress(self, event: TaskProgressEvent) -> None:
        if not self.is_alive:
            return
        self.view.show_log(f"[{event.task_name}] {event.message}")
