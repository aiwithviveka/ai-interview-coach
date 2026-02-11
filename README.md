## AI Multimodal Interview Coach (AIDATA)

The **AI Multimodal Interview Coach** is a comprehensive preparation tool that evaluates candidates through audio, video, and text analysis. By combining **RAG (Retrieval-Augmented Generation)** with computer vision and verbal metrics, it provides objective, coaching-style feedback to help job seekers master the **STAR method**.

---

### 🚀 Key Features

* **Multimodal Analysis:** Evaluates facial engagement (OpenCV), verbal fluency (Regex), and answer quality (RAG).
* **Smart RAG Feedback:** Uses a vector database (ChromaDB) to retrieve specific interview best practices from custom guides.
* **Real-time Performance Metrics:** * **Visual Focus:** Tracks eye contact and facial visibility.
* **Filler Word Detection:** Identifies "um", "uh", "like", and "basically".
* **Clarity Score:** Analyzes tone and content for professional delivery.


* **Interactive Dashboard:** A dual-column interface for live video streaming and chat history.

---

### 🛠️ Tech Stack

<img width="617" height="327" alt="image" src="https://github.com/user-attachments/assets/14aab232-6ce6-4efc-87fc-1045befdf00a" />


---

### 📂 Project Structure

<img width="810" height="283" alt="image" src="https://github.com/user-attachments/assets/d74615fb-a60f-4c79-bc13-7dfa0f35b6ac" />


### 📥 Installation & Setup

1. **Clone the Repository:**
```bash
git clone https://github.com/aiwithviveka/ai-interview-coach.git
cd ai-interview-coach

```


2. **Set Up Virtual Environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

```


3. **Configure Environment Variables:**
Create a `.env` file in the root directory:
```text
OPENAI_API_KEY=your_openai_api_key_here

```


4. **Initialize the Knowledge Base:**
Place your interview tips in `data/interview_guides.txt` and run:
```bash
python ingest.py

```



---

### 🚦 How to Run

1. **Start the Backend API:**
```bash
python app.py

```


2. **Start the Streamlit UI:**
In a new terminal, run:
```bash
streamlit run ui.py

```



---

### 📊 Evaluation Metrics

* **Visual Focus %:** Calculated as (Frames with Face Detected / Total Frames).
* **Filler Word Count:** Uses rule-based keyword matching to identify verbal crutches.
* **STAR Method Score:** AI-generated score (1–10) based on semantic similarity to ideal STAR responses.

---

### 🤝 Contributing

Contributions are welcome! Please ensure you do not commit your `.env` file or the `vectorstore/` folder to the repository.

Would you like me to help you create a **PowerPoint outline** based on this README for your presentation?
