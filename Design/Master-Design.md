
```mermaid

flowchart TB
    Entry["Entry Point<br/>(CLI / Batch / UI)"]

    subgraph Adapters["Adapters Layer"]
        CLI["CLI Adapter"]
        subgraph UI_Adapter["UI Adapter (Qt)"]
            View["View<br/>(QMainWindow, Widgets)"]
            InputParser["Input Parser"]
            Presenter["Presenter<br/>(Gọi AppController, nhận callback)"]
            ViewModel["ViewModel / DTO"]
        end
    end

    subgraph Core["Application Core (Headless-first)"]
        AppController["IAppController<br/>(Interface)"]
        AppControllerImpl["AppControllerImpl<br/>(Điều phối command, quản lý callback)"]
        ApplicationService["ApplicationService<br/>(Use Cases / Orchestration)"]
        IRepo["IRepository<br/><<interface>>"]
        SSOT["In-Memory Store<br/>(Domain Data + App State)"]
    end

    subgraph Domain["Domain Layer"]
        DomainModel["Domain Model<br/>(Entities, Value Objects)"]
        DomainEvent["Domain Events"]
    end

    subgraph Infra["Infrastructure"]
        RepositoryImpl["RepositoryImpl<br/>(implements IRepository)"]
        DB[("(Database)")]
    end

    %% ===== Khởi tạo =====
    Entry --> CLI
    Entry --> View

    %% ===== Luồng điều khiển (chỉ qua AppController) =====
    View -- "1. Người dùng thao tác" --> InputParser
    InputParser -- "2. Dữ liệu chuẩn hóa" --> Presenter
    Presenter -- "3. Gửi Command (kèm callback)" --> AppController
    CLI -- "3b. Gửi Command (kèm callback)" --> AppController

    AppController -- "4. Gọi Use Case tương ứng" --> ApplicationService
    ApplicationService -- "5. Thao tác Domain" --> DomainModel
    DomainModel -- "6. Tạo sự kiện" --> DomainEvent
    DomainEvent -- "7. Trả về ApplicationService" --> ApplicationService

    ApplicationService -- "8. Gọi interface lưu trữ" --> IRepo
    IRepo -. "9. triển khai bởi" .-> RepositoryImpl
    RepositoryImpl -- "10. Kết nối" --> DB

    ApplicationService -- "11. Cập nhật SSOT (nếu cần)" --> SSOT

    %% ===== Trả kết quả (callback) =====
    ApplicationService -- "12. Trả kết quả (Result/Data)" --> AppController
    AppController -- "13. Gọi callback cho UI" --> Presenter
    AppController -- "13b. Gọi callback cho CLI" --> CLI

    Presenter -- "14. Tạo ViewModel" --> ViewModel
    ViewModel -- "15. Cập nhật View" --> View
```

```mermaid
sequenceDiagram
    actor User
    participant View
    participant InputParser
    participant Presenter
    participant AppController
    participant ApplicationService
    participant DomainModel
    participant IStudentRepo
    participant RepositoryImpl
    participant DB
    participant SSOT

    User->>View: Điền form, bấm "Thêm"
    View->>InputParser: 1. Raw data
    InputParser->>Presenter: 2. Dữ liệu chuẩn hóa
    Presenter->>AppController: 3. Execute(AddStudentCommand, callback)
    AppController->>ApplicationService: 4. Execute(command)
    ApplicationService->>DomainModel: 5. Validate + Create Student entity
    DomainModel-->>ApplicationService: Entity hợp lệ
    ApplicationService->>IStudentRepo: 6. Save(entity)
    IStudentRepo->>RepositoryImpl: 7. INSERT
    RepositoryImpl-->> DB: 
    DB-->>RepositoryImpl: OK
    RepositoryImpl-->>IStudentRepo :
    IStudentRepo-->>ApplicationService: OK
    ApplicationService->>SSOT: 8. Cập nhật danh sách (thêm student)
    ApplicationService-->>AppController: 9. Result::Success(StudentId)
    AppController->>Presenter: 10. Gọi callback(Result)
    Presenter->>Presenter: Xử lý Result, tạo ViewModel
    Presenter->>View: 11. Cập nhật ViewModel
    View->>User: Hiển thị sinh viên mới
```


