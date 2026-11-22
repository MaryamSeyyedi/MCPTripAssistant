# MCP Trip Assistant

Implementation of an AI Travel Planner  which accepts the user's requests in natural-language and returns a practical travel plan (flight suggestions, hotel ideas, weather details and daily itinerary) using different techniques:<br/>
    
* LLM powered responses
* Multi-agent orchestration
* MCP tool integration
* Conversation state persistence
* FastAPI backend


## Technology Stack

| Component  | Technology |
| ------------- | ------------- |
| Hotel suggestions  | Tavily API  |
| Flight Research  | AviationStack API  |
| Backend  | FastAPI, Python  |
| Multi-agent Orchestration  | LangGraph and MCP  |
| Database  | PostgreSQL  |
| LLM  | Groq  |
| MCP  | `langchain-mcp-adapters` and `mcp`  |
| UI  | Jinja2 + HTML/CSS/JavaScript  |



### Prerequisites
- API Keys:
	- Groq
	- Tavily
	- AviationStack
	- OpenWeather
- PostgreSQL


### Installation

Create Conda environment, install requirements:
```
python -m venv .venv
source .venv\Scripts\activate
pip install -r requirements.tx
```

## Run App

Start the FastAPI server:

```
python app.py
```
 Now, you can access your app using: [http://127.0.0.1:8000/](http://127.0.0.1:8000/) 

## API Endpoints

| Service | URL |
| ------------- | ------------- |
| Web application | [http://127.0.0.1/8000/](http://127.0.0.1/8000/)
| Health Check | [http://127.0.0.1/8000/health](http://127.0.0.1/8000/health)
| Travel Planner | [http://127.0.0.1/8000/api/travel](http://127.0.0.1/8000/api/travel)

Example request:

```bash
curl -X POST http://127.0.0.1:8000/api/travel \
  -H "Content-Type: application/json" \
  -d '{"message":"Plan a 3-day trip to Tokyo with a budget of $1200"}'
```

## Workflow

1. The user submits the travel requests in natural-language
2. The flight agent uses MCP-backed AviationStack data.
3. The hotel agent uses a Tavily MCP search
4. The weather agent uses the custom weather MCP server.
5. The itenerary agent creates a practical plan using tha data from flight, hotel and weather agents.
6. The response is returned by the web API.