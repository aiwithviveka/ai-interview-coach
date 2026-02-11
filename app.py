from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from rag import get_rag_chain
import uvicorn
import re

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class InterviewAnswer(BaseModel):
    answer: str

def count_fillers(text):
    fillers = ["um", "uh", "like", "actually", "basically", "you know"]
    found_fillers = {}
    total = 0
    for word in fillers:
        count = len(re.findall(r'\b' + word + r'\b', text.lower()))
        if count > 0:
            found_fillers[word] = count
            total += count
    return total, found_fillers

# Initialize RAG
try:
    rag_chain = get_rag_chain()
    print("✅ RAG Chain loaded successfully")
except Exception as e:
    print(f"❌ Error loading RAG Chain: {e}")
    rag_chain = None

@app.post("/feedback")
async def interview_feedback(data: InterviewAnswer):
    if not data.answer or data.answer.strip() == "":
        return {"error": "No answer provided"}
        
    if rag_chain is None:
        return {"error": "RAG Chain offline"}
    
    try:
        # 1. Get AI Coaching Feedback via RAG
        ai_result = rag_chain.invoke(data.answer)
        
        # 2. Calculate Verbal Metrics
        f_total, f_details = count_fillers(data.answer)
        
        return {
            "feedback": ai_result,
            "metrics": {
                "filler_count": f_total,
                "filler_details": f_details
            }
        }
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)