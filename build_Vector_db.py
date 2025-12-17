import os
from langchain_community.document_loaders import CSVLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

# --- 全局配置 ---
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
EMBEDDING_MODEL = "BAAI/bge-small-zh-v1.5"
PERSIST_DIRECTORY = "./chroma_db"
COLLECTION_NAME = "langchain"

DATA_DIR = "./data_csv"

def build_or_update_database():
    """
    从指定目录加载所有CSV文件，处理并存入向量数据库。
    """
    if not os.path.exists(DATA_DIR):
        print(f"错误：数据目录 '{DATA_DIR}' 不存在。请先运行数据获取脚本生成CSV文件。")
        return

    print(f"--- 正在从目录 '{DATA_DIR}' 加载所有CSV文件 ---")
    
    # 使用DirectoryLoader一次性加载目录下所有CSV文件
    loader = DirectoryLoader(
        path=DATA_DIR,
        glob="**/*.csv",
        loader_cls=CSVLoader,
        loader_kwargs={'encoding': 'utf-8-sig'},
        show_progress=True,
        use_multithreading=True
    )
    documents = loader.load()

    if not documents:
        print("未找到任何文档，程序终止。")
        return
        
    print(f"加载完成，共找到 {len(documents)} 个文档。")

    # 对加载的文档进行分块
    print("--- 正在进行文本分块 ---")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
    )
    docs_to_add = text_splitter.split_documents(documents)
    print(f"分块完成，共生成 {len(docs_to_add)} 个文本块准备入库。")
    
    # 初始化嵌入模型和向量数据库
    print("--- 正在初始化模型和数据库 ---")
    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )
    
    # 使用from_documents创建全新的数据库
    vector_db = Chroma.from_documents(
        documents=docs_to_add,
        embedding=embeddings,
        persist_directory=PERSIST_DIRECTORY,
        collection_name=COLLECTION_NAME
    )
    
    # 持久化
    vector_db.persist()
    
    print("\n所有CSV数据已成功构建并存入向量数据库！")

if __name__ == "__main__":
    build_or_update_database()