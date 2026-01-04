import uiautomation as auto
import pyautogui
import pyperclip
import time

class WeChatDriver:
    def __init__(self, config):
        self.config = config
        drag_bottom_abs = config.get("drag_select_bottom_abs") or {}
        drag_top_abs = config.get("drag_select_top_abs") or {}
        input_abs = config.get("input_area_click_abs") or {}

        self.drag_start = (drag_bottom_abs.get("x"), drag_bottom_abs.get("y"))
        self.drag_end = (drag_top_abs.get("x"), drag_top_abs.get("y"))
        self.input_click = (input_abs.get("x"), input_abs.get("y"))
        
        if self.input_click[0] is None and self.drag_start[0] is not None:
             self.input_click = (self.drag_start[0], self.drag_start[1] + 50)
             print(f"⚠️ 自动推算输入框位置 (下顶点 + 50): {self.input_click}")
        self.uia_window = None
        self.find_window()

    def find_window(self):
        print("正在寻找微信窗口...")
        self.uia_window = auto.WindowControl(Name='微信')
        if not self.uia_window.Exists(1):
             self.uia_window = auto.WindowControl(Name='Weixin')
        
        if self.uia_window.Exists(1):
            print("✅ 找到微信窗口")
            return True
        print("❌ 未找到微信窗口")
        return False

    def activate_window(self):
        if self.uia_window and self.uia_window.Exists():
            self.uia_window.SwitchToThisWindow()
            return True
        return False

    def go_to_contact(self, name):
        if not self.activate_window(): return False
        
        time.sleep(0.2)
        pyautogui.hotkey('ctrl', 'f')
        time.sleep(0.5)
        pyperclip.copy(name)
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(1.0)
        pyautogui.press('enter')
        time.sleep(0.5)
        return True

    def get_chat_history_text(self):
        if self.drag_start[0] is None or self.drag_start[1] is None or self.drag_end[0] is None or self.drag_end[1] is None:
            print("❌ 未配置拖拽坐标，无法获取历史")
            return ""

        x1, y1 = self.drag_start
        x2, y2 = self.drag_end

        pyautogui.moveTo(x1, y1)
        time.sleep(0.05)
        pyautogui.mouseDown(button='left')
        time.sleep(0.05)
        pyautogui.moveTo(x2, y2, duration=0.8)
        time.sleep(0.05)
        pyautogui.mouseUp(button='left')
        
        time.sleep(0.2)
        
        pyperclip.copy("") 
        pyautogui.hotkey('ctrl', 'c')
        time.sleep(0.2)
        
        return pyperclip.paste()

    def send_message(self, msg):
        if self.input_click[0] is None or self.input_click[1] is None:
            print("❌ 未配置输入框坐标")
            return False
            
        x, y = self.input_click
        pyautogui.click(x, y)
        time.sleep(0.2)
        
        pyperclip.copy(msg)
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(0.2)
        pyautogui.press('enter')
        return True