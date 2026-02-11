import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

def get_rag_chain():
    # Use OpenAI Embeddings to match the ingestion format
    embeddings = OpenAIEmbeddings()
    
    # Load existing vectorstore
    vectorstore = Chroma(
        persist_directory="vectorstore", 
        embedding_function=embeddings
    )
    
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

    template = """You are an expert AI Interview Coach. 
    Use the following pieces of retrieved context to evaluate the user's answer.
    
    Context:
    {context}

    User Answer: {question}
    
    Instructions:
    1. Provide a score out of 10.
    2. Give structured feedback focusing on Clarity and the STAR method (Situation, Task, Action, Result).
    3. If the answer is vague, suggest a specific improvement.
    """
    
    prompt = ChatPromptTemplate.from_template(template)
    llm = ChatOpenAI(model_name="gpt-4o-mini", temperature=0.3)

    chain = (
        {"context": retriever, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    return chain