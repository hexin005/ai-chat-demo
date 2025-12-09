# 在文件顶部导入必要的模块
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import base64
import json
import logging
import os
import requests
from io import BytesIO
from PIL import Image

# 导入多模型API客户端（移除不再需要的导入）
# 将第13行的导入语句：

# 修改为：
from multi_model_api_client import MultiModelAPIClient

app = Flask(__name__)
# 配置CORS，允许所有来源
CORS(app, origins='*', allow_headers='*', methods=['GET', 'POST', 'OPTIONS'])

# 创建多模型API客户端实例
multi_model_client = MultiModelAPIClient()

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 更新图片生成端点以支持多模型
@app.route('/api/generate_image', methods=['POST'])
def generate_image_api():
    try:
        data = request.get_json()
        
        if not data or 'prompt' not in data:
            return jsonify({'success': False, 'error': '缺少必要的参数'})
        
        prompt = data['prompt']
        model_name = data.get('model', 'model1')  # 支持指定模型，默认为model1
        size = data.get('size', '2K')
        
        # 验证提示词长度
        if len(prompt) > 500:
            return jsonify({'success': False, 'error': '提示词不能超过500个字符'})
        
        # 使用多模型客户端生成图像
        result = multi_model_client.generate_image(prompt, model_name=model_name, size=size)
        
        if result['success']:
            return jsonify({
                'success': True,
                'image_url': result['image_url'],
                'model_used': result['model_used']
            })
        else:
            return jsonify({
                'success': False,
                'error': result.get('error', '生成图片失败，请重试')
            })
    
    except Exception as e:
        logger.error(f'生成图片时发生错误: {str(e)}')
        return jsonify({
            'success': False,
            'error': f'服务器内部错误: {str(e)}'
        })

# 更新聊天端点以支持多模型
# 增强日志记录，帮助调试
@app.route('/api/chat', methods=['POST'])
def chat_api():
    try:
        data = request.get_json()
        logger.info(f"收到聊天请求: {json.dumps(data, ensure_ascii=False)}")
        
        if not data or 'question' not in data:
            logger.error("缺少必要的参数: question")
            return jsonify({'success': False, 'error': '缺少必要的参数'})
        
        question = data['question']
        model_name = data.get('model', 'model1')
        
        logger.info(f"使用模型 {model_name} 处理请求，问题: {question[:50]}...")
        result = multi_model_client.call_chat_api(question, model_name=model_name)
        logger.info(f"模型返回结果: 成功={result['success']}, 内容长度={len(result.get('content', ''))}")
        
        if result['success']:
            return jsonify({
                'success': True,
                'answer': result['content'],
                'model_used': result['model_used']
            })
        else:
            error_msg = result.get('error', '未知错误')
            logger.warning(f"模型调用失败: {error_msg}")
            return jsonify({
                'success': False,
                'error': error_msg
            })
    
    except Exception as e:
        logger.error(f'处理聊天请求时发生错误: {str(e)}', exc_info=True)
        return jsonify({
            'success': False,
            'error': f'服务器内部错误: {str(e)}'
        })

# 添加获取可用模型列表的端点
@app.route('/api/models', methods=['GET'])
def get_models():
    return jsonify({
        'success': True,
        'models': ['model1', 'model2']
    })

# 静态文件服务路由（保持不变）
@app.route('/')
def index():
    try:
        return send_from_directory('.', 'index.html')
    except Exception as e:
        logger.error(f'提供静态文件时出错: {str(e)}')
        return f'无法加载页面: {str(e)}', 500

# Flask应用运行入口
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)