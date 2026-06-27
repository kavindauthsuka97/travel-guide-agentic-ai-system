This project definitely deserves a professional README. Here's a concise version suitable for GitHub.

# 🌍 Travel Guide Agentic AI System

A production-style **multi-agent travel planning system** built with **LangGraph**, **FastAPI**, **Groq LLMs**, and **Model Context Protocol (MCP)** servers. Instead of relying on a single LLM prompt, the system coordinates multiple specialized AI agents, each responsible for a specific part of travel planning such as destination recommendations, attractions, budgeting, accommodation, itinerary generation, and complex reasoning.

---

## 🚀 Features

* Multi-Agent Orchestration using LangGraph
* Supervisor-based intelligent routing
* MCP-enabled specialist agents
* ReAct agent with real tool calling
* FastAPI REST API
* Streaming responses (Server-Sent Events)
* Session-based conversation memory
* Token budgeting and model routing
* Input & output guardrails
* Reflection and synthesis pipeline
* Docker support
* Production-ready architecture

---

# 🏗️ System Architecture

The workflow consists of the following stages:

```
User
   │
Chat UI
   │
FastAPI
   │
Rate Limiter
   │
Input Guardrail
   │
Supervisor Agent
   │
┌────────────────────────────────────────────┐
│ Destination Agent                          │
│ Accommodation Agent                        │
│ Attraction Agent                           │
│ Budget Agent                               │
│ Itinerary Agent                            │
│ ReAct Agent (Complex Tool Reasoning)       │
└────────────────────────────────────────────┘
   │
Reflection Agent
   │
Synthesizer Agent
   │
Output Guardrail
   │
Streaming Response
```

---

# 🤖 Multi-Agent Architecture

The Supervisor Agent analyses the user request and selects one or more specialist agents.

### Destination Agent

* Destination recommendations
* Weather-aware suggestions
* Cultural guidance

**MCP Tools**

* Places Search
* Weather
* Web Fetch

---

### Accommodation Agent

* Best areas to stay
* Hotel recommendations
* Location comparison

**MCP Tools**

* Places Search
* Web Fetch

---

### Attraction Agent

* Tourist attractions
* Museums
* Food experiences
* Local activities

**MCP Tools**

* Places Search
* Weather
* Web Fetch

---

### Budget Agent

* Trip cost estimation
* Currency conversion
* Budget breakdown

**MCP Tools**

* Currency Conversion
* Web Fetch

---

### Itinerary Agent

* Day-by-day planning
* Route optimization
* Travel scheduling

**MCP Tools**

* Places Search
* Directions
* Weather
* File Save / Read

---

### ReAct Agent

Handles complex requests requiring multiple reasoning steps and dynamic tool usage.

Unlike specialist agents, the ReAct Agent has access to all registered MCP tools.

---

# 🔧 MCP Tool Servers

The system uses real Model Context Protocol (MCP) servers to expose reusable tools.

### Places MCP Server

* Place search
* Destination search
* Geocoding

---

### Weather MCP Server

* Current weather
* Multi-day forecast
* Climate information

---

### Directions MCP Server

* Route planning
* Distance calculation
* Travel duration

---

### Currency MCP Server

* Currency conversion
* Exchange rates

---

### Web Fetch MCP Server

* Read public webpages
* Extract clean text

---

### File MCP Server

* Save itineraries
* Read saved itineraries

---

# 🛡️ Guardrails

### Input Guardrail

* PII detection and masking
* Prompt injection detection
* Toxicity checks
* Policy validation

### Output Guardrail

* Hallucination checks
* Unsafe advice detection
* Sensitive information filtering

---

# 🧠 Memory

The chatbot maintains conversation state using session-based memory.

It stores:

* Conversation history
* User preferences
* Travel context
* Agent state

Each new session starts with fresh memory.

---

# ⚡ Streaming

Responses are streamed back to the client using Server-Sent Events (SSE), providing a real-time chat experience.

---

# 💰 Token Budgeting

Before executing the workflow, the system estimates the token usage and selects the most appropriate language model for each task to reduce latency and inference cost.

---

# 🧩 Technology Stack

| Category         | Technologies                                 |
| ---------------- | -------------------------------------------- |
| Backend          | FastAPI                                      |
| Agent Framework  | LangGraph                                    |
| LLM Provider     | Groq                                         |
| Models           | Llama 3.3 70B, DeepSeek R1 Distill Llama 70B |
| MCP              | Model Context Protocol                       |
| Memory           | LangGraph Checkpointer                       |
| Tool Calling     | MCP Tool Servers                             |
| Containerization | Docker                                       |
| Monitoring       | LangSmith                                    |
| Language         | Python 3.12                                  |

---

# 📂 Project Structure

```
travel-guide-agentic-ai-system
│
├── app
│   ├── agents
│   ├── api
│   ├── core
│   ├── graph
│   ├── guardrails
│   ├── mcp
│   │   ├── servers
│   │   ├── mcp_client.py
│   │   └── tool_registry.py
│   ├── memory
│   ├── schemas
│   └── utils
│
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
└── README.md
```
---

# 📌 Future Improvements

* Flight booking MCP server
* Hotel booking MCP server
* Event recommendation server
* Translation MCP server
* Multi-modal travel assistant
* Kubernetes deployment
* CI/CD pipeline
* Long-term vector memory

---


