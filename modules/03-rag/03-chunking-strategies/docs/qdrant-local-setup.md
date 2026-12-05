# Running Qdrant locally on Windows

Two ways, both used by the notebook through `get_client()`, which tries a server first and falls back to local mode.

| | A. Docker server | B. Python local mode |
|---|---|---|
| Install | Docker Desktop | Nothing (comes with `qdrant-client`) |
| Behaves like production | Yes | Not intended to be |
| Dashboard | `http://localhost:6333/dashboard` | None |
| Use for | This walkthrough, and the index benchmark planned in 03.04 | Quick runs, tests, machines where Docker is blocked |

## A. Docker server (recommended)

**1. Install Docker Desktop** (needs virtualisation enabled; check Docker's licence terms if you use it for work):
```powershell
winget install Docker.DockerDesktop
```
Restart if asked, open Docker Desktop, and wait until it reports that the engine is running.

**2. Download the Qdrant image**
```powershell
docker pull qdrant/qdrant
```

**3. Start Qdrant**
```powershell
docker run -d --name qdrant -p 6333:6333 -p 6334:6334 -v qdrant_storage:/qdrant/storage qdrant/qdrant
```
- `-d` runs it in the background; `--name qdrant` gives the container a name you can refer to.
- `-p 6333:6333` is the REST API and dashboard, `-p 6334:6334` is gRPC.
- `-v qdrant_storage:/qdrant/storage` keeps your data in a named Docker volume. Qdrant's own guide notes that on
  Windows a named volume may be needed instead of mounting a local folder.

**4. Check that it works**
```powershell
curl.exe http://localhost:6333/healthz
```
Expected: `healthz check passed`. Then open `http://localhost:6333/dashboard` in a browser. (Use `curl.exe`, not
`curl`: in PowerShell `curl` is an alias for a different command.)

**5. Connect from Python**
```python
from qdrant_client import QdrantClient

client = QdrantClient(url="http://localhost:6333")
```
The notebook does this for you through `get_client()`.

### Everyday commands
| Task | Command |
|---|---|
| Is it running? | `docker ps` |
| Stop | `docker stop qdrant` |
| Start again (data is kept) | `docker start qdrant` |
| See logs | `docker logs qdrant` |
| Remove the container (data stays in the volume) | `docker rm -f qdrant` |
| Delete all stored data | `docker volume rm qdrant_storage` |

### If something goes wrong
| What you see | Likely cause and fix |
|---|---|
| `error during connect` or the daemon is not running | Docker Desktop is not started; open it and wait for the engine |
| `port is already allocated` | Something else uses 6333; stop it, or map another port such as `-p 6335:6333` and use that URL |
| Container name already in use | `docker rm -f qdrant`, then run step 3 again |
| Installer or Docker blocked by Windows (error 4551) | Your machine's Application Control policy blocks it; use option B or ask IT |

## B. Python local mode (no install)

With no server running, `get_client()` falls back to local mode and stores data in a folder called `.qdrant_local`
next to the notebook (it is git-ignored). Qdrant documents local mode as suited to development, prototyping and
testing, so do not use it to judge index speed or memory. If you see an error that the storage folder is already
in use, another notebook or kernel has it open; close that one.

```python
from qdrant_client import QdrantClient

client = QdrantClient(path=".qdrant_local")  # persists to disk
client = QdrantClient(":memory:")  # throwaway
```

## Sources
- Qdrant quickstart (Docker image, ports, dashboard, Windows volume note): https://qdrant.tech/documentation/quickstart/
- Python client (server, local disk and in-memory modes): https://github.com/qdrant/qdrant-client
- Checked on 2026-12-05. Re-check before relying on it; install instructions change.
