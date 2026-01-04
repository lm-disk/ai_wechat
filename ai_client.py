import json
import openai
from prompts import PERSONAS

class AIClient:
    def __init__(self, config_path="config.json"):
        self.load_config(config_path)
        self.client = None
        self.history = []
        self.system_prompt = PERSONAS.get(self.config.get("selected_persona", "friend"))
        
        api_key = self.config.get("openai_api_key")
        base_url = self.config.get("openai_base_url")
        
        if api_key:
            self.client = openai.OpenAI(
                api_key=api_key,
                base_url=base_url if base_url else None
            )
        else:
            print("警告: 未配置 OpenAI API Key，AI 功能将无法使用。")

    def load_config(self, path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                self.config = json.load(f)
        except Exception as e:
            print(f"读取配置文件失败: {e}")
            self.config = {}

    def get_reply(self, user_msg, history_limit=None):
        if not self.client:
            return "（AI 尚未配置，请在 config.json 中填入 Key）"

        if history_limit is None:
            history_limit = self.config.get("history_limit", 10)

        self.history.append({"role": "user", "content": user_msg})
        
        if len(self.history) > history_limit * 2:
            self.history = self.history[-(history_limit * 2):]

        messages = [{"role": "system", "content": self.system_prompt}] + self.history

        try:
            response = self.client.chat.completions.create(
                model=self.config.get("model_name", "gpt-3.5-turbo"),
                messages=messages,
                temperature=0.7
            )
            
            reply = response.choices[0].message.content.strip()
            
            self.history.append({"role": "assistant", "content": reply})
            
            return reply

        except Exception as e:
            print(f"AI 接口调用失败: {e}")
            return None

    def update_persona(self, persona_key):
        if persona_key in PERSONAS:
            self.system_prompt = PERSONAS[persona_key]
            self.history = []
            print(f"人设已切换为: {persona_key}")
            return True
        return False