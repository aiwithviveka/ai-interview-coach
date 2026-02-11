import os
import time
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma

load_dotenv() 

def ingest_data():
    # 1. Load data
    file_path = "data/interview_guides.txt"
    if not os.path.exists(file_path):
        print(f"❌ Error: {file_path} not found.")
        return

    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()

    # 2. Split text into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500, # Increased slightly for better context
        chunk_overlap=50
    )
    docs = splitter.create_documents([text])
    print(f"📄 Prepared {len(docs)} document chunks.")

    # 3. Create vector store with explicit persistence
    # In recent versions, data is saved automatically on object deletion
    vectorstore = Chroma.from_documents(
        documents=docs,
        embedding=OpenAIEmbeddings(),
        persist_directory="vectorstore"
    )
    
    # Force a small wait to ensure SQLite write-ahead log (WAL) commits
    time.sleep(2)
    print("✅ Knowledge base ingested and persisted successfully.")

if __name__ == "__main__":
    ingest_data()