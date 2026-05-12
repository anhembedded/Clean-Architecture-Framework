import enum
from EntryPoint.ApplicationBase import BaseApplication
from EntryPoint.GUIApplication import GUIApplication
from EntryPoint.CLIApplication import CLIApplication


class App_Mode_Type(enum.Enum):
    GUI = 1
    CLI = 2

class ApplicationFactory:
    def __init__(self):
        pass

    def create_application(self, app_mode: App_Mode_Type) -> BaseApplication:
        if app_mode == App_Mode_Type.GUI:
            return GUIApplication()
        elif app_mode == App_Mode_Type.CLI:
            return CLIApplication()
        else:
            raise ValueError(f"Invalid mode: {app_mode}")

    def create_repository(self, app_mode: App_Mode_Type):
        pass
    
    def create_service(self, app_mode: App_Mode_Type):
        pass
    
    def create_controller(self, app_mode: App_Mode_Type):
        pass
    
    def create_view(self, app_mode: App_Mode_Type):
        pass