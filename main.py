from fastapi.responses import FileResponse
import json
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path
from io import BytesIO
from uuid import uuid4
from fastapi.responses import FileResponse
import jwt
from jwt.exceptions import InvalidTokenError

from fastapi import (
    FastAPI,
    HTTPException,
    Depends,
    UploadFile,
    File
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import (
    OAuth2PasswordBearer,
    OAuth2PasswordRequestForm
)
from pydantic import BaseModel, Field
from pwdlib import PasswordHash
from pypdf import PdfReader


# ---------------------------------
# 1. APPLICATION CONFIGURATION
# ---------------------------------

app = FastAPI(
    title="Student Management API",
    description="Student API with JWT Authentication, "
                "Role-Based Authorization and Document Management",
    version="3.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://editor.swagger.io"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------
# 2. JWT CONFIGURATION
# ---------------------------------

SECRET_KEY = secrets.token_urlsafe(32)
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

password_hash = PasswordHash.recommended()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


# ---------------------------------
# 3. USER DATABASE (DEMO)
# ---------------------------------

users = {
    "student": {
        "username": "student",
        "hashed_password": password_hash.hash("student@123"),
        "role": "user"
    },
    "admin": {
        "username": "admin",
        "hashed_password": password_hash.hash("admin@123"),
        "role": "admin"
    }
}


# ---------------------------------
# 4. STUDENT MODELS
# ---------------------------------

class StudentInput(BaseModel):
    name: str = Field(min_length=1)
    course: str = Field(min_length=1)


class Student(StudentInput):
    id: int


# ---------------------------------
# 5. STUDENT DATA
# ---------------------------------

students = [
    {"id": 101, "name": "Anika", "course": "B.Tech CSE"},
    {"id": 102, "name": "Rahul", "course": "B.Tech IT"}
]


# ---------------------------------
# 6. PASSWORD VERIFICATION
# ---------------------------------

def verify_password(plain_password, hashed_password):
    return password_hash.verify(
        plain_password,
        hashed_password
    )


def authenticate_user(username, password):
    user = users.get(username)

    if not user:
        return None

    if not verify_password(password, user["hashed_password"]):
        return None

    return user


# ---------------------------------
# 7. CREATE JWT ACCESS TOKEN
# ---------------------------------

def create_access_token(data: dict):
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({"exp": expire})

    return jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


# ---------------------------------
# 8. LOGIN ENDPOINT
# ---------------------------------

@app.post("/token", tags=["Authentication"])
def login(form_data: OAuth2PasswordRequestForm = Depends()):

    user = authenticate_user(
        form_data.username,
        form_data.password
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    access_token = create_access_token(
        data={
            "sub": user["username"],
            "role": user["role"]
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# ---------------------------------
# 9. AUTHENTICATE JWT TOKEN
# ---------------------------------

def get_current_user(token: str = Depends(oauth2_scheme)):

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        username = payload.get("sub")
        role = payload.get("role")

        if username is None or role is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid token",
                headers={"WWW-Authenticate": "Bearer"}
            )

        user = users.get(username)

        if user is None or user["role"] != role:
            raise HTTPException(
                status_code=401,
                detail="Invalid token",
                headers={"WWW-Authenticate": "Bearer"}
            )

        return user

    except InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )


# ---------------------------------
# 10. ADMIN AUTHORIZATION
# ---------------------------------

def admin_only(user: dict = Depends(get_current_user)):

    if user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin privileges required"
        )

    return user


# ---------------------------------
# 11. GET ALL STUDENTS
# ---------------------------------

@app.get("/students", response_model=list[Student], tags=["Students"])
def get_students(user: dict = Depends(get_current_user)):
    return students


# ---------------------------------
# 12. GET STUDENT BY ID
# ---------------------------------

@app.get("/students/{student_id}", response_model=Student, tags=["Students"])
def get_student(
    student_id: int,
    user: dict = Depends(get_current_user)
):

    for student in students:
        if student["id"] == student_id:
            return student

    raise HTTPException(
        status_code=404,
        detail=f"Student with ID {student_id} not found"
    )


# ---------------------------------
# 13. CREATE STUDENT (ADMIN ONLY)
# ---------------------------------

@app.post(
    "/students",
    response_model=Student,
    status_code=201,
    tags=["Students"]
)
def create_student(
    student: StudentInput,
    user: dict = Depends(admin_only)
):

    new_id = max(
        (s["id"] for s in students),
        default=100
    ) + 1

    new_student = {
        "id": new_id,
        "name": student.name,
        "course": student.course
    }

    students.append(new_student)

    return new_student


# ---------------------------------
# 14. ROOT ENDPOINT
# ---------------------------------

@app.get("/")
def home():
    return {"message": "Welcome to Student Management API"}


# ---------------------------------
# 15. DOCUMENT STORAGE CONFIGURATION
# ---------------------------------

DOCUMENT_DIR = Path(__file__).parent / "documents"

UPLOAD_DIR = DOCUMENT_DIR / "uploads"
EXTRACTED_DIR = DOCUMENT_DIR / "extracted"
METADATA_DIR = DOCUMENT_DIR / "metadata"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)
METADATA_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------
# 16. ADMIN: UPLOAD DOCUMENT
# ---------------------------------

@app.post("/documents/upload", tags=["Documents"])
async def upload_document(
    file: UploadFile = File(...),
    user: dict = Depends(admin_only)
):

    allowed_extensions = {".pdf", ".txt"}

    filename = Path(file.filename or "").name
    extension = Path(filename).suffix.lower()

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are supported."
        )

    content = await file.read(10 * 1024 * 1024 + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 10 MB."
        )

    try:
        if extension == ".pdf":

            reader = PdfReader(BytesIO(content))

            if reader.is_encrypted:
                raise HTTPException(
                    status_code=400,
                    detail="Password-protected PDFs are not supported."
                )

            extracted_text = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

        else:
            extracted_text = content.decode("utf-8")

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to read the uploaded document."
        )

    if not extracted_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable text found in the document."
        )

    document_id = str(uuid4())

    original_path = UPLOAD_DIR / f"{document_id}{extension}"
    text_path = EXTRACTED_DIR / f"{document_id}.txt"

    document_metadata = {
        "document_id": document_id,
        "filename": filename,
        "file_type": extension,
        "characters_extracted": len(extracted_text),
        "uploaded_by": user["username"],
        "uploaded_at": datetime.now(timezone.utc).isoformat()
    }

    metadata_path = METADATA_DIR / f"{document_id}.json"

    # Save document and extracted text
    original_path.write_bytes(content)
    text_path.write_text(extracted_text, encoding="utf-8")

    # Save document metadata
    metadata_path.write_text(
        json.dumps(document_metadata, indent=4),
        encoding="utf-8"
    )

    return {
        "message": "Document uploaded successfully",
        **document_metadata
    }


