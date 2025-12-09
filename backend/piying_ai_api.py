import requests
import base64
import json
import traceback
import os
from dotenv import load_dotenv
from typing import List, Dict, Optional, Union, Tuple

class PiyingAI:
    def __init__(self):
        # 加载环境变量
        load_dotenv()
        
        # API配置 - 火山方舟API
        self.API_CONFIG = {
            'endpoint': os.getenv('MODEL2_ENDPOINT', 'https://ark.cn-beijing.volces.com/api/v3/chat/completions'),
            'apiKey': os.getenv('MODEL2_API_KEY'),
            'timeout': int(os.getenv('MODEL2_TIMEOUT', '30')),
            'model': os.getenv('MODEL2_DEFAULT_MODEL', 'doubao-seed-1-6-vision-250815')
        }
        
        # 确保API密钥已配置
        if not self.API_CONFIG['apiKey']:
            raise ValueError("API密钥未配置，请在.env文件中设置MODEL2_API_KEY")
        
        # 对话历史管理
        self.conversation_history = []
        
        # 系统提示信息
        self.SYSTEM_PROMPT = """
        你是一个专业的皮影艺术知识助手，精通皮影戏的历史、制作工艺、流派特色等方面的知识。你还具备图像分析能力，可以识别和解析皮影相关图片。

        回答用户问题时，请先思考，然后再给出最终答案。请按照以下格式回答：

        **思考过程**：
        [在这里详细展示你的思考过程，分析问题，考虑不同角度，引用相关知识]

        **最终答案**：
        [简洁明了的最终回答]

        请用友好、专业的语言回答，确保内容准确且有深度。如果问题超出你的知识范围，请诚实表示并提供可能的参考方向。
        """
        
        # 当前上传的图像URL
        self.uploaded_image_url = None
    
    def encode_image_to_base64(self, image_path: str) -> Optional[str]:
        """将本地图像文件编码为base64字符串"""
        try:
            with open(image_path, "rb") as image_file:
                return base64.b64encode(image_file.read()).decode('utf-8')
        except Exception as e:
            print(f"图像编码错误: {e}")
            return None
    
    def set_image(self, image_path: str = None, base64_str: str = None) -> bool:
        """设置要分析的图像"""
        if image_path:
            base64_str = self.encode_image_to_base64(image_path)
            if base64_str:
                self.uploaded_image_url = f"data:image/jpeg;base64,{base64_str}"
                return True
        elif base64_str:
            self.uploaded_image_url = base64_str
            return True
        return False
    
    def clear_image(self) -> None:
        """清除已设置的图像"""
        self.uploaded_image_url = None
    
    def generate_backup_response(self, question: str) -> str:
        """当API调用失败时，生成备用回答 - 改进版，支持更广泛的问题"""
        has_image = self.uploaded_image_url is not None
        
        # 如果有图像，优先提供图像相关的思考和回答
        if has_image:
            thinking = '用户上传了一张图片，由于API调用失败，我无法直接分析图像内容。但基于皮影艺术knowledge，我可以提供一些关于如何分析皮影图像的一般性思路。'
            answer = '很抱歉，由于系统限制，我无法直接分析您上传的图像。如果您能告诉我图片中展示的是什么类型的皮影（人物、动物、场景等）或有什么具体特征，我可以为您提供更准确的信息。'
            return f"**思考过程**：\n{thinking}\n\n**最终答案**：\n{answer}"
        
        # 扩展的关键词匹配逻辑，包含更多主题和问题类型
        backup_responses = {
            # 基础信息类
            '历史': {
                'thinking': '用户询问关于皮影戏的历史，我需要回顾皮影戏的起源和发展脉络。',
                'answer': '皮影戏起源于汉代，据传汉武帝因思念已故李夫人，方士少翁用剪纸投影的方式再现其形象，这是皮影戏最早的记载。唐代得到进一步发展，宋代达到成熟，成为民间广泛流行的艺术形式。'
            },
            '起源': {
                'thinking': '关于皮影戏的起源，历史文献中有明确记载，我需要引用这些信息来回答。',
                'answer': '皮影戏的起源可以追溯到两千多年前的汉代。据《汉书》记载，汉武帝因思念已故的李夫人，方士少翁用棉帛裁成李夫人影像，在灯光下投影于帷幕，汉武帝看到后甚为喜悦。这被认为是皮影戏的雏形。'
            },
            '制作': {
                'thinking': '皮影的制作是一门复杂的工艺，涉及多个步骤，我需要详细介绍制作流程。',
                'answer': '皮影制作通常包括选皮、制皮、画稿、过稿、镂刻、敷彩、熨平、缀结等八道工序。每个步骤都需要精湛的技艺，一件精美的皮影作品往往需要数天甚至数周的时间才能完成。'
            },
            '工序': {
                'thinking': '用户询问皮影制作的具体工序，我需要列出每个步骤及其作用。',
                'answer': '皮影制作工序主要包括：1.选皮：通常选用牛皮、羊皮或驴皮；2.制皮：去除毛发，刮薄、晒平；3.画稿：设计图案；4.过稿：将图案描到皮上；5.镂刻：雕刻细节；6.敷彩：上色；7.熨平：整理形状；8.缀结：连接关节。'
            },
            '流派': {
                'thinking': '中国皮影戏在不同地区发展出了各具特色的流派，我需要介绍主要的系统分类。',
                'answer': '中国皮影戏主要分为七大系统：秦晋影系、滦州影系、山东影系、杭州影系、川鄂滇影系、湘赣影系和潮州影系。每个流派都有其独特的艺术风格和表演特色。'
            },
            '分类': {
                'thinking': '皮影戏可以按照地域等方式进行分类，南北皮影在风格上有明显差异。',
                'answer': '皮影戏按地域可分为北方皮影和南方皮影。北方皮影以滦州皮影为代表，造型粗犷，色彩鲜艳；南方皮影以浙江、四川皮影为代表，造型细腻，动作灵活。'
            },
            '特点': {
                'thinking': '皮影戏有其独特的艺术特点，包括造型、色彩、动作等多个方面。',
                'answer': '皮影戏的艺术特点包括：造型精美、色彩鲜艳、动作灵活、唱腔独特。影人通常由头、上身、下身、两腿、两臂、两手和十指等部分组成，关节处用线连接，便于操纵。'
            },
            '现状': {
                'thinking': '传统艺术在现代社会面临的挑战和保护措施是一个重要话题。',
                'answer': '随着现代娱乐形式的冲击，传统皮影戏面临传承困境。但近年来，通过非遗保护、数字化保存和创新演出形式，皮影戏正在焕发新的生机。许多年轻人开始学习皮影制作和表演，各地也举办各种皮影艺术节和展览活动。'
            },
            
            # 新增：未来发展相关
            '未来': {
                'thinking': '用户询问皮影戏的未来发展，这是一个关于传统艺术现代化的重要问题，需要从多个角度进行思考。',
                'answer': '皮影戏的未来发展可以从以下几个方向探索：1.数字化保护与传播：利用3D建模、VR/AR等技术记录和展示皮影艺术；2.创新演出形式：将传统皮影与现代音乐、舞蹈、戏剧元素结合；3.教育普及：走进学校和社区，培养年轻观众和传承人；4.产业化发展：开发文创产品，拓展皮影艺术的商业价值；5.国际交流：参与国际文化交流活动，提升全球影响力。'
            },
            '发展': {
                'thinking': '思考皮影戏的发展路径，需要结合传统与现代，寻找适合这一古老艺术的创新之路。',
                'answer': '皮影戏的现代发展需要在传承与创新之间找到平衡。一方面要保护传统技艺和表演形式，另一方面要积极拥抱新技术和新媒体。具体措施包括：建立皮影艺术数据库、培养年轻传承人、创新剧目内容、开发数字化展示平台、打造特色文化旅游项目等。通过这些方式，让古老的皮影艺术在现代社会焕发新的生机。'
            },
            '创新': {
                'thinking': '传统艺术的创新是一个值得深入思考的话题，需要既保留核心价值又适应现代审美。',
                'answer': '皮影艺术的创新可以体现在多个方面：1.内容创新：创作反映现代生活的新剧目；2.形式创新：融合现代舞台技术，如灯光、音效、多媒体等；3.材料创新：探索新的制作材料，同时保留传统技艺；4.传播创新：利用互联网、短视频平台扩大影响力；5.参与式创新：让观众参与到皮影艺术的创作和表演中来。创新的关键是在保持皮影艺术本质特征的前提下，使其更好地适应现代社会的需求。'
            },
            
            # 新增：文化意义相关
            '文化': {
                'thinking': '皮影戏作为中国传统文化的重要组成部分，具有深厚的文化内涵和历史价值。',
                'answer': '皮影戏是中国传统文化的瑰宝，具有多方面的文化价值：1.历史价值：见证了中国民间艺术的发展历程；2.艺术价值：融合了绘画、雕刻、音乐、表演等多种艺术形式；3.民俗价值：反映了不同地区的风俗习惯和审美偏好；4.教育价值：承载着传统文化知识和道德观念；5.精神价值：体现了中华民族的创造力和审美追求。保护和传承皮影艺术，对于弘扬中华优秀传统文化具有重要意义。'
            },
            '价值': {
                'thinking': '评估皮影艺术的价值，需要从多个维度进行分析，包括艺术、历史、社会等方面。',
                'answer': '皮影艺术的价值主要体现在以下几个方面：1.艺术价值：精湛的雕刻技艺和独特的表演形式，展现了中国传统艺术的魅力；2.历史价值：作为古老的民间艺术，承载着丰富的历史信息；3.文化价值：是中华文化的重要组成部分，体现了中华民族的审美追求；4.社会价值：在促进文化认同、增强文化自信方面发挥着重要作用；5.经济价值：通过文化acee记录，可以创造就业机会和经济收益。'
            },
            
            # 新增：表演相关
            '表演': {
                'thinking': '皮影戏的表演艺术是其核心魅力所在，需要介绍其独特的表演方式和技巧。',
                'answer': '皮影戏表演是一门独特的艺术，主要包括以下方面：1.操纵技巧：艺人们通过手指的灵活运动，控制皮影人物做出各种动作；2.配音艺术：表演者通常一人分饰多角，通过声音变化表现不同角色；3.音乐伴奏：传统皮影戏通常有专门的乐队伴奏，使用锣鼓、胡琴等乐器；4.光影效果：通过灯光的变化创造不同的舞台氛围；5.即兴发挥：优秀的皮影艺人能够根据现场情况进行即兴表演，增强演出的生动性。'
            },
            '艺人': {
                'thinking': '皮影艺人是传承和发展这一艺术的核心力量，需要介绍他们的重要性。',
                'answer': '皮影艺人是皮影艺术的传承者和创造者，他们通常需要掌握多种技能：雕刻、绘画、表演、配音等。传统上，皮影技艺多为家族传承或师徒相授。然而，随着社会的变迁，许多年轻一代不愿从事这一行业，导致艺人老龄化严重。近年来，通过非遗保护政策的支持，一些年轻艺人开始学习这门技艺，同时也有一些高校开设相关专业，为皮影艺术的传承注入新的活力。'
            },
            
            # 新增：常见问题补充
            '保护': {
                'thinking': '如何有效保护皮影这一非物质文化遗产，是一个需要全社会共同关注的问题。',
                'answer': '保护皮影艺术的主要措施包括：1.记录保存：对传统剧目、技艺和艺人进行全面记录和数字化保存；2.传承培养：建立传承人制度，支持老艺人带徒授艺；3.教育推广：将皮影艺术纳入学校教育和社会教育体系；4.政策支持：制定相关法律法规和政策，为保护工作提供制度保障；5.市场开发：通过合理的市场化运作，增强皮影艺术的生命力；6.国际合作：加强与国际社会的交流与合作，共同保护人类的文化遗产。'
            },
            '材料': {
                'thinking': '皮影的制作材料对成品的质量和艺术效果有着重要影响，需要详细介绍。',
                'answer': '传统皮影的制作材料主要是动物皮革，常见的有：1.牛皮：质地坚韧，适合制作大幅皮影，是北方皮影的主要材料；2.羊皮：质地较薄，透明度好，适合制作精细的南方皮影；3.驴皮：介于牛皮和羊皮之间，是一些地区常用的材料。除了皮革，制作皮影还需要用到各种颜料（传统上使用矿物颜料）、清漆、线绳等材料。近年来，也有艺人尝试使用一些新型材料，但传统材料仍然是制作高质量皮影的首选。'
            }
        }
        
        # 增强的关键词匹配逻辑：支持多个相关关键词
        question_lower = question.lower()
        
        # 首先尝试精确匹配
        for keyword, response in backup_responses.items():
            if keyword in question:
                return f"**思考过程**：\n{response['thinking']}\n\n**最终答案**：\n{response['answer']}"
        
        # 尝试模糊匹配：检查问题中是否包含相关主题的多个关键词
        topic_keywords = {
            '未来发展': ['未来', '发展', '前景', '前途', '趋势'],
            '保护传承': ['保护', '传承', '保存', '继承'],
            '制作工艺': ['制作', '工艺', '工序', '材料', '工具'],
            '表演艺术': ['表演', '演出', '舞台', '技巧'],
            '文化意义': ['文化', '意义', '价值', '重要性']
        }
        
        # 检查是否匹配某个主题
        for topic, keywords in topic_keywords.items():
            matched_count = 0
            for kw in keywords:
                if kw in question_lower:
                    matched_count += 1
            # 如果匹配到该主题的多个关键词，使用相关回答
            if matched_count >= 2:
                if topic == '未来发展':
                    return backup_responses['未来']
                elif topic == '保护传承':
                    return backup_responses['保护']
                elif topic == '制作工艺':
                    return backup_responses['制作']
                elif topic == '表演艺术':
                    return backup_responses['表演']
                elif topic == '文化意义':
                    return backup_responses['文化']
        
        # 针对"皮影未来该如何发展"这样的具体问题的特殊处理
        if '未来' in question and ('如何' in question or '怎样' in question or '怎么' in question):
            response = backup_responses['未来']
            return f"**思考过程**：\n{response['thinking']}\n\n**最终答案**：\n{response['answer']}"
        
        # 智能默认回答：根据问题内容生成更相关的默认回答
        if any(word in question_lower for word in ['什么', '是', '定义', '意思']):
            default_thinking = '用户询问关于皮影的基本信息，虽然没有匹配到特定关键词，但我可以提供一些基础介绍。'
            default_answer = '皮影戏是中国传统民间艺术，又称"影子戏"或"灯影戏"，是一种以兽皮或纸板做成的人物剪影以表演故事的民间戏剧。表演时，艺人在白色幕布后面，一边操纵影人，一边用当地流行的曲调讲述故事，同时配以打击乐器和弦乐，有强烈的乡土气息。'
        elif any(word in question_lower for word in ['如何', '怎样', '怎么']):
            default_thinking = '用户询问关于皮影的方法或建议，我需要提供一些实用的信息。'
            default_answer = '了解皮影艺术可以通过多种途径：1.参观博物馆和展览，欣赏精美的皮影作品；2.观看现场表演，感受皮影戏的艺术魅力；3.参加体验活动，亲手制作简单的皮影；4.阅读相关书籍和资料，深入了解皮影的历史和文化；5.关注相关的社交媒体账号和网站，获取最新的皮影艺术信息。'
        else:
            default_thinking = '用户的问题涉及皮影艺术，但没有明确匹配到我的知识库中的关键词。我将提供一些通用信息。'
            default_answer = '皮影戏是中国传统文化的重要组成部分，有着悠久的历史和丰富的文化内涵。它不仅是一种表演艺术，也是一种手工艺术，融合了绘画、雕刻、音乐、文学等多种艺术形式。如果您有更具体的问题，比如关于皮影的历史、制作工艺、表演技巧或流派特色等，我很乐意为您提供更详细的信息。'
        
        return f"**思考过程**：\n{default_thinking}\n\n**最终答案**：\n{default_answer}"
    
    def call_ai_api(self, question: str) -> str:
        """调用AI API获取回答，支持多模态"""
        try:
            print("\n[调试] 开始API调用...")
            
            # 构建请求数据 - 修正消息格式
            messages = [
                {"role": "system", "content": self.SYSTEM_PROMPT},
                *self.conversation_history
            ]
            
            # 构建用户消息（修正格式）
            if self.uploaded_image_url:
                # 多模态消息 - 使用标准格式
                user_message = {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": question},
                        {"type": "image_url", "image_url": {"url": self.uploaded_image_url}}
                    ]
                }
            else:
                # 纯文本消息
                user_message = {
                    "role": "user",
                    "content": question
                }
            
            messages.append(user_message)
            
            request_data = {
                "model": self.API_CONFIG["model"],
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 2000
            }
            
            # 打印请求数据（不包含敏感信息）
            print(f"[调试] 请求模型: {self.API_CONFIG['model']}")
            print(f"[调试] 请求消息数量: {len(messages)}")
            print(f"[调试] 是否包含图像: {self.uploaded_image_url is not None}")
            
            # 设置请求头
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.API_CONFIG['apiKey']}"
            }
            
            # 发送请求
            print(f"[调试] 正在发送请求到: {self.API_CONFIG['endpoint']}")
            response = requests.post(
                self.API_CONFIG["endpoint"],
                headers=headers,
                data=json.dumps(request_data),
                timeout=self.API_CONFIG["timeout"]
            )
            
            # 打印响应状态
            print(f"[调试] 响应状态码: {response.status_code}")
            
            if not response.ok:
                error_msg = f"API请求失败: {response.status_code} {response.text}"
                print(f"[调试] 错误详情: {error_msg}")
                raise Exception(error_msg)
            
            # 打印响应内容（部分）
            print(f"[调试] 响应内容长度: {len(response.text)} 字符")
            
            data = response.json()
            
            # 检查响应格式
            if "choices" not in data or not data["choices"]:
                error_msg = f"API返回的数据格式不正确: {json.dumps(data, ensure_ascii=False)}"
                print(f"[调试] {error_msg}")
                raise Exception(error_msg)
            
            # 提取回答内容
            answer = data["choices"][0].get("message", {}).get("content", "抱歉，我无法生成回答。")
            print(f"[调试] 成功获取回答，长度: {len(answer)} 字符")
            
            # 更新对话历史
            self.conversation_history.append(
                {"role": "user", "content": question}
            )
            self.conversation_history.append(
                {"role": "assistant", "content": answer}
            )
            
            # 限制对话历史长度
            if len(self.conversation_history) > 20:
                self.conversation_history = self.conversation_history[-20:]
            
            return answer
            
        except requests.Timeout:
            error_msg = "请求超时，请稍后重试"
            print(f"[调试] 超时错误: {error_msg}")
            raise Exception(error_msg)
        except requests.ConnectionError:
            error_msg = "网络连接失败，请检查您的网络设置"
            print(f"[调试] 连接错误: {error_msg}")
            raise Exception(error_msg)
        except requests.RequestException as e:
            error_msg = f"请求异常: {str(e)}"
            print(f"[调试] 请求异常: {error_msg}")
            print(f"[调试] 异常详情: {traceback.format_exc()}")
            raise
        except Exception as e:
            error_msg = f"API调用错误: {str(e)}"
            print(f"[调试] 一般错误: {error_msg}")
            print(f"[调试] 异常详情: {traceback.format_exc()}")
            raise
    
    def send_message(self, question: str, use_backup: bool = True) -> str:
        """发送消息并获取回答"""
        if not question.strip():
            return "请输入问题"
        
        try:
            # 尝试调用API
            reply = self.call_ai_api(question)
            return reply
        except Exception as api_error:
            print(f"API调用失败，错误: {str(api_error)}")
            
            # API调用失败时，如果启用了备用回答，使用备用回答
            if use_backup:
                reply = self.generate_backup_response(question)
                reply += "\n\n(注：当前使用的是本地备用回答。API调用失败，请检查网络连接或API配置。)"
                return reply
            else:
                raise
    
    # 在PiyingAI类中添加generate_image方法
    def generate_image(self, prompt, width=512, height=512):
        """
        生成皮影风格图片
        
        Args:
            prompt: 图片描述提示词
            width: 图片宽度
            height: 图片高度
        
        Returns:
            包含生成结果的字典
        """
        try:
            # 构造请求数据
            request_data = {
                "model": "your-image-model",  # 根据API要求设置正确的模型名称
                "prompt": prompt,
                "width": width,
                "height": height,
                "steps": 50,
                "guidance_scale": 7.5
            }
            
            # 设置请求头
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            }
            
            # 发送请求（这里使用火山方舟API的图像生成端点）
            response = requests.post(
                self.image_generate_url,  # 确保已在__init__中设置此URL
                headers=headers,
                data=json.dumps(request_data),
                timeout=self.timeout
            )
            
            # 检查响应状态
            if response.status_code == 200:
                result = response.json()
                # 假设API返回的是base64编码的图像数据
                if 'image' in result:
                    # 将base64数据转换为data URL
                    image_data = result['image']
                    image_url = f"data:image/png;base64,{image_data}"
                    return {
                        "success": True,
                        "image_url": image_url
                    }
                else:
                    return {
                        "success": False,
                        "error": "API返回格式不正确，缺少image字段"
                    }
            else:
                return {
                    "success": False,
                    "error": f"API请求失败，状态码: {response.status_code}, 响应: {response.text}"
                }
        
        except requests.exceptions.Timeout:
            return {"success": False, "error": "请求超时"}
        except requests.exceptions.RequestException as e:
            return {"success": False, "error": f"网络请求错误: {str(e)}"}
        except Exception as e:
            return {"success": False, "error": f"生成图片时发生错误: {str(e)}"}

    def generate_image(self, prompt, size="2K"):
        """调用火山方舟API生成图像
        
        Args:
            prompt (str): 图像生成提示词
            size (str): 图像尺寸，支持2K、1K等
            
        Returns:
            str or None: 生成的图像URL，如果失败则返回None
        """
        try:
            print(f"\n[调试] 开始图像生成请求...")
            
            # 火山方舟图像生成API端点
            endpoint = "https://ark.cn-beijing.volces.com/api/v3/images/generations"
            
            # 设置请求头
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.API_CONFIG['apiKey']}"
            }
            
            # 构建请求参数
            payload = {
                "model": "doubao-seedream-4-0-250828",  # 豆包图像生成模型
                "prompt": prompt,
                "sequential_image_generation": "disabled",
                "response_format": "url",
                "size": size,
                "stream": False,
                "watermark": True
            }
            
            # 打印调试信息
            print(f"[调试] 图像生成模型: {payload['model']}")
            print(f"[调试] 提示词: {prompt}")
            print(f"[调试] 尺寸: {size}")
            
            # 发送请求（图像生成可能需要较长时间，设置更长的超时）
            print(f"[调试] 正在发送图像生成请求到: {endpoint}")
            response = requests.post(
                endpoint,
                headers=headers,
                json=payload,  # 直接使用json参数，requests会自动处理序列化
                timeout=60  # 图像生成可能需要较长时间
            )
            
            # 打印响应状态
            print(f"[调试] 图像生成响应状态码: {response.status_code}")
            
            # 检查响应状态
            if not response.ok:
                error_msg = f"图像生成API请求失败: {response.status_code} {response.text}"
                print(f"[调试] 图像生成错误: {error_msg}")
                raise Exception(error_msg)
            
            # 解析响应
            data = response.json()
            print(f"[调试] 图像生成响应: {json.dumps(data, ensure_ascii=False)[:200]}...")
            
            # 提取图像URL
            if 'data' in data and data['data'] and 'url' in data['data'][0]:
                image_url = data['data'][0]['url']
                print(f"[调试] 成功生成图像，URL: {image_url}")
                return image_url
            else:
                print(f"[调试] 图像生成响应格式不正确: {json.dumps(data, ensure_ascii=False)}")
                return None
                
        except requests.Timeout:
            error_msg = "图像生成请求超时，请稍后重试"
            print(f"[调试] 图像生成超时: {error_msg}")
            return None
        except requests.ConnectionError:
            error_msg = "图像生成网络连接失败"
            print(f"[调试] 图像生成连接错误: {error_msg}")
            return None
        except Exception as e:
            error_msg = f"图像生成失败: {str(e)}"
            print(f"[调试] {error_msg}")
            print(f"[调试] 异常详情: {traceback.format_exc()}")
            return None

# 使用示例
def main():
    ai = PiyingAI()
    
    # 示例1：纯文本问题
    print("示例1: 纯文本问题")
    answer1 = ai.send_message("简述皮影戏的历史起源")
    print(answer1)
    print("="*50)
    
    # 示例2：关于未来发展的问题（新增测试）
    print("示例2: 关于未来发展的问题")
    answer2 = ai.send_message("皮影未来该如何发展？")
    print(answer2)
    print("="*50)
    
    # 示例3：带图像的问题（如果有图像文件，可以取消下面的注释）
    # image_path = "path/to/your/image.jpg"
    # if ai.set_image(image_path):
    #     print("示例3: 带图像的问题")
    #     answer3 = ai.send_message("请分析这张皮影图片的特点")
    #     print(answer3)
    #     ai.clear_image()  # 清除图像
    #     print("="*50)
    
    # 示例4：追问（展示对话历史功能）
    print("示例4: 追问")
    answer4 = ai.send_message("皮影艺术的文化价值体现在哪些方面？")
    print(answer4)

if __name__ == "__main__":
    main()