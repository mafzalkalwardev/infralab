# InfraLab engineering
At the beginning of every new engineering session:

1. Read AGENTS.md.
2. Read MEMORY.md.
3. Read HANDOFF.md.
4. Read TASKS.md.
5. Read PROGRESS.md.
6. Inspect Git status and recent changes.
7. Read relevant sections of PRD.md.
8. Read architecture and security documentation relevant to the current task.
9. Identify the next incomplete implementation milestone.
10. Continue from the verified repository state.

Check PROJECT_STATUS.md and query graphify before broad searches if indexed. Keep the student lab on one host with Python 3.11+, Compose, Flask, SQLite and local CSS. Follow DESIGN.md. Keep operator actions in infralab/, HTTP in apps/, runbooks in docs/. Use pathlib, parameterized SQL, fixed argv with timeouts and Ruff formatting. Never log credentials, commit runtime files, expose backends or give web apps Docker access.
Work by BUILD_PLAN.md dependency, test each change with Ruff and pytest plus affected live drills. Record evidence, limitations and next action in tasks, memory, progress and handoff. Update decisions and guides when behavior changes. Done requires PRD §28 observed on a supported host. Mark blocked tests honestly. Preserve unrelated edits, use conventional commits only when authorized, never rewrite history. Require explicit approval before publishing, host changes, data deletion or cloud operations.
