# How it was built — rag-playground

← Back to [README](../README.md) · see also [CASE_STUDY.md](CASE_STUDY.md) · [ARCHITECTURE.md](ARCHITECTURE.md)

How this project was made: an experiment in **agentic, AI-assisted software engineering**.
The [case study](CASE_STUDY.md) covers *what* it solves and *how* it is engineered; this
page covers *how it was built* — the working method, and what "agentic" means here versus
"vibe coding."

---

## TL;DR

| | |
| --- | --- |
| **Method** | Most code was authored by **GitHub Copilot acting as a coding agent**, directed against explicit written instructions, reviewed diff by diff, and gated on tests + lint. |
| **Human role** | Architect, instruction-writer, reviewer, and quality gate — the decisions that determine quality stayed with the project owner. |
| **Vibe vs agentic** | This is **agentic coding** (spec-driven, reviewed, test-gated), not **vibe coding** (improvised, accept-what-you-get). |
| **Why it matters** | It shows a *repeatable* way to build real, maintainable software with AI agents — not a one-off prompt-and-paste. |

---

## Agentic AI development

Most of the code in this repository was **authored by GitHub Copilot acting as a coding
agent.** The project owner's role was the part that actually determines quality:

- **Architecting** the system — the library boundaries, the data flow, and the
  separation that keeps it maintainable.
- **Writing precise instructions and skills** — the repository-level
  [copilot-instructions](../.github/copilot-instructions.md), per-module instruction files,
  and reusable agent skills that steer the AI toward the project's conventions.
- **Reviewing every change** — reading diffs for correctness, simplicity, and adherence to
  the conventions, and sending work back when it drifted.
- **Testing and verifying** — insisting on reproducing tests for bugs, high coverage, and
  clean lint before anything is "done."

In other words, this project is a **double showcase**: it demonstrates a non-trivial RAG
system *and* a repeatable way of working — using agentic AI to design, build, and verify
real software while a human owns the architecture, specification, review, and quality gate.

## Vibe coding vs agentic coding

The two terms describe very different ways of working with an AI. They sit on a spectrum
from improvisation to disciplined direction:

| | **Vibe coding** | **Agentic coding** |
| --- | --- | --- |
| **How you work** | Describe what you want in natural language and largely **accept what the AI produces**, iterating by feel. | Direct an AI **agent** that plans and executes multi-step tasks against **explicit specs, conventions, and tests**. |
| **Guardrails** | Few — little formal spec, review, or automated testing. | Written instructions, per-module rules, reusable skills, boundary tests, code review. |
| **Who owns quality** | Mostly the tool; quality is uneven. | The human — architecture, specification, review, and the test/lint gate. |
| **Best for** | Quick prototypes and throwaway scripts. | Maintainable, reviewable, production-leaning codebases. |
| **Speed vs rigor** | Fast, exploratory, low-rigor. | A little slower per step, far higher per-step reliability. |

Neither is "wrong" — vibe coding is great for exploring an idea fast; agentic coding is how
you turn an idea into software you can maintain and trust.

### Which is this project?

**This project is agentic**, not vibe. The evidence is in the repository itself:

- **Written specifications** steer every change — the
  [copilot-instructions](../.github/copilot-instructions.md) and the per-module
  `*.instructions.md` files encode the conventions, boundaries, and data flow.
- **Reusable agent skills** (e.g.
  [agent-orchestration](../.github/skills/agent-orchestration/SKILL.md), `code-reviewer`,
  `test-runner`) give the agent repeatable procedures instead of ad-hoc prompts.
- **Boundary tests** enforce the library/UI separation, so the architecture can't silently rot.
- **~1:1 test-to-code ratio** with high coverage; nothing is "done" until tests **and** lint pass.
- **Diff-by-diff review** — every change was read for correctness and simplicity, and sent
  back when it drifted from the conventions.

Everything that **ships** in this repository went through that spec-driven, reviewed,
test-gated process — which is squarely **agentic**. Vibe coding, by contrast, suits quick
throwaway exploration that never has to pass review or tests, so by its nature little of it
survives in a codebase held to this bar.

## Skills demonstrated

System design & clean architecture · RAG and LLM application engineering · prompt-injection
defense · Python library design & packaging · test-driven, high-coverage development ·
CI/CD · cloud architecture (AWS, 3-tier) · technical writing · **directing and reviewing AI
coding agents** (specification, orchestration, quality control).

---

## Explore further

- **What & how:** [CASE_STUDY.md](CASE_STUDY.md) (problem → solution → results)
- **Architecture:** [ARCHITECTURE.md](ARCHITECTURE.md) (helicopter → magnified views)
- **The instructions that steer the agent:** [.github/copilot-instructions.md](../.github/copilot-instructions.md)
