import gradio as gr
from fastapi import FastAPI
import uvicorn
import threading

# Aapka existing FastAPI app
from main import app 

def run_fastapi():
    uvicorn.run(app, host="0.0.0.0", port=7860)

# Gradio interface (sirf placeholder)
iface = gr.Interface(fn=lambda x: x, inputs="text", outputs="text")

if __name__ == "__main__":
    # FastAPI ko ek alag thread mein chalayein
    threading.Thread(target=run_fastapi, daemon=True).start()
    # Gradio launch karein
    iface.launch()