```mermaid
sequenceDiagram
    actor User
    participant CLI_Adapter
    participant AppController
    participant ApplicationService
    participant DomainModel
    participant IStudentRepo
    participant RepositoryImpl
    participant DB
    participant SSOT

    User->>CLI_Adapter: update-grade --id S01 --grade 9.5
    CLI_Adapter->>AppController: Execute(UpdateGradeCommand, callback)
    AppController->>ApplicationService: Execute(command)
    ApplicationService->>DomainModel: student.updateGrade(9.5) (validate)
    DomainModel-->>ApplicationService: OK
    ApplicationService->>IStudentRepo: Save(student)
    IStudentRepo->>RepositoryImpl:
    RepositoryImpl->>DB: UPDATE
    DB-->>RepositoryImpl: OK
    RepositoryImpl-->>IStudentRepo: OK
    IStudentRepo-->>ApplicationService: OK
    ApplicationService->>SSOT: Cập nhật điểm trong store
    ApplicationService-->>AppController: Result::Success
    AppController->>CLI_Adapter: Gọi callback(Success)
    CLI_Adapter->>User: In "Cập nhật thành công"
```

```mermaid
sequenceDiagram
    actor User
    participant View
    participant Presenter
    participant AppController
    participant ApplicationService
    participant IStudentRepo
    participant RepositoryImpl
    participant DB
    participant SSOT

    User->>View: Mở màn hình danh sách
    View->>Presenter: loadStudents()
    Presenter->>AppController: Execute(GetStudentListQuery, callback)
    AppController->>ApplicationService: Execute(query)
    ApplicationService->>IStudentRepo: findAll()
    IStudentRepo->>RepositoryImpl:
    RepositoryImpl->>DB: SELECT * FROM students
    DB-->>RepositoryImpl: rows
    RepositoryImpl-->>IStudentRepo: List<Student>
    IStudentRepo-->>ApplicationService: List<Student>
    ApplicationService->>SSOT: Cập nhật cache
    ApplicationService-->>AppController: List<Student>
    AppController->>Presenter: Gọi callback(List<Student>)
    Presenter->>Presenter: Tạo ViewModel (danh sách)
    Presenter->>View: setViewModel(listVM)
    View->>User: Hiển thị bảng

```

```mermaid
sequenceDiagram
    actor User
    participant View
    participant Presenter
    participant AppController
    participant ApplicationService
    participant DomainModel
    participant IStudentRepo

    User->>View: Click "Xóa" sinh viên S03
    View->>Presenter: deleteStudent(S03)
    Presenter->>AppController: Execute(DeleteStudentCommand, callback)
    AppController->>ApplicationService: Execute(command)
    ApplicationService->>IStudentRepo: findById(S03)
    IStudentRepo-->>ApplicationService: Student entity
    ApplicationService->>DomainModel: student.validateDeletion()
    DomainModel-->>ApplicationService: Lỗi: "Còn khóa học đang diễn ra"
    ApplicationService-->>AppController: Result::Failure("Còn khóa học...")
    AppController->>Presenter: callback(Failure)
    Presenter->>View: Hiển thị thông báo lỗi
```

```mermaid
sequenceDiagram
    actor User
    participant CLI_Adapter
    participant AppController
    participant ApplicationService
    participant SSOT

    User->>CLI_Adapter: export-report --type pdf
    CLI_Adapter->>AppController: Execute(ExportReportCommand, callback)
    AppController->>ApplicationService: Execute(command)
    ApplicationService->>SSOT: Lấy danh sách students
    SSOT-->>ApplicationService: List<Student>
    loop Xử lý từng sinh viên
        ApplicationService->>ApplicationService: Tính toán, tạo dòng
        ApplicationService->>SSOT: setProgress(percent) (chỉ lưu nội bộ)
        ApplicationService-->>AppController: callback.notifyProgress(percent)
        AppController->>CLI_Adapter: Gọi callback với progress
        CLI_Adapter->>User: In progress: 45%...
    end
    ApplicationService-->>AppController: Result::Success(filePath)
    AppController->>CLI_Adapter: callback(FinalResult)
    CLI_Adapter->>User: "Báo cáo đã lưu tại /reports/..."
```