# File Encrypt Decrypt Application using Tkinter and Fernet Encryption (AES)
# --- IMPORTS ---
import tkinter as tk
from tkinter import messagebox, filedialog
import base64
from PIL import Image, ImageTk, ImageDraw # Added ImageDraw for fallback
import io
import tempfile
import os
import webbrowser
import smtplib
import requests # <-- REQUIRED for fetching the image URL
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase 
from email import encoders 
from cryptography.fernet import Fernet
from Crypto.Random import get_random_bytes 

# --- GLOBAL VARIABLES & CONFIGURATION ---

# Placeholder icon (small, simple PNG)
BASE64_ICON = 'iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAAB4sgndAAAABmJLR0QA/wD/AP+gvaeTAAAAj0lEQVRYhe2TwaoAIBAF/x7NnU7iUzh150X7B93MhM/bQ0gISJg+5xL9E2g/595S/hAAGm0iADQ0iQCggxM0n+0gAATg5P82gAGg3m0jAdg4T20AAUjB7T8LgIYbS8AwgAbLSwAQgAaLSgASgAbLSwASgAdLSwAOgAdLSwAQgAdLSwASgAdLSwASgAdLSwASgAdLSwA3gB/fQxM0n+0gAQAAgAABf2yDkwAAAABJRU5ErkJggg=='
# User's provided URL for the folder/lock image
IMAGE_URL = 'https://image2url.com/images/1759641405138-19b27b54-f7b4-4134-b184-9065d0f69af4.png'

# --- ENCRYPTION/DECRYPTION LOGIC (Fernet is AES-based) ---

def encrypt_file(file_path, key):
    """Encrypts a single file using the provided Fernet key."""
    try:
        f = Fernet(key)
        with open(file_path, 'rb') as original_file:
            original_data = original_file.read()
        
        encrypted_data = f.encrypt(original_data)
        
        encrypted_file_path = file_path + ".aes"
        with open(encrypted_file_path, 'wb') as encrypted_file:
            encrypted_file.write(encrypted_data)
            
        return True, encrypted_file_path
    except Exception as e:
        return False, str(e)

def decrypt_file(file_path, key):
    """Decrypts a single file using the provided Fernet key."""
    try:
        f = Fernet(key)
        with open(file_path, 'rb') as encrypted_file:
            encrypted_data = encrypted_file.read()
            
        decrypted_data = f.decrypt(encrypted_data)
        
        if file_path.endswith(".aes"):
            decrypted_file_path = file_path[:-4]
        else:
            decrypted_file_path = file_path + ".decrypted"
            
        with open(decrypted_file_path, 'wb') as decrypted_file:
            decrypted_file.write(decrypted_data)
            
        return True, decrypted_file_path
    except Exception as e:
        return False, str(e)

def send_key_via_smtp(sender_email, smtp_password, receiver_email, encrypted_file_path, encryption_key):
    """
    Project Enhancement: Sends the encryption key and attaches the encoded file via SMTP.
    """
    
    if not sender_email or not smtp_password or not receiver_email:
        messagebox.showerror("SMTP Error", "Sender/Receiver email and SMTP Password must be provided for email key transmission.")
        return False

    smtp_server = "smtp.gmail.com"  
    smtp_port = 587
    
    file_name = os.path.basename(encrypted_file_path)
    
    subject = f"Encrypted File and Key: {file_name}"
    body = f"""
    Hello,
    
    The file '{file_name}' has been encrypted and is attached to this email.
    
    Encryption Key (Fernet/AES): {encryption_key.decode()}
    
    Please use the attached file and this key to decrypt the contents using the File Encrypt Decrypt Application. DO NOT share this key.
    
    Regards,
    File Encrypt Decrypt System
    """
    
    try:
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = receiver_email
        msg['Subject'] = subject
        
        msg.attach(MIMEText(body, 'plain'))
        
        # --- ATTACH ENCODED FILE (Enhancement #2) ---
        part = MIMEBase('application', 'octet-stream')
        with open(encrypted_file_path, 'rb') as file:
            part.set_payload(file.read())
        
        encoders.encode_base64(part)
        part.add_header('Content-Disposition', f'attachment; filename="{file_name}"')
        msg.attach(part)
        # --- END ATTACHMENT ---
        
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, smtp_password)
        text = msg.as_string()
        server.sendmail(sender_email, receiver_email, text)
        server.quit()
        return True
    except Exception as e:
        messagebox.showerror("SMTP Error", f"Failed to send email. Check credentials/server settings. Error: {e}")
        return False

# --- UI UTILITY FUNCTIONS ---

