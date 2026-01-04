import random
import time

class WeChatBot:
    def __init__(self, driver, ai_client, config):
        self.driver = driver
        self.ai = ai_client
        self.config = config
        
        self.last_tail_signature = ()
        self.last_history_text = ""
        self.last_msg_content = ""
        
        self.my_aliases = set(config.get("my_sender_aliases", ["我", ".", "Self"]))
        if config.get("my_nickname") and config.get("my_nickname") != "YourNameHere":
            self.my_aliases.add(config.get("my_nickname"))

    def parse_messages(self, text):
        if not text: return []
        lines = text.strip().splitlines()
        return lines

    def get_latest_valid_msg(self, text):
        if not text: return None, None
        
        lines = [l.strip() for l in text.strip().splitlines() if l.strip()]
        if not lines: return None, None
        return "Unknown", lines[-1]

    def is_new_message(self, text):
        if not text: return False
        if text == self.last_history_text:
            return False
            
        lines = [l.strip() for l in text.strip().splitlines() if l.strip()]
        if not lines: return False
        
        last_line = lines[-1]
        if "：" in last_line:
            parts = last_line.split("：", 1)
        elif ":" in last_line:
            parts = last_line.split(":", 1)
        else:
            return True
            
        sender = parts[0].strip()
        
        if sender in self.my_aliases:
            self.last_history_text = text
            return False
            
        return True

    def process_loop(self, listen_list):
        def normalize_lines(text):
            return [l.strip() for l in (text or "").splitlines() if l.strip()]

        def extract_tail_signature(text, n=3):
            lines = normalize_lines(text)
            msg_lines = []
            for line in lines:
                if "：" in line:
                    sender = line.split("：", 1)[0].strip()
                    if sender:
                        msg_lines.append(line)
                    continue
                if ":" in line:
                    sender = line.split(":", 1)[0].strip()
                    if sender:
                        msg_lines.append(line)
            if msg_lines:
                return tuple(msg_lines[-n:])
            return tuple(lines[-n:])

        def parse_sender_content(line):
            if not line:
                return None, None
            if "：" in line:
                parts = line.split("：", 1)
                return parts[0].strip(), parts[1].strip()
            if ":" in line:
                parts = line.split(":", 1)
                return parts[0].strip(), parts[1].strip()
            return None, line.strip()

        try:
            current_text = self.driver.get_chat_history_text()
        except Exception as e:
            print(f"获取聊天记录失败: {e}")
            return
        
        if not current_text:
            return

        current_sig = extract_tail_signature(current_text, 3)
        if current_sig == self.last_tail_signature:
            return 
            
        print("检测到聊天记录变化...")
        print("当前复制到的聊天记录：")
        print(current_text)
        
        print("等待 20 秒以确保消息接收完整...")
        time.sleep(20)
        
        try:
            final_text = self.driver.get_chat_history_text()
        except Exception as e:
            print(f"二次获取聊天记录失败: {e}")
            return
        if not final_text:
            return
        print("二次复制到的聊天记录：")
        print(final_text)
        
        final_tail_lines = list(extract_tail_signature(final_text, 3))
        self.last_tail_signature = tuple(final_tail_lines)
        self.last_history_text = "\n".join(final_tail_lines)
        
        if not final_tail_lines:
            return

        last_msg = final_tail_lines[-1]
        print(f"最后一条消息: {last_msg}")
        
        sender, content = parse_sender_content(last_msg)
            
        if sender in self.my_aliases:
            return
        if not sender:
            return

        if sender and sender not in listen_list:
            return

        if content == self.last_msg_content:
            return
        self.last_msg_content = content
        
        if sender:
            print(f"收到 [{sender}] 新消息: {content}")
        else:
            print(f"收到新消息: {content}")
        print("正在请求 AI 回复...")
        
        full_lines = normalize_lines(final_text)
        context = "\n".join(full_lines[-50:])
        
        target_name = listen_list[0] if listen_list else "对方"
        my_names = list(self.my_aliases)
        
        prompt = f"""
【聊天背景信息】
我（用户）的昵称/别名：{my_names}
对方（你需要回复的人）的昵称：{target_name}

【聊天记录】
{context}

【指令】
请根据上方聊天记录，识别出最新的对话语境。
我是“我”，对方是“{target_name}”。
请针对“{target_name}”发的消息进行回复。

【关键要求】
1. 你可以一次回复多条消息，以模拟真人聊天的节奏（比如先发一条短的，再发一条补充）。
2. 请务必使用 "|||" (三个竖线) 作为多条回复之间的分隔符。
3. 如果只需回复一条，则不需要分隔符,尽量岔这来1、2、3条都得有这样子，不能一直回复两条。
4. 请完全沉浸在设定的人设中（见系统提示词），直接输出回复内容，不要包含任何解释。

例如：
好的呀|||我马上就来|||等我哦😘
"""
        print(f"====== 发送给 AI 的 Prompt ======\n{prompt}\n================================")
        
        try:
            reply = self.ai.get_reply(prompt)
        except Exception as e:
            print(f"AI 调用失败: {e}")
            return
        
        if reply:
            print(f"AI 原始回复: {reply}")
            
            # 解析多条消息
            messages = [m.strip() for m in reply.split("|||") if m.strip()]
            
            for msg in messages:
                print(f"准备发送: {msg}")
                # 拟人化延迟
                min_wait = float(self.config.get("reply_interval_min", 2))
                max_wait = float(self.config.get("reply_interval_max", 5))
                # 消息越长延迟越久
                extra_wait = min(4, max(0, len(msg) * 0.1))
                
                # 第一条消息前的延迟可以稍微长一点（思考时间），后续消息可以短一点（打字时间）
                sleep_time = random.uniform(min_wait, max_wait) + extra_wait
                print(f"等待 {sleep_time:.1f}s ...")
                time.sleep(sleep_time)
                
                try:
                    self.driver.send_message(msg)
                except Exception as e:
                    print(f"发送消息失败: {e}")
                    return
                print("已发送")