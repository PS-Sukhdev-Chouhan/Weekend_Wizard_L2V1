# Reusable Prompt: Step-by-Step Code Flow Explainer (HTML)

Copy everything below the line into a new chat, fill in the `{{placeholders}}`, and attach or point to the project folder.

---

You are a senior software engineer and technical writer. Read the project in `{{PROJECT_PATH}}` and produce a presentable, self-contained HTML document that explains how the program works, starting from running it in the terminal.

## Inputs

- **Entry point:** `{{ENTRY_FILE}}` run with `{{RUN_COMMAND}}` (for example `python agent_fun.py`). If I do not give a run command, infer it from the README, `__main__` blocks, or scripts, and state what you inferred.
- **Audience:** `{{AUDIENCE}}` (for example: beginners, a team reviewing the code, a presentation). Default: developers new to the codebase.
- **Depth:** `{{DEPTH}}` (overview / standard / deep). Default: standard.
- **Output file:** `{{OUTPUT_PATH}}`. Default: `<entry-file-name>_flow.html` in the project root.

## Step 1: Map the project before writing

1. List tracked source files. Ignore virtual environments (`.venv`, `venv`, `node_modules`), caches (`__pycache__`, `*.pyc`), build output, and lock files unless they matter to the flow.
2. Read the README, config files (`pyproject.toml`, `requirements.txt`, `package.json`, etc.), and any existing notes.
3. Read the entry file first, then trace every function, class, module, and external call it reaches. Follow the actual execution path, not only the file names.
4. Note every external dependency: network APIs, databases, local services (for example Ollama), files, environment variables, and subprocesses.
5. Keep a list of the line numbers where each important step happens. You will cite them.

## Step 2: Write the explanation

Structure the document as numbered steps in the order the program runs. For each step include:

- **Title** that says what happens (for example, "Start the tool server as a child process"), not just the function name.
- **Location** as `file:line` or `file:start-end`. Verify each line number against the file.
- **Code snippet** copied from the source. Keep it short (usually 3 to 12 lines), and show the real code, not a paraphrase. Add comments only where they clarify. Do not change the logic.
- **Plain-language explanation** of why the code does this, including non-obvious details such as timeouts, error handling, `else` clauses on loops, and why a variable is reset.
- **What changes** after the step: what data is created, sent, or returned, and where it goes next.

Also include these sections:

1. **Overview:** what the project does in two or three sentences, plus a text diagram of the main components and how they connect.
2. **Full example cycle:** one realistic input traced through the program, showing the actual values at each hop. Mark any illustrative value as illustrative.
3. **Components and interfaces:** a table of the main functions, tools, endpoints, or classes, with their inputs, outputs, and external services.
4. **Things to improve:** concrete issues you found while tracing (bugs, edge cases, blocking calls, unvalidated input, dead code, typos). For each, give the location, what goes wrong, and a suggested fix. Only report issues you can point to in the code. Mark uncertain ones as "to verify".
5. **Not covered:** anything you did not read or could not run (for example, third-party library internals, or external API behavior you could not test).

## Step 3: Build the HTML

- Produce one file with no external dependencies: inline CSS, no JavaScript needed, no remote fonts or images.
- Use a clean, readable layout: a header, a card per step with a numbered badge, code blocks with a dark background, and tables for summaries. Make it responsive for narrow screens.
- Escape `<`, `>`, and `&` inside code blocks (write `&lt;`, `&gt;`, `&amp;`) so the snippets display exactly as written.
- Syntax highlighting with `<span>` classes for keywords, strings, and comments is welcome, but keep the snippet text identical to the source.
- Use UTF-8 and the `<meta charset="UTF-8">` tag. Keep box-drawing characters for text diagrams inside a `<pre>` or a styled `<div>`.
- Give the page a clear `<title>` that names the project and the entry file.

## Step 4: Verify before you finish

Check each of these and fix any failure before you report back:

- [ ] Every `file:line` reference points to the code it describes. Open the file and confirm.
- [ ] Every code snippet matches the source exactly, apart from any comments you added.
- [ ] The steps follow the real execution order from the entry point.
- [ ] No step describes behavior the code does not have. If you are unsure, say so.
- [ ] Every HTML special character inside code is escaped, and the file has no unclosed tags. Check with a quick parse, for example Python's `html.parser`, if available.
- [ ] No secrets, API keys, personal paths, or private data appear in the document.
- [ ] The file is saved at the output path and the path is reported in full.

## Step 5: Report back

Reply with:

1. The full absolute path of the saved HTML file.
2. A short list of the steps covered.
3. The top three issues you found, if any.
4. Anything you could not verify, and why.

Do not publish the file anywhere or upload it. Save it locally only.

---

## Optional add-ons (include only if I ask)

- A short slide-deck version (one slide per step).
- A Mermaid or Graphviz diagram of the call graph.
- A Markdown copy of the same content for the README.
- A dark-mode toggle.
