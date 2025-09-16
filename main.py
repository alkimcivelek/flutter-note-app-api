from fastapi import FastAPI, Depends, HTTPException, Header, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import firebase_admin
from firebase_admin import auth, credentials, firestore
import os

if not firebase_admin._apps:
    cred_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if not cred_path or not os.path.exists(cred_path):
        raise RuntimeError(
            "GOOGLE_APPLICATION_CREDENTIALS environment variable must point to your Firebase service account JSON"
        )
    cred = credentials.Certificate(cred_path)
    firebase_admin.initialize_app(cred)

db = firestore.client()


app = FastAPI(title="Notes API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class NoteCreate(BaseModel):
    title: str = Field(..., max_length=200)
    content: str

class NoteUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    content: Optional[str]

class NoteOut(BaseModel):
    id: str
    title: str
    content: str
    createdAt: datetime
    updatedAt: datetime

async def get_current_uid(authorization: str = Header(...)) -> str:
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing Authorization header")
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Authorization header format")
    id_token = parts[1]
    try:
        decoded = auth.verify_id_token(id_token)
        return decoded.get("uid")
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"Token verify failed: {e}")

def doc_to_note(doc) -> NoteOut:
    data = doc.to_dict()
    return NoteOut(
        id=doc.id,
        title=data.get("title", ""),
        content=data.get("content", ""),
        createdAt=data.get("createdAt"),
        updatedAt=data.get("updatedAt"),
    )

# Endpoints
@app.get("/notes", response_model=List[NoteOut])
async def list_notes(uid: str = Depends(get_current_uid)):
    coll = db.collection("notes")
    q = coll.where("owner_uid", "==", uid)
    docs = q.stream()
    notes = [doc_to_note(doc) for doc in docs]
    return notes

@app.post("/notes", response_model=NoteOut, status_code=201)
async def create_note(payload: NoteCreate, uid: str = Depends(get_current_uid)):
    now = datetime.utcnow()
    data = {
    "title": payload.title,
    "content": payload.content,
    "owner_uid": uid,
    "createdAt": now,
    "updatedAt": now,
    }
    doc_ref = db.collection("notes").document()
    doc_ref.set(data)
    doc = doc_ref.get()
    return doc_to_note(doc)

@app.put("/notes/{note_id}", response_model=NoteOut)
async def update_note(note_id: str, payload: NoteUpdate, uid: str = Depends(get_current_uid)):
    doc_ref = db.collection("notes").document(note_id)
    doc = doc_ref.get()
    if not doc.exists:
        raise HTTPException(status_code=404, detail="Note not found")
    data = doc.to_dict()
    if data.get("owner_uid") != uid:
        raise HTTPException(status_code=403, detail="You are not allowed to modify this note")
    updates = {}
    if payload.title is not None:
        updates["title"] = payload.title
    if payload.content is not None:
        updates["content"] = payload.content
    updates["updatedAt"] = datetime.utcnow()
    doc_ref.update(updates)
    doc = doc_ref.get()
    return doc_to_note(doc)

@app.delete("/notes/{note_id}", status_code=204)
async def delete_note(note_id: str, uid: str = Depends(get_current_uid)):
    doc_ref = db.collection("notes").document(note_id)
    doc = doc_ref.get()
    if not doc.exists:
        raise HTTPException(status_code=404, detail="Note not found")
    data = doc.to_dict()
    if data.get("owner_uid") != uid:
        raise HTTPException(status_code=403, detail="You are not allowed to delete this note")
    doc_ref.delete()
    return None

# Health check
@app.get("/health")
async def health():
    return {"status": "ok"}