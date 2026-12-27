
import subprocess
import time

from pynput import mouse
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer

from ui import MacroUI


class MacroController:
    def __init__(self, ui):
        self.ui = ui

        self.user_workspace = 0
        self.sober_workspace = 1

        self.interval = 5

        self.click_x = None
        self.click_y = None

        self.capturing = False
        self.running = False

        self.timer = QTimer()
        self.timer.timeout.connect(self.click_sober)

    # -------------------------
    # RUN COMMAND
    # -------------------------
    def run(self, cmd):
        return subprocess.run(
            cmd,
            check=True,
            capture_output=True,
            text=True
        )

    # -------------------------
    # GET MOUSE POSITION
    # -------------------------
    def get_mouse_pos(self):
        out = self.run(
            ["xdotool", "getmouselocation", "--shell"]
        ).stdout

        data = {}

        for line in out.splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                data[k] = int(v)

        return data["X"], data["Y"]

    # -------------------------
    # GET SCREEN CENTER
    # -------------------------
    def get_screen_center(self):
        out = self.run(
            ["xdotool", "getdisplaygeometry"]
        ).stdout.strip()

        w, h = map(int, out.split())

        return w // 2, h // 2

    # -------------------------
    # WORKSPACE SYNCHRONIZATION
    # -------------------------
    def wait_for_workspace(self, workspace, timeout=2.0):
        start = time.monotonic()

        while time.monotonic() - start < timeout:
            current = self.run(
                ["xdotool", "get_desktop"]
            ).stdout.strip()

            if int(current) == workspace:
                return True

            time.sleep(0.01)

        raise TimeoutError(
            f"Workspace {workspace} switch timed out."
        )

    # -------------------------
    # MOUSE LOCK
    # -------------------------
    def disable_mouse(self):
        device_id = self.ui.device_id_input.value()

        self.run(
            ["xinput", "disable", str(device_id)]
        )

        print(f"Mouse locked. Device ID: {device_id}")

        return device_id

    def enable_mouse(self, device_id):
        if device_id is None:
            return

        self.run(
            ["xinput", "enable", str(device_id)]
        )

        print(f"Mouse unlocked. Device ID: {device_id}")

    # -------------------------
    # DOUBLE CLICK
    # -------------------------
    
    def instant_click(self, x, y):
        self.run([
            "xdotool",
            "mousemove", "--sync", str(x), str(y)
        ])

        time.sleep(0.05)

        self.run(["xdotool", "click", "1"])

        time.sleep(0.01)

        self.run(["xdotool", "click", "1"])

        print(f"Clicked twice at ({x}, {y})")


    # -------------------------
    # MAIN MACRO LOOP
    # -------------------------
    def click_sober(self):
        # Prevent overlapping executions
        if self.running:
            return

        self.running = True

        disabled_device = None
        orig_x = None
        orig_y = None

        try:
            # 1. Save original cursor position
            orig_x, orig_y = self.get_mouse_pos()

            # 2. Lock physical mouse
            disabled_device = self.disable_mouse()

            # 3. Switch to target workspace
            self.run([
                "xdotool",
                "set_desktop",
                str(self.sober_workspace)
            ])

            self.wait_for_workspace(self.sober_workspace)

            # 4. Determine click coordinates
            if self.click_x is not None:
                x, y = self.click_x, self.click_y
            else:
                x, y = self.get_screen_center()

            # 5. Perform both clicks
            self.instant_click(x, y)

            # 6. Switch back to original workspace
            self.run([
                "xdotool",
                "set_desktop",
                str(self.user_workspace)
            ])

            self.wait_for_workspace(self.user_workspace)

            print("Returned to original workspace.")

        except Exception as e:
            print("Macro error:", e)

        finally:
            # 7. Restore workspace if an error occurred
            if orig_x is not None:
                try:
                    current = self.run(
                        ["xdotool", "get_desktop"]
                    ).stdout.strip()

                    if int(current) != self.user_workspace:
                        self.run([
                            "xdotool",
                            "set_desktop",
                            str(self.user_workspace)
                        ])

                        self.wait_for_workspace(
                            self.user_workspace
                        )

                except Exception as e:
                    print("Workspace restore error:", e)

            # 8. Restore original cursor position
            if orig_x is not None:
                try:
                    self.run([
                        "xdotool",
                        "mousemove", "--sync",
                        str(orig_x), str(orig_y)
                    ])

                except Exception as e:
                    print("Cursor restore error:", e)

            # 9. Unlock physical mouse
            if disabled_device is not None:
                try:
                    self.enable_mouse(disabled_device)

                except Exception as e:
                    print("Mouse unlock error:", e)

            self.running = False

    # -------------------------
    # START / STOP
    # -------------------------
    def start(self):
        self.timer.start(self.interval * 1000)
        print(f"Macro started. Interval: {self.interval}s")

    def stop(self):
        self.timer.stop()
        print("Macro stopped.")

    # -------------------------
    # CAPTURE CLICK POSITION
    # -------------------------
    def start_capture(self):
        if self.capturing:
            return

        self.capturing = True
        self.ui.coord_label.setText(
            "Click anywhere to set position..."
        )

        def on_click(x, y, button, pressed):
            if pressed:
                self.click_x = x
                self.click_y = y

                self.ui.coord_label.setText(
                    f"Position: ({x}, {y})"
                )

                print("Saved coordinates:", x, y)

                self.capturing = False
                return False

        mouse.Listener(on_click=on_click).start()


# -------------------------
# MAIN APP
# -------------------------
def main():
    app = QApplication([])

    app.setApplicationName("Anti AFK")
    app.setDesktopFileName("Anti AFK.desktop")

    ui = MacroUI()
    controller = MacroController(ui)

    # Interval setting
    ui.interval_input.valueChanged.connect(
        lambda v: setattr(controller, "interval", v)
    )

    # Start / Stop
    def toggle():
        if ui.toggle_button.isChecked():
            controller.start()
            ui.toggle_button.setText("Stop")
        else:
            controller.stop()
            ui.toggle_button.setText("Start")

    ui.toggle_button.clicked.connect(toggle)

    # Capture coordinates
    ui.coord_button.clicked.connect(
        controller.start_capture
    )

    ui.show()

    app.exec()


if __name__ == "__main__":
    main()