def project_info():
    """Project Enhancement: Generates an HTML report and opens it in the default browser."""
    html_code = f"""
<!DOCTYPE html>
<html>
<head>
<title>Project Information</title>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
body {{
    font-family: Arial, sans-serif;
    margin: 0;
    padding: 0;
    background-color: #f2f2f2;
}}
.container {{
    max-width: 800px;
    margin: 40px auto;
    padding: 50px 20px;
    background-color: #fff;
    box-shadow: 0 0 15px rgba(0, 0, 0, 0.1);
    border-radius: 8px;
    position: relative;
}}
h1 {{ color: #333; border-bottom: 2px solid #ccc; padding-bottom: 10px; }}
h2 {{ color: #555; margin-top: 30px; border-bottom: 1px dashed #eee; padding-bottom: 5px;}}
p {{ color: #666; line-height: 1.6; }}
table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
th {{ background-color: #f8f8f8; color: #333; }}
.logo {{ position: absolute; top: 50px; right: 20px; width: 120px; height: auto; }}
.strong-text {{ font-weight: bold; }}
</style>
</head>
<body>
<div class="container">
    <img src="https://image2url.com/images/1759635201916-dc921ac4-efbf-498b-9897-cebcc7ab9c4d.png" class="logo" alt="Supraja Logo"/>
    <h1>Project Information</h1>
    
    <p>This project was developed by <span class="strong-text">Arsh Parvez Siddiqui</span> as part of a <span class="strong-text">Cyber Security Internship</span>. IT is designed to <span class="strong-text">Secure the Organizations in Real World from Cyber Frauds performed by Hackers</span>.</p>

    <h2>Project Details</h2>
    <table>
        <tr><th>Project Name</th><td>File Encrytion Using AES</td></tr>
        <tr><th>Project Description</th><td>Implementing Secured Encryption for Files which Contains Sensity Data</td></tr>
        <tr><th>Project Start Date</th><td>21-SEP-2025</td></tr>
        <tr><th>Project End Date</th><td>25-OCT-2025</td></tr>
        <tr><th>Project Status</th><td>Completed</td></tr>
    </table>

    <h2>Developer Details</h2>
    <table>
        <tr><th>Name</th><th>Employee ID</th><th>Email</th></tr>
        <tr><td>Arsh Parvez Siddiqui</td><td>ST#IS#8239</td><td>arshsiddiqui5678@gmail.com</td></tr>
    </table>
    
    <h2>Company Details</h2>
    <table>
        <tr><td>Company</td><td>Supraja Technologies</td></tr>
        <tr><td>Email</td><td>contact@suprajatechnologies.com</td></tr>
    </table>

</div>
</body>
</html>
"""
    try:
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.html') as temp_file:
            temp_file.write(html_code)
            temp_file_path = temp_file.name

        webbrowser.open('file://' + os.path.realpath(temp_file_path))
    except Exception as e:
        messagebox.showerror("Web Browser Error", f"Could not open project info in browser: {e}")

def create_preview_window(file_path):
    """Project Enhancement: Creates a Tkinter window to preview the content of a decrypted file."""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
    except Exception as e:
        content = f"Error reading file for preview: {e}\n\n(File may be binary or too large to read as text.)"

    preview_window = tk.Toplevel(root)
    preview_window.title(f"Preview: {os.path.basename(file_path)}")
    preview_window.geometry("500x400")
    
    text_widget = tk.Text(preview_window, wrap='word', font=("Arial", 10), padx=5, pady=5)
    
    limit = 5000 
    text_widget.insert(tk.END, content[:limit]) 
    
    if len(content) > limit:
         text_widget.insert(tk.END, "\n\n--- CONTENT TRUNCATED FOR PREVIEW ---", 'warning')
         text_widget.tag_config('warning', foreground='red')
         
    text_widget.config(state=tk.DISABLED)
    text_widget.pack(expand=True, fill='both', padx=10, pady=10)


# --- ENCRYPT/DECRYPT WINDOWS ---

def encrypt_decrypt_window(is_encrypt):
    """Handles the Toplevel window for either encryption or decryption."""
    global file_window
    if 'file_window' in globals() and file_window and file_window.winfo_exists():
        file_window.destroy()
        
    file_window = tk.Toplevel(root)
    file_window.title("Select File" if is_encrypt else "Select File or Folder") 
    file_window.geometry("560x280")
    file_window.configure(bg='lightgray')

    file_or_folder_path = tk.StringVar(file_window, value="")
    sender_email = tk.StringVar(file_window, value="")
    smtp_password = tk.StringVar(file_window, value="")
    receiver_email = tk.StringVar(file_window, value="")
    encryption_key = tk.StringVar(file_window, value="") 

    main_frame = tk.Frame(file_window, padx=10, pady=10, bg='lightgray')
    main_frame.pack(expand=True, fill='both')

    label_style = {'bg': 'lightgray', 'font': ("Arial", 10)}
    entry_style = {'width': 45, 'bd': 2, 'relief': 'groove', 'font': ("Arial", 10)}
    button_style_small = {'bg': 'gray', 'fg': 'black', 'bd': 1, 'relief': 'raised', 'font': ("Arial", 10)}

    def browse_action():
        if is_encrypt:
            path = filedialog.askopenfilename(title="Select File to Encrypt")
        else:
            # --- Decryption: Allow File or Folder Selection ---
            selection = messagebox.askyesno("Select Type", "Do you want to select a single encrypted file (.aes)?\n\nClick 'Yes' for a file, or 'No' for a folder.")
            if selection:
                path = filedialog.askopenfilename(title="Select Encrypted File", filetypes=[("Encrypted Files", "*.aes"), ("All Files", "*.*")])
            else:
                path = filedialog.askdirectory(title="Select Folder Containing Encrypted Files")
        
        file_or_folder_path.set(path)

    # 1. Path Row 
    tk.Label(main_frame, text="File/Folder Path", **label_style).grid(row=0, column=0, padx=5, pady=5, sticky='w')
    entry_path = tk.Entry(main_frame, textvariable=file_or_folder_path, **entry_style)
    entry_path.grid(row=0, column=1, padx=5, pady=5)
    tk.Button(main_frame, text="Browse...", command=browse_action, # <-- Simplified button text
              **button_style_small).grid(row=0, column=2, padx=5, pady=5, sticky='e')

    # 2. Dynamic Input Fields
    if is_encrypt:
        tk.Label(main_frame, text="Sender Email", **label_style).grid(row=1, column=0, padx=5, pady=5, sticky='w')
        tk.Entry(main_frame, textvariable=sender_email, **entry_style).grid(row=1, column=1, padx=5, pady=5, columnspan=2, sticky='ew')
        
        tk.Label(main_frame, text="SMTP Password", **label_style).grid(row=2, column=0, padx=5, pady=5, sticky='w')
        tk.Entry(main_frame, textvariable=smtp_password, show="*", **entry_style).grid(row=2, column=1, padx=5, pady=5, columnspan=2, sticky='ew')
        
        tk.Label(main_frame, text="Receiver Email", **label_style).grid(row=3, column=0, padx=5, pady=5, sticky='w')
        tk.Entry(main_frame, textvariable=receiver_email, **entry_style).grid(row=3, column=1, padx=5, pady=5, columnspan=2, sticky='ew')
    
    else:
        tk.Label(main_frame, text="Password", **label_style).grid(row=1, column=0, padx=5, pady=5, sticky='w')
        tk.Entry(main_frame, textvariable=encryption_key, show="*", **entry_style).grid(row=1, column=1, padx=5, pady=5, columnspan=2, sticky='ew')
        
    # --- Action Button Logic ---
    
    def handle_action():
        path = file_or_folder_path.get()
        if not path:
            messagebox.showerror("Input Error", "Please select a file or folder.")
            return

        if is_encrypt:
            # ENCRYPTION LOGIC (Unchanged)
            key = Fernet.generate_key() 
            sender = sender_email.get()
            receiver = receiver_email.get()
            
            success, encrypted_file_path = encrypt_file(path, key)
            
            if success:
                messagebox.showinfo("Success", f"File Encrypted successfully to: {encrypted_file_path}")
                
                send_success = send_key_via_smtp(sender, smtp_password.get(), receiver, encrypted_file_path, key)
                
                if not send_success:
                    messagebox.showwarning("Key Failure", f"Encryption succeeded, but failed to send email. Key is: {key.decode()}. Save it safely!")
            else:
                messagebox.showerror("Encryption Failed", f"Error: {encrypted_file_path}")
        
        else:
            # DECRYPTION LOGIC (Updated to handle file OR folder)
            key_str = encryption_key.get()
            if not key_str:
                messagebox.showerror("Input Error", "Please enter the encryption key/password.")
                return

            try:
                key = key_str.encode() 
                files_to_decrypt = []

                if os.path.isfile(path) and path.endswith(".aes"):
                    # Case 1: Single file selected
                    files_to_decrypt.append(path)
                elif os.path.isdir(path):
                    # Case 2: Folder selected - iterate through .aes files
                    for item in os.listdir(path):
                        item_path = os.path.join(path, item)
                        if os.path.isfile(item_path) and item_path.endswith(".aes"):
                            files_to_decrypt.append(item_path)
                else:
                    messagebox.showerror("Input Error", "Path is not a valid encrypted file (.aes) or folder.")
                    return
                
                decrypted_files = []
                for file_path in files_to_decrypt:
                    success, result = decrypt_file(file_path, key)
                    if success:
                        decrypted_files.append(result)

                if decrypted_files:
                    messagebox.showinfo("Decryption Success", f"Successfully decrypted {len(decrypted_files)} file(s).")
                    
                    if messagebox.askyesno("Preview Decrypted File?", "Do you want to preview the first decrypted file?"):
                        create_preview_window(decrypted_files[0])
                        
                else:
                    messagebox.showinfo("Decryption Failed", "No encrypted files were decrypted. Check the key and file path(s).")
                    
            except Exception as e:
                messagebox.showerror("Decryption Failed", f"General Decryption Error: {e}")
                
        file_window.destroy()

    action_button = tk.Button(main_frame, 
                              text="Encrypt File" if is_encrypt else "Decrypt", # Simplified button text
                              command=handle_action,
                              font=("Arial", 16, "bold"), 
                              bg='red', fg='white', 
                              activebackground='darkred', activeforeground='white',
                              bd=0, relief='raised', width=20)
    
    action_button.grid(row=5 if is_encrypt else 2, column=0, columnspan=3, pady=20)
    
# --- MAIN WINDOW SETUP ---

def create_main_window():
    """Sets up the main Tkinter window and its components."""
    global root, background_photo
    
    root = tk.Tk()
    root.title("File Encrypt Decrypt")

    try:
        icon_data = base64.b64decode(BASE64_ICON)
        icon_image = tk.PhotoImage(data=icon_data)
        root.iconphoto(True, icon_image)
    except Exception:
        pass

    window_width = 600
    window_height = 500
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = int((screen_width / 2) - (window_width / 2))
    y = int((screen_height / 2) - (window_height / 2))
    root.geometry(f"{window_width}x{window_height}+{x}+{y}")
    root.configure(bg='black')

    # 2. Top Info Button
    info_button = tk.Button(root, text="Project Info", command=project_info, 
                            font=("Arial", 14, "bold"), bg='red', fg='white', 
                            activebackground='darkred', activeforeground='white',
                            bd=0, relief='raised', padx=20, pady=5)
    info_button.pack(pady=20)

    # 3. Title Label
    project_label = tk.Label(root, text="File Encrypt And Decrypt!!!", font=("Arial", 18), 
                             bg='black', fg='white')
    project_label.pack(pady=25)

    # 4. Background Image (Folder/Lock) - HYBRID LOADING FIX
    try:
        # Step 1: Try to download the image from the user's URL
        response = requests.get(IMAGE_URL, timeout=10)
        response.raise_for_status() 
        image_data = response.content
        
        background_image = Image.open(io.BytesIO(image_data))
        print("Image downloaded successfully from URL.")
        
    except Exception as e:
        # Step 2: Fallback to a guaranteed working, simple image if the URL fails
        print(f"Image download/loading failed: {e}. Using simple fallback image.")
        
        # Create a simple, blank yellow image (Folder color)
        background_image = Image.new('RGB', (200, 150), color='#FFC107')
        draw = ImageDraw.Draw(background_image)
        # Draw a black box (simulating the lock icon)
        draw.rectangle([130, 80, 190, 140], fill="black", outline="white") 


    # Common image display code (executed regardless of loading method)
    try:
        background_image = background_image.resize((200, 150), Image.Resampling.LANCZOS)
        background_photo = ImageTk.PhotoImage(background_image) 
        
        # Create a frame with a white border to simulate the frame around the image
        image_frame = tk.Frame(root, bg='white', bd=3, relief='solid')
        image_frame.pack(pady=10) 
        
        # Store a reference to background_photo on the label to prevent garbage collection
        background_label = tk.Label(image_frame, image=background_photo, bg='black')
        background_label.image = background_photo # Crucial for Tkinter
        background_label.pack(padx=2, pady=2)
        
    except Exception as e:
        # Final fallback error message if even the basic PIL image creation fails
        print(f"Final Image Display Error: {e}")
        tk.Label(root, text="[FINAL IMAGE DISPLAY FAILED]", font=("Arial", 14), bg='black', fg='gray').pack()

    # 5. Button Frame for Encrypt/Decrypt buttons
    button_frame = tk.Frame(root, bg="gray") 
    button_frame.pack(expand=True, fill='x', pady=(40, 20), padx=150) 

    button_font = ("Arial", 14, "bold")
    button_style = {'font': button_font, 'fg': 'white', 'bg': 'red', 'bd': 0, 'relief': 'raised',
                    'activebackground': 'darkred', 'activeforeground': 'white',
                    'padx': 50, 'pady': 10}

    # Encrypt Button
    button1 = tk.Button(button_frame, text="Encrypt files", command=lambda: encrypt_decrypt_window(True), **button_style)
    button1.pack(side="top", fill="x", padx=5, pady=5) 

    # Decrypt Button
    button2 = tk.Button(button_frame, text="Decrypt files", command=lambda: encrypt_decrypt_window(False), **button_style)
    button2.pack(side="bottom", fill="x", padx=5, pady=5)
    root.mainloop()

# --- EXECUTION START ---
if __name__ == '__main__':
    create_main_window()