import os
import requests
import json
import traceback
import logging
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MultiModelAPIClient:
    """多模型API客户端，支持调用不同的AI模型"""
    
    # 在__init__方法中添加image_endpoint初始化
    def __init__(self):
        # 加载.env文件中的环境变量
        load_dotenv()
        logger.info("开始加载环境变量...")
        
        # 打印环境变量加载状态
        model1_key = os.getenv('MODEL1_API_KEY')
        model2_key = os.getenv('MODEL2_API_KEY')
        logger.info(f"MODEL1_API_KEY 已加载: {model1_key is not None}")
        logger.info(f"MODEL2_API_KEY 已加载: {model2_key is not None}")
        
        # 从环境变量初始化两个不同模型的API配置
        self.models = {
            "model1": {
                "api_key": model1_key or '9450f067-10e0-49a5-8949-4df0bbe86967',
                "endpoint": os.getenv('MODEL1_ENDPOINT', 'https://ark.cn-beijing.volces.com/api/v3/chat/completions'),
                "timeout": int(os.getenv('MODEL1_TIMEOUT', '60')),
                "default_model": os.getenv('MODEL1_DEFAULT_MODEL', 'doubao-seed-1-6-vision-250815')
            },
            "model2": {
                "api_key": model2_key or 'ebc60465-6a32-49d6-9afd-40da7c4b9f1c',
                "endpoint": os.getenv('MODEL2_ENDPOINT', 'https://ark.cn-beijing.volces.com/api/v3/chat/completions'),
                "timeout": int(os.getenv('MODEL2_TIMEOUT', '60')),
                "default_model": os.getenv('MODEL2_DEFAULT_MODEL', 'doubao-seed-1-6-vision-250815')
            }
        }
        
        # 初始化图像生成端点 - 这是缺失的关键行！
        self.image_endpoint = os.getenv('IMAGE_GENERATION_ENDPOINT', 'https://ark.cn-beijing.volces.com/api/v3/images/generations')
        logger.info(f"图像生成端点: {self.image_endpoint}")
        
        logger.info("环境变量加载完成")
    
    def _create_headers(self, api_key: str) -> Dict[str, str]:
        """创建请求头，包含API密钥"""
        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
    
    def call_chat_api(self, message: str, model_name: str = "model1", 
                     custom_model: Optional[str] = None, 
                     temperature: float = 0.7, 
                     max_tokens: int = 1000) -> Dict[str, Any]:
        """
        调用聊天API，支持选择不同的模型
        
        Args:
            message (str): 用户消息内容
            model_name (str): 选择要使用的模型配置，支持'model1'或'model2'
            custom_model (str, optional): 自定义模型名称，优先级高于默认配置
            temperature (float): 生成温度参数
            max_tokens (int): 最大生成token数
            
        Returns:
            Dict: 包含成功状态和响应内容的字典
        """
        try:
            # 验证模型选择
            if model_name not in self.models:
                logger.error(f"不支持的模型: {model_name}")
                return {
                    "success": False,
                    "error": f"不支持的模型: {model_name}，请选择'model1'或'model2'"
                }
            
            model_config = self.models[model_name]
            headers = self._create_headers(model_config["api_key"])
            
            # 构建请求数据
            payload = {
                "model": custom_model or model_config["default_model"],
                "messages": [
                    {"role": "user", "content": message}
                ],
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            
            logger.info(f"正在使用 {model_name} 发送API请求...")
            response = requests.post(
                model_config["endpoint"],
                headers=headers,
                json=payload,
                timeout=model_config["timeout"]
            )
            
            # 处理响应
            if response.status_code == 200:
                data = response.json()
                if "choices" in data and data["choices"]:
                    logger.info(f"API调用成功，使用模型: {model_name}")
                    return {
                        "success": True,
                        "content": data["choices"][0].get("message", {}).get("content", ""),
                        "model_used": model_name,
                        "full_response": data  # 保存完整响应供调试使用
                    }
                else:
                    logger.warning("API返回格式不正确")
                    return {
                        "success": False,
                        "error": "API返回格式不正确",
                        "response_data": data
                    }
            else:
                logger.error(f"API调用失败: 状态码 {response.status_code}")
                return {
                    "success": False,
                    "error": f"API调用失败: 状态码 {response.status_code}",
                    "response_text": response.text[:200] + "..." if len(response.text) > 200 else response.text  # 限制错误信息长度
                }
                
        except requests.Timeout:
            logger.error("请求超时")
            return {
                "success": False,
                "error": "请求超时，请稍后重试"
            }
        except requests.ConnectionError:
            logger.error("网络连接错误")
            return {
                "success": False,
                "error": "网络连接错误，请检查网络设置"
            }
        except Exception as e:
            logger.error(f"调用过程中发生错误: {str(e)}")
            logger.debug(traceback.format_exc())  # 只在调试级别记录详细堆栈
            return {
                "success": False,
                "error": f"调用过程中发生错误: {str(e)}"
            }
    
    # 确保generate_image方法使用正确的端点
    def generate_image(self, prompt: str, model_name: str = "model1", 
                      size: str = "2K", 
                      response_format: str = "url") -> Dict[str, Any]:
        """
        使用指定模型生成图像
        
        Args:
            prompt (str): 图像生成提示词
            model_name (str): 选择要使用的模型配置
            size (str): 图像尺寸，支持'2K'、'1K'等
            response_format (str): 响应格式，支持'url'或其他格式
            
        Returns:
            Dict: 包含成功状态和图像URL的字典
        """
        try:
            # 验证模型选择
            if model_name not in self.models:
                logger.error(f"不支持的模型: {model_name}")
                return {
                    "success": False,
                    "error": f"不支持的模型: {model_name}，请选择'model1'或'model2'"
                }
            
            model_config = self.models[model_name]
            headers = self._create_headers(model_config["api_key"])
            
            payload = {
                "model": "doubao-seedream-4-0-250828",
                "prompt": prompt,
                "size": size,
                "response_format": response_format,
                "sequential_image_generation": "disabled",
                "stream": False,
                "watermark": True
            }
            
            logger.info(f"正在使用 {model_name} 生成图像...")
            # 确保使用正确的图像生成端点
            response = requests.post(
            self.image_endpoint,  # 现在这个属性已正确初始化
            headers=headers,
            json=payload,
            timeout=60  # 图像生成需要更长时间
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'data' in data and data['data'] and 'url' in data['data'][0]:
                    logger.info(f"图像生成成功，使用模型: {model_name}")
                    return {
                        "success": True,
                        "image_url": data['data'][0]['url'],
                        "model_used": model_name
                    }
                else:
                    logger.warning("图像生成失败: 返回格式不正确")
                    return {
                        "success": False,
                        "error": "图像生成失败: 返回格式不正确",
                        "response_data": data
                    }
            else:
                logger.error(f"图像API调用失败: 状态码 {response.status_code}")
                return {
                    "success": False,
                    "error": f"图像API调用失败: 状态码 {response.status_code}",
                    "response_text": response.text[:200] + "..." if len(response.text) > 200 else response.text
                }
                
        except requests.Timeout:
            logger.error("图像生成请求超时")
            return {"success": False, "error": "图像生成请求超时"}
        except requests.ConnectionError:
            logger.error("网络连接错误")
            return {"success": False, "error": "网络连接错误"}
        except Exception as e:
            logger.error(f"图像生成过程中发生错误: {str(e)}")
            logger.debug(traceback.format_exc())
            return {
                "success": False,
                "error": f"图像生成过程中发生错误: {str(e)}"
            }

# 使用示例
# 注意：这个示例现在只作为参考，实际命令行功能将在单独的脚本中实现
def main():
    print("===== 多模型API调用客户端 ======")
    
    try:
        # 创建多模型API客户端
        client = MultiModelAPIClient()
        
        while True:
            print("\n请选择操作:")
            print("1. 发送文本消息 (使用model1)")
            print("2. 发送文本消息 (使用model2)")
            print("3. 生成图像 (使用model1)")
            print("4. 生成图像 (使用model2)")
            print("0. 退出")
            
            choice = input("请输入选项 (0-4): ")
            
            if choice == "0":
                print("谢谢使用，再见！")
                break
            
            elif choice == "1":
                message = input("请输入您的问题: ")
                if message.strip():
                    result = client.call_chat_api(message, model_name="model1")
                    if result["success"]:
                        print(f"\n===== 回复 (使用model1) =====")
                        print(result["content"])
                    else:
                        print(f"\n❌ 错误: {result['error']}")
                else:
                    print("问题不能为空，请重新输入")
            
            elif choice == "2":
                message = input("请输入您的问题: ")
                if message.strip():
                    result = client.call_chat_api(message, model_name="model2")
                    if result["success"]:
                        print(f"\n===== 回复 (使用model2) =====")
                        print(result["content"])
                    else:
                        print(f"\n❌ 错误: {result['error']}")
                else:
                    print("问题不能为空，请重新输入")
            
            elif choice == "3":
                prompt = input("请输入图像描述: ")
                if prompt.strip():
                    print("可选尺寸: 2K, 1K")
                    size = input("请输入图像尺寸 (默认: 2K): ") or "2K"
                    if size not in ["2K", "1K"]:
                        size = "2K"
                        print("使用默认尺寸: 2K")
                    
                    result = client.generate_image(prompt, model_name="model1", size=size)
                    if result["success"]:
                        print(f"\n===== 图像生成结果 (使用model1) =====")
                        print(f"图像URL: {result['image_url']}")
                    else:
                        print(f"\n❌ 错误: {result['error']}")
                else:
                    print("图像描述不能为空，请重新输入")
            
            elif choice == "4":
                prompt = input("请输入图像描述: ")
                if prompt.strip():
                    print("可选尺寸: 2K, 1K")
                    size = input("请输入图像尺寸 (默认: 2K): ") or "2K"
                    if size not in ["2K", "1K"]:
                        size = "2K"
                        print("使用默认尺寸: 2K")
                    
                    result = client.generate_image(prompt, model_name="model2", size=size)
                    if result["success"]:
                        print(f"\n===== 图像生成结果 (使用model2) =====")
                        print(f"图像URL: {result['image_url']}")
                    else:
                        print(f"\n❌ 错误: {result['error']}")
                else:
                    print("图像描述不能为空，请重新输入")
            
            else:
                print("无效的选项，请重新输入")
                
    except Exception as e:
        print(f"发生未知错误: {str(e)}")
        logger.error(f"发生未知错误: {str(e)}")
        logger.debug(traceback.format_exc())

if __name__ == "__main__":
    main()