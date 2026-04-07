import uuid
from pathlib import Path
from git import Repo, GitCommandError


class GitHubCloneManager:
    """Manage GitHub repository cloning."""

    def __init__(self, clone_dir: str = "./projects"):
        self.clone_dir = Path(clone_dir)
        self.clone_dir.mkdir(parents=True, exist_ok=True)

    def clone_repo(self, repo_url: str) -> dict:
        """
        Clone a GitHub repository.

        Args:
            repo_url: GitHub repository URL (e.g., https://github.com/user/repo)

        Returns:
            {
                "project_id": "...",
                "path": "...",
                "status": "success"|"error",
                "message": "..."
            }
        """
        project_id = str(uuid.uuid4())[:8]
        project_dir = self.clone_dir / project_id

        try:
            # Validate URL format
            if not (repo_url.startswith("https://github.com/") or
                    repo_url.startswith("git@github.com:")):
                return {
                    "project_id": project_id,
                    "status": "error",
                    "message": "Invalid GitHub URL"
                }

            # Clone repository
            Repo.clone_from(repo_url, str(project_dir))

            # Check if there's a single top-level directory (shouldn't happen for git clone)
            items = list(project_dir.iterdir())

            return {
                "project_id": project_id,
                "path": str(project_dir),
                "status": "success",
                "message": "Repository cloned successfully"
            }

        except GitCommandError as e:
            return {
                "project_id": project_id,
                "status": "error",
                "message": f"Git error: {str(e)}"
            }
        except Exception as e:
            return {
                "project_id": project_id,
                "status": "error",
                "message": f"Error: {str(e)}"
            }