# ---------------------------------
# 17. GET ALL AVAILABLE DOCUMENTS
# ---------------------------------

@app.get("/documents", tags=["Documents"])
def get_documents(user: dict = Depends(get_current_user)):

    documents = []

    for metadata_file in METADATA_DIR.glob("*.json"):

        try:
            with open(metadata_file, "r", encoding="utf-8") as f:
                document = json.load(f)
                documents.append(document)

        except (OSError, json.JSONDecodeError):
            continue

    return {
        "total_documents": len(documents),
        "documents": documents
    }

# 18. SEARCH DOCUMENTS BY NAME

@app.get("/documents/search", tags=["Documents"])
def search_documents(
    name: str,
    user: dict = Depends(get_current_user)
):
    matching_documents = []

    for metadata_file in METADATA_DIR.glob("*.json"):
        try:
            with open(metadata_file, "r", encoding="utf-8") as f:
                document = json.load(f)

            if name.lower() in document["filename"].lower():
                matching_documents.append(document)

        except (OSError, json.JSONDecodeError, KeyError):
            continue

    return {
        "search_query": name,
        "total_results": len(matching_documents),
        "documents": matching_documents
    }



# 19. VIEW DOCUMENT

@app.get("/documents/{document_id}/view", tags=["Documents"])
def view_document(
    document_id: str,
    user: dict = Depends(get_current_user)
):
    metadata_path = METADATA_DIR / f"{document_id}.json"

    if not metadata_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    try:
        with open(metadata_path, "r", encoding="utf-8") as f:
            document = json.load(f)
    except (OSError, json.JSONDecodeError):
        raise HTTPException(
            status_code=500,
            detail="Unable to read document metadata"
        )

    extension = document["file_type"]
    file_path = UPLOAD_DIR / f"{document_id}{extension}"

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Document file not found"
        )

    media_type = (
        "application/pdf" if extension == ".pdf"
        else "text/plain"
    )

    return FileResponse(
        path=file_path,
        media_type=media_type,
        filename=document["filename"],
        content_disposition_type="inline"
    )

# 20. DOWNLOAD DOCUMENT

@app.get("/documents/{document_id}/download", tags=["Documents"])
def download_document(
    document_id: str,
    user: dict = Depends(get_current_user)
):
    metadata_path = METADATA_DIR / f"{document_id}.json"

    if not metadata_path.exists():
        raise HTTPException(status_code=404, detail="Document not found")

    with open(metadata_path, "r", encoding="utf-8") as f:
        document = json.load(f)

    extension = document["file_type"]
    file_path = UPLOAD_DIR / f"{document_id}{extension}"

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Document file not found")

    return FileResponse(
        path=file_path,
        media_type="application/octet-stream",
        filename=document["filename"],
        content_disposition_type="attachment"
    )
