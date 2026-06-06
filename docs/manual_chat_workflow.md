# Manual chat workflow

No API key is required. The core counterexample and Lean loop is fully local.

Users with ChatGPT, Claude, Gemini, or another web chat tool can:

1. Generate a prompt:

   ```bash
   python -m ai_math_lab.cli make-chat-prompt path/to/problem.yaml
   ```

2. Copy `chat_prompts/<problem_id>.md` into the chosen chat tool.
3. Save the response manually as `plans/<problem_id>.md`.
4. Include it in a run:

   ```bash
   python -m ai_math_lab.cli check path/to/problem.yaml --plan plans/<problem_id>.md
   ```

The response is preserved for inspection but is not deeply parsed, executed, or treated as verified. Counterexample search and Lean remain the verification layer.

AI Math Lab does not automate or scrape the ChatGPT web UI or another web UI. It does not read browser sessions, store credentials, or request an API key. Future API providers may use the planner interface, but they are outside this MVP.
