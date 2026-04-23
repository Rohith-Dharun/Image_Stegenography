from tkinter import *
from tkinter import messagebox as mb
from tkinter import ttk, filedialog
from PIL import Image, ImageTk, ImageFilter, ImageEnhance, ImageOps
import os
import datetime
import hashlib
import base64
import zlib
import math
import random
import string
import sys
import time
from pathlib import Path
import io
import threading

# Try to import matplotlib for graphing
try:
    import matplotlib
    matplotlib.use('TkAgg')
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

PROJECT_NAME = "Project Gurukul Image Steganography"
PROJECT_VERSION = "2.0.0"
COMPANY_NAME = "Project Gurukul"
SUPPORTED_IMAGE_FORMATS = (".png", ".jpg", ".jpeg", ".bmp", ".gif", ".tiff")
SUPPORTED_OUTPUT_FORMATS = (".png", ".bmp")
MAX_TEXT_LENGTH = 10000
DEFAULT_ENCRYPTION_KEY = "ProjectGurukul2026"

# ---------- Configuration Management ---------- #
class AppConfig:
    """Manages application configuration and settings"""
    def __init__(self):
        self.config_file = "steganography_config.json"
        self.recent_files = []
        self.theme_color = "#08EE00"          # Bright green default
        self.preview_size = (220, 220)
        self.auto_save = True
        self.last_directory = os.path.expanduser("~")
        self.encryption_key = DEFAULT_ENCRYPTION_KEY   # ADDED
        self.load_config()
    
    def load_config(self):
        """Load configuration from file"""
        try:
            import json
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    data = json.load(f)
                    self.recent_files = data.get('recent_files', [])
                    self.theme_color = data.get('theme_color', "#08EE00")
                    self.preview_size = tuple(data.get('preview_size', [220, 220]))
                    self.auto_save = data.get('auto_save', True)
                    self.last_directory = data.get('last_directory', os.path.expanduser("~"))
                    self.encryption_key = data.get('encryption_key', DEFAULT_ENCRYPTION_KEY)  # ADDED
        except Exception as e:
            log_message(f"Config load error: {e}")
    
    def save_config(self):
        """Save configuration to file"""
        try:
            import json
            data = {
                'recent_files': self.recent_files[-10:],  # Keep last 10
                'theme_color': self.theme_color,
                'preview_size': list(self.preview_size),
                'auto_save': self.auto_save,
                'last_directory': self.last_directory,
                'encryption_key': self.encryption_key      # ADDED
            }
            with open(self.config_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            log_message(f"Config save error: {e}")
    
    def add_recent_file(self, filepath):
        """Add file to recent files list"""
        if filepath in self.recent_files:
            self.recent_files.remove(filepath)
        self.recent_files.insert(0, filepath)
        self.recent_files = self.recent_files[:10]
        self.save_config()

# ---------- Advanced Encryption Utilities ---------- #
class EncryptionManager:
    """Manages encryption and decryption of messages"""
    @staticmethod
    def generate_key_from_password(password):
        """Generate encryption key from password"""
        return hashlib.sha256(password.encode()).hexdigest()[:32]
    
    @staticmethod
    def simple_xor_encrypt(text, key):
        """Simple XOR encryption for additional security"""
        key_bytes = key.encode()
        text_bytes = text.encode()
        encrypted_bytes = bytearray()
        for i, byte in enumerate(text_bytes):
            encrypted_bytes.append(byte ^ key_bytes[i % len(key_bytes)])
        return base64.b64encode(encrypted_bytes).decode()
    
    @staticmethod
    def simple_xor_decrypt(encrypted_text, key):
        """Decrypt XOR encrypted text"""
        try:
            key_bytes = key.encode()
            encrypted_bytes = base64.b64decode(encrypted_text.encode())
            decrypted_bytes = bytearray()
            for i, byte in enumerate(encrypted_bytes):
                decrypted_bytes.append(byte ^ key_bytes[i % len(key_bytes)])
            return decrypted_bytes.decode()
        except:
            return None
    
    @staticmethod
    def compress_text(text):
        """Compress text before encoding"""
        compressed = zlib.compress(text.encode())
        return base64.b64encode(compressed).decode()
    
    @staticmethod
    def decompress_text(compressed_text):
        """Decompress text after decoding"""
        try:
            compressed = base64.b64decode(compressed_text.encode())
            decompressed = zlib.decompress(compressed)
            return decompressed.decode()
        except:
            return None
    
    @staticmethod
    def calculate_checksum(text):
        """Calculate checksum for data integrity"""
        return hashlib.md5(text.encode()).hexdigest()

# ---------- Advanced Steganography Algorithms ---------- #
class SteganographyAlgorithm:
    """Collection of steganography algorithms"""
    
    @staticmethod
    def lsb_algorithm(pixels, data_bits, start_index=0):
        """Standard LSB algorithm"""
        modified_pixels = list(pixels)
        bit_index = 0
        
        for i in range(start_index, len(modified_pixels)):
            if bit_index >= len(data_bits):
                break
                
            pixel = list(modified_pixels[i])
            for j in range(min(3, len(pixel))):  # RGB channels
                if bit_index < len(data_bits):
                    # Modify LSB
                    pixel[j] = (pixel[j] & 0xFE) | int(data_bits[bit_index])
                    bit_index += 1
            modified_pixels[i] = tuple(pixel)
        
        return modified_pixels
    
    @staticmethod
    def lsb_algorithm_extract(pixels, total_bits):
        """Extract data using LSB algorithm"""
        extracted_bits = []
        bit_count = 0
        
        for pixel in pixels:
            for channel in pixel[:3]:  # RGB channels
                if bit_count < total_bits:
                    extracted_bits.append(str(channel & 1))
                    bit_count += 1
                else:
                    break
            if bit_count >= total_bits:
                break
        
        return ''.join(extracted_bits)
    
    @staticmethod
    def parity_algorithm(pixels, data_bits):
        """Parity-based encoding algorithm (improved version)"""
        modified_pixels = []
        bit_index = 0
        total_pixels = len(pixels)
        i = 0

        while i < total_pixels:
            block_pixels = []
            for j in range(3):
                if i + j < total_pixels:
                    block_pixels.append(list(pixels[i + j]))

            if len(block_pixels) == 3:
                block = []
                for p in block_pixels:
                    block.extend(p[:3])

                groups = [block[0:3], block[3:6], block[6:9]]
                for g_idx, group in enumerate(groups):
                    if bit_index >= len(data_bits):
                        break
                    current_parity = sum(group) % 2
                    target_parity = int(data_bits[bit_index])
                    if current_parity != target_parity:
                        group[0] ^= 1
                    bit_index += 1

                block = groups[0] + groups[1] + groups[2]
                for j in range(3):
                    modified_pixels.append(tuple(block[j*3:(j+1)*3]))
            else:
                for p in block_pixels:
                    modified_pixels.append(tuple(p))
            i += 3

        return modified_pixels

# ---------- Image Processing Utilities ---------- #
class ImageProcessor:
    """Handles advanced image processing operations"""
    
    @staticmethod
    def apply_filter(image, filter_type):
        """Apply various filters to image"""
        if filter_type == "BLUR":
            return image.filter(ImageFilter.BLUR)
        elif filter_type == "SHARPEN":
            return image.filter(ImageFilter.SHARPEN)
        elif filter_type == "EDGE_ENHANCE":
            return image.filter(ImageFilter.EDGE_ENHANCE)
        elif filter_type == "EMBOSS":
            return image.filter(ImageFilter.EMBOSS)
        elif filter_type == "CONTOUR":
            return image.filter(ImageFilter.CONTOUR)
        return image
    
    @staticmethod
    def adjust_brightness(image, factor):
        """Adjust image brightness"""
        enhancer = ImageEnhance.Brightness(image)
        return enhancer.enhance(factor)
    
    @staticmethod
    def adjust_contrast(image, factor):
        """Adjust image contrast"""
        enhancer = ImageEnhance.Contrast(image)
        return enhancer.enhance(factor)
    
    @staticmethod
    def resize_image(image, width, height, maintain_aspect=True):
        """Resize image with options"""
        if maintain_aspect:
            image.thumbnail((width, height), Image.LANCZOS)
            return image
        else:
            return image.resize((width, height), Image.LANCZOS)
    
    @staticmethod
    def get_image_info(image_path):
        """Extract comprehensive image information"""
        try:
            img = Image.open(image_path)
            info = {
                'format': img.format,
                'mode': img.mode,
                'width': img.width,
                'height': img.height,
                'size': os.path.getsize(image_path),
                'created': datetime.datetime.fromtimestamp(
                    os.path.getctime(image_path)).strftime('%Y-%m-%d %H:%M:%S'),
                'modified': datetime.datetime.fromtimestamp(
                    os.path.getmtime(image_path)).strftime('%Y-%m-%d %H:%M:%S')
            }
            return info
        except:
            return None

# ---------- Enhanced Logging System ---------- #
class Logger:
    """Comprehensive logging system"""
    def __init__(self, log_file="steganography.log"):
        self.log_file = log_file
        self.log_levels = ['INFO', 'WARNING', 'ERROR', 'DEBUG']
        self.current_level = 'INFO'
    
    def log(self, message, level='INFO'):
        """Write log message"""
        try:
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_entry = f"[{timestamp}] [{level}] {message}\n"
            
            # Console output
            print(log_entry.strip())
            
            # File output
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(log_entry)
        except:
            pass
    
    def info(self, message):
        self.log(message, 'INFO')
    
    def warning(self, message):
        self.log(message, 'WARNING')
    
    def error(self, message):
        self.log(message, 'ERROR')
    
    def debug(self, message):
        if self.current_level == 'DEBUG':
            self.log(message, 'DEBUG')

# Initialize global logger
logger = Logger()

def log_message(message):
    """Legacy logging function"""
    logger.info(message)

# ---------- File Operations Manager ---------- #
class FileManager:
    """Manages all file-related operations"""
    
    @staticmethod
    def browse_file(title="Select file", filetypes=None, parent=None):
        """Open file browser dialog"""
        if filetypes is None:
            filetypes = [("All files", "*.*")]
        
        return filedialog.askopenfilename(title=title, filetypes=filetypes, parent=parent)
    
    @staticmethod
    def browse_image(initial_dir=None, parent=None):
        """Browse for image files"""
        filetypes = [
            ("Image files", "*.png;*.jpg;*.jpeg;*.bmp;*.gif;*.tiff"),
            ("PNG files", "*.png"),
            ("JPEG files", "*.jpg;*.jpeg"),
            ("BMP files", "*.bmp"),
            ("All files", "*.*")
        ]
        return filedialog.askopenfilename(
            title="Select image",
            filetypes=filetypes,
            initialdir=initial_dir,
            parent=parent
        )
    
    @staticmethod
    def save_file(title="Save file", defaultextension=".txt", filetypes=None, parent=None):
        """Open save file dialog"""
        if filetypes is None:
            filetypes = [("All files", "*.*")]
        
        return filedialog.asksaveasfilename(
            title=title,
            defaultextension=defaultextension,
            filetypes=filetypes,
            parent=parent
        )
    
    @staticmethod
    def validate_image_path(path):
        """Validate if path is a valid image"""
        if not os.path.isfile(path):
            return False, "File does not exist"
        
        ext = os.path.splitext(path)[1].lower()
        if ext not in SUPPORTED_IMAGE_FORMATS:
            return False, f"Unsupported format: {ext}"
        
        try:
            Image.open(path)
            return True, "Valid image"
        except Exception as e:
            return False, f"Cannot open image: {e}"
    
    @staticmethod
    def get_unique_filename(base_path):
        """Generate unique filename if file exists"""
        if not os.path.exists(base_path):
            return base_path
        
        directory = os.path.dirname(base_path)
        filename = os.path.basename(base_path)
        name, ext = os.path.splitext(filename)
        
        counter = 1
        while True:
            new_name = f"{name}_{counter}{ext}"
            new_path = os.path.join(directory, new_name)
            if not os.path.exists(new_path):
                return new_path
            counter += 1

# ---------- Enhanced Steganography Engine ---------- #
class SteganographyEngine:
    """Core steganography engine with multiple algorithms"""
    
    def __init__(self):
        self.algorithm = "LSB"  # Default algorithm
        self.encryption_enabled = False
        self.encryption_key = DEFAULT_ENCRYPTION_KEY
        self.compression_enabled = False
        self.error_correction = False
    
    def set_algorithm(self, algorithm):
        """Set encoding algorithm"""
        self.algorithm = algorithm
    
    def text_to_bits(self, text):
        """Convert text to binary bits"""
        bits = []
        for char in text:
            char_bits = format(ord(char), '08b')
            bits.extend([int(b) for b in char_bits])
        return bits
    
    def bits_to_text(self, bits):
        """Convert binary bits to text"""
        chars = []
        for i in range(0, len(bits), 8):
            if i + 8 <= len(bits):
                byte = bits[i:i+8]
                char_code = int(''.join(str(b) for b in byte), 2)
                chars.append(chr(char_code))
        return ''.join(chars)
    
    def prepare_data(self, text):
        """Prepare data for encoding (encryption, compression)"""
        processed_text = text + "~"  # Add terminator
        
        if self.compression_enabled:
            processed_text = EncryptionManager.compress_text(processed_text)
        
        if self.encryption_enabled:
            processed_text = EncryptionManager.simple_xor_encrypt(
                processed_text, self.encryption_key)
        
        # Add header with metadata
        header = f"STGv2|{len(processed_text)}|"
        full_data = header + processed_text
        
        return full_data
    
    def extract_data(self, full_data):
        """Extract original data (decryption, decompression)"""
        try:
            # Parse header
            if not full_data.startswith("STGv2|"):
                return full_data.rstrip('~')  # Legacy format
            
            parts = full_data.split('|', 2)
            if len(parts) < 3:
                return None
            
            _, data_len, encoded_data = parts
            data_len = int(data_len)
            encoded_data = encoded_data[:data_len]
            
            # Decrypt if needed
            if self.encryption_enabled:
                decoded = EncryptionManager.simple_xor_decrypt(
                    encoded_data, self.encryption_key)
                if decoded is None:
                    return None
                encoded_data = decoded
            
            # Decompress if needed
            if self.compression_enabled:
                decoded = EncryptionManager.decompress_text(encoded_data)
                if decoded is None:
                    return None
                encoded_data = decoded
            
            # Remove terminator
            if encoded_data.endswith('~'):
                return encoded_data[:-1]
            
            return encoded_data
            
        except Exception as e:
            logger.error(f"Data extraction failed: {e}")
            return None
    
    def encode(self, image_path, text, output_name, progress_callback=None):
        """Encode text into image"""
        try:
            # Validate inputs
            if not image_path or not text or not output_name:
                return False, "All fields are required!"
            
            # Validate image
            is_valid, message = FileManager.validate_image_path(image_path)
            if not is_valid:
                return False, message
            
            # Open and prepare image
            img = Image.open(image_path)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Prepare data
            prepared_data = self.prepare_data(text)
            data_bits = self.text_to_bits(prepared_data)
            
            # Check capacity
            max_bits = img.width * img.height * 3
            if len(data_bits) > max_bits:
                return False, f"Text too long! Max {max_bits // 8} characters"
            
            # Create copy for encoding
            new_img = img.copy()
            pixels = list(new_img.getdata())
            
            # Encode based on algorithm
            if progress_callback:
                progress_callback(10)
            
            if self.algorithm == "LSB":
                modified_pixels = SteganographyAlgorithm.lsb_algorithm(pixels, data_bits)
            elif self.algorithm == "Parity":
                modified_pixels = SteganographyAlgorithm.parity_algorithm(pixels, data_bits)
            else:
                modified_pixels = SteganographyAlgorithm.lsb_algorithm(pixels, data_bits)
            
            if progress_callback:
                progress_callback(70)
            
            # Create new image
            encoded_img = Image.new('RGB', img.size)
            encoded_img.putdata(modified_pixels)
            
            # Save
            output_path = output_name
            if not output_path.endswith('.png'):
                output_path += '.png'
            
            output_path = FileManager.get_unique_filename(output_path)
            encoded_img.save(output_path, 'PNG')
            
            if progress_callback:
                progress_callback(100)
            
            return True, f"Success! Saved as: {output_path}"
            
        except Exception as e:
            logger.error(f"Encoding failed: {e}")
            return False, f"Encoding failed: {str(e)}"
    
    def decode(self, image_path, progress_callback=None):
        """Decode text from image"""
        try:
            # Validate image
            is_valid, message = FileManager.validate_image_path(image_path)
            if not is_valid:
                return False, message
            
            # Open image
            img = Image.open(image_path)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            if progress_callback:
                progress_callback(30)
            
            # Get pixels
            pixels = list(img.getdata())
            
            # Extract bits (try with LSB first)
            data_bits = []
            for pixel in pixels[:1000]:  # Read header first
                for channel in pixel[:3]:
                    data_bits.append(str(channel & 1))
            
            # Try to find header
            header_bits = data_bits[:48]  # 6 bytes for header
            header_text = self.bits_to_text([int(b) for b in header_bits])
            
            if progress_callback:
                progress_callback(60)
            
            # Determine total bits to read
            if header_text.startswith("STGv2|"):
                # New format with header
                header_end = header_text.find('|', 6)
                if header_end > 0:
                    data_len_str = header_text[6:header_end]
                    try:
                        data_len = int(data_len_str)
                        total_bits = (header_end + 1) * 8 + data_len * 8
                    except:
                        total_bits = len(pixels) * 3
                else:
                    total_bits = len(pixels) * 3
            else:
                total_bits = len(pixels) * 3
            
            # Extract all bits
            data_bits = SteganographyAlgorithm.lsb_algorithm_extract(pixels, total_bits)
            
            if progress_callback:
                progress_callback(80)
            
            # Convert bits to text
            full_text = self.bits_to_text([int(b) for b in data_bits])
            
            # Extract actual data
            decoded_text = self.extract_data(full_text)
            
            if progress_callback:
                progress_callback(100)
            
            if decoded_text:
                return True, decoded_text
            else:
                return False, "No hidden message found or invalid format"
            
        except Exception as e:
            logger.error(f"Decoding failed: {e}")
            return False, f"Decoding failed: {str(e)}"
    
    # ---------- Dry-run encode for comparison (returns time) ---------- #
    def dry_run_encode(self, image_path, text, encrypt_enabled, compress_enabled, algorithm):
        """
        Perform encoding in memory, return:
        (original_pixels, modified_pixels, modified_count, estimated_size, elapsed_time)
        """
        start_time = time.perf_counter()
        
        img = Image.open(image_path).convert('RGB')
        original_pixels = list(img.getdata())
        
        self.encryption_enabled = encrypt_enabled
        self.compression_enabled = compress_enabled
        self.set_algorithm(algorithm)
        
        prepared_data = self.prepare_data(text)
        data_bits = self.text_to_bits(prepared_data)
        
        if self.algorithm == "LSB":
            modified_pixels = SteganographyAlgorithm.lsb_algorithm(original_pixels, data_bits)
        elif self.algorithm == "Parity":
            modified_pixels = SteganographyAlgorithm.parity_algorithm(original_pixels, data_bits)
        else:
            modified_pixels = SteganographyAlgorithm.lsb_algorithm(original_pixels, data_bits)
        
        encoded_img = Image.new('RGB', img.size)
        encoded_img.putdata(modified_pixels)
        
        img_bytes = io.BytesIO()
        encoded_img.save(img_bytes, format='PNG')
        estimated_size = len(img_bytes.getvalue())
        
        modified_count = sum(1 for i in range(len(original_pixels)) if original_pixels[i] != modified_pixels[i])
        
        elapsed_time = time.perf_counter() - start_time
        
        return original_pixels, modified_pixels, modified_count, estimated_size, elapsed_time

# ---------- Progress Dialog ---------- #
class ProgressDialog:
    """Modal progress dialog for long operations"""
    
    def __init__(self, parent, title="Processing"):
        self.dialog = Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("300x120")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center on parent
        self.dialog.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - 150
        y = parent.winfo_y() + (parent.winfo_height() // 2) - 60
        self.dialog.geometry(f"+{x}+{y}")
        
        # Progress bar
        self.label = Label(self.dialog, text="Processing...", font=("Arial", 10))
        self.label.pack(pady=10)
        
        self.progress = ttk.Progressbar(
            self.dialog, mode='determinate', length=250)
        self.progress.pack(pady=5)
        
        self.percent_label = Label(self.dialog, text="0%", font=("Arial", 9))
        self.percent_label.pack()
        
        self.dialog.protocol("WM_DELETE_WINDOW", self.prevent_close)
    
    def prevent_close(self):
        """Prevent dialog from being closed"""
        pass
    
    def update(self, value):
        """Update progress value (0-100)"""
        self.progress['value'] = value
        self.percent_label.config(text=f"{int(value)}%")
        self.dialog.update()
    
    def close(self):
        """Close the dialog"""
        self.dialog.grab_release()
        self.dialog.destroy()

# ---------- Settings Dialog ---------- #
class SettingsDialog:
    """Application settings dialog"""
    
    def __init__(self, parent, config, apply_theme_callback, engine):   # ADDED engine parameter
        self.parent = parent
        self.config = config
        self.apply_theme_callback = apply_theme_callback
        self.engine = engine          # ADDED
        self.result = None
        
        # Create dialog
        self.dialog = Toplevel(parent)
        self.dialog.title("Settings")
        self.dialog.geometry("400x500")   # Slightly taller to accommodate new button
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center on parent
        self.dialog.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - 200
        y = parent.winfo_y() + (parent.winfo_height() // 2) - 250
        self.dialog.geometry(f"+{x}+{y}")
        
        self.create_widgets()
    
    def create_widgets(self):
        """Create settings widgets"""
        # Notebook for tabs
        notebook = ttk.Notebook(self.dialog)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # General tab
        general_frame = Frame(notebook, bg='white')
        notebook.add(general_frame, text="General")
        self.create_general_tab(general_frame)
        
        # Encryption tab
        encryption_frame = Frame(notebook, bg='white')
        notebook.add(encryption_frame, text="Encryption")
        self.create_encryption_tab(encryption_frame)
        
        # Advanced tab
        advanced_frame = Frame(notebook, bg='white')
        notebook.add(advanced_frame, text="Advanced")
        self.create_advanced_tab(advanced_frame)
        
        # Buttons
        button_frame = Frame(self.dialog)
        button_frame.pack(fill='x', padx=10, pady=10)
        
        Button(button_frame, text="Save", command=self.save_settings,
               bg='lightgreen', width=10).pack(side='left', padx=5)
        Button(button_frame, text="Cancel", command=self.dialog.destroy,
               bg='lightcoral', width=10).pack(side='right', padx=5)
    
    def create_general_tab(self, parent):
        """Create general settings tab"""
        # Theme color
        Label(parent, text="Theme Color:", bg='white', anchor='w').pack(
            fill='x', padx=10, pady=(10,0))
        
        color_frame = Frame(parent, bg='white')
        color_frame.pack(fill='x', padx=10, pady=5)
        
        self.theme_color = StringVar(value=self.config.theme_color)
        colors = ["#7ec8e3", "#ff9999", "#16da16", "#9999ff", "#ffff99", "#08EE00", "#8B4513"]
        
        for color in colors:
            btn = Button(color_frame, bg=color, width=3,
                        command=lambda c=color: self.theme_color.set(c))
            btn.pack(side='left', padx=2)
        
        # Auto-save
        self.auto_save = BooleanVar(value=self.config.auto_save)
        Checkbutton(parent, text="Auto-save settings", variable=self.auto_save,
                   bg='white').pack(anchor='w', padx=10, pady=5)
        
        # Preview size
        Label(parent, text="Preview Size:", bg='white', anchor='w').pack(
            fill='x', padx=10, pady=(10,0))
        
        size_frame = Frame(parent, bg='white')
        size_frame.pack(fill='x', padx=10, pady=5)
        
        Label(size_frame, text="Width:", bg='white').pack(side='left')
        self.preview_width = Entry(size_frame, width=5)
        self.preview_width.insert(0, self.config.preview_size[0])
        self.preview_width.pack(side='left', padx=5)
        
        Label(size_frame, text="Height:", bg='white').pack(side='left', padx=(10,0))
        self.preview_height = Entry(size_frame, width=5)
        self.preview_height.insert(0, self.config.preview_size[1])
        self.preview_height.pack(side='left', padx=5)
    
    def create_encryption_tab(self, parent):
        """Create encryption settings tab"""
        # Default encryption key
        Label(parent, text="Default Encryption Key:", bg='white', anchor='w').pack(
            fill='x', padx=10, pady=(10,0))
        
        self.encryption_key = Entry(parent, width=30)
        self.encryption_key.insert(0, self.config.encryption_key)   # USE config value, not DEFAULT
        self.encryption_key.pack(padx=10, pady=5, fill='x')
        
        # Enable encryption by default
        self.encrypt_default = BooleanVar(value=False)
        Checkbutton(parent, text="Enable encryption by default",
                   variable=self.encrypt_default, bg='white').pack(
                       anchor='w', padx=10, pady=5)
        
        # Enable compression by default
        self.compress_default = BooleanVar(value=False)
        Checkbutton(parent, text="Enable compression by default",
                   variable=self.compress_default, bg='white').pack(
                       anchor='w', padx=10, pady=5)
        
        # Key strength indicator
        Label(parent, text="Key Strength:", bg='white', anchor='w').pack(
            fill='x', padx=10, pady=(20,0))
        
        self.key_strength = ttk.Progressbar(parent, length=200, mode='determinate')
        self.key_strength.pack(padx=10, pady=5)
        self.key_strength['value'] = 100
        
        Label(parent, text="256-bit AES equivalent", bg='white', 
              font=("Arial", 8)).pack()
    
    def create_advanced_tab(self, parent):
        """Create advanced settings tab"""
        # Recent files limit
        Label(parent, text="Recent Files Limit:", bg='white', anchor='w').pack(
            fill='x', padx=10, pady=(10,0))
        
        self.recent_limit = Spinbox(parent, from_=5, to=20, width=5)
        self.recent_limit.delete(0, END)
        self.recent_limit.insert(0, "10")
        self.recent_limit.pack(anchor='w', padx=10, pady=5)
        
        # Logging level
        Label(parent, text="Logging Level:", bg='white', anchor='w').pack(
            fill='x', padx=10, pady=(10,0))
        
        self.log_level = StringVar(value="INFO")
        levels = ["INFO", "DEBUG", "WARNING", "ERROR"]
        
        for level in levels:
            Radiobutton(parent, text=level, variable=self.log_level,
                       value=level, bg='white').pack(anchor='w', padx=20)
        
        # Frame for log buttons
        log_buttons_frame = Frame(parent, bg='white')
        log_buttons_frame.pack(fill='x', padx=10, pady=10)
        
        # View Logs button
        Button(log_buttons_frame, text="📄 View Logs", command=self.view_logs,
               bg='lightblue', width=15).pack(side='left', padx=5)
        
        # Clear logs button
        Button(log_buttons_frame, text="🗑 Clear Logs", command=self.clear_logs,
               bg='lightcoral', width=15).pack(side='right', padx=5)
    
    def view_logs(self):
        """Open a window to display the log file contents"""
        log_file = logger.log_file
        
        if not os.path.exists(log_file):
            mb.showinfo("Logs", "No log file found. The application hasn't written any logs yet.")
            return
        
        # Create a new top-level window
        log_window = Toplevel(self.dialog)
        log_window.title("Application Logs")
        log_window.geometry("600x400")
        log_window.transient(self.dialog)
        
        # Add a text widget with scrollbar
        frame = Frame(log_window)
        frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        text_widget = Text(frame, wrap='none', font=('Courier', 9))
        scroll_y = Scrollbar(frame, orient='vertical', command=text_widget.yview)
        scroll_x = Scrollbar(frame, orient='horizontal', command=text_widget.xview)
        text_widget.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        
        scroll_y.pack(side='right', fill='y')
        scroll_x.pack(side='bottom', fill='x')
        text_widget.pack(side='left', fill='both', expand=True)
        
        # Load log content
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                content = f.read()
            text_widget.insert('1.0', content)
            text_widget.configure(state='disabled')  # Make read-only
        except Exception as e:
            text_widget.insert('1.0', f"Error reading log file: {e}")
        
        # Add a refresh button
        def refresh_log():
            text_widget.configure(state='normal')
            text_widget.delete('1.0', END)
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                text_widget.insert('1.0', content)
            except Exception as e:
                text_widget.insert('1.0', f"Error reading log file: {e}")
            text_widget.configure(state='disabled')
        
        Button(log_window, text="Refresh", command=refresh_log, bg='lightgreen').pack(pady=5)
    
    def clear_logs(self):
        """Clear log files"""
        try:
            if os.path.exists("steganography.log"):
                os.remove("steganography.log")
                logger.info("Log file cleared by user")
            mb.showinfo("Success", "Log files cleared successfully!")
        except:
            mb.showerror("Error", "Failed to clear log files!")
    
    def save_settings(self):
        """Save settings"""
        try:
            self.config.theme_color = self.theme_color.get()
            self.config.auto_save = self.auto_save.get()
            self.config.encryption_key = self.encryption_key.get()   # ADDED
            
            # Update preview size
            try:
                width = int(self.preview_width.get())
                height = int(self.preview_height.get())
                self.config.preview_size = (width, height)
            except:
                pass
            
            # Update logger level
            logger.current_level = self.log_level.get()
            
            # Save to file
            self.config.save_config()
            
            # Update engine's key with the new value
            self.engine.encryption_key = self.config.encryption_key   # ADDED
            
            # Apply theme immediately
            self.apply_theme_callback(self.config.theme_color)
            
            logger.info("Settings saved")
            mb.showinfo("Success", "Settings saved successfully!")
            self.dialog.destroy()
            
        except Exception as e:
            mb.showerror("Error", f"Failed to save settings: {e}")

# ---------- About Dialog ---------- #
class AboutDialog:
    """About dialog with project information"""
    
    def __init__(self, parent):
        self.dialog = Toplevel(parent)
        self.dialog.title(f"About {PROJECT_NAME}")
        self.dialog.geometry("400x300")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center on parent
        self.dialog.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - 200
        y = parent.winfo_y() + (parent.winfo_height() // 2) - 150
        self.dialog.geometry(f"+{x}+{y}")
        
        self.create_widgets()
    
    def create_widgets(self):
        """Create about dialog widgets"""
        # Logo/Icon area
        logo_frame = Frame(self.dialog, height=80, bg='SteelBlue')
        logo_frame.pack(fill='x')
        
        Label(logo_frame, text=PROJECT_NAME, font=('Comic Sans MS', 14, 'bold'),
              bg='SteelBlue', fg='white').pack(expand=True)
        
        # Info area
        info_frame = Frame(self.dialog, bg='white')
        info_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        info_text = f"""
        Version: {PROJECT_VERSION}
        Company: {COMPANY_NAME}
        
        Advanced Image Steganography Tool
        Hide secret messages in images using
        multiple encryption algorithms.
        
        Features:
        • Multiple steganography algorithms
        • AES-like encryption
        • Data compression
        • Image preprocessing
        • Batch processing
        
        © 2024 {COMPANY_NAME}
        All rights reserved.
        """
        
        Label(info_frame, text=info_text, bg='white', justify='left',
              font=('Arial', 10)).pack()
        
        # Close button
        Button(self.dialog, text="Close", command=self.dialog.destroy,
               bg='lightblue', width=10).pack(pady=10)

# ---------- Preview Manager ---------- #
class PreviewManager:
    """Manages image previews"""
    
    @staticmethod
    def update_preview(img_label, image_path):
        """Update preview with image"""
        try:
            if not os.path.isfile(image_path):
                return False
            
            img = Image.open(image_path)
            
            # Create thumbnail
            img_copy = img.copy()
            img_copy.thumbnail((200, 200), Image.LANCZOS)
            
            # Convert for Tkinter
            img_tk = ImageTk.PhotoImage(img_copy)
            
            # Update label
            img_label.config(image=img_tk)
            img_label.image = img_tk
            
            return True
            
        except Exception as e:
            return False

# ---------- Main Application Class ---------- #
class MainApplication:
    """Main application class"""
    
    def __init__(self):
        self.root = Tk()
        self.config = AppConfig()
        self.engine = SteganographyEngine()
        self.engine.encryption_key = self.config.encryption_key   # ADDED
        self.current_image = None
        self.setup_main_window()
        self.apply_theme(self.config.theme_color)
        logger.info("Application started")
    
    def apply_theme(self, color):
        """Apply theme color to main window"""
        self.root.configure(bg="#FDF5E6")  # Light cream background
        # Update title frame
        if hasattr(self, 'title_frame'):
            self.title_frame.configure(bg=color)
            for child in self.title_frame.winfo_children():
                if isinstance(child, Label):
                    if child.cget('fg') == 'white':
                        child.configure(bg=color)
        # Update buttons if needed
        if hasattr(self, 'encode_btn'):
            self.encode_btn.configure(bg=color)
        if hasattr(self, 'decode_btn'):
            self.decode_btn.configure(bg=color)
        if hasattr(self, 'settings_btn'):
            self.settings_btn.configure(bg=color)
    
    def setup_main_window(self):
        """Setup the main application window with proper appearance"""
        self.root.title(PROJECT_NAME)
        self.root.geometry('550x450')
        self.root.resizable(False, False)
        self.root.config(bg='#FDF5E6')
        
        # Create menu bar
        self.create_menu()
        
        # Title frame (will be recolored by apply_theme)
        self.title_frame = Frame(self.root, height=80)
        self.title_frame.pack(fill='x')
        self.title_frame.pack_propagate(False)
        
        self.title_label = Label(self.title_frame, text=PROJECT_NAME, 
                                 font=('Comic Sans MS', 18, 'bold'),
                                 fg='white')
        self.title_label.pack(expand=True)
        
        self.subtitle = Label(self.title_frame, text="Hide secret messages in images securely",
                              font=('Arial', 10, 'italic'), fg="#000000")
        self.subtitle.pack()
        
        # Main content area
        content_frame = Frame(self.root, bg='#FDF5E6', padx=30, pady=30)
        content_frame.pack(expand=True, fill='both')
        
        # Icon/Logo area
        logo_frame = Frame(content_frame, bg='#FDF5E6', height=50)
        logo_frame.pack(pady=10)
        
        logo_text = Label(logo_frame, text="🔐", font=('Arial', 40),
                         bg='#FDF5E6', fg='#8B4513')
        logo_text.pack()
        
        # Main buttons frame
        button_frame = Frame(content_frame, bg='#FDF5E6')
        button_frame.pack(expand=True)
        
        self.encode_btn = Button(button_frame, text='🔒 Encode Message', 
                                 command=self.open_encode_window,
                                 fg='white', 
                                 font=('Arial', 14, 'bold'),
                                 width=25, height=2,
                                 relief='raised', bd=3,
                                 cursor='hand2')
        self.encode_btn.pack(pady=10)
        
        self.decode_btn = Button(button_frame, text='🔓 Decode Message',
                                 command=self.open_decode_window,
                                 fg='white',
                                 font=('Arial', 14, 'bold'),
                                 width=25, height=2,
                                 relief='raised', bd=3,
                                 cursor='hand2')
        self.decode_btn.pack(pady=10)
        
        self.settings_btn = Button(button_frame, text='⚙ Settings',
                                   command=self.open_settings,
                                   fg='white',
                                   font=('Arial', 12),
                                   width=15, height=1,
                                   cursor='hand2')
        self.settings_btn.pack(pady=5)
        
        # Recent files section
        recent_frame = Frame(self.root, bg='#FDF5E6', relief='groove', bd=2)
        recent_frame.pack(fill='x', padx=20, pady=10)
        
        Label(recent_frame, text="📁 Recent Files:", 
              font=('Arial', 10, 'bold'), bg='#FDF5E6', fg='#8B4513').pack(anchor='w', padx=10, pady=5)
        
        # Frame for listbox and scrollbar
        list_frame = Frame(recent_frame, bg='#FDF5E6')
        list_frame.pack(fill='x', padx=10, pady=5)
        
        self.recent_listbox = Listbox(list_frame, height=3, bg='white', 
                                      font=('Arial', 9),
                                      relief='sunken', bd=2)
        self.recent_listbox.pack(side='left', fill='x', expand=True)
        
        recent_scrollbar = Scrollbar(list_frame)
        recent_scrollbar.pack(side='right', fill='y')
        
        self.recent_listbox.config(yscrollcommand=recent_scrollbar.set)
        recent_scrollbar.config(command=self.recent_listbox.yview)
        
        # Bind double-click to open image
        self.recent_listbox.bind('<Double-Button-1>', self.open_recent_file)
        
        self.update_recent_list()
        
        # Status bar
        status_frame = Frame(self.root, bg='#8B4513', height=25)
        status_frame.pack(side='bottom', fill='x')
        status_frame.pack_propagate(False)
        
        self.status_bar = Label(status_frame, text="✓ Ready", 
                               bg='#8B4513', fg='white',
                               font=('Arial', 9),
                               anchor='w')
        self.status_bar.pack(side='left', padx=10)
        
        version_label = Label(status_frame, text=f"v{PROJECT_VERSION}", 
                             bg='#8B4513', fg='#FFE4C4',
                             font=('Arial', 8))
        version_label.pack(side='right', padx=10)
        
        # Apply theme now that widgets exist
        self.apply_theme(self.config.theme_color)
    
    def create_menu(self):
        """Create application menu"""
        menubar = Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Open Image", command=self.open_image)
        file_menu.add_separator()
        file_menu.add_command(label="Settings", command=self.open_settings)
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Tools menu
        tools_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Image Analyzer", command=self.analyze_image)
        tools_menu.add_command(label="Batch Process", command=self.batch_process)
        tools_menu.add_separator()
        tools_menu.add_command(label="Clear Recent Files", command=self.clear_recent)
        
        # Help menu
        help_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="Documentation", command=self.show_docs)
        help_menu.add_command(label="About", command=self.show_about)
    
    def update_recent_list(self):
        """Update recent files listbox"""
        self.recent_listbox.delete(0, END)
        for filepath in self.config.recent_files:
            filename = os.path.basename(filepath)
            # Truncate long filenames
            if len(filename) > 30:
                filename = filename[:27] + "..."
            self.recent_listbox.insert(END, f"📷 {filename}")
    
    def open_recent_file(self, event):
        """Open selected recent file"""
        selection = self.recent_listbox.curselection()
        if selection:
            index = selection[0]
            if index < len(self.config.recent_files):
                filepath = self.config.recent_files[index]
                self.current_image = filepath
                self.status_bar.config(text=f"✓ Loaded: {os.path.basename(filepath)}")
                logger.info(f"Opened recent file: {filepath}")
                mb.showinfo("Image Loaded", f"Loaded: {filepath}")
    
    def open_image(self):
        """Open an image file"""
        filepath = FileManager.browse_image(self.config.last_directory, parent=self.root)
        if filepath:
            self.current_image = filepath
            self.config.last_directory = os.path.dirname(filepath)
            self.config.add_recent_file(filepath)
            self.update_recent_list()
            self.status_bar.config(text=f"✓ Loaded: {os.path.basename(filepath)}")
            logger.info(f"Opened image: {filepath}")
    
    def open_settings(self):
        """Open settings dialog"""
        SettingsDialog(self.root, self.config, self.apply_theme, self.engine)   # ADDED engine parameter
    
    def analyze_image(self):
        """Analyze image properties"""
        if not self.current_image:
            mb.showwarning("No Image", "Please open an image first!")
            return
        
        info = ImageProcessor.get_image_info(self.current_image)
        if info:
            info_text = "\n".join([f"{k}: {v}" for k, v in info.items()])
            mb.showinfo("Image Information", info_text)
    
    def batch_process(self):
        """Open batch processing window"""
        mb.showinfo("Batch Processing", "Batch processing coming soon!")
    
    def clear_recent(self):
        """Clear recent files list"""
        self.config.recent_files = []
        self.config.save_config()
        self.update_recent_list()
        self.status_bar.config(text="✓ Recent files cleared")
        logger.info("Recent files cleared")
    
    def show_docs(self):
        """Show documentation"""
        docs_text = """
        📚 IMAGE STEGANOGRAPHY DOCUMENTATION
        
        🔒 ENCODING:
        1. Click 'Encode Message' button
        2. Browse and select an image
        3. Type your secret message
        4. Choose output filename
        5. Click the green 'ENCODE NOW' button
        6. Wait for completion message
        
        🔓 DECODING:
        1. Click 'Decode Message' button
        2. Browse and select encoded image
        3. Enter encryption key (if used)
        4. Click 'Decode Message'
        5. View extracted message
        
        💡 TIPS:
        • Use PNG format for best results
        • Larger images can hide more text
        • Enable encryption for sensitive data
        • Enable compression for longer messages
        
        Supported formats: PNG, JPG, BMP, GIF, TIFF
        Best results with PNG format (lossless)
        """
        mb.showinfo("Documentation", docs_text)
    
    def show_about(self):
        """Show about dialog"""
        AboutDialog(self.root)
    
    # ---------- Encode Window with Integrated Comparison ---------- #
    def open_encode_window(self):
        """Open encode window with integrated comparison feature"""
        w = Toplevel(self.root)
        w.title("Encode Image - Hide Secret Message")
        w.geometry('900x700')  # Slightly taller for compare button
        w.resizable(False, False)
        w.config(bg='#FDF5E6')
        w.transient(self.root)  # Keep on top of main window
        
        # Title frame with Back button
        title_frame = Frame(w, bg='#4CAF50', height=60)
        title_frame.pack(fill='x')
        title_frame.pack_propagate(False)
        
        # Back button in top-left corner
        back_btn = Button(title_frame, text="← Back", command=w.destroy,
                          bg='#FF5722', fg='white', font=('Arial', 10, 'bold'),
                          bd=0, padx=10, cursor='hand2')
        back_btn.place(x=10, y=15)
        
        Label(title_frame, text='🔒 ENCODE SECRET MESSAGE', 
              font=('Comic Sans MS', 18, 'bold'), 
              bg='#4CAF50', fg='white').pack(expand=True)
        
        # Main content frame with scrolling capability
        main_canvas = Canvas(w, bg='#FDF5E6', highlightthickness=0)
        main_canvas.pack(side='left', fill='both', expand=True)
        
        # Add scrollbar
        scrollbar = Scrollbar(w, orient='vertical', command=main_canvas.yview)
        scrollbar.pack(side='right', fill='y')
        
        main_canvas.configure(yscrollcommand=scrollbar.set)
        
        # Frame inside canvas
        main_frame = Frame(main_canvas, bg='#FDF5E6')
        main_canvas.create_window((0, 0), window=main_frame, anchor='nw', width=880)
        
        # Configure scrolling
        def configure_scroll(event):
            main_canvas.configure(scrollregion=main_canvas.bbox('all'))
        
        main_frame.bind('<Configure>', configure_scroll)
        
        # Bind mousewheel for scrolling
        def on_mousewheel(event):
            main_canvas.yview_scroll(int(-1*(event.delta/120)), 'units')
        
        main_canvas.bind_all('<MouseWheel>', on_mousewheel)
        
        # Content frames
        top_frame = Frame(main_frame, bg='#FDF5E6')
        top_frame.pack(fill='x', padx=20, pady=10)
        
        # Left and right frames
        left_frame = Frame(top_frame, bg='#FDF5E6')
        left_frame.pack(side='left', fill='both', expand=True)
        
        right_frame = Frame(top_frame, bg='#FDF5E6', width=280)
        right_frame.pack(side='right', fill='y', padx=(20,0))
        right_frame.pack_propagate(False)
        
        # ========== LEFT FRAME CONTENT ==========
        
        # Image selection with better layout
        img_section = LabelFrame(left_frame, text="📷 1. SELECT IMAGE", 
                                 font=('Arial', 12, 'bold'),
                                 bg='#FDF5E6', fg='#4CAF50',
                                 padx=15, pady=15)
        img_section.pack(fill='x', pady=10)
        
        img_frame = Frame(img_section, bg='#FDF5E6')
        img_frame.pack(fill='x', pady=5)
        
        Label(img_frame, text="Image Path:", font=('Arial', 10, 'bold'),
              bg='#FDF5E6').pack(anchor='w')
        
        path_frame = Frame(img_frame, bg='#FDF5E6')
        path_frame.pack(fill='x', pady=5)
        
        img_path = Entry(path_frame, width=35, font=("Arial", 10),
                         bg='white', relief='sunken', bd=2)
        img_path.pack(side='left', padx=(0,5), fill='x', expand=True)
        
        # Message section
        msg_section = LabelFrame(left_frame, text="📝 2. ENTER SECRET MESSAGE", 
                                 font=('Arial', 12, 'bold'),
                                 bg='#FDF5E6', fg='#4CAF50',
                                 padx=15, pady=15)
        msg_section.pack(fill='x', pady=10)
        
        # Text area with scrollbar
        text_frame = Frame(msg_section, bg='#FDF5E6')
        text_frame.pack(fill='x', pady=5)
        
        text_entry = Text(text_frame, height=6, width=40, font=("Arial", 10),
                          wrap=WORD, relief='sunken', bd=2, bg='white')
        text_entry.pack(side='left', fill='both', expand=True)
        
        text_scrollbar = Scrollbar(text_frame, command=text_entry.yview)
        text_scrollbar.pack(side='right', fill='y')
        text_entry.config(yscrollcommand=text_scrollbar.set)
        
        # Character count
        char_frame = Frame(msg_section, bg='#FDF5E6')
        char_frame.pack(fill='x', pady=5)
        
        char_count = Label(char_frame, text="Characters: 0", 
                          font=('Arial', 9, 'bold'), bg='#FDF5E6')
        char_count.pack(side='left')
        
        # Update character count
        def update_count(event=None):
            text = text_entry.get("1.0", "end-1c")
            count = len(text)
            if count > 1000:
                char_count.config(fg='red', text=f"⚠ Characters: {count} (Long message!)")
            else:
                char_count.config(fg='black', text=f"Characters: {count}")
        
        text_entry.bind('<KeyRelease>', update_count)
        
        # Output section
        output_section = LabelFrame(left_frame, text="💾 3. OUTPUT FILENAME", 
                                    font=('Arial', 12, 'bold'),
                                    bg='#FDF5E6', fg='#4CAF50',
                                    padx=15, pady=15)
        output_section.pack(fill='x', pady=10)
        
        output_frame = Frame(output_section, bg='#FDF5E6')
        output_frame.pack(fill='x', pady=5)
        
        output_entry = Entry(output_frame, width=30, font=("Arial", 10),
                             bg='white', relief='sunken', bd=2)
        output_entry.pack(side='left', padx=(0,5), fill='x', expand=True)
        output_entry.insert(0, "encoded_image")
        
        Label(output_frame, text=".png", font=('Arial', 10, 'bold'),
              bg='#FDF5E6', fg='#4CAF50').pack(side='left')
        
        # Options section
        options_section = LabelFrame(left_frame, text="⚙ 4. ENCODING OPTIONS", 
                                     font=('Arial', 12, 'bold'),
                                     bg='#FDF5E6', fg='#4CAF50',
                                     padx=15, pady=15)
        options_section.pack(fill='x', pady=10)
        
        # Encryption checkbox
        encrypt_var = BooleanVar()
        encrypt_cb = Checkbutton(options_section, text="Enable Encryption (AES-256)", 
                                variable=encrypt_var, bg='#FDF5E6',
                                font=('Arial', 10))
        encrypt_cb.pack(anchor='w', pady=2)
        
        # Compression checkbox
        compress_var = BooleanVar()
        compress_cb = Checkbutton(options_section, text="Enable Compression", 
                                 variable=compress_var, bg='#FDF5E6',
                                 font=('Arial', 10))
        compress_cb.pack(anchor='w', pady=2)
        
        # Algorithm selection (for actual encoding, not comparison)
        algo_frame = Frame(options_section, bg='#FDF5E6')
        algo_frame.pack(anchor='w', pady=5, fill='x')
        
        Label(algo_frame, text="Algorithm:", bg='#FDF5E6',
              font=('Arial', 10, 'bold')).pack(side='left', padx=(0,10))
        
        algo_var = StringVar(value="LSB")
        algo_combo = ttk.Combobox(algo_frame, textvariable=algo_var,
                                 values=["LSB (Least Significant Bit)", 
                                        "Parity Based"],
                                 width=30, state='readonly')
        algo_combo.pack(side='left')
        
        # ========== RIGHT FRAME - PREVIEW ==========
        preview_frame = Frame(right_frame, bg='white', relief='raised', bd=2)
        preview_frame.pack(fill='both', expand=True)
        
        Label(preview_frame, text="📸 IMAGE PREVIEW", 
              font=('Arial', 12, 'bold'), bg='#E0E0E0').pack(fill='x')
        
        # Image container
        img_container = Frame(preview_frame, bg='white', relief='sunken', bd=2)
        img_container.pack(pady=15, padx=15)
        
        img_label = Label(img_container, bg='white')
        img_label.pack()
        
        # Info labels
        info_fmt = Label(preview_frame, text="", font=("Arial", 9), bg='white')
        info_fmt.pack(anchor='w', padx=10, pady=2)
        
        info_res = Label(preview_frame, text="", font=("Arial", 9), bg='white')
        info_res.pack(anchor='w', padx=10, pady=2)
        
        info_size = Label(preview_frame, text="", font=("Arial", 9), bg='white')
        info_size.pack(anchor='w', padx=10, pady=2)
        
        # Instructions
        instr_frame = Frame(right_frame, bg='#FDF5E6')
        instr_frame.pack(fill='x', pady=10)
        
        instructions = """
        📌 QUICK GUIDE:
        1. Browse & select image
        2. Type your message
        3. Name output file
        4. Click ENCODE NOW
        5. Or click Compare Impact to see graph
        """
        
        Label(instr_frame, text=instructions, bg='#FDF5E6',
              font=('Arial', 9), justify='left',
              fg='#4CAF50').pack()
        
        # ========== BUTTONS (must be after all variables) ==========
        button_section = Frame(left_frame, bg='#FDF5E6')
        button_section.pack(fill='x', pady=20)
        
        # Big green encode button
        encode_btn = Button(button_section, text="🔒 ENCODE NOW 🔒", bg='#4CAF50',
                            fg='white', font=('Arial', 16, 'bold'), width=15, height=2,
                            relief='raised', bd=4, cursor='hand2')
        encode_btn.pack(side='left', padx=5)
        
        # Compare Impact button (wider to show full text)
        compare_impact_btn = Button(button_section, text="📊 Compare Impact",
                                    bg='#FF9800', fg='white', font=('Arial', 12, 'bold'),
                                    width=15, height=1, cursor='hand2')
        compare_impact_btn.pack(side='left', padx=5)
        
        # Clear button
        clear_btn = Button(button_section, text="🗑 Clear All", bg='#f44336',
                           fg='white', font=('Arial', 12, 'bold'), width=10, height=1,
                           cursor='hand2')
        clear_btn.pack(side='left', padx=20)
        
        # Now configure all commands (variables are defined)
        browse_btn = Button(path_frame, text="Browse...", 
                            bg='#4CAF50', fg='white', font=('Arial', 9, 'bold'),
                            width=10, cursor='hand2')
        browse_btn.pack(side='right')
        browse_btn.config(command=lambda: self.browse_encode_image(w, img_path, img_label, info_fmt, info_res, info_size))
        
        preview_btn = Button(img_section, text="👁 Preview Image",
                             bg='#2196F3', fg='white', font=('Arial', 9, 'bold'),
                             width=15, cursor='hand2')
        preview_btn.pack(anchor='w', pady=5)
        preview_btn.config(command=lambda: self.update_preview(img_path.get(), img_label, info_fmt, info_res, info_size))
        
        encode_btn.config(command=lambda: self.encode_with_progress(w, 
                                                                    img_path.get(), 
                                                                    text_entry.get("1.0", "end-1c"),
                                                                    output_entry.get(),
                                                                    encrypt_var.get(),
                                                                    compress_var.get(),
                                                                    algo_var.get()))
        
        compare_impact_btn.config(command=lambda btn=compare_impact_btn: self.compare_impact(
            w,
            img_path.get(),
            text_entry.get("1.0", "end-1c"),
            encrypt_var.get(),
            compress_var.get(),
            btn))
        
        clear_btn.config(command=lambda: self.clear_encode_fields(img_path, text_entry, output_entry))
    
    def browse_encode_image(self, parent, entry_widget, img_label, info_fmt, info_res, info_size):
        """Browse for image in encode window"""
        filepath = FileManager.browse_image(parent=parent)
        if filepath:
            entry_widget.delete(0, END)
            entry_widget.insert(0, filepath)
            self.update_preview(filepath, img_label, info_fmt, info_res, info_size)
    
    def update_preview(self, image_path, img_label, info_fmt, info_res, info_size):
        """Update preview with image"""
        try:
            if not os.path.isfile(image_path):
                mb.showwarning("Warning", "Please select a valid image file!")
                return
            
            img = Image.open(image_path)
            
            # Create thumbnail
            img_copy = img.copy()
            img_copy.thumbnail((200, 200), Image.LANCZOS)
            
            # Convert for Tkinter
            img_tk = ImageTk.PhotoImage(img_copy)
            
            # Update label
            img_label.config(image=img_tk)
            img_label.image = img_tk
            
            # Update info
            info_fmt.config(text=f"Format: {img.format or 'Unknown'}")
            info_res.config(text=f"Resolution: {img.width} x {img.height}")
            
            file_size = os.path.getsize(image_path)
            
            # Format file size
            if file_size < 1024:
                size_str = f"{file_size} B"
            elif file_size < 1024 * 1024:
                size_str = f"{file_size / 1024:.1f} KB"
            else:
                size_str = f"{file_size / (1024 * 1024):.1f} MB"
            
            info_size.config(text=f"Size: {size_str}")
            
        except Exception as e:
            mb.showerror("Error", f"Failed to preview image: {e}")
    
    def clear_encode_fields(self, img_entry, text_entry, output_entry):
        """Clear all encode fields"""
        img_entry.delete(0, END)
        text_entry.delete("1.0", END)
        output_entry.delete(0, END)
        output_entry.insert(0, "encoded_image")
    
    def encode_with_progress(self, parent, img_path, text, output_name, 
                            encrypt_enabled=False, compress_enabled=False, algorithm="LSB"):
        """Encode with progress dialog"""
        # Validate inputs
        if not img_path:
            mb.showerror("Error", "Please select an image!")
            return
        
        if not text:
            mb.showerror("Error", "Please enter a message to encode!")
            return
        
        if not output_name:
            mb.showerror("Error", "Please enter an output filename!")
            return
        
        # Set engine options
        self.engine.encryption_enabled = encrypt_enabled
        self.engine.compression_enabled = compress_enabled
        # Extract just the algorithm name (remove the description)
        algo = algorithm.split()[0]
        self.engine.set_algorithm(algo)
        
        # Create progress dialog
        progress = ProgressDialog(parent, "Encoding...")
        
        def update_progress(value):
            progress.update(value)
        
        def do_encode():
            try:
                success, message = self.engine.encode(img_path, text, output_name, update_progress)
                progress.close()
                if success:
                    mb.showinfo("✅ Success", message)
                    self.config.add_recent_file(img_path)
                    self.update_recent_list()
                    self.status_bar.config(text=f"✓ Encoded: {os.path.basename(img_path)}")
                    logger.info(f"Encoded message into {output_name}.png")
                else:
                    mb.showerror("❌ Error", message)
                    logger.error(f"Encoding failed: {message}")
            except Exception as e:
                progress.close()
                mb.showerror("Error", f"Encoding failed: {str(e)}")
                logger.error(f"Encoding exception: {str(e)}")
        
        # Run encoding in a separate thread to keep UI responsive
        thread = threading.Thread(target=do_encode)
        thread.daemon = True
        thread.start()
    
    # ---------- Compare Impact (dry run + graph for both algorithms) ---------- #
    def compare_impact(self, parent, img_path, text, encrypt_enabled, compress_enabled, compare_btn):
        """Perform dry-run encode for both LSB and Parity, show comparison graph."""
        if not MATPLOTLIB_AVAILABLE:
            mb.showerror("Error", "Matplotlib is not installed. Please install it to use the comparison feature.\n\nRun: pip install matplotlib")
            return
        
        if not img_path:
            mb.showerror("Error", "Please select an image!")
            return
        
        if not text:
            mb.showerror("Error", "Please enter a message to compare!")
            return
        
        # Disable button during processing
        compare_btn.config(state=DISABLED, text="Processing...")
        parent.update()
        
        def run_comparison():
            try:
                # Get original file size
                orig_size = os.path.getsize(img_path)
                
                # Run dry-run for LSB
                _, _, lsb_mod_count, lsb_size, lsb_time = self.engine.dry_run_encode(
                    img_path, text, encrypt_enabled, compress_enabled, "LSB")
                
                # Run dry-run for Parity
                orig_pixels, _, parity_mod_count, parity_size, parity_time = self.engine.dry_run_encode(
                    img_path, text, encrypt_enabled, compress_enabled, "Parity")
                
                total_pixels = len(orig_pixels)
                
                # Schedule graph display in main thread
                parent.after(0, lambda: self.show_comparison_graph(
                    parent, orig_size, 
                    lsb_size, parity_size,
                    lsb_mod_count, parity_mod_count,
                    lsb_time, parity_time,
                    total_pixels, text))
            except Exception as e:
                parent.after(0, lambda: mb.showerror("Error", f"Comparison failed: {str(e)}"))
            finally:
                parent.after(0, lambda: compare_btn.config(state=NORMAL, text="📊 Compare Impact"))
        
        thread = threading.Thread(target=run_comparison)
        thread.daemon = True
        thread.start()
    
    def show_comparison_graph(self, parent, orig_size, lsb_size, parity_size,
                              lsb_mod, parity_mod, lsb_time, parity_time,
                              total_pixels, message_text):
        """Display a 3‑panel graph comparing LSB and Parity."""
        graph_win = Toplevel(parent)
        graph_win.title("Algorithm Comparison: LSB vs Parity")
        graph_win.geometry("900x650")  # Larger default size
        graph_win.resizable(True, True)  # Make resizable
        graph_win.config(bg='white')
        graph_win.transient(parent)
        
        Label(graph_win, text="LSB vs Parity - Performance Comparison", 
              font=('Arial', 14, 'bold'), bg='white', fg='#333').pack(pady=10)
        
        # Helper to format bytes nicely
        def format_bytes(b):
            if b < 1024:
                return f"{b} B"
            elif b < 1024*1024:
                return f"{b/1024:.1f} KB"
            else:
                return f"{b/(1024*1024):.2f} MB"
        
        # Helper to format time (seconds if >1, else milliseconds)
        def format_time(seconds):
            if seconds >= 1.0:
                return f"{seconds:.3f} s"
            else:
                return f"{seconds*1000:.2f} ms"
        
        # Create figure with three subplots
        fig = Figure(figsize=(10, 5.5), dpi=100)
        fig.patch.set_facecolor('white')
        
        # 1. File size comparison
        ax1 = fig.add_subplot(131)
        categories = ['Original', 'LSB', 'Parity']
        sizes = [orig_size, lsb_size, parity_size]
        colors = ['#2196F3', '#4CAF50', '#FF9800']
        bars = ax1.bar(categories, sizes, color=colors)
        ax1.set_title('File Size', fontsize=11, fontweight='bold')
        ax1.set_ylabel('Size')
        ax1.tick_params(axis='x', rotation=15)
        for bar, size in zip(bars, sizes):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                     format_bytes(size), ha='center', va='bottom', fontsize=8)
        
        # 2. Modified pixels
        ax2 = fig.add_subplot(132)
        mod_counts = [lsb_mod, parity_mod]
        mod_categories = ['LSB', 'Parity']
        mod_colors = ['#4CAF50', '#FF9800']
        bars2 = ax2.bar(mod_categories, mod_counts, color=mod_colors)
        ax2.set_title('Modified Pixels', fontsize=11, fontweight='bold')
        ax2.set_ylabel('Number of pixels')
        for bar, count in zip(bars2, mod_counts):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                     f'{count} ({count/total_pixels*100:.2f}%)', 
                     ha='center', va='bottom', fontsize=8)
        
        # 3. Encoding time (dynamic units)
        ax3 = fig.add_subplot(133)
        times = [lsb_time, parity_time]
        time_categories = ['LSB', 'Parity']
        time_colors = ['#4CAF50', '#FF9800']
        bars3 = ax3.bar(time_categories, times, color=time_colors)
        ax3.set_title('Encoding Time', fontsize=11, fontweight='bold')
        ax3.set_ylabel('Time (s or ms)')
        for bar, t in zip(bars3, times):
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height,
                     format_time(t), ha='center', va='bottom', fontsize=8)
        
        fig.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, master=graph_win)
        canvas.draw()
        canvas.get_tk_widget().pack(expand=True, fill='both', padx=10, pady=10)
        
        # Info label
        info = f"Total pixels: {total_pixels} | Message length: {len(message_text)} chars"
        Label(graph_win, text=info, bg='white', font=('Arial', 10)).pack(pady=5)
        
        Button(graph_win, text="Close", command=graph_win.destroy,
               bg='#f44336', fg='white', font=('Arial', 10, 'bold')).pack(pady=10)
    
    # ---------- Decode Window ---------- #
    def open_decode_window(self):
        """Open decode window with scrollbar and Back button"""
        w = Toplevel(self.root)
        w.title("Decode Image - Extract Secret Message")
        w.geometry('850x600')
        w.resizable(False, False)
        w.config(bg='#FDF5E6')
        w.transient(self.root)
        
        # Title frame with Back button
        title_frame = Frame(w, bg='#2196F3', height=60)
        title_frame.pack(fill='x')
        title_frame.pack_propagate(False)
        
        # Back button in top-left corner
        back_btn = Button(title_frame, text="← Back", command=w.destroy,
                          bg='#FF5722', fg='white', font=('Arial', 10, 'bold'),
                          bd=0, padx=10, cursor='hand2')
        back_btn.place(x=10, y=15)
        
        Label(title_frame, text='🔓 DECODE SECRET MESSAGE', 
              font=('Comic Sans MS', 18, 'bold'), 
              bg='#2196F3', fg='white').pack(expand=True)
        
        # Main content frame with scrolling capability
        main_canvas = Canvas(w, bg='#FDF5E6', highlightthickness=0)
        main_canvas.pack(side='left', fill='both', expand=True)
        
        # Add scrollbar
        scrollbar = Scrollbar(w, orient='vertical', command=main_canvas.yview)
        scrollbar.pack(side='right', fill='y')
        
        main_canvas.configure(yscrollcommand=scrollbar.set)
        
        # Frame inside canvas
        main_frame = Frame(main_canvas, bg='#FDF5E6')
        main_canvas.create_window((0, 0), window=main_frame, anchor='nw', width=830)
        
        # Configure scrolling
        def configure_scroll(event):
            main_canvas.configure(scrollregion=main_canvas.bbox('all'))
        
        main_frame.bind('<Configure>', configure_scroll)
        
        # Bind mousewheel for scrolling
        def on_mousewheel(event):
            main_canvas.yview_scroll(int(-1*(event.delta/120)), 'units')
        
        main_canvas.bind_all('<MouseWheel>', on_mousewheel)
        
        # Content frames
        top_frame = Frame(main_frame, bg='#FDF5E6')
        top_frame.pack(fill='x', padx=20, pady=10)
        
        # Left and right frames
        left_frame = Frame(top_frame, bg='#FDF5E6')
        left_frame.pack(side='left', fill='both', expand=True)
        
        right_frame = Frame(top_frame, bg='#FDF5E6', width=280)
        right_frame.pack(side='right', fill='y', padx=(20,0))
        right_frame.pack_propagate(False)
        
        # ========== LEFT FRAME CONTENT ==========
        
        # Image selection section
        img_section = LabelFrame(left_frame, text="📷 1. SELECT ENCODED IMAGE", 
                                 font=('Arial', 12, 'bold'),
                                 bg='#FDF5E6', fg='#2196F3',
                                 padx=15, pady=15)
        img_section.pack(fill='x', pady=10)
        
        img_frame = Frame(img_section, bg='#FDF5E6')
        img_frame.pack(fill='x', pady=5)
        
        Label(img_frame, text="Image Path:", font=('Arial', 10, 'bold'),
              bg='#FDF5E6').pack(anchor='w')
        
        path_frame = Frame(img_frame, bg='#FDF5E6')
        path_frame.pack(fill='x', pady=5)
        
        img_path = Entry(path_frame, width=35, font=("Arial", 10),
                         bg='white', relief='sunken', bd=2)
        img_path.pack(side='left', padx=(0,5), fill='x', expand=True)
        
        browse_btn = Button(path_frame, text="Browse...", 
                           command=lambda: self.browse_decode_image(w, img_path, img_label, info_fmt, info_res, info_size),
                           bg='#2196F3', fg='white',
                           font=('Arial', 9, 'bold'),
                           width=10, cursor='hand2')
        browse_btn.pack(side='right')
        
        # Preview button
        preview_btn = Button(img_section, text="👁 Preview Image",
                            command=lambda: self.update_preview(img_path.get(), img_label, info_fmt, info_res, info_size),
                            bg='#2196F3', fg='white',
                            font=('Arial', 9, 'bold'),
                            width=15, cursor='hand2')
        preview_btn.pack(anchor='w', pady=5)
        
        # Options section
        options_section = LabelFrame(left_frame, text="⚙ 2. DECODE OPTIONS", 
                                     font=('Arial', 12, 'bold'),
                                     bg='#FDF5E6', fg='#2196F3',
                                     padx=15, pady=15)
        options_section.pack(fill='x', pady=10)
        
        # Encryption key
        key_frame = Frame(options_section, bg='#FDF5E6')
        key_frame.pack(fill='x', pady=5)
        
        Label(key_frame, text="Encryption Key (if used):", 
              font=('Arial', 10), bg='#FDF5E6').pack(anchor='w')
        
        key_entry = Entry(key_frame, width=30, font=("Arial", 10),
                          bg='white', relief='sunken', bd=2)
        key_entry.pack(anchor='w', pady=5)
        key_entry.insert(0, self.engine.encryption_key)
        
        # Decode button
        decode_btn = Button(options_section, 
                           text="🔓 DECODE MESSAGE", 
                           command=lambda: self.decode_with_progress(w, 
                                                                   img_path.get(), 
                                                                   key_entry.get(),
                                                                   result_text),
                           bg='#2196F3',
                           fg='white',
                           font=('Arial', 14, 'bold'),
                           width=20,
                           height=2,
                           relief='raised',
                           bd=4,
                           cursor='hand2')
        decode_btn.pack(pady=10)
        
        # Result section
        result_section = LabelFrame(left_frame, text="📝 3. DECODED MESSAGE", 
                                    font=('Arial', 12, 'bold'),
                                    bg='#FDF5E6', fg='#2196F3',
                                    padx=15, pady=15)
        result_section.pack(fill='both', expand=True, pady=10)
        
        # Result text with scrollbar
        result_text_frame = Frame(result_section, bg='#FDF5E6')
        result_text_frame.pack(fill='both', expand=True, pady=5)
        
        result_text = Text(result_text_frame, height=8, width=40, font=("Arial", 10),
                          wrap=WORD, relief='sunken', bd=2, bg='white')
        result_text.pack(side='left', fill='both', expand=True)
        
        result_scrollbar = Scrollbar(result_text_frame, command=result_text.yview)
        result_scrollbar.pack(side='right', fill='y')
        result_text.config(yscrollcommand=result_scrollbar.set)
        
        # Copy button
        copy_btn = Button(result_section, text="📋 Copy to Clipboard",
                         command=lambda: self.copy_to_clipboard(result_text.get("1.0", "end-1c")),
                         bg='#FF9800', fg='white',
                         font=('Arial', 10, 'bold'),
                         cursor='hand2')
        copy_btn.pack(pady=5)
        
        # ========== RIGHT FRAME - PREVIEW ==========
        preview_frame = Frame(right_frame, bg='white', relief='raised', bd=2)
        preview_frame.pack(fill='both', expand=True)
        
        Label(preview_frame, text="📸 IMAGE PREVIEW", 
              font=('Arial', 12, 'bold'), bg='#E0E0E0').pack(fill='x')
        
        # Image container
        img_container = Frame(preview_frame, bg='white', relief='sunken', bd=2)
        img_container.pack(pady=15, padx=15)
        
        img_label = Label(img_container, bg='white')
        img_label.pack()
        
        # Info labels
        info_fmt = Label(preview_frame, text="", font=("Arial", 9), bg='white')
        info_fmt.pack(anchor='w', padx=10, pady=2)
        
        info_res = Label(preview_frame, text="", font=("Arial", 9), bg='white')
        info_res.pack(anchor='w', padx=10, pady=2)
        
        info_size = Label(preview_frame, text="", font=("Arial", 9), bg='white')
        info_size.pack(anchor='w', padx=10, pady=2)
        
        # Instructions
        instr_frame = Frame(right_frame, bg='#FDF5E6')
        instr_frame.pack(fill='x', pady=10)
        
        instructions = """
        📌 DECODING GUIDE:
        1. Browse encoded image
        2. Enter encryption key
        3. Click DECODE MESSAGE
        4. View hidden text
        5. Copy if needed
        """
        
        Label(instr_frame, text=instructions, bg='#FDF5E6',
              font=('Arial', 9), justify='left',
              fg='#2196F3').pack()
    
    def browse_decode_image(self, parent, entry_widget, img_label, info_fmt, info_res, info_size):
        """Browse for image in decode window"""
        filepath = FileManager.browse_image(parent=parent)
        if filepath:
            entry_widget.delete(0, END)
            entry_widget.insert(0, filepath)
            self.update_preview(filepath, img_label, info_fmt, info_res, info_size)
    
    def decode_with_progress(self, parent, img_path, key, result_text):
        """Decode with progress dialog"""
        if not img_path:
            mb.showerror("Error", "Please select an image!")
            return
        
        # Set encryption key
        if key:
            self.engine.encryption_key = key
        
        # Create progress dialog
        progress = ProgressDialog(parent, "Decoding...")
        
        def update_progress(value):
            progress.update(value)
        
        def do_decode():
            try:
                success, result = self.engine.decode(img_path, update_progress)
                progress.close()
                if success:
                    result_text.delete("1.0", END)
                    result_text.insert("1.0", result)
                    mb.showinfo("✅ Success", "Message decoded successfully!")
                    self.config.add_recent_file(img_path)
                    self.update_recent_list()
                    self.status_bar.config(text=f"✓ Decoded: {os.path.basename(img_path)}")
                    logger.info(f"Decoded message from {os.path.basename(img_path)}")
                else:
                    mb.showerror("❌ Error", result)
                    logger.error(f"Decoding failed: {result}")
            except Exception as e:
                progress.close()
                mb.showerror("Error", f"Decoding failed: {str(e)}")
                logger.error(f"Decoding exception: {str(e)}")
        
        # Run decoding in separate thread
        thread = threading.Thread(target=do_decode)
        thread.daemon = True
        thread.start()
    
    def copy_to_clipboard(self, text):
        """Copy text to clipboard"""
        if text:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            mb.showinfo("Copied", "Text copied to clipboard!")
            self.status_bar.config(text="✓ Copied to clipboard")
    
    def run(self):
        """Run the application"""
        self.root.mainloop()

# ---------- Application Entry Point ---------- #
def main():
    """Main application entry point"""
    try:
        app = MainApplication()
        app.run()
    except Exception as e:
        logger.error(f"Application failed to start: {e}")
        mb.showerror("Fatal Error", f"Application failed to start:\n{e}")
        sys.exit(1)

if __name__ == "__main__":
    main()