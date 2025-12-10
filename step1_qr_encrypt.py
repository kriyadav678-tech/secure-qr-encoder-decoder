#!/usr/bin/env python3
"""
STEP 1 – CORE LOGIC (No Docker, No GUI)

Encrypt → QR → Read QR → Decrypt
"""

import os
from cryptography.fernet import Fernet
import qrcode
from pyzbar.pyzbar import decode
from PIL import Image

KEY_FILE = "fernet.key"


def load_or_create_key():
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "rb") as f:
            key = f.read()
        print("[INFO] Encryption key loaded.")
    else:
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as f:
            f.write(key)
        print("[INFO] New encryption key generated.")
    return key


def create_qr_from_text(fernet, text):
    encrypted_text = fernet.encrypt(text.encode())
    encrypted_str = encrypted_text.decode()

    qr = qrcode.QRCode(version=1, box_size=8, border=2)
    qr.add_data(encrypted_str)
    qr.make(fit=True)

    img = qr.make_image(fill="black", back_color="white")
    img.save("encrypted_qr.png")

    print("[SUCCESS] QR code generated: encrypted_qr.png")
    return encrypted_str


def read_qr_and_decrypt(fernet):
    img = Image.open("encrypted_qr.png")
    decoded_data = decode(img)

    if not decoded_data:
        raise RuntimeError("No QR code detected")

    encrypted_str = decoded_data[0].data.decode()
    decrypted_text = fernet.decrypt(encrypted_str.encode()).decode()
    return decrypted_text


def main():
    print("\n==== QR Encoder / Decoder – Step 1 ====\n")

    key = load_or_create_key()
    fernet = Fernet(key)

    text = input("Enter text to encode: ").strip()
    if not text:
        print("No input provided. Exiting.")
        return

    encrypted_value = create_qr_from_text(fernet, text)
    print("Encrypted value stored inside QR:")
    print(encrypted_value)

    print("\nReading QR code and decrypting...")
    original_text = read_qr_and_decrypt(fernet)

    print("\n==== RESULT ====")
    print("Original text :", text)
    print("Decoded text  :", original_text)


if __name__ == "__main__":
    main()
