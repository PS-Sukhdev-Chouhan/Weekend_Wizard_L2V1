# Weekend Wizard

Weekend Wizard is a small MCP-based assistant. The MCP server exposes free, no-key APIs for weather, books, jokes, dog pictures, and trivia. The agent client uses Ollama to decide which tools to call.

## Project files

- `server_fun.py` — MCP server and tool definitions.
- `agent_fun.py` — interactive Ollama agent client.
- `.venv/` — recommended local Python environment.

## Requirements

- Python 3.11 or newer.
- An Ollama installation with the `mistral:7b` model available.
- Python packages installed in the project environment:

  ```powershell
  pip install mcp requests ollama
  ```

Pull the model before starting the agent:

```powershell
ollama pull mistral:7b
```

## Run the agent

From the project directory, activate the virtual environment and start the client:

```powershell
.venv\Scripts\Activate.ps1
python agent_fun.py
```

The client starts `server_fun.py` automatically over MCP stdio. At the `You:` prompt, try:

```text
Plan a cozy Saturday in New York at (40.7128, -74.0060). Include the current weather, 2 book ideas about mystery, one joke, and a dog pic.
```

Enter `exit` or `quit` to stop the client.

## Available MCP tools

| Tool | Description |
| --- | --- |
| `get_weather` | Gets current temperature, weather code, and wind speed for latitude and longitude using Open-Meteo. |
| `book_recs` | Searches Open Library for book recommendations by topic. |
| `random_joke` | Gets a safe single-line joke from JokeAPI. |
| `random_dog` | Gets a random dog image URL from Dog CEO. |
| `trivia` | Gets one multiple-choice trivia question from Open Trivia DB. |

## Run the MCP server directly

The server normally runs as a child process of `agent_fun.py`. To inspect it independently:

```powershell
python server_fun.py
```

The server communicates over standard input/output, so it is intended to be used by an MCP client or MCP Inspector rather than a web browser.

## How it works

1. `agent_fun.py` starts `server_fun.py` through MCP stdio.
2. The client discovers the available tools.
3. Ollama returns JSON describing either a tool call or a final answer.
4. The client executes requested tools and adds their results to the current request context.
5. Ollama produces a final response, followed by a lightweight reflection check.

Each external API call uses a timeout and requires no API key.

## Troubleshooting

### Ollama errors

Make sure Ollama is running and that the model exists:

```powershell
ollama list
ollama pull mistral:7b
```

### MCP import errors

Install the dependencies inside the active virtual environment:

```powershell
python -m pip install --upgrade mcp requests ollama
```

This project uses the MCP 2.x server API, where `MCPServer` is imported from `mcp.server.mcpserver`.

### Network errors

The weather, book, joke, dog, and trivia tools depend on public APIs. Check your internet connection if a tool request times out or returns an HTTP error.
