"""Vercel WSGI entrypoint for KlinikCare."""
from app import create_app

app = create_app()
