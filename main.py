import time
import json
import sys
from wxauto import WeChatDriver
from wechat_bot import WeChatBot
from ai_client import AIClient
import pyautogui

def load_config():
    try:
        with open("config.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def save_config(config):
    with open("config.json", "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=4)

def get_cursor_pos():
    x, y = pyautogui.position()
    return int(x), int(y)

def calibrate(config):
    print("=== 校准模式 ===")
    
    print("1. 拖拽起点（下顶点）：请把鼠标移动到聊天记录最下方空白处，按回车")
    input()
    x1, y1 = get_cursor_pos()
    print(f"起点: {x1}, {y1}")
    
    print("2. 拖拽终点（上顶点）：请把鼠标移动到聊天记录上方（覆盖足够多的历史），按回车")
    input()
    x2, y2 = get_cursor_pos()
    print(f"终点: {x2}, {y2}")
    
    print("3. 输入框点击点：请把鼠标移动到输入框，按回车")
    input()
    x3, y3 = get_cursor_pos()
    print(f"输入框: {x3}, {y3}")
    
    config["drag_select_bottom_abs"] = {"x": x1, "y": y1}
    config["drag_select_top_abs"] = {"x": x2, "y": y2}
    config["input_area_click_abs"] = {"x": x3, "y": y3}
    
    save_config(config)
    print("校准完成！")

def main():
    print("=== AI 微信陪伴助手 ===")
    config = load_config()
    
    if "--calibrate" in sys.argv:
        calibrate(config)
        return

    driver = WeChatDriver(config)
    if not driver.find_window():
        print("程序退出")
        return

    listen_list = config.get("listen_list", [])
    if listen_list:
        target = listen_list[0]
        print(f"正在跳转到联系人: {target}")
        driver.go_to_contact(target)
    else:
        print("未配置联系人")
        return

    ai = AIClient()
    bot = WeChatBot(driver, ai, config)
    
    print("开始监听...")
    try:
        while True:
            bot.process_loop(listen_list)
            time.sleep(5)
            
    except KeyboardInterrupt:
        print("\n停止运行")

if __name__ == "__main__":
    main()