import os
import json
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel

from api.upload import FileUploadManager
from api.github import GitHubCloneManager
from api.deploy import DeploymentManager

# Initialize FastAPI app
app = FastAPI(title="Auto-Deploy Preview Tool", version="1.0.0")

# Initialize managers
projects_dir = os.getenv("PROJECTS_DIR", "./projects")
nginx_config_dir = os.getenv("NGINX_CONFIG_DIR", None)

upload_manager = FileUploadManager(projects_dir)
github_manager = GitHubCloneManager(projects_dir)

# Lazy initialization of deploy_manager to handle Docker connection issues
_deploy_manager = None

def get_deploy_manager():
    global _deploy_manager
    if _deploy_manager is None:
        _deploy_manager = DeploymentManager(projects_dir, nginx_config_dir)
    return _deploy_manager

# Mount static files (UI)
static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


# Request/Response Models
class GitHubURLRequest(BaseModel):
    url: str


class DeployRequest(BaseModel):
    project_id: str


# Routes

@app.get("/")
async def root():
    """Serve the main UI."""
    static_dir = Path(__file__).parent / "static" / "index.html"
    if static_dir.exists():
        return FileResponse(static_dir)
    return {"message": "Auto-Deploy Preview Tool"}


@app.post("/api/upload")
async def upload_project(file: UploadFile = File(...)):
    """Upload and extract a ZIP file."""
    if not file.filename.endswith(".zip"):
        raise HTTPException(status_code=400, detail="Only ZIP files are supported")

    result = await upload_manager.upload_zip(file)
    return JSONResponse(result)


@app.post("/api/github")
async def clone_github(request: GitHubURLRequest):
    """Clone a GitHub repository."""
    result = github_manager.clone_repo(request.url)
    return JSONResponse(result)


@app.post("/api/deploy")
async def deploy_project(request: DeployRequest):
    """Deploy a project."""
    result = get_deploy_manager().deploy(request.project_id)
    return JSONResponse(result)


@app.get("/api/status/{project_id}")
async def get_project_status(project_id: str):
    """Get project deployment status."""
    result = get_deploy_manager().get_status(project_id)
    return JSONResponse(result)


@app.post("/api/stop/{project_id}")
async def stop_project(project_id: str):
    """Stop a deployed project."""
    result = get_deploy_manager().stop(project_id)
    return JSONResponse(result)


@app.delete("/api/project/{project_id}")
async def delete_project(project_id: str):
    """Delete a project completely."""
    result = get_deploy_manager().delete(project_id)
    return JSONResponse(result)


@app.get("/api/projects")
async def list_projects():
    """List all projects."""
    projects = get_deploy_manager().list_projects()
    return JSONResponse({"projects": projects})


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))

    uvicorn.run(app, host=host, port=port)
