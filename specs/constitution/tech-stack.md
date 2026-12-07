# Technology stack

The owner has directed the project to retain its current local stack. Acceptance of a delivered feature is recorded separately in the [roadmap](roadmap.md). The authoritative Python dependency ranges, extras, build settings, and pytest configuration live in [pyproject.toml](../../pyproject.toml).

## Implemented technology and decision status

| Technology | Role and rationale | Scope and constraints |
|---|---|---|
| Python 3.12 and the project `.venv` | Runs the module CLI, services, UI launcher, and tests with one local toolchain. | Retain the repository environment rules. The historical baseline used Python 3.12.14. [Engineering instructions](../../AGENTS.md) |
| Pydantic 2 and python-docx | Typed models validate artifact boundaries. DOCX parsing captures source structure, and programmatic generation builds the document from validated content. | Used in the approved extraction, planning, and core generation contracts. Heading interpretation remains heuristic. The shipped blank template has a separate builder. [Models](../../src/resume_assistant/models.py) · [Renderer](../../src/resume_assistant/docx_renderer.py) |
| Local LibreOffice Writer | Converts DOCX to submission PDF with the local page layout. | Approved core export. PDF requires an installed converter. Later profile-isolation and compact-fit changes await review. WeasyPrint is an optional development preview for the blank template only. [Converter](../../src/resume_assistant/docx_renderer.py) · [Template preview](../../tests/render_template_pdf.py) |
| Filesystem persistence | Private manifests, immutable extraction generations, and JSON artifacts preserve evidence and provenance using local files. | Approved managed extraction and core artifact contracts. UI caching and run directories are implemented under pending Phase 5/5.1. Descriptor-relative protections depend on supported OS facilities. [Publication store](../../src/resume_assistant/publication_store.py) · [Pipeline](../../src/resume_assistant/pipeline.py) |
| Existing provider abstraction | `LLMConfig` and `AgentRouterClient` use standard-library HTTP for Responses, Chat Completions, or Gemini. Callers can inject a transport. | Preserve the approved core integration and its request boundaries. Endpoint choice and private live use require owner authorization. The CLI reads the environment. The UI launcher also loads root `.env` while preserving exported settings. [Client](../../src/resume_assistant/llm_client.py) · [Launcher](../../main.py) |
| Gradio 6 | The existing local interface binds to loopback with sharing disabled and exposes preview, audit, and document downloads. | Retain the interface for Release 1. Phase 5/5.1 implementation and Phase 6 letter UI await acceptance. [UI](../../src/resume_assistant/ui.py) |
| pytest, synthetic fixtures, and injectable model transport | Exercise deterministic failures and cross-stage behavior without a paid provider. | Retain the existing test stack. Declare when a case needs the real Master, a socket, or an installed converter. [Fixtures](../../tests/fixtures) · [Offline transport example](../../tests/test_planning_pipeline.py) |

## Proposed and deferred choices

SQLite is a candidate for a future local application tracker if real usage shows that file-based records cannot meet an approved retrieval or update requirement. A tracking specification would compare options, define private data and migration boundaries, and seek an owner decision before implementation.

Database migration, vector storage, a new frontend framework, additional agent orchestration, and deployment infrastructure are deferred. The current decision authorizes preservation of the implemented stack. Future choices must address a concrete approved need and follow the [feature workflow](../../AGENTS.md#feature-specifications-and-acceptance).
