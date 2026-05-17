FROM python:3.13-slim

WORKDIR /app

# Install dependencies
RUN pip install a2a-protocol httpx uvicorn fastapi pydantic

# Copy agent code
COPY penpot_a2a_agent.py .

# Expose A2A port
EXPOSE 3002

# Run the agent
CMD ["python", "penpot_a2a_agent.py"]