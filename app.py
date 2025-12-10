import os
from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from cryptography.fernet import Fernet
import qrcode
from pyzbar.pyzbar import decode
from PIL import Image

KEY_FILE = "fernet.key"
QR_FILE = "encrypted_qr.png"

# templates for GUI
templates = Jinja2Templates(directory="templates")

# main FastAPI app
app = FastAPI(title="QR Encoder / Decoder API", version="1.0.0")


# ---------- helpers ----------

def load_or_create_key() -> Fernet:
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "rb") as f:
            key = f.read()
        print("[INFO] Encryption key loaded.")
    else:
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as f:
            f.write(key)
        print("[INFO] New encryption key generated.")
    return Fernet(key)


fernet = load_or_create_key()


def create_qr_from_text(text: str, out_path: str = QR_FILE) -> str:
    token = fernet.encrypt(text.encode())
    token_str = token.decode()

    qr = qrcode.QRCode(version=1, box_size=8, border=2)
    qr.add_data(token_str)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    img.save(out_path)

    return out_path


def decode_qr_file(path: str) -> str:
    if not os.path.exists(path):
        raise FileNotFoundError("QR file not found")

    img = Image.open(path).convert("RGB")
    decoded_list = decode(img)

    if not decoded_list:
        raise RuntimeError("No QR code detected in image")

    token_str = decoded_list[0].data.decode()
    decoded_text = fernet.decrypt(token_str.encode()).decode()
    return decoded_text


# ---------- request models ----------

class TextPayload(BaseModel):
    text: str


# ---------- routes ----------

@app.get("/")
def root():
    return {"message": "QR Encoder / Decoder API is running."}


# GUI page
@app.get("/ui")
def ui(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


# API: encode text -> generate QR
@app.post("/encode")
def encode_text(payload: TextPayload):
    if not payload.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")

    path = create_qr_from_text(payload.text)
    return {
        "status": "ok",
        "qr_file": path,
        "note": "You can GET /qr to see the latest QR image."
    }


# API: serve latest QR image
@app.get("/qr")
def get_latest_qr():
    if not os.path.exists(QR_FILE):
        raise HTTPException(status_code=404, detail="No QR generated yet")
    return FileResponse(QR_FILE, media_type="image/png")


# API: upload QR image -> decode text
@app.post("/decode-qr")
async def decode_uploaded_qr(file: UploadFile = File(...)):
    temp_path = "uploaded_qr.png"
    with open(temp_path, "wb") as f:
        f.write(await file.read())

    try:
        text = decode_qr_file(temp_path)
        return {"status": "ok", "decoded_text": text}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

