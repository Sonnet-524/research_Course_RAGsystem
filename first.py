import os
from typing import List, Dict, Optional
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from openai import OpenAI

os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'


class SimpleRAG:

    def __init__(self):
        """
        初始化RAG系统
        """
        #检索器配置
        DB_PATH = "./chroma_db"
        COLLECTION_NAME = "langchain"
        EMBEDDING_MODEL_NAME = "BAAI/bge-small-zh-v1.5"
        
        # LLM 配置(使用了Deepseek的API)
        API_KEY = "sk-68991bfe9462432e81826c23741361e5"
        BASE_URL = "https://api.deepseek.com/v1"
        LLM_MODEL = "deepseek-chat"
        
        print("正在初始化RAG系统...")
        
        # 初始化嵌入模型
        print(f"  - 正在加载嵌入模型: {EMBEDDING_MODEL_NAME}...")
        self.embedding_function = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL_NAME,
            model_kwargs={'device': 'cpu'},
            encode_kwargs={
                'normalize_embeddings': True,
            }
        )

        print("  - 正在连接到向量数据库...")
        self.vector_store = Chroma(
            persist_directory=DB_PATH,
            collection_name=COLLECTION_NAME,
            embedding_function=self.embedding_function
        )
        
        # 初始化大语言模型客户端
        print("  - 正在初始化大语言模型...")
        self.llm_client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
        self.llm_model = LLM_MODEL
        
        print("RAG系统初始化成功！")

    def retrieve(self, query: str, k: int = 5) -> List[str]:
        """
        步骤1：使用LangChain的vector_store进行相似性搜索。
        """
        # LangChain的Chroma对象使用 .similarity_search 方法来查询
        retrieved_docs = self.vector_store.similarity_search(query, k=k)
        
        # 返回文档的内容(page_content)
        return [doc.page_content for doc in retrieved_docs]

    def build_prompt(self, user_query: str, contexts: List[str], system_prompt: str, user_template: str) -> List[Dict[str, str]]:
        context_str = "\n\n---\n\n".join(contexts)
        final_user_prompt = user_template.format(
            contexts=context_str, 
            user_query=user_query
        )
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": final_user_prompt}
        ]
        return messages

    def ask(
        self,
        question: str,
        system_prompt: Optional[str] = None,
        user_template: Optional[str] = None,
        k: int = 5,
        temperature: float = 0.1
    ) -> str:
        print(f"\n用户问题: {question}")
        print(f"正在检索 {k} 个相关文档...")
        retrieved_contexts = self.retrieve(question, k=k)
        if not retrieved_contexts:
            return "抱歉，知识库中没有找到与您问题相关的信息。"
        print("检索完成。")
        
        final_system_prompt = system_prompt or "你是一名专业的AI助手，请根据提供的上下文信息回答问题。"
        final_user_template = user_template or """请根据以下上下文信息回答问题：

        <context>
        {contexts}
        </context>

        问题：{user_query}"""
        
        print("正在构建发送给大语言模型的Prompt...")
        messages = self.build_prompt(
            user_query=question,
            contexts=retrieved_contexts,
            system_prompt=final_system_prompt,
            user_template=final_user_template
        )
        print("Prompt构建完成。")
        
        print("正在调用大语言模型生成答案...")
        response = self.llm_client.chat.completions.create(
            model=self.llm_model,
            messages=messages,
            temperature=temperature
        )
        print("答案生成成功！")
        
        return response.choices[0].message.content.strip()

# --- 使用示例 ---
if __name__ == "__main__":
    rag = SimpleRAG()
    
    financial_analyst_template = """你是一名专业的金融分析师。请根据提供的<context>中的公司新闻，撰写一份简要的投资分析报告。

    报告需包含以下部分：
    1. 核心亮点：列出近期最主要的积极进展。
    2. 潜在风险：列出近期已出现或潜在的风险因素。
    3. 综合展望：基于以上信息，给出对该公司未来6-12个月投资前景的定性判断（例如：积极、谨慎、中性），并简要说明理由。

    请严格根据<context>提供的信息进行分析，不要使用外部知识。如果信息不足以下结论，请明确指出。

    <context>
    {contexts}
    </context>

    基于以上信息，请分析：{user_query}"""
    
    question = "请结合财报和新闻，分析宁德时代近期的投资价值"
    
    answer = rag.ask(
        question=question,
        system_prompt="你是一名专业的金融分析师，擅长基于公开信息进行投资分析。",
        user_template=financial_analyst_template,
        k=5
    )
    
    print("\n" + "="*20 + " 分析报告 " + "="*20)
    print(f"\n{answer}")
    print("="*52)