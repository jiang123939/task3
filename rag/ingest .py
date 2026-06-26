# ingest.py
import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
import pickle
import os

# 配置
CORPUS_FILE = "wiki_docs.jsonl"          # 你的语料文件
CHUNK_SIZE = 300                         # 每块最大字符数（可调整）
OVERLAP = 50                             # 重叠字符数
EMBEDDING_MODEL = "all-MiniLM-L6-v2"     # 轻量嵌入模型
INDEX_SAVE_PATH = "faiss_index.bin"      # 保存 FAISS 索引
META_SAVE_PATH = "chunk_metadata.pkl"    # 保存块元数据（文本、来源等）

def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=OVERLAP):
    """将长文本切分成块，带重叠"""
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end]
        chunks.append(chunk)
        if end == len(text):
            break
        start = end - overlap  # 重叠部分
    return chunks

def main():
    print("📚 加载语料...")
    docs = []
    with open(CORPUS_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            doc = json.loads(line)
            docs.append(doc)
    print(f"✅ 加载了 {len(docs)} 篇文档")

    print("✂️ 分块中...")
    chunk_texts = []
    chunk_metadata = []
    for doc in docs:
        doc_id = doc["id"]
        title = doc["title"]
        text = doc["text"]
        chunks = chunk_text(text)
        for i, chunk in enumerate(chunks):
            chunk_texts.append(chunk)
            chunk_metadata.append({
                "doc_id": doc_id,
                "title": title,
                "chunk_index": i,
                "text": chunk,
                "min_role": "intern"   # 默认角色权限，可后续修改
            })
    print(f"✅ 共生成 {len(chunk_texts)} 个块")

    print("🧠 生成嵌入向量...")
    model = SentenceTransformer(EMBEDDING_MODEL)
    embeddings = model.encode(chunk_texts, show_progress_bar=True)
    dim = embeddings.shape[1]
    print(f"✅ 向量维度: {dim}")

    # 存入 FAISS（使用内积相似度）
    print("💾 创建 FAISS 索引...")
    index = faiss.IndexFlatIP(dim)   # 内积（cosine 相似度需归一化）
    # 归一化向量（使内积等于余弦相似度）
    faiss.normalize_L2(embeddings)
    index.add(embeddings.astype(np.float32))
    print(f"✅ 索引中有 {index.ntotal} 个向量")

    # 保存索引和元数据
    faiss.write_index(index, INDEX_SAVE_PATH)
    with open(META_SAVE_PATH, 'wb') as f:
        pickle.dump(chunk_metadata, f)
    print(f"✅ 索引保存至 {INDEX_SAVE_PATH}")
    print(f"✅ 元数据保存至 {META_SAVE_PATH}")

if __name__ == "__main__":
    main()