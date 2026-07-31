import uuid
import hashlib
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.project import Project
from app.models.document import Document
from app.schemas.document import DocumentResponse
from app.core.dependencies import get_current_user
from app.core.filestore import file_store
from app.core.vector_store import vector_store

router = APIRouter(prefix="/projects/{project_id}/documents", tags=["Documents"])

def parse_document_content(filename: str, content: bytes) -> str:
    ext = filename.split(".")[-1].lower()
    if ext in ["txt", "md"]:
        return content.decode("utf-8", errors="ignore")
    elif ext == "pdf":
        try:
            import pypdf
            import io
            reader = pypdf.PdfReader(io.BytesIO(content))
            text = []
            for page in reader.pages:
                text.append(page.extract_text() or "")
            return "\n".join(text)
        except Exception as e:
            return content.decode("utf-8", errors="ignore")
    elif ext == "docx":
        try:
            import docx
            import io
            doc = docx.Document(io.BytesIO(content))
            return "\n".join([p.text for p in doc.paragraphs if p.text])
        except Exception as e:
            return content.decode("utf-8", errors="ignore")
    else:
        return content.decode("utf-8", errors="ignore")

def chunk_text(text: str, chunk_size: int = 1000) -> List[str]:
    paragraphs = text.split("\n\n")
    chunks = []
    current_chunk = ""
    for p in paragraphs:
        if len(current_chunk) + len(p) < chunk_size:
            current_chunk += p + "\n\n"
        else:
            if current_chunk.strip():
                chunks.append(current_chunk.strip())
            current_chunk = p + "\n\n"
    if current_chunk.strip():
        chunks.append(current_chunk.strip())
    return chunks or [text]

@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    project_id: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    content = await file.read()
    content_hash = hashlib.sha256(content).hexdigest()

    # Check for existing document hash in same project
    existing = db.query(Document).filter(
        Document.project_id == project_id,
        Document.content_hash == content_hash
    ).first()
    if existing:
        return existing

    # Save to file store
    saved_path = file_store.save_uploaded_file(project_id, file.filename, content)
    
    # Parse & chunk for vector indexing
    extracted_text = parse_document_content(file.filename, content)
    chunks = chunk_text(extracted_text)

    doc_id = str(uuid.uuid4())
    doc = Document(
        id=doc_id,
        project_id=project_id,
        filename=file.filename,
        file_type=file.filename.split(".")[-1].lower(),
        content_hash=content_hash,
        file_path=str(saved_path),
        chunk_count=len(chunks)
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    # Index in ChromaDB
    metadatas = [{"filename": file.filename, "chunk_index": i} for i in range(len(chunks))]
    vector_store.add_document_chunks(
        project_id=project_id,
        doc_id=doc_id,
        chunks=chunks,
        metadatas=metadatas
    )

    return doc

@router.get("", response_model=List[DocumentResponse])
def list_documents(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return db.query(Document).filter(Document.project_id == project_id).all()
