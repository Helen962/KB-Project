from openai import OpenAI
from django.conf import settings


class LLMClient:
    """LLM 客户端（使用 NVIDIA Nemotron API）"""

    def __init__(self):
        """初始化 NVIDIA API 客户端"""
        self.client = OpenAI(
            base_url=settings.NVIDIA_API_BASE,
            api_key=settings.NVIDIA_API_KEY
        )
        self.model = settings.NVIDIA_MODEL

    def generate(self, prompt, system_prompt=None, temperature=0.7, max_tokens=1024):
        """
        生成回答

        Args:
            prompt: 用户提示
            system_prompt: 系统提示
            temperature: 温度参数
            max_tokens: 最大 token 数

        Returns:
            str: 生成的回答
        """
        messages = []

        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt
            })

        messages.append({
            "role": "user",
            "content": prompt
        })

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )

            return response.choices[0].message.content

        except Exception as e:
            raise Exception(f"LLM 生成失败: {str(e)}")

    def generate_with_context(self, question, context_chunks, temperature=0.7, max_tokens=1024):
        """
        基于上下文生成回答（RAG）

        Args:
            question: 用户问题
            context_chunks: 检索到的上下文块列表
            temperature: 温度参数
            max_tokens: 最大 token 数

        Returns:
            str: 生成的回答
        """
        # 构建上下文
        context = "\n\n".join([
            f"[文档 {i+1}]\n{chunk['content']}"
            for i, chunk in enumerate(context_chunks)
        ])

        # 构建提示
        system_prompt = """你是一个智能助手，负责根据提供的知识库内容回答用户的问题。

请遵循以下规则：
1. 仅根据提供的上下文内容回答问题
2. 如果上下文中没有相关信息，请明确告知用户
3. 回答要准确、简洁、有条理
4. 可以引用具体的文档编号来说明信息来源"""

        user_prompt = f"""上下文信息：
{context}

用户问题：{question}

请根据上述上下文信息回答用户的问题。"""

        return self.generate(
            prompt=user_prompt,
            system_prompt=system_prompt,
            temperature=temperature,
            max_tokens=max_tokens
        )
