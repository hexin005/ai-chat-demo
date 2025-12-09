import os
import requests
import json
from dotenv import load_dotenv

class SecureAPIClient:
    def __init__(self):
        # 加载.env文件中的环境变量
        load_dotenv()
        
        # 从环境变量安全获取API密钥
        self.api_key = os.getenv('ARK_API_KEY')
        if not self.api_key:
            raise EnvironmentError("未设置ARK_API_KEY环境变量")
        
        # API端点配置
        self.endpoints = {
            'chat': 'https://ark.cn-beijing.volces.com/api/v3/chat/completions',
            'image': 'https://ark.cn-beijing.volces.com/api/v3/images/generations'
        }
        self.timeout = 30
    
    def _create_headers(self):
        """创建请求头，包含API密钥"""
        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
    
    def call_chat_api(self, message, model="doubao-seed-1-6-vision-250815"):
        """安全调用聊天API"""
        try:
            headers = self._create_headers()
            
            # 构建请求数据
            payload = {
                "model": model,
                "messages": [
                    {"role": "user", "content": message}
                ],
                "temperature": 0.7,
                "max_tokens": 1000
            }
            
            print("正在发送API请求...")
            response = requests.post(
                self.endpoints['chat'],
                headers=headers,
                json=payload,
                timeout=self.timeout
            )
            
            # 安全处理响应，不打印完整响应（可能包含敏感信息）
            if response.status_code == 200:
                data = response.json()
                if "choices" in data and data["choices"]:
                    return data["choices"][0].get("message", {}).get("content", "")
                else:
                    return "API返回格式不正确"
            else:
                # 不打印完整错误信息，避免泄露密钥相关内容
                return f"API调用失败: 状态码 {response.status_code}"
                
        except Exception as e:
            # 异常处理时不打印完整错误堆栈，避免泄露敏感信息
            print(f"发生错误，请检查日志了解详情")
            # 在实际应用中，应该记录详细错误到日志文件
            return f"调用过程中发生错误"
    
    def generate_image(self, prompt, size="2K"):
        """安全调用图像生成API"""
        try:
            headers = self._create_headers()
            
            payload = {
                "model": "doubao-seedream-4-0-250828",
                "prompt": prompt,
                "size": size,
                "response_format": "url",
                "sequential_image_generation": "disabled",
                "stream": False,
                "watermark": True
            }
            
            print("正在生成图像...")
            response = requests.post(
                self.endpoints['image'],
                headers=headers,
                json=payload,
                timeout=60  # 图像生成需要更长时间
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'data' in data and data['data'] and 'url' in data['data'][0]:
                    return data['data'][0]['url']
                else:
                    return "图像生成失败: 返回格式不正确"
            else:
                return f"图像API调用失败: 状态码 {response.status_code}"
                
        except Exception as e:
            print(f"发生错误，请检查日志了解详情")
            return f"图像生成过程中发生错误"

    def clear_chat_history(self):
        """清除对话历史（如果需要维护对话上下文）"""
        # 此方法可以扩展为维护对话历史
        pass
