import streamlit as st
import requests
import cv2
import av
import sounddevice as sd
import soundfile as sf
import speech_recognition as sr
import time
import os

# --- PAGE SETUP ---
st.set_page_config(page_title="AI Interview Coach", layout="wide")

# --- VIDEO ANALYSIS ---
class InterviewVideoProcessor:
    def __init__(self):
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        self.face_frames = 0
        self.total_frames = 0

    def recv(self, frame):
        img = frame.to_ndarray(format="bgr24")
        small_img = cv2.resize(img, (0, 0), fx=0.5, fy=0.5)
        gray = cv2.cvtColor(small_img, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
        
        self.total_frames += 1
        if len(faces) > 0:
            self.face_frames += 1
            for (x, y, w, h) in faces:
                cv2.rectangle(img, (x*2, y*2), ((x+w)*2, (y+h)*2), (0, 255, 0), 2)
        
        return av.VideoFrame.from_ndarray(img, format="bgr24")

# --- INITIALIZE SESSION STATE ---
if 'history' not in st.session_state:
    st.session_state.history = [{"role": "assistant", "content": "Welcome! I'm ready to start the interview. Turn on your camera and click 'Start' when you're ready to answer."}]
if 'is_recording' not in st.session_state:
    st.session_state.is_recording = False
if 'start_time' not in st.session_state:
    st.session_state.start_time = None

# --- RESTART LOGIC ---
def restart_interview():
    st.session_state.history = [{"role": "assistant", "content": "Interview reset. I'm ready for your first answer!"}]
    st.session_state.is_recording = False
    st.session_state.start_time = None
    if os.path.exists("speech_input.wav"):
        os.remove("speech_input.wav")
    st.rerun()

# --- TRANSCRIPTION LOGIC ---
def transcribe_audio(file_path):
    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(file_path) as source:
            audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data)
            return text
    except Exception as e:
        return f"[Audio error: {str(e)}]"

# --- UI LAYOUT ---
st.title("AI Multimodal Interview Coach")

# Sidebar for Controls
with st.sidebar:
    st.header("Settings")
    if st.button("🔄 Restart Interview", type="secondary", use_container_width=True):
        restart_interview()
    st.write("---")
    st.info("The AI Coach analyzes your STAR method, filler words, and facial focus.")

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📹 Real-time Video Analysis")
    from streamlit_webrtc import webrtc_streamer, WebRtcMode
    ctx = webrtc_streamer(
        key="interview-cam",
        mode=WebRtcMode.SENDRECV,
        video_processor_factory=InterviewVideoProcessor,
        async_processing=True,
        media_stream_constraints={"video": True, "audio": False},
    )

with col2:
    st.subheader("💬 Interview Conversation")
    
    chat_box = st.container(height=300)
    for msg in st.session_state.history:
        with chat_box.chat_message(msg["role"]):
            st.write(msg["content"])

    # --- RECORDING & TIMER LOGIC ---
    st.write("---")
    if not st.session_state.is_recording:
        if st.button("🎤 Start Recording Answer", use_container_width=True):
            st.session_state.is_recording = True
            st.session_state.start_time = time.time()
            st.session_state.audio_buffer = sd.rec(int(300 * 44100), samplerate=44100, channels=1)
            st.rerun()
    else:
        # Live Timer Display
        elapsed = int(time.time() - st.session_state.start_time)
        st.error(f"⏱️ Recording: {elapsed} seconds")
        
        if st.button("🛑 Stop & Process", type="primary", use_container_width=True):
            st.session_state.is_recording = False
            duration = time.time() - st.session_state.start_time
            sd.stop()
            
            clean_audio = st.session_state.audio_buffer[:int(duration * 44100)]
            sf.write("speech_input.wav", clean_audio, 44100)
            
            with st.spinner("Transcribing..."):
                text = transcribe_audio("speech_input.wav")
                st.session_state.history.append({"role": "user", "content": text})
            st.rerun()
        
        # Auto-refresh the UI every second to update the timer
        time.sleep(1)
        st.rerun()

# --- PERFORMANCE ANALYSIS ---
st.divider()
if st.button("📊 Analyze My Performance", use_container_width=True):
    engagement = 0
    if ctx.video_processor:
        if ctx.video_processor.total_frames > 0:
            engagement = int((ctx.video_processor.face_frames / ctx.video_processor.total_frames) * 100)
    
    user_texts = [m["content"] for m in st.session_state.history if m["role"] == "user"]
    
    if user_texts:
        combined_text = " ".join(user_texts)
        try:
            response = requests.post("http://127.0.0.1:8000/feedback", json={"answer": combined_text}).json()
            
            st.subheader("🎯 Overall Performance Report")
            m1, m2, m3 = st.columns(3)
            m1.metric("Visual Focus", f"{engagement}%")
            m2.metric("Filler Words", response.get('metrics', {}).get('filler_count', 0))
            m3.metric("Clarity", "Analyzed")
            
            st.info(f"**AI Coaching Feedback:**\n{response.get('feedback')}")
        except Exception as e:
            st.error(f"Backend Error: {e}. Ensure FastAPI (app.py) is running.")
    else:
        st.warning("No recorded answers found to analyze.")