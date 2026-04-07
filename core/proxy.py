import re
from pathlib import Path
from typing import Dict


class NginxProxy:
    """Manage Nginx proxy configuration for deployed projects."""

    NGINX_CONFIG_DIR = "/etc/nginx/conf.d"
    NGINX_CONFIG_FILE = "/etc/nginx/conf.d/projects.conf"
    PORT_RANGE_START = 8100
    PORT_RANGE_END = 8999

    def __init__(self, config_dir: str = None):
        """Initialize with optional custom config directory."""
        if config_dir:
            self.NGINX_CONFIG_DIR = config_dir
            self.NGINX_CONFIG_FILE = f"{config_dir}/projects.conf"

    def allocate_port(self, project_id: str) -> int:
        """
        Allocate a free port for a project.
        Simple approach: use project_id hash to deterministically assign port.
        """
        hash_val = int(hashlib.md5(project_id.encode()).hexdigest(), 16)
        port = self.PORT_RANGE_START + (hash_val % (self.PORT_RANGE_END - self.PORT_RANGE_START))
        return port

    def add_project(self, project_id: str, port: int):
        """Add project location block to Nginx config."""
        location_block = f"""
    location /preview/{project_id}/ {{
        proxy_pass http://127.0.0.1:{port}/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect / /preview/{project_id}/;
    }}
"""
        self._append_to_config(location_block)
        self.reload()

    def remove_project(self, project_id: str):
        """Remove project location block from Nginx config."""
        config_path = Path(self.NGINX_CONFIG_FILE)
        if not config_path.exists():
            return

        content = config_path.read_text()

        # Remove the location block for this project
        pattern = rf"    location /preview/{re.escape(project_id)}/ {{[^}}]*}}\n"
        content = re.sub(pattern, "", content, flags=re.DOTALL)

        config_path.write_text(content)
        self.reload()

    def _append_to_config(self, content: str):
        """Append content to projects.conf."""
        config_path = Path(self.NGINX_CONFIG_FILE)

        if not config_path.exists():
            # Create initial config
            initial = f"""server {{
    listen 80;
    server_name _;

{content}
}}
"""
            config_path.parent.mkdir(parents=True, exist_ok=True)
            config_path.write_text(initial)
        else:
            # Append to existing server block
            current = config_path.read_text()
            # Insert before closing brace
            current = current.rstrip()
            if current.endswith("}"):
                current = current[:-1] + content + "}\n"
            config_path.write_text(current)

    def reload(self):
        """Reload Nginx (if running in container, this will be a no-op or use docker exec)."""
        import subprocess
        try:
            subprocess.run(["nginx", "-s", "reload"], check=False)
        except FileNotFoundError:
            # Nginx not in PATH, skip reload (useful for testing)
            pass


import hashlib
