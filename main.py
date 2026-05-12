import argparse
import sys
from ApplicationFactory.AppFactory import (App_Mode_Type, ApplicationFactory, 
                                    GUIApplication,
                                    CLIApplication,
                                    BaseApplication)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UI Framework Runner")
    parser.add_argument("--app", type=str, default="default", help="Name of the application to run")
    parser.add_argument("--mode", type=str, choices=["gui", "cli"], default="gui", help="Running mode (gui/cli)")
    args = parser.parse_args()
    
    app : BaseApplication
    factory : ApplicationFactory = ApplicationFactory()

    mode_mapper = {
        "gui": App_Mode_Type.GUI,
        "cli": App_Mode_Type.CLI
    }
    
    try:
        mode = mode_mapper.get(args.mode)
        if not mode:
            raise ValueError(f"Invalid mode: {args.mode}")
        app = factory.create_application(mode)
        if app:
            app.run()
        else:
            print(f"Failed to create application for mode: {mode}")
    except Exception as e:
        print(f"An error occurred: {e}")
        sys.exit(1)