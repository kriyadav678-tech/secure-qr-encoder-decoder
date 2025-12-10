# Secure QR Code Encoder & Decoder

This project implements a secure QR Code Encoder and Decoder system using
Python, FastAPI, Docker, and AWS Cloud Computing.

The application encrypts user input text before generating a QR code and
allows secure decoding of the QR code to retrieve the original text.

---

## Features
- Encrypts text using Fernet (AES-based) encryption
- Generates QR codes with encrypted data
- Decodes QR codes and decrypts original text
- Web-based interface for easy usage
- Containerized using Docker
- Deployed on AWS EC2
- Performance monitored using AWS CloudWatch

---

## Technologies Used
- Python 3.x
- FastAPI
- Cryptography (Fernet)
- QR Code (qrcode, pyzbar)
- Docker
- AWS EC2
- AWS CloudWatch
- HTML, CSS, JavaScript

---

## How to Run Locally
1. Install Python 3.x
2. Install required dependencies:

pip install -r requirements.txt

3. Run the backend server:


uvicorn app:app --reload

4. Open browser and visit:


http://127.0.0.1:8000/ui


---

## Cloud Deployment
The application is deployed on an AWS EC2 instance using Docker containers.
Security groups are configured to allow access on port 8000.

---

## Project Authors
- Krishna Yadav

---

## Reference
This repository is created for academic project submission and demonstration.
