from pathlib import Path
from typing import Dict, Any


class DockerfileBuilder:
    """Generate Dockerfile based on project type."""

    @staticmethod
    def build_dockerfile(project_info: Dict[str, Any], output_path: str) -> str:
        """
        Generate appropriate Dockerfile for project type.

        Args:
            project_info: Detection result from ProjectDetector
            output_path: Path to write Dockerfile

        Returns:
            Dockerfile content
        """
        project_type = project_info.get("type", "unknown")

        if project_type == "react":
            content = DockerfileBuilder._build_react(project_info)
        elif project_type == "vue":
            content = DockerfileBuilder._build_vue(project_info)
        elif project_type == "nextjs":
            content = DockerfileBuilder._build_nextjs(project_info)
        elif project_type == "nuxt":
            content = DockerfileBuilder._build_nuxt(project_info)
        elif project_type == "node":
            content = DockerfileBuilder._build_node(project_info)
        elif project_type == "fastapi":
            content = DockerfileBuilder._build_fastapi(project_info)
        elif project_type == "flask":
            content = DockerfileBuilder._build_flask(project_info)
        elif project_type == "django":
            content = DockerfileBuilder._build_django(project_info)
        elif project_type == "python":
            content = DockerfileBuilder._build_python(project_info)
        elif project_type == "static":
            content = DockerfileBuilder._build_static(project_info)
        else:
            content = DockerfileBuilder._build_node(project_info)

        # Write to file
        Path(output_path).write_text(content)
        return content

    @staticmethod
    def _build_react(info: Dict) -> str:
        """Build React project."""
        return """FROM node:18-alpine AS builder

WORKDIR /app
COPY package*.json ./
RUN npm install --legacy-peer-deps

COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/build /usr/share/nginx/html
COPY --from=builder /app/nginx.conf /etc/nginx/nginx.conf || true

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
"""

    @staticmethod
    def _build_vue(info: Dict) -> str:
        """Build Vue project."""
        return """FROM node:18-alpine AS builder

WORKDIR /app
COPY package*.json ./
RUN npm install --legacy-peer-deps

COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
"""

    @staticmethod
    def _build_nextjs(info: Dict) -> str:
        """Build Next.js project."""
        return """FROM node:18-alpine

WORKDIR /app
COPY package*.json ./
RUN npm install --legacy-peer-deps

COPY . .
RUN npm run build

EXPOSE 3000
ENV NODE_ENV production
CMD ["npm", "start"]
"""

    @staticmethod
    def _build_nuxt(info: Dict) -> str:
        """Build Nuxt project."""
        return """FROM node:18-alpine

WORKDIR /app
COPY package*.json ./
RUN npm install --legacy-peer-deps

COPY . .
RUN npm run build

EXPOSE 3000
ENV NODE_ENV production
CMD ["npm", "start"]
"""

    @staticmethod
    def _build_node(info: Dict) -> str:
        """Build generic Node.js project."""
        return """FROM node:18-alpine

WORKDIR /app
COPY package*.json ./
RUN npm install --legacy-peer-deps

COPY . .

EXPOSE 3000
CMD ["npm", "start"]
"""

    @staticmethod
    def _build_fastapi(info: Dict) -> str:
        """Build FastAPI project."""
        return """FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
"""

    @staticmethod
    def _build_flask(info: Dict) -> str:
        """Build Flask project."""
        return """FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn

COPY . .

EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
"""

    @staticmethod
    def _build_django(info: Dict) -> str:
        """Build Django project."""
        return """FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn

COPY . .
RUN python manage.py collectstatic --noinput || true

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "config.wsgi"]
"""

    @staticmethod
    def _build_python(info: Dict) -> str:
        """Build generic Python project."""
        return """FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["python", "main.py"]
"""

    @staticmethod
    def _build_static(info: Dict) -> str:
        """Build static HTML project."""
        return """FROM nginx:alpine

COPY . /usr/share/nginx/html

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
"""
