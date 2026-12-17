from pathlib import Path
import streamlit as st


def save_upload(upload, destination):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    target = destination / upload.name
    target.write_bytes(upload.getbuffer())
    return target


def render_document_upload():
    uploads = st.file_uploader(
        "Add banking documents",
        type=["pdf", "docx", "csv", "txt"],
        accept_multiple_files=True,
    )
    return uploads