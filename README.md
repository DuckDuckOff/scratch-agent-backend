# Scratch Agent Backend

FastAPI backend for the Scratch AI Agent. Uses scratchattach to interact with scratch.mit.edu.

## Setup

1. Deploy to Railway
2. Set environment variables:
   - `SCRATCH_USERNAME` — your Scratch username
   - `SCRATCH_PASSWORD` — your Scratch password

## Endpoints

- `GET /health` — check status
- `GET /profile` — get your profile
- `POST /profile/update` — update bio/status
- `GET /projects` — list your projects
- `GET /projects/{id}` — get project details
- `POST /projects/comment` — post a comment
- `GET /cloud/{project_id}/{variable}` — get cloud var
- `POST /cloud/set` — set cloud var
- `GET /studios/{id}` — get studio info
- `POST /studios/add-project` — add project to studio
- `POST /studios/remove-project` — remove project from studio
- `POST /sandbox` — test actions without executing
