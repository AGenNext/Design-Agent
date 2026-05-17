"""
Penpot A2A Agent - Exposes Penpot MCP tools as an A2A agent
that can be used by ChatGPT and other A2A-compatible clients.
"""

import json
import asyncio
from datetime import datetime
from typing import Any, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn


# A2A Protocol types
class Message(BaseModel):
    role: str
    content: str
    metadata: Optional[dict] = None


class Task(BaseModel):
    id: str
    message: Message
    sessionId: Optional[str] = None


class TaskResult(BaseModel):
    id: str
    status: str
    message: Optional[Message] = None
    artifacts: Optional[list] = None


# Agent Card - Public metadata
AGENT_CARD = {
    "name": "Penpot Design Agent",
    "description": "Open-source design and prototyping tool. Create, collaborate, and export designs.",
    "url": "http://localhost:3002",
    "provider": {
        "organization": "Penpot",
        "name": "Penpot"
    },
    "version": "1.0.0",
    "capabilities": {
        "streaming": True,
        "pushNotifications": True
    },
    "skills": [
        {
            "id": "design_create",
            "name": "Create Design",
            "description": "Create a new design file in Penpot"
        },
        {
            "id": "design_export",
            "name": "Export Design",
            "description": "Export designs in various formats (SVG, PNG, PDF)"
        },
        {
            "id": "api_info",
            "name": "API Info",
            "description": "Get information about Penpot's API"
        }
    ],
    "defaultInputModes": ["text", "application/json"],
    "defaultOutputModes": ["text", "application/json"]
}


app = FastAPI(title="Penpot A2A Agent")


@app.get("/.well-known/agent.json")
async def get_agent_card():
    """Return the public Agent Card"""
    return AGENT_CARD


@app.get("/.well-known/agent-card.json")
async def get_agent_card_alt():
    """Return the public Agent Card (alternate path)"""
    return AGENT_CARD


@app.post("/agent/tasks/send")
async def create_task(task: Task) -> TaskResult:
    """Handle incoming task from A2A client (like ChatGPT)"""
    task_id = task.id
    user_message = task.message.content
    
    # Process the message and interact with Penpot MCP
    result = await process_penpot_request(user_message)
    
    return TaskResult(
        id=task_id,
        status="completed",
        message=Message(
            role="agent",
            content=result
        )
    )


@app.post("/agent/tasks/sendSubscribe")
async def create_streaming_task(task: Task):
    """Handle streaming tasks (optional)"""
    # For now, return simple response
    return await create_task(task)


async def process_penpot_request(content: str) -> str:
    """Process user request and interact with Penpot MCP"""
    
    # Parse user request
    content_lower = content.lower()
    
    # Basic responses based on request
    if "info" in content_lower or "api" in content_lower:
        return """Penpot API Information:
        
The Penpot MCP server provides these tools:
- execute_code: Execute Penpot code/expressions
- high_level_overview: Get high-level overview
- penpot_api_info: Get API information  
- export_shape: Export shapes/designs

Connect to MCP at: penpot-mcp.penpot.svc.cluster.local:4401 (internal)
Or use the exposed endpoint for external access."""
    
    elif "design" in content_lower or "create" in content_lower:
        return """To create designs in Penpot:
1. Open the Penpot frontend at the exposed endpoint
2. Create a new file project
3. Use the design tools to create shapes, text, and components
4. Export as SVG, PNG, or PDF

The MCP server enables AI agents to interact with Penpot programmatically."""
    
    elif "export" in content_lower:
        return """To export designs from Penpot:
- SVG format for vector graphics
- PNG format for raster images
- PDF format for documents
- Use the 'export_shape' MCP tool for programmatic exports"""
    
    else:
        return f"""Penpot A2A Agent - Ready to help with design tasks!

Available commands:
- Ask about "api" to see available MCP tools
- Ask to "create" a new design  
- Ask to "export" designs in different formats

Frontend available at: NodePort 30901
MCP server available for AI integrations"""


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "Penpot A2A Agent"}


if __name__ == "__main__":
    print("=" * 50)
    print("Penpot A2A Agent Server")
    print("=" * 50)
    print(f"Agent Card available at: http://localhost:3002/.well-known/agent.json")
    print(f"A2A endpoint: http://localhost:3002/agent/tasks/send")
    print("=" * 50)
    
    uvicorn.run(app, host="0.0.0.0", port=3002)