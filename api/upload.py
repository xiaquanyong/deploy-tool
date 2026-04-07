import zipfile
import uuid
from pathlib import Path
from fastapi import UploadFile, File


class FileUploadManager:
    """Manage file uploads and extraction."""

    def __init__(self, upload_dir: str = "./projects"):
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    async def upload_zip(self, file: UploadFile) -> dict:
        """
        Handle ZIP file upload, extract, and return project info.

        Args:
            file: Uploaded ZIP file

        Returns:
            {
                "project_id": "...",
                "path": "...",
                "status": "success"|"error",
                "message": "..."
            }
        """
        project_id = str(uuid.uuid4())[:8]
        project_dir = self.upload_dir / project_id

        try:
            # Create project directory
            project_dir.mkdir(parents=True, exist_ok=True)

            # Save and extract ZIP
            zip_path = project_dir / file.filename
            content = await file.read()
            zip_path.write_bytes(content)

            # Extract ZIP
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(project_dir)

            # Remove ZIP file after extraction
            zip_path.unlink()

            # Check if there's a single top-level directory and move contents up
            items = list(project_dir.iterdir())
            if len(items) == 1 and items[0].is_dir():
                # Move contents from subdirectory to project_dir
                subdir = items[0]
                for item in subdir.iterdir():
                    if item.is_dir():
                        import shutil
                        target = project_dir / item.name
                        if target.exists():
                            shutil.rmtree(target)
                        shutil.move(str(item), str(target))
                    else:
                        item.rename(project_dir / item.name)
                subdir.rmdir()

            return {
                "project_id": project_id,
                "path": str(project_dir),
                "status": "success",
                "message": "File uploaded and extracted successfully"
            }

        except zipfile.BadZipFile:
            return {
                "project_id": project_id,
                "status": "error",
                "message": "Invalid ZIP file"
            }
        except Exception as e:
            return {
                "project_id": project_id,
                "status": "error",
                "message": f"Error: {str(e)}"
            }
