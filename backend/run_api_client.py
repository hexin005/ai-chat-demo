import argparse
import sys
import os
from multi_model_api_client import MultiModelAPIClient
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    """命令行工具主函数，统一入口点"""
    parser = argparse.ArgumentParser(description='多模型AI API客户端命令行工具')
    
    # 创建子命令解析器
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # chat命令 - 发送文本消息
    chat_parser = subparsers.add_parser('chat', help='发送文本消息到AI模型')
    chat_parser.add_argument('message', help='要发送的消息内容')
    chat_parser.add_argument('--model', '-m', default='model1', choices=['model1', 'model2'],
                           help='选择使用的模型 (默认: model1)')
    chat_parser.add_argument('--temperature', '-t', type=float, default=0.7,
                           help='生成温度参数 (默认: 0.7)')
    chat_parser.add_argument('--max-tokens', type=int, default=1000,
                           help='最大生成token数 (默认: 1000)')
    
    # image命令 - 生成图像
    image_parser = subparsers.add_parser('image', help='生成AI图像')
    image_parser.add_argument('prompt', help='图像生成提示词')
    image_parser.add_argument('--model', '-m', default='model1', choices=['model1', 'model2'],
                            help='选择使用的模型 (默认: model1)')
    image_parser.add_argument('--size', '-s', default='2K', choices=['2K', '1K'],
                            help='图像尺寸 (默认: 2K)')
    
    # interactive命令 - 交互式模式
    subparsers.add_parser('interactive', help='启动交互式模式')
    
    args = parser.parse_args()
    
    try:
        client = MultiModelAPIClient()
        
        if args.command == 'chat':
            # 执行单次聊天
            result = client.call_chat_api(
                args.message,
                model_name=args.model,
                temperature=args.temperature,
                max_tokens=args.max_tokens
            )
            
            if result['success']:
                print(f"\n===== AI回复 (使用{args.model}) =====")
                print(result['content'])
            else:
                print(f"\n❌ 错误: {result['error']}")
                sys.exit(1)
        
        elif args.command == 'image':
            # 执行单次图像生成
            result = client.generate_image(
                args.prompt,
                model_name=args.model,
                size=args.size
            )
            
            if result['success']:
                print(f"\n===== 图像生成成功 (使用{args.model}) =====")
                print(f"图像URL: {result['image_url']}")
            else:
                print(f"\n❌ 错误: {result['error']}")
                sys.exit(1)
        
        elif args.command == 'interactive':
            # 启动交互式模式
            interactive_mode(client)
        
        else:
            # 如果没有提供命令，显示帮助信息
            parser.print_help()
            sys.exit(1)
    
    except Exception as e:
        logger.error(f"程序运行出错: {str(e)}")
        print(f"\n❌ 程序运行出错: {str(e)}")
        sys.exit(1)

def interactive_mode(client):
    """交互式模式实现"""
    print("===== 多模型API客户端 - 交互式模式 =====")
    print("输入 'exit' 或 'quit' 退出")
    print("输入 'help' 查看命令帮助")
    
    current_model = 'model1'  # 默认模型
    
    while True:
        try:
            command = input(f"\n[{current_model}]> ").strip()
            
            if command.lower() in ['exit', 'quit', 'bye']:
                print("谢谢使用，再见！")
                break
            
            elif command.lower() == 'help':
                show_help()
            
            elif command.lower().startswith('model '):
                # 切换模型
                model_cmd = command.split(' ', 1)
                if len(model_cmd) > 1:
                    new_model = model_cmd[1].strip()
                    if new_model in ['model1', 'model2']:
                        current_model = new_model
                        print(f"已切换到模型: {current_model}")
                    else:
                        print("无效的模型选择，请使用 'model1' 或 'model2'")
                else:
                    print(f"当前模型: {current_model}")
            
            elif command.lower().startswith('image '):
                # 生成图像
                parts = command.split(' ', 1)
                if len(parts) > 1:
                    prompt = parts[1]
                    print(f"正在生成图像，提示词: {prompt}")
                    result = client.generate_image(prompt, model_name=current_model)
                    if result['success']:
                        print(f"\n图像URL: {result['image_url']}")
                    else:
                        print(f"\n❌ 错误: {result['error']}")
                else:
                    print("请提供图像生成提示词")
            
            elif command:
                # 默认执行聊天
                result = client.call_chat_api(command, model_name=current_model)
                if result['success']:
                    print(f"\n{result['content']}")
                else:
                    print(f"\n❌ 错误: {result['error']}")
        
        except KeyboardInterrupt:
            print("\n操作被中断")
        except Exception as e:
            logger.error(f"交互过程中出错: {str(e)}")
            print(f"\n❌ 发生错误: {str(e)}")

def show_help():
    """显示帮助信息"""
    print("\n可用命令:")
    print("  [message]                - 发送消息到当前模型")
    print("  image [prompt]           - 使用当前模型生成图像")
    print("  model [model1|model2]    - 切换模型")
    print("  help                     - 显示此帮助信息")
    print("  exit/quit/bye            - 退出程序")

if __name__ == "__main__":
    main()