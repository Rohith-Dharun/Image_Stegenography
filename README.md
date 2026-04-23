# 🔐 Project Gurukul Image Steganography

**Hide secret messages inside images** using multiple steganography algorithms, encryption, and compression.  
A powerful desktop application built with Python and Tkinter.

![Python](https://img.shields.io/badge/Python-3.7%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)

## ✨ Features

- **Two steganography algorithms**  
  - **LSB (Least Significant Bit)** – classic, high capacity  
  - **Parity‑based** – more robust against some image modifications  
- **Strong encryption** – XOR cipher with SHA‑256 key derivation (AES‑256 equivalent strength)  
- **Data compression** – embed longer messages by compressing them before encoding  
- **Image preview & info** – view format, resolution, file size  
- **Algorithm comparison** – interactive graph comparing LSB vs Parity:  
  - Final file size  
  - Number of modified pixels  
  - Encoding time  
- **Progress dialogs & threading** – UI stays responsive  
- **Recent files list** – quick access to previously used images  
- **Settings management** – theme color, default encryption key, logging level  
- **Logging system** – all actions logged to `steganography.log` (view/clear from inside the app)

## 🖼️ Supported Formats

| Operation | Formats |
|-----------|---------|
| **Input**  | PNG, JPG, JPEG, BMP, GIF, TIFF |
| **Output** | PNG, BMP *(PNG recommended for lossless encoding)* |

## 🚀 Installation

1. **Clone the repository**  
   ```bash
   git clone https://github.com/yourusername/steganography-tool.git
   cd steganography-tool
Install dependencies

bash
pip install pillow matplotlib
matplotlib is optional – only needed for the algorithm comparison graph.

Run the application

bash
python steganography.py
🧑‍💻 How to Use
Encode a secret message
Click Encode Message.

Browse and select an image.

Type your secret message.

Choose an output filename (.png is added automatically).

(Optional) Enable Encryption and/or Compression.

Click ENCODE NOW.

Decode a hidden message
Click Decode Message.

Select an encoded image.

Enter the encryption key (if one was used during encoding).

Click DECODE MESSAGE – the hidden text will appear.

Compare algorithms (LSB vs Parity)
In the Encode window, after selecting an image and typing a message, click Compare Impact.
A 3‑panel graph will show you:

File size after encoding (original, LSB, Parity)

Number of modified pixels (and percentage)

Encoding time (seconds or milliseconds)

🛠️ Technical Details
LSB algorithm – replaces the least significant bit of RGB channels with message bits.

Parity algorithm – adjusts pixel values to match the parity of groups of channels.

Encryption – XOR cipher with a key derived from your password using SHA‑256.

Compression – zlib + base64.

Header format – STGv2|data_len|encrypted+compressed_data~ (ensures integrity and auto‑detection).

📁 Log File
The application writes a log file steganography.log in the working directory.
You can view or clear it from Settings → Advanced inside the app.
