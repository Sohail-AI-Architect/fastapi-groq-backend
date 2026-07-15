# Python ka lightweight version
FROM python:3.12-slim

# Working directory set karein
WORKDIR /app

# Dependencies install karne ke liye files copy karein
COPY pyproject.toml uv.lock ./

# UV install karein aur dependencies install karein
RUN pip install uv && uv sync

# Saara code copy karein
COPY . .

# FastAPI start karne ke liye command (Hugging Face 7860 port use karta hai)
CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7860"]