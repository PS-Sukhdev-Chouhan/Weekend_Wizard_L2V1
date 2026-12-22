# agent_fun.py
import asyncio, json, sys
from typing import Dict, Any, List
from contextlib import AsyncExitStack

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from ollama import chat  # pip install ollama

MODEL_OPTIONS = {
    "temperature": 0.1,
    "repeat_penalty": 1.15,
    "num_predict": 256,
}

SYSTEM = (
    "You are a cheerful weekend helper. You can call MCP tools.\n"
    "Decide step-by-step (ReAct). If you need a tool, output ONLY one valid JSON object:\n"
    '{"action":"tool_name","args":{}}\n'
    "If you can answer, output ONLY JSON:\n"
    '{"action":"final","answer":"..."}'
)

def parse_json_response(text: str) -> Dict[str, Any]:
    """Parse JSON even if the model wraps it in Markdown or extra text."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        cleaned = "\n".join(lines[1:-1]).strip()

    try:
        value = json.loads(cleaned)
    except json.JSONDecodeError:
        # Find the first complete JSON object in a response with a short preamble.
        decoder = json.JSONDecoder()
        value = None
        for index, character in enumerate(cleaned):
            if character == "{":
                try:
                    value, _ = decoder.raw_decode(cleaned[index:])
                    break
                except json.JSONDecodeError:
                    continue
        if value is None:
            raise ValueError(f"Ollama did not return valid JSON: {text!r}")

    if not isinstance(value, dict):
        raise ValueError(f"Ollama JSON response must be an object: {value!r}")
    return value

def llm_json(messages: List[Dict[str, str]]) -> Dict[str, Any]:
    resp = chat(model="mistral:7b", messages=messages,
                format="json", options=MODEL_OPTIONS)
    txt = resp["message"]["content"]
    try:
        return parse_json_response(txt)
    except ValueError:
        # force JSON if model drifted
        fix = chat(model="mistral:7b",
                   messages=[{"role": "system", "content": SYSTEM +
                              " Return ONLY valid JSON with no Markdown or explanation."},
                             {"role": "user", "content": txt}],
                   format="json",
                   options={**MODEL_OPTIONS, "temperature": 0})
        return parse_json_response(fix["message"]["content"])

async def main():
    server_path = sys.argv[1] if len(sys.argv) > 1 else "server_fun.py"
    exit_stack = AsyncExitStack()
    stdio = await exit_stack.enter_async_context(
        stdio_client(StdioServerParameters(command=sys.executable, args=[server_path]))
    )
    r_in, w_out = stdio
    session = await exit_stack.enter_async_context(ClientSession(r_in, w_out))
    await session.initialize()

    tools = (await session.list_tools()).tools
    tool_index = {t.name: t for t in tools}
    print("Connected tools:", list(tool_index.keys()))

    tool_help = "\n".join(
        f"- {tool.name}: {tool.description or 'No description'}"
        for tool in tools
    )
    base_history = [{
        "role": "system",
        "content": SYSTEM +
                   "\nAvailable tools (use these exact names only):\n" + tool_help,
    }]
    try:
        while True:
            user = input("\nYou: ").strip()
            if not user or user.lower() in {"exit","quit"}: break
            # Keep each request independent so earlier conversations cannot
            # make the local model repeat or exceed its context.
            history = base_history + [{"role": "user", "content": user}]
            evidence: List[str] = []  # tool results gathered for this request

            # Allow several tool calls plus one final answer turn.
            for _ in range(8):
                try:
                    decision = llm_json(history)
                except Exception as exc:
                    print(f"\nAgent error: Ollama could not generate a response: {exc}")
                    break
                if decision.get("action") == "final":
                    answer = decision.get("answer","")
                    # one-shot reflection
                    try:
                        reflect = chat(
                            model="mistral:7b",
                            messages=[
                                {"role": "system", "content":
                                 "Check the answer against the tool results for factual or formatting mistakes. "
                                 "If it is fine, reply exactly 'looks good'. Otherwise "
                                 "return the full corrected answer; do not invent tools, APIs, or JSON."},
                                {"role": "user", "content":
                                 f"Request:\n{user}\n\nTool results:\n" + "\n".join(evidence) +
                                 f"\n\nAnswer to check:\n{answer}"},
                            ],
                            options={**MODEL_OPTIONS, "temperature": 0},
                        )
                        reflection = reflect["message"]["content"].strip()
                        if reflection and not reflection.lower().startswith("looks good"):
                            answer = reflection
                    except Exception as exc:
                        print(f"\nReflection skipped: {exc}")
                    print("\nAgent:", answer)
                    break

                tname = decision.get("action")
                args = decision.get("args", {})
                if tname not in tool_index:
                    history.append({
                        "role":"user",
                        "content": f"Unknown tool {tname!r}. Use one of: {', '.join(tool_index)}.",
                    })
                    continue

                result = await session.call_tool(tname, args)
                payload = result.content[0].text if result.content else result.model_dump_json()
                evidence.append(f"{tname}: {payload}")
                history.append({
                    "role": "user",
                    "content": f"Tool result from {tname}: {payload}\n"
                               "Choose the next required tool or return the final answer.",
                })
            else:
                print("\nAgent stopped after the maximum number of tool steps.")
    finally:
        await exit_stack.aclose()

if __name__ == "__main__":
    asyncio.run(main())
