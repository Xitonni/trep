# Trep Autonomous AI Agent

A modern autonomous AI-agent scaffold that can be extended with an LLM planner and production integrations.

## Capabilities

- 🧠 Understand natural-language tasks through a pluggable planner interface.
- 🌐 Search and fetch information from the internet.
- 📂 Read and create files.
- 💻 Write and run code through a subprocess tool.
- 📧 Send emails through SMTP.
- 📅 Create calendar events as `.ics` files.
- 🔌 Connect to APIs and external services with HTTP requests.
- 💾 Store persistent user memory in JSON.
- 🤖 Execute multi-step tasks with bounded autonomous loops.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
trep-agent "найди информацию в интернете и создай файл с результатом"
```

## Architecture

- `autonomous_agent.agent.AutonomousAgent` orchestrates tasks and tools.
- `autonomous_agent.tools` contains web, file, code, email, calendar, and API tools.
- `autonomous_agent.memory.JsonMemory` persists user context.

Production deployments should add an LLM planner, secrets management, human approval policies for sensitive actions, and observability.
