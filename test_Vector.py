# simple_vector_db_test.py
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

def simple_vector_db_test(persist_directory="./chroma_db"):

    print("向量数据库质量测试")
    print("=" * 40)
    
    # 1. 加载数据库
    try:
        embeddings = HuggingFaceEmbeddings(
            model_name="BAAI/bge-small-zh-v1.5", 
            model_kwargs={'device': 'cpu'}
        )
        
        vector_db = Chroma(
            persist_directory=persist_directory,
            embedding_function=embeddings
        )
        print("数据库加载成功")
    except Exception as e:
        print(f"数据库加载失败: {e}")
        return
    
    # 2. 基础统计
    print("\n基础统计:")
    collection = vector_db._collection
    total_docs = collection.count()
    print(f"文档总数: {total_docs}")
    print(f"集合名称: {collection.name}")
    
    # 3. 文档样例
    if total_docs > 0:
        sample_results = collection.get(limit=min(3, total_docs))
        print(f"\n文档样例:")
        for i, doc in enumerate(sample_results['documents'][:2]):
            print(f"文档{i+1}: {doc[:100]}...")
    
    # 4. 检索测试
    print("\n检索测试:")
    test_queries = [
        "宁德时代",
        "汽车",
        "京东"
    ]
    
    for query in test_queries:
        results = vector_db.similarity_search(query, k=2)
        print(f"查询: '{query}' -> 返回 {len(results)} 个结果")
        if results:
            print(f"  最相关: {results[0].page_content[:100]}...")
        print("")

if __name__ == "__main__":
    simple_vector_db_test()