<div align="center">

<img src="https://capsule-render.vercel.app/api?type=rect&color=0:1E1B4B,100:6D28D9&height=110&section=header&text=Multi-Agent%20Research%20Assistant&fontSize=30&fontColor=EDE9FE&fontAlignY=55" width="100%"/>

A collaborative **Agent-to-Agent (A2A)** system that turns a single question into a sourced, reviewed research report.

<br>

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=flat-square&logo=langchain&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-FF6F00?style=flat-square&logo=graphql&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Together AI](https://img.shields.io/badge/Together%20AI-0F172A?style=flat-square&logo=openai&logoColor=white)
![Tavily](https://img.shields.io/badge/Tavily%20Search-4F46E5?style=flat-square&logo=duckduckgo&logoColor=white)
![uv](https://img.shields.io/badge/uv-DE5FE9?style=flat-square&logo=astral&logoColor=white)

</div>

<br>

Four specialised agents — a supervisor, a researcher, a writer, and a critiquer — pass control between each other on a LangGraph state machine. The supervisor routes work, the researcher gathers live sources from the web, the writer drafts, and the critiquer sends the draft back for revision until it meets the bar. The result is a report that has been through an actual review loop rather than a single generation pass.

## Contents

- [Architecture](#architecture)
- [Technology stack](#technology-stack)
- [Repository structure](#repository-structure)
- [The agents](#the-agents)
- [Prerequisites](#prerequisites)
- [Environment variables](#environment-variables)
- [Quick start](#quick-start)
- [Usage](#usage)
- [Graph visualisation](#graph-visualisation)
- [Tests](#tests)
- [Configuration notes](#configuration-notes)
- [Troubleshooting](#troubleshooting)
- [Roadmap](#roadmap)

<img src="https://img.shields.io/badge/-6D28D9?style=flat-square" height="3" width="100%"/>

## Architecture

```mermaid
flowchart LR
    U[User query] --> S{Supervisor}
    S -->|needs sources| R[Researcher]
    R -->|findings| S
    S -->|has findings| W[Writer]
    W -->|draft| C[Critiquer]
    C -->|feedback| S
    S -->|approved| F[Final report]

    R -.->|Tavily Search API| WEB[(Web)]
    S -.-> LLM[(Together AI)]
    W -.-> LLM
    C -.-> LLM
```

State flows through a single shared object on the graph. Each node reads what it needs, appends its contribution, and hands back to the supervisor, which owns every routing decision. The revision cycle is bounded so a critiquer that is never satisfied cannot loop forever.

```mermaid
sequenceDiagram
    participant U as User
    participant S as Supervisor
    participant R as Researcher
    participant W as Writer
    participant C as Critiquer

    U->>S: Research topic
    S->>R: Gather sources
    R-->>S: Findings + citations
    S->>W: Draft report
    W-->>S: Draft v1
    S->>C: Review
    C-->>S: Revision notes
    S->>W: Revise with feedback
    W-->>S: Draft v2
    S->>C: Review
    C-->>S: Approved
    S-->>U: Final report
```

<img src="https://img.shields.io/badge/-6D28D9?style=flat-square" height="3" width="100%"/>

## Technology stack

- **Orchestration** — LangGraph state machine with conditional edges and a supervisor router
- **LLM layer** — LangChain over Together AI's OpenAI-compatible endpoint
- **Retrieval** — Tavily Search API for live, citation-bearing web results
- **Interface** — Streamlit, with streamed agent-by-agent progress
- **Tooling** — uv for dependency resolution and locked, reproducible environments
- **Visualisation** — Graphviz rendering of the compiled graph

<img src="https://img.shields.io/badge/-6D28D9?style=flat-square" height="3" width="100%"/>

## Repository structure

```text
assets/                  Rendered graph visualisations
tests/                   Test suite
prompts.py               System prompts and role definitions for each agent
agents.py                Agent implementations and tool bindings
graph.py                 LangGraph state schema, nodes, and routing edges
visualize_graph.py       Renders the compiled graph to assets/
app.py                   Streamlit interface
main.py                  CLI entry point
pyproject.toml           Project metadata and dependencies
uv.lock                  Locked dependency versions
.env                     Local secrets (Git-ignored)
```

<img src="https://img.shields.io/badge/-6D28D9?style=flat-square" height="3" width="100%"/>

## The agents

| Agent | Responsibility | Tools |
|---|---|---|
| **Supervisor** | Owns routing. Reads the current state and decides which agent runs next, or whether the report is done. | — |
| **Researcher** | Decomposes the topic into search queries, retrieves sources, and compiles structured findings. | Tavily Search |
| **Writer** | Turns findings into a structured report; on later passes, applies the critiquer's feedback rather than rewriting blind. | — |
| **Critiquer** | Reviews for accuracy, coverage, structure, and sourcing. Returns actionable notes or an approval. | — |

<img src="https://img.shields.io/badge/-6D28D9?style=flat-square" height="3" width="100%"/>

## Prerequisites

- Python 3.11 or higher
- [uv](https://docs.astral.sh/uv/) (recommended) or pip
- A **Together AI** API key — powers all four agents
- A **Tavily** API key — powers the researcher's web search
- *(Optional)* Graphviz, only for rendering the graph diagram

Both API providers have free tiers that are sufficient to run the project end to end.

<img src="https://img.shields.io/badge/-6D28D9?style=flat-square" height="3" width="100%"/>

## Environment variables

Create a `.env` file in the project root:

```bash
TOGETHER_API_KEY=your_together_api_key
TAVILY_API_KEY=your_tavily_api_key
```

| Variable | Purpose | Where to get it |
|---|---|---|
| `TOGETHER_API_KEY` | LLM inference for every agent | [together.ai](https://www.together.ai/) |
| `TAVILY_API_KEY` | Web search for the researcher agent | [tavily.com](https://tavily.com/) |

No quotes, no spaces around `=`. `.env` is Git-ignored and contains the only secrets in the project — nothing sensitive is committed to source control.

<img src="https://img.shields.io/badge/-6D28D9?style=flat-square" height="3" width="100%"/>

## Quick start

```bash
git clone https://github.com/<owner>/multi-agent-research-assistant.git
cd multi-agent-research-assistant
uv sync
uv run streamlit run app.py
```

`uv sync` reads `pyproject.toml` and `uv.lock` to build an environment with exactly the pinned versions, and fetches the correct Python interpreter if it is missing. `uv run` handles activation, so no manual virtual-environment step is needed.

<details>
<summary>Using pip instead</summary>

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

On Windows, if PowerShell blocks the activation script, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` once and retry.

</details>

<img src="https://img.shields.io/badge/-6D28D9?style=flat-square" height="3" width="100%"/>

## Usage

The Streamlit app opens at <http://localhost:8501>. Enter a research topic, and the interface streams each agent's contribution as the graph executes — search queries, findings, draft, critique, revision — so the collaboration is visible rather than hidden behind a spinner.

For a headless run:

```bash
uv run python main.py
```

<img src="https://img.shields.io/badge/-6D28D9?style=flat-square" height="3" width="100%"/>

## Graph visualisation

```bash
uv run python visualize_graph.py
```

Renders the compiled LangGraph to `assets/research_graph.png`. This step requires Graphviz on the system path:

```bash
# Ubuntu / Debian
sudo apt-get install graphviz graphviz-dev

# macOS
brew install graphviz

# Windows
choco install graphviz
```

The visualisation is entirely optional — the application runs without it.

<img src="https://img.shields.io/badge/-6D28D9?style=flat-square" height="3" width="100%"/>

## Tests

```bash
uv run pytest
```

Running the suite before first launch is the fastest way to confirm that dependencies resolved and both API keys are being read correctly.

<img src="https://img.shields.io/badge/-6D28D9?style=flat-square" height="3" width="100%"/>

## Configuration notes

- The model identifier is set in `agents.py`. Together AI retires model IDs periodically, so a `404` from the API usually means a stale identifier rather than a bad key — check the current model list and update the constant.
- Agent behaviour lives entirely in `prompts.py`. Tuning report tone, depth, or the critiquer's strictness is a prompt edit, not a code change.
- The revision loop has a maximum iteration count in `graph.py`. Raising it produces more thorough reports at proportionally higher token cost.

<img src="https://img.shields.io/badge/-6D28D9?style=flat-square" height="3" width="100%"/>

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| Terminal prompts `Tavily API key:` | `.env` is missing, misnamed, or not in the project root. Confirm the file is `.env` and not `.env.txt`. |
| `401` / `403` from Together AI | Key is invalid or the account has no remaining credit. |
| `404` on model not found | The hardcoded model ID in `agents.py` has been retired. Swap in a currently served model. |
| `SyntaxWarning: invalid escape sequence` on startup | Harmless. It originates in `langchain_tavily`'s own docstrings under newer Python versions and can be ignored. |
| Import errors after pulling changes | Re-resolve the environment with `uv sync`. |
| Graphviz executable not found | Only affects `visualize_graph.py`. Install Graphviz or skip the step. |

<img src="https://img.shields.io/badge/-6D28D9?style=flat-square" height="3" width="100%"/>

## Roadmap

- [ ] Persist completed reports with their source citations
- [ ] Export to Markdown and PDF
- [ ] Configurable model selection from the interface
- [ ] Human-in-the-loop approval before the final pass
- [ ] Token and cost accounting per run

<br>

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:6D28D9,100:1E1B4B&height=100&section=footer&text=Thank%20you&fontSize=22&fontColor=EDE9FE&fontAlignY=70&animation=fadeIn"/>

Amine Bouallegue

</div>