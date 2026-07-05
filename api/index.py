"""
Vercel serverless entry point for FastAPI.

Locally, run from the repo root:
  uvicorn backend.main:app --reload --port 8080

On Vercel, the backend/ folder is the project root and this file
bootstraps the `backend.*` import path used across the codebase.
"""
import os
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def _register_backend_package() -> None:
    """Map the flat Vercel layout to the `backend.*` package namespace."""
    if "backend" in sys.modules:
        return

    backend_pkg = types.ModuleType("backend")
    backend_pkg.__path__ = [ROOT]
    sys.modules["backend"] = backend_pkg

    for name in ("auth", "github", "user", "utils"):
        subpath = os.path.join(ROOT, name)
        if not os.path.isdir(subpath):
            continue
        subpkg = types.ModuleType(f"backend.{name}")
        subpkg.__path__ = [subpath]
        sys.modules[f"backend.{name}"] = subpkg

    cloudinary_path = os.path.join(ROOT, "utils", "cloudinary")
    if os.path.isdir(cloudinary_path):
        cloudinary_pkg = types.ModuleType("backend.utils.cloudinary")
        cloudinary_pkg.__path__ = [cloudinary_path]
        sys.modules["backend.utils.cloudinary"] = cloudinary_pkg


_register_backend_package()

from backend.main import app  # noqa: E402
