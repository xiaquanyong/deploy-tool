import json
import docker
import hashlib
from pathlib import Path
from typing import Dict, Optional
from core.detector import ProjectDetector
from core.builder import DockerfileBuilder
from core.proxy import NginxProxy


class DeploymentManager:
    """Manage project deployment (build, run, stop)."""

    PORT_RANGE_START = 8100
    PORT_RANGE_END = 8999

    def __init__(self, projects_dir: str = "./projects", nginx_config_dir: str = None):
        self.projects_dir = Path(projects_dir)
        self.client = docker.from_env()
        self.nginx = NginxProxy(nginx_config_dir) if nginx_config_dir else NginxProxy()

    def deploy(self, project_id: str) -> dict:
        """
        Deploy a project: detect type, build Docker image, run container.

        Args:
            project_id: Project ID (same as directory name in projects/)

        Returns:
            {
                "project_id": "...",
                "status": "success"|"error",
                "message": "...",
                "preview_url": "/preview/{project_id}/" (if success),
                "port": 8100+ (if success)
            }
        """
        project_path = self.projects_dir / project_id

        if not project_path.exists():
            return {
                "project_id": project_id,
                "status": "error",
                "message": "Project not found"
            }

        try:
            # Step 1: Detect project type
            project_info = ProjectDetector.detect(str(project_path))

            if project_info.get("type") == "unknown":
                return {
                    "project_id": project_id,
                    "status": "error",
                    "message": "Could not detect project type"
                }

            # Step 2: Generate Dockerfile
            dockerfile_path = project_path / "Dockerfile"
            DockerfileBuilder.build_dockerfile(project_info, str(dockerfile_path))

            # Step 3: Allocate port
            port = self._allocate_port(project_id)

            # Step 4: Build Docker image
            image_name = f"deploy-tool-{project_id}:latest"
            image_tag = f"deploy-tool-{project_id}:latest"

            try:
                self.client.images.build(
                    path=str(project_path),
                    dockerfile="Dockerfile",
                    tag=image_tag,
                    rm=True
                )
            except Exception as e:
                return {
                    "project_id": project_id,
                    "status": "error",
                    "message": f"Docker build failed: {str(e)}"
                }

            # Step 5: Stop any existing container
            self._stop_container(project_id)

            # Step 6: Run container
            try:
                container = self.client.containers.run(
                    image_tag,
                    name=f"deploy-{project_id}",
                    ports={"80/tcp": port, "3000/tcp": port, "5000/tcp": port, "8000/tcp": port},
                    detach=True,
                    restart_policy={"Name": "unless-stopped"}
                )
            except docker.errors.APIError as e:
                if "already exists" in str(e):
                    # Container already exists, try to start it
                    try:
                        container = self.client.containers.get(f"deploy-{project_id}")
                        container.start()
                    except:
                        return {
                            "project_id": project_id,
                            "status": "error",
                            "message": f"Container error: {str(e)}"
                        }
                else:
                    return {
                        "project_id": project_id,
                        "status": "error",
                        "message": f"Container error: {str(e)}"
                    }

            # Step 7: Update metadata
            metadata_path = project_path / "deploy.json"
            metadata = {
                "project_id": project_id,
                "project_type": project_info.get("type"),
                "port": port,
                "container_name": f"deploy-{project_id}",
                "image_tag": image_tag,
                "status": "running"
            }
            metadata_path.write_text(json.dumps(metadata, indent=2))

            # Step 8: Update Nginx config
            self.nginx.add_project(project_id, port)

            return {
                "project_id": project_id,
                "status": "success",
                "message": "Project deployed successfully",
                "preview_url": f"/preview/{project_id}/",
                "port": port,
                "project_type": project_info.get("type")
            }

        except Exception as e:
            return {
                "project_id": project_id,
                "status": "error",
                "message": f"Deployment failed: {str(e)}"
            }

    def get_status(self, project_id: str) -> dict:
        """Get deployment status."""
        project_path = self.projects_dir / project_id
        metadata_path = project_path / "deploy.json"

        if not metadata_path.exists():
            return {
                "project_id": project_id,
                "status": "not_deployed",
                "message": "Project not deployed yet"
            }

        try:
            metadata = json.loads(metadata_path.read_text())
            container_name = metadata.get("container_name")

            # Check if container is running
            try:
                container = self.client.containers.get(container_name)
                container_status = container.status
            except docker.errors.NotFound:
                container_status = "not_found"

            return {
                "project_id": project_id,
                "status": "running" if container_status == "running" else "stopped",
                "container_status": container_status,
                "port": metadata.get("port"),
                "preview_url": f"/preview/{project_id}/",
                "project_type": metadata.get("project_type")
            }
        except Exception as e:
            return {
                "project_id": project_id,
                "status": "error",
                "message": str(e)
            }

    def stop(self, project_id: str) -> dict:
        """Stop a deployed project."""
        try:
            self._stop_container(project_id)
            self.nginx.remove_project(project_id)

            # Update metadata
            project_path = self.projects_dir / project_id
            metadata_path = project_path / "deploy.json"
            if metadata_path.exists():
                metadata = json.loads(metadata_path.read_text())
                metadata["status"] = "stopped"
                metadata_path.write_text(json.dumps(metadata, indent=2))

            return {
                "project_id": project_id,
                "status": "success",
                "message": "Project stopped"
            }
        except Exception as e:
            return {
                "project_id": project_id,
                "status": "error",
                "message": str(e)
            }

    def delete(self, project_id: str) -> dict:
        """Delete a project completely."""
        try:
            # Stop container
            self._stop_container(project_id)

            # Remove from Nginx
            self.nginx.remove_project(project_id)

            # Remove image
            image_tag = f"deploy-tool-{project_id}:latest"
            try:
                self.client.images.remove(image_tag, force=True)
            except:
                pass

            # Remove project directory
            project_path = self.projects_dir / project_id
            import shutil
            if project_path.exists():
                shutil.rmtree(project_path)

            return {
                "project_id": project_id,
                "status": "success",
                "message": "Project deleted"
            }
        except Exception as e:
            return {
                "project_id": project_id,
                "status": "error",
                "message": str(e)
            }

    def _allocate_port(self, project_id: str) -> int:
        """Allocate a port using project_id hash."""
        hash_val = int(hashlib.md5(project_id.encode()).hexdigest(), 16)
        port = self.PORT_RANGE_START + (hash_val % (self.PORT_RANGE_END - self.PORT_RANGE_START))
        return port

    def _stop_container(self, project_id: str):
        """Stop and remove container if exists."""
        container_name = f"deploy-{project_id}"
        try:
            container = self.client.containers.get(container_name)
            container.stop()
            container.remove()
        except docker.errors.NotFound:
            pass

    def list_projects(self) -> list:
        """List all projects with their status."""
        projects = []
        for project_dir in self.projects_dir.iterdir():
            if project_dir.is_dir():
                project_id = project_dir.name
                status = self.get_status(project_id)
                projects.append(status)
        return projects
