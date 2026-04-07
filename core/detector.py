import json
import os
from pathlib import Path
from typing import Optional


class ProjectDetector:
    """Detect project type by scanning files."""

    @staticmethod
    def detect(project_path: str) -> dict:
        """
        Detect project type and framework.

        Returns:
            {
                "type": "react" | "vue" | "static" | "node" | "flask" | "fastapi",
                "language": "js" | "python",
                "details": {...}
            }
        """
        project_path = Path(project_path)

        # Check for Python projects first
        if (project_path / "requirements.txt").exists():
            return ProjectDetector._detect_python(project_path)

        if (project_path / "pyproject.toml").exists():
            return ProjectDetector._detect_python(project_path)

        # Check for Node.js projects
        if (project_path / "package.json").exists():
            return ProjectDetector._detect_nodejs(project_path)

        # Check for static HTML
        if (project_path / "index.html").exists():
            return {"type": "static", "language": "html", "port": 80}

        return {"type": "unknown", "error": "Could not detect project type"}

    @staticmethod
    def _detect_python(project_path: Path) -> dict:
        """Detect Python framework (Flask, FastAPI, Django, etc.)."""

        # Read requirements.txt
        req_file = project_path / "requirements.txt"
        if not req_file.exists():
            req_file = project_path / "setup.py"

        requirements = ""
        if req_file.exists():
            try:
                requirements = req_file.read_text().lower()
            except:
                pass

        # Detect framework
        if "fastapi" in requirements:
            return {
                "type": "fastapi",
                "language": "python",
                "port": 8000,
                "server": "uvicorn"
            }
        elif "flask" in requirements:
            return {
                "type": "flask",
                "language": "python",
                "port": 5000,
                "server": "gunicorn"
            }
        elif "django" in requirements:
            return {
                "type": "django",
                "language": "python",
                "port": 8000,
                "server": "gunicorn"
            }
        else:
            return {
                "type": "python",
                "language": "python",
                "port": 8000,
                "server": "uvicorn"
            }

    @staticmethod
    def _detect_nodejs(project_path: Path) -> dict:
        """Detect Node.js framework (React, Vue, Express, etc.)."""

        try:
            package_json_path = project_path / "package.json"
            with open(package_json_path, "r") as f:
                package_data = json.load(f)
        except:
            return {"type": "node", "language": "js", "port": 3000}

        scripts = package_data.get("scripts", {})
        dependencies = package_data.get("dependencies", {})
        dev_dependencies = package_data.get("devDependencies", {})

        all_deps = {**dependencies, **dev_dependencies}

        # Detect React
        if "react" in all_deps or "react-scripts" in all_deps:
            return {
                "type": "react",
                "language": "js",
                "port": 3000,
                "build_cmd": "npm run build",
                "start_cmd": "npm start"
            }

        # Detect Vue
        if "vue" in all_deps:
            if "next" in all_deps:
                return {
                    "type": "nuxt",
                    "language": "js",
                    "port": 3000,
                    "build_cmd": "npm run build",
                    "start_cmd": "npm start"
                }
            else:
                return {
                    "type": "vue",
                    "language": "js",
                    "port": 5173,
                    "build_cmd": "npm run build",
                    "start_cmd": "npm run dev"
                }

        # Detect Next.js
        if "next" in all_deps:
            return {
                "type": "nextjs",
                "language": "js",
                "port": 3000,
                "build_cmd": "npm run build",
                "start_cmd": "npm start"
            }

        # Detect Express or other servers
        if "express" in all_deps or "fastify" in all_deps:
            return {
                "type": "node",
                "language": "js",
                "port": 3000,
                "start_cmd": "npm start"
            }

        # Default Node.js
        return {
            "type": "node",
            "language": "js",
            "port": 3000,
            "start_cmd": "npm start"
        }
