import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import random
import hashlib
import time
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import os
import base64

class EllipticCurveSuite:
    def __init__(self, root):
        self.root = root
        self.root.title("🌀 ECC CRYPTOSYSTEM | ELLIPTIC CURVE CRYPTOGRAPHY 🌀")
        self.root.geometry("1500x1000")
        self.root.configure(bg='#0a0a1a')  # Deep space theme
        
        # Modern ECC theme colors
        self.bg_color = "#0a0a1a"
        self.curve_purple = "#9b59b6"
        self.curve_cyan = "#00d4ff"
        self.curve_green = "#2ecc71"
        self.curve_pink = "#ff6b9d"
        
        # Small curve for educational demo (y^2 = x^3 + 7 mod 97)
        self.p_small = 97
        self.a_small = 0
        self.b_small = 7
        
        # Store points
        self.G_small = None  # Generator point
        self.private_A_small = None
        self.public_A_small = None
        self.private_B_small = None
        self.public_B_small = None
        
        self.setup_ui()
        
    def setup_ui(self):
        main_container = tk.Frame(self.root, bg=self.bg_color)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        self.create_ecc_header(main_container)
        
        # Notebook
        style = ttk.Style()
        style.theme_use('default')
        style.configure('ECC.TNotebook', background=self.bg_color, borderwidth=0)
        style.configure('ECC.TNotebook.Tab', background='#151530', foreground=self.curve_cyan,
                       padding=[15, 8], font=('Segoe UI', 10, 'bold'))
        style.map('ECC.TNotebook.Tab',
                 background=[('selected', self.curve_cyan), ('active', '#252540')],
                 foreground=[('selected', '#0a0a1a'), ('active', self.curve_cyan)])
        
        notebook = ttk.Notebook(main_container, style='ECC.TNotebook')
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tabs
        self.tab1 = tk.Frame(notebook, bg=self.bg_color)
        notebook.add(self.tab1, text="🌀 ECC PEDAGOGICAL (mod 97)")
        self.setup_small_curve()
        
        self.tab2 = tk.Frame(notebook, bg=self.bg_color)
        notebook.add(self.tab2, text="🔐 ECDH (P-256)")
        self.setup_ecdh()
        
        self.tab3 = tk.Frame(notebook, bg=self.bg_color)
        notebook.add(self.tab3, text="🔒 ECIES (HYBRID)")
        self.setup_ecies()
        
        self.tab4 = tk.Frame(notebook, bg=self.bg_color)
        notebook.add(self.tab4, text="📊 SECURITY ANALYSIS")
        self.setup_security()
        
        self.create_status_bar(main_container)
    
    def create_ecc_header(self, parent):
        header = tk.Frame(parent, bg=self.bg_color, height=90)
        header.pack(fill=tk.X, pady=(10, 0))
        
        header_text = """
╔══════════════════════════════════════════════════════════════════════════════════════════╗
║  ███████╗ ██████╗ ██████╗     ██████╗██████╗ ██╗   ██╗██████╗ ████████╗ ██████╗ ██████╗ ║
║  ██╔════╝██╔════╝██╔════╝    ██╔════╝██╔══██╗╚██╗ ██╔╝██╔══██╗╚══██╔══╝██╔═══██╗██╔══██╗║
║  █████╗  ██║     ██║         ██║     ██████╔╝ ╚████╔╝ ██████╔╝   ██║   ██║   ██║██████╔╝║
║  ██╔══╝  ██║     ██║         ██║     ██╔══██╗  ╚██╔╝  ██╔══██╗   ██║   ██║   ██║██╔══██╗║
║  ███████╗╚██████╗╚██████╗    ╚██████╗██║  ██║   ██║   ██║  ██║   ██║   ╚██████╔╝██║  ██║║
║  ╚══════╝ ╚═════╝ ╚═════╝     ╚═════╝╚═╝  ╚═╝   ╚═╝   ╚═╝  ╚═╝   ╚═╝    ╚═════╝ ╚═╝  ╚═╝║
║                     ELLIPTIC CURVE CRYPTOGRAPHY - NIST P-256                         ║
║                 y² = x³ + ax + b mod p  |  ECDH  |  ECIES  |  ECDLP                 ║
╚══════════════════════════════════════════════════════════════════════════════════════════╝
"""
        lbl = tk.Label(header, text=header_text, font=('Courier', 7), fg=self.curve_cyan,
                      bg=self.bg_color, justify=tk.LEFT)
        lbl.pack()
    
    def create_status_bar(self, parent):
        status_frame = tk.Frame(parent, bg='#151530', height=30)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_label = tk.Label(status_frame, text="🌀 ECC ENGINE READY | P-256 CURVE LOADED",
                                     font=('Segoe UI', 9), fg=self.curve_cyan, bg='#151530')
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        for _ in range(3):
            sym = tk.Label(status_frame, text="◉", font=('Arial', 10), fg=self.curve_purple, bg='#151530')
            sym.pack(side=tk.RIGHT, padx=5)
    
    # ==================== PEDAGOGICAL CURVE (mod 97) ====================
    def mod_inverse(self, a, p):
        """Modular inverse using extended Euclidean algorithm"""
        return pow(a, -1, p)
    
    def point_add(self, P, Q, p, a):
        """Add two points on elliptic curve"""
        if P is None:
            return Q
        if Q is None:
            return P
        
        x1, y1 = P
        x2, y2 = Q
        
        if x1 == x2 and y1 == y2:
            # Point doubling
            slope = (3 * x1 * x1 + a) * self.mod_inverse(2 * y1, p) % p
        else:
            # Point addition
            slope = (y2 - y1) * self.mod_inverse(x2 - x1, p) % p
        
        x3 = (slope * slope - x1 - x2) % p
        y3 = (slope * (x1 - x3) - y1) % p
        
        return (x3, y3)
    
    def scalar_mult(self, k, P, p, a):
        """Scalar multiplication k*P using double-and-add algorithm"""
        result = None
        addend = P
        
        while k:
            if k & 1:
                result = self.point_add(result, addend, p, a)
            addend = self.point_add(addend, addend, p, a)
            k >>= 1
        
        return result
    
    def find_generator(self, p, a, b, order):
        """Find a generator point on the curve"""
        # Try points until we find one of full order
        for x in range(p):
            # Check if x^3 + ax + b is quadratic residue
            rhs = (x*x*x + a*x + b) % p
            y = self.mod_sqrt(rhs, p)
            if y is not None:
                P = (x, y)
                # Check order
                if self.scalar_mult(order, P, p, a) is None:
                    return P
        return (1, 1)  # Fallback
    
    def mod_sqrt(self, a, p):
        """Modular square root using Tonelli-Shanks (simplified for small p)"""
        for i in range(p):
            if (i*i) % p == a:
                return i
        return None
    
    # ==================== TAB 1: PEDAGOGICAL CURVE ====================
    def setup_small_curve(self):
        main_frame = tk.Frame(self.tab1, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Curve info
        info_frame = tk.LabelFrame(main_frame, text="📐 CURVE PARAMETERS (Weierstrass Form)", 
                                   font=('Segoe UI', 11, 'bold'),
                                   fg=self.curve_cyan, bg=self.bg_color, relief=tk.GROOVE, bd=2)
        info_frame.pack(fill=tk.X, pady=10)
        
        info_text = f"""
        Curve Equation: y² = x³ + {self.a_small}x + {self.b_small} mod {self.p_small}
        """
        info_lbl = tk.Label(info_frame, text=info_text, font=('Consolas', 11),
                           fg='#00ff00', bg=self.bg_color, justify=tk.LEFT)
        info_lbl.pack(padx=10, pady=10)
        
        # Control panel
        control_frame = tk.Frame(main_frame, bg=self.bg_color)
        control_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(control_frame, text="🌀 SET GENERATOR POINT", command=self.set_generator_small,
                 font=('Segoe UI', 10, 'bold'), bg=self.curve_purple, fg='white', padx=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="🔑 GENERATE KEY PAIRS", command=self.generate_keys_small,
                 font=('Segoe UI', 10, 'bold'), bg=self.curve_cyan, fg='#0a0a1a', padx=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="🤝 COMPUTE SHARED SECRET", command=self.compute_shared_small,
                 font=('Segoe UI', 10, 'bold'), bg=self.curve_green, fg='#0a0a1a', padx=15).pack(side=tk.LEFT, padx=5)
        
        # Results
        results_frame = tk.LabelFrame(main_frame, text="📊 ECC OPERATIONS", 
                                      font=('Segoe UI', 11, 'bold'),
                                      fg=self.curve_cyan, bg=self.bg_color, relief=tk.GROOVE, bd=2)
        results_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.small_results = scrolledtext.ScrolledText(results_frame, height=25, font=('Consolas', 9),
                                                       bg='#151530', fg='#00ff00')
        self.small_results.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def set_generator_small(self):
        self.small_results.delete('1.0', tk.END)
        
        # Try to find a point on the curve
        for x in range(self.p_small):
            rhs = (x*x*x + self.a_small*x + self.b_small) % self.p_small
            y = self.mod_sqrt(rhs, self.p_small)
            if y is not None:
                self.G_small = (x, y)
                self.small_results.insert(tk.END, f"✅ Generator point found!\n")
                self.small_results.insert(tk.END, f"G = ({x}, {y})\n")
                self.small_results.insert(tk.END, f"Curve: y² = x³ + {self.a_small}x + {self.b_small} mod {self.p_small}\n")
                self.small_results.insert(tk.END, f"Verification: {y}² = {(y*y) % self.p_small}, RHS = {rhs}\n")
                break
        
        self.status_label.config(text=f"🌀 Generator set: G = {self.G_small}")
    
    def generate_keys_small(self):
        if self.G_small is None:
            messagebox.showerror("Error", "Set generator point first!")
            return
        
        # Generate Alice's key pair
        self.private_A_small = random.randint(2, self.p_small-2)
        self.public_A_small = self.scalar_mult(self.private_A_small, self.G_small, self.p_small, self.a_small)
        
        # Generate Bob's key pair
        self.private_B_small = random.randint(2, self.p_small-2)
        self.public_B_small = self.scalar_mult(self.private_B_small, self.G_small, self.p_small, self.a_small)
        
        self.small_results.insert(tk.END, "\n🔑 KEY PAIRS GENERATED\n")
        self.small_results.insert(tk.END, "=" * 60 + "\n")
        self.small_results.insert(tk.END, f"Alice's private key: {self.private_A_small}\n")
        self.small_results.insert(tk.END, f"Alice's public key: {self.public_A_small}\n\n")
        self.small_results.insert(tk.END, f"Bob's private key: {self.private_B_small}\n")
        self.small_results.insert(tk.END, f"Bob's public key: {self.public_B_small}\n")
        
        self.status_label.config(text="🔑 Key pairs generated | ECDLP demonstrated")
    
    def compute_shared_small(self):
        if self.private_A_small is None or self.private_B_small is None:
            messagebox.showerror("Error", "Generate key pairs first!")
            return
        
        # Alice computes shared secret
        shared_A = self.scalar_mult(self.private_A_small, self.public_B_small, self.p_small, self.a_small)
        
        # Bob computes shared secret
        shared_B = self.scalar_mult(self.private_B_small, self.public_A_small, self.p_small, self.a_small)
        
        self.small_results.insert(tk.END, "\n🤝 ECDH SHARED SECRET COMPUTATION\n")
        self.small_results.insert(tk.END, "=" * 60 + "\n")
        self.small_results.insert(tk.END, f"Alice computes: K = a·(b·G) = {shared_A}\n")
        self.small_results.insert(tk.END, f"Bob computes: K = b·(a·G) = {shared_B}\n\n")
        
        if shared_A == shared_B:
            shared_secret_hash = hashlib.sha256(str(shared_A).encode()).hexdigest()[:16]
            self.small_results.insert(tk.END, f"✅ Shared secret matches!\n")
            self.small_results.insert(tk.END, f"Shared point: {shared_A}\n")
            self.small_results.insert(tk.END, f"Derived key: {shared_secret_hash}\n")
            self.status_label.config(text="🤝 Shared secret established | ECDH successful")
        else:
            self.small_results.insert(tk.END, "❌ Shared secrets do not match!\n")
    
    # ==================== TAB 2: ECDH (P-256) ====================
    def setup_ecdh(self):
        main_frame = tk.Frame(self.tab2, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Control panel
        control_frame = tk.LabelFrame(main_frame, text="🔐 ECDH KEY EXCHANGE (NIST P-256)", 
                                      font=('Segoe UI', 11, 'bold'),
                                      fg=self.curve_cyan, bg=self.bg_color, relief=tk.GROOVE, bd=2)
        control_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(control_frame, text="🔑 GENERATE ALICE'S KEY PAIR", command=self.generate_alice_ecdh,
                 font=('Segoe UI', 10, 'bold'), bg=self.curve_purple, fg='white', padx=15).pack(pady=5)
        
        tk.Button(control_frame, text="🔑 GENERATE BOB'S KEY PAIR", command=self.generate_bob_ecdh,
                 font=('Segoe UI', 10, 'bold'), bg=self.curve_purple, fg='white', padx=15).pack(pady=5)
        
        tk.Button(control_frame, text="🤝 COMPUTE ECDH SHARED SECRET", command=self.compute_ecdh_shared,
                 font=('Segoe UI', 11, 'bold'), bg=self.curve_green, fg='#0a0a1a', padx=15).pack(pady=5)
        
        # Results
        results_frame = tk.LabelFrame(main_frame, text="📊 ECDH (P-256) RESULTS", 
                                      font=('Segoe UI', 11, 'bold'),
                                      fg=self.curve_cyan, bg=self.bg_color, relief=tk.GROOVE, bd=2)
        results_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.ecdh_results = scrolledtext.ScrolledText(results_frame, height=25, font=('Consolas', 9),
                                                      bg='#151530', fg='#00ff00')
        self.ecdh_results.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Store keys
        self.alice_private_ecdh = None
        self.alice_public_ecdh = None
        self.bob_private_ecdh = None
        self.bob_public_ecdh = None
        self.shared_secret_ecdh = None
    
    def generate_alice_ecdh(self):
        try:
            self.alice_private_ecdh = ec.generate_private_key(ec.SECP256R1(), default_backend())
            self.alice_public_ecdh = self.alice_private_ecdh.public_key()
            
            pem_public = self.alice_public_ecdh.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
            
            self.ecdh_results.delete('1.0', tk.END)
            self.ecdh_results.insert('1.0', "👩 ALICE'S KEY PAIR (P-256)\n")
            self.ecdh_results.insert(tk.END, "=" * 60 + "\n")
            self.ecdh_results.insert(tk.END, f"Public Key (PEM):\n{pem_public.decode()}\n")
            self.ecdh_results.insert(tk.END, f"Curve: SECP256R1 (NIST P-256)\n")
            self.ecdh_results.insert(tk.END, f"Key size: 256 bits\n")
            
            self.status_label.config(text="👩 Alice's ECDH key pair generated | P-256 curve")
        except Exception as e:
            messagebox.showerror("Error", f"Key generation failed: {str(e)}")
    
    def generate_bob_ecdh(self):
        try:
            self.bob_private_ecdh = ec.generate_private_key(ec.SECP256R1(), default_backend())
            self.bob_public_ecdh = self.bob_private_ecdh.public_key()
            
            pem_public = self.bob_public_ecdh.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
            
            self.ecdh_results.insert(tk.END, "\n👨 BOB'S KEY PAIR (P-256)\n")
            self.ecdh_results.insert(tk.END, "=" * 60 + "\n")
            self.ecdh_results.insert(tk.END, f"Public Key (PEM):\n{pem_public.decode()}\n")
            self.ecdh_results.insert(tk.END, f"Curve: SECP256R1 (NIST P-256)\n")
            
            self.status_label.config(text="👨 Bob's ECDH key pair generated | Ready for exchange")
        except Exception as e:
            messagebox.showerror("Error", f"Key generation failed: {str(e)}")
    
    def compute_ecdh_shared(self):
        if self.alice_private_ecdh is None or self.bob_public_ecdh is None:
            messagebox.showerror("Error", "Generate both key pairs first!")
            return
        
        try:
            # Compute shared secret
            shared_secret = self.alice_private_ecdh.exchange(ec.ECDH(), self.bob_public_ecdh)
            
            # Derive AES key using HKDF
            hkdf = HKDF(
                algorithm=hashes.SHA256(),
                length=32,
                salt=None,
                info=b'ecdh-key-derivation',
                backend=default_backend()
            )
            aes_key = hkdf.derive(shared_secret)
            
            self.shared_secret_ecdh = aes_key
            
            self.ecdh_results.insert(tk.END, "\n🤝 ECDH SHARED SECRET\n")
            self.ecdh_results.insert(tk.END, "=" * 60 + "\n")
            self.ecdh_results.insert(tk.END, f"Raw shared secret (first 32 bytes): {shared_secret[:32].hex()}\n\n")
            self.ecdh_results.insert(tk.END, f"Derived AES-256 key: {aes_key.hex()}\n")
            self.ecdh_results.insert(tk.END, f"Key size: {len(aes_key) * 8} bits\n")
            self.ecdh_results.insert(tk.END, "\n✅ ECDH key exchange complete!\n")
            
            self.status_label.config(text="🤝 ECDH shared secret established | AES-256 key derived")
        except Exception as e:
            messagebox.showerror("Error", f"Key exchange failed: {str(e)}")
    
    # ==================== TAB 3: ECIES (HYBRID) ====================
    def setup_ecies(self):
        main_frame = tk.Frame(self.tab3, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Message input
        msg_frame = tk.LabelFrame(main_frame, text="📝 MESSAGE TO ENCRYPT", 
                                  font=('Segoe UI', 11, 'bold'),
                                  fg=self.curve_cyan, bg=self.bg_color, relief=tk.GROOVE, bd=2)
        msg_frame.pack(fill=tk.X, pady=10)
        
        self.ecies_message = scrolledtext.ScrolledText(msg_frame, height=4, font=('Consolas', 11),
                                                       bg='#151530', fg='#00ff00')
        self.ecies_message.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.ecies_message.insert('1.0', "This is a secret message encrypted with ECIES (Elliptic Curve Integrated Encryption Scheme)!")
        
        # Buttons
        btn_frame = tk.Frame(main_frame, bg=self.bg_color)
        btn_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(btn_frame, text="🔒 ENCRYPT (ECIES)", command=self.ecies_encrypt,
                 font=('Segoe UI', 11, 'bold'), bg=self.curve_cyan, fg='#0a0a1a', padx=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="🔓 DECRYPT (ECIES)", command=self.ecies_decrypt,
                 font=('Segoe UI', 11, 'bold'), bg=self.curve_green, fg='#0a0a1a', padx=15).pack(side=tk.LEFT, padx=5)
        
        # Results
        results_frame = tk.LabelFrame(main_frame, text="📊 ECIES ENCRYPTION RESULTS", 
                                      font=('Segoe UI', 11, 'bold'),
                                      fg=self.curve_cyan, bg=self.bg_color, relief=tk.GROOVE, bd=2)
        results_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.ecies_results = scrolledtext.ScrolledText(results_frame, height=20, font=('Consolas', 9),
                                                       bg='#151530', fg='#00ff00')
        self.ecies_results.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Store encrypted data
        self.ecies_ephemeral_pub = None
        self.ecies_ciphertext = None
        self.ecies_iv = None
    
    def ecies_encrypt(self):
        try:
            if self.bob_public_ecdh is None:
                messagebox.showerror("Error", "Generate Bob's ECDH key pair in ECDH tab first!")
                return
            
            message = self.ecies_message.get('1.0', tk.END).strip().encode()
            
            # Step 1: Generate ephemeral key pair
            ephemeral_private = ec.generate_private_key(ec.SECP256R1(), default_backend())
            ephemeral_public = ephemeral_private.public_key()
            
            # Step 2: Compute shared secret using Bob's public key
            shared_secret = ephemeral_private.exchange(ec.ECDH(), self.bob_public_ecdh)
            
            # Step 3: Derive encryption key using HKDF
            hkdf = HKDF(
                algorithm=hashes.SHA256(),
                length=32,
                salt=None,
                info=b'ecies-encryption',
                backend=default_backend()
            )
            aes_key = hkdf.derive(shared_secret)
            
            # Step 4: Encrypt message with AES-256-CBC
            iv = os.urandom(16)
            cipher = Cipher(algorithms.AES(aes_key), modes.CBC(iv), backend=default_backend())
            encryptor = cipher.encryptor()
            
            # Pad message to multiple of 16 bytes
            padding_length = 16 - (len(message) % 16)
            padded_message = message + bytes([padding_length] * padding_length)
            
            ciphertext = encryptor.update(padded_message) + encryptor.finalize()
            
            # Store for decryption
            self.ecies_ephemeral_pub = ephemeral_public
            self.ecies_ciphertext = ciphertext
            self.ecies_iv = iv
            
            # Display results
            self.ecies_results.delete('1.0', tk.END)
            self.ecies_results.insert('1.0', "🔒 ECIES ENCRYPTION COMPLETE\n")
            self.ecies_results.insert(tk.END, "=" * 60 + "\n\n")
            self.ecies_results.insert(tk.END, f"Ephemeral public key (PEM):\n")
            pem_ephemeral = ephemeral_public.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
            self.ecies_results.insert(tk.END, f"{pem_ephemeral.decode()}\n")
            self.ecies_results.insert(tk.END, f"IV: {iv.hex()}\n")
            self.ecies_results.insert(tk.END, f"Ciphertext: {ciphertext.hex()}\n")
            self.ecies_results.insert(tk.END, f"Ciphertext size: {len(ciphertext)} bytes\n")
            
            self.status_label.config(text="🔒 ECIES encryption complete | Message encrypted for Bob")
        except Exception as e:
            messagebox.showerror("Error", f"Encryption failed: {str(e)}")
    
    def ecies_decrypt(self):
        try:
            if self.bob_private_ecdh is None:
                messagebox.showerror("Error", "Generate Bob's ECDH key pair in ECDH tab first!")
                return
            
            if self.ecies_ciphertext is None:
                messagebox.showerror("Error", "Encrypt a message first!")
                return
            
            # Step 1: Compute shared secret using ephemeral public key
            shared_secret = self.bob_private_ecdh.exchange(ec.ECDH(), self.ecies_ephemeral_pub)
            
            # Step 2: Derive same encryption key
            hkdf = HKDF(
                algorithm=hashes.SHA256(),
                length=32,
                salt=None,
                info=b'ecies-encryption',
                backend=default_backend()
            )
            aes_key = hkdf.derive(shared_secret)
            
            # Step 3: Decrypt ciphertext
            cipher = Cipher(algorithms.AES(aes_key), modes.CBC(self.ecies_iv), backend=default_backend())
            decryptor = cipher.decryptor()
            
            decrypted_padded = decryptor.update(self.ecies_ciphertext) + decryptor.finalize()
            
            # Remove padding
            padding_length = decrypted_padded[-1]
            decrypted = decrypted_padded[:-padding_length]
            
            self.ecies_results.insert(tk.END, "\n🔓 ECIES DECRYPTION COMPLETE\n")
            self.ecies_results.insert(tk.END, "=" * 60 + "\n\n")
            self.ecies_results.insert(tk.END, f"Decrypted message:\n{decrypted.decode()}\n")
            
            original = self.ecies_message.get('1.0', tk.END).strip()
            if decrypted.decode() == original:
                self.ecies_results.insert(tk.END, "\n✅ SUCCESS! Message correctly decrypted!\n")
                self.status_label.config(text="🔓 ECIES decryption complete | Message recovered")
            else:
                self.ecies_results.insert(tk.END, "\n❌ Decryption failed!\n")
                
        except Exception as e:
            messagebox.showerror("Error", f"Decryption failed: {str(e)}")
    
    # ==================== TAB 4: SECURITY ANALYSIS ====================
    def setup_security(self):
        text_frame = tk.Frame(self.tab4, bg=self.bg_color)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        security_text = scrolledtext.ScrolledText(text_frame, height=35, font=('Consolas', 9),
                                                  bg='#151530', fg='#00ff00')
        security_text.pack(fill=tk.BOTH, expand=True)
        
        content = """
╔══════════════════════════════════════════════════════════════════════════════════════════╗
║                    🌀 ECC SECURITY ANALYSIS - ECDLP vs RSA 🌀                            ║
╚══════════════════════════════════════════════════════════════════════════════════════════╝

1. THE ELLIPTIC CURVE DISCRETE LOGARITHM PROBLEM (ECDLP)
═══════════════════════════════════════════════════════════════════════════════════════════

Given: Points P and Q on elliptic curve, where Q = k·P
Find: The integer k

DIFFICULTY: No known sub-exponential algorithm for general curves!
Best known: Pollard's Rho with complexity O(√n)

COMPARISON WITH OTHER PROBLEMS:
───────────────────────────────────────────────────────────────────────────────────────────
┌──────────────┬─────────────────────────────┬─────────────────────────────────────────────┐
│ Problem      │ Best Known Algorithm        │ Complexity                                  │
├──────────────┼─────────────────────────────┼─────────────────────────────────────────────┤
│ ECDLP        │ Pollard's Rho               │ O(√n) - exponential                        │
│ Integer      │ Number Field Sieve          │ Sub-exponential                            │
│ Factorization│                             │                                             │
│ Discrete Log │ Number Field Sieve          │ Sub-exponential                            │
│ (mod p)      │                             │                                             │
└──────────────┴─────────────────────────────┴─────────────────────────────────────────────┘

2. KEY SIZE COMPARISON (NIST SP 800-57)
═══════════════════════════════════════════════════════════════════════════════════════════

┌──────────────────┬──────────────────┬──────────────────┬─────────────────────────────────┐
│ Security Level   │ RSA Key Size     │ ECC Key Size     │ Ratio                          │
├──────────────────┼──────────────────┼──────────────────┼─────────────────────────────────┤
│ 80 bits          │ 1024 bits        │ 160 bits         │ 6.4x smaller!                  │
│ 112 bits         │ 2048 bits        │ 224 bits         │ 9.1x smaller!                  │
│ 128 bits         │ 3072 bits        │ 256 bits         │ 12x smaller!                   │
│ 192 bits         │ 7680 bits        │ 384 bits         │ 20x smaller!                   │
│ 256 bits         │ 15360 bits       │ 512 bits         │ 30x smaller!                   │
└──────────────────┴──────────────────┴──────────────────┴─────────────────────────────────┘

ECC-256 provides the same security as RSA-3072 with 12x smaller keys!

3. PERFORMANCE ADVANTAGES
═══════════════════════════════════════════════════════════════════════════════════════════

┌──────────────────────────┬──────────────────┬──────────────────┬─────────────────────────┐
│ Operation                │ RSA-3072         │ ECC-256          │ Speedup                 │
├──────────────────────────┼──────────────────┼──────────────────┼─────────────────────────┤
│ Key Generation           │ ~0.8s            │ ~0.05s           │ 16x faster              │
│ Signing                  │ ~0.05s           │ ~0.008s          │ 6x faster               │
│ Verification             │ ~0.003s          │ ~0.015s          │ RSA faster              │
│ Key Exchange (ECDH)      │ Not applicable   │ ~0.01s           │ N/A                     │
└──────────────────────────┴──────────────────┴──────────────────┴─────────────────────────┘

4. PRACTICAL APPLICATIONS
═══════════════════════════════════════════════════════════════════════════════════════════

WHERE ECC IS USED:
───────────────────────────────────────────────────────────────────────────────────────────
• TLS 1.3 (ECDHE for key exchange)
• Bitcoin/Ethereum (secp256k1 for signatures)
• SSH (Ed25519, NIST curves)
• Signal Protocol (X3DH, Double Ratchet)
• Apple iMessage (ECC encryption)
• WhatsApp (Signal protocol integration)

WHY ECC IS PREFERRED FOR MODERN SYSTEMS:
───────────────────────────────────────────────────────────────────────────────────────────
• Smaller keys → Less storage, faster transmission
• Lower computational requirements → Better for mobile
• Perfect for constrained environments (IoT, smart cards)
• Excellent for key agreement (ECDH)
• Strong security with efficient implementations

5. ECIES: ELLIPTIC CURVE INTEGRATED ENCRYPTION SCHEME
═══════════════════════════════════════════════════════════════════════════════════════════

ECIES = ECDH + AES + MAC

PROCESS:
───────────────────────────────────────────────────────────────────────────────────────────
1. Alice generates ephemeral key pair (e, E = e·G)
2. Computes shared secret K = e·Bob_public
3. Derives encryption key Ke and MAC key Km
4. Encrypts message with AES using Ke
5. Computes MAC tag using Km
6. Sends (E, ciphertext, tag)

SECURITY PROPERTIES:
───────────────────────────────────────────────────────────────────────────────────────────
✓ IND-CCA2 secure (chosen ciphertext security)
✓ Forward secrecy (ephemeral keys)
✓ Authentication (MAC)
✓ Smaller ciphertext than RSA

6. ECDLP VS RSA - THE FUTURE
═══════════════════════════════════════════════════════════════════════════════════════════

CURRENT STATUS:
───────────────────────────────────────────────────────────────────────────────────────────
• ECC is NOT quantum-resistant (Shor's algorithm breaks both)
• Post-quantum cryptography is emerging (lattice-based)
• For now, ECC provides best performance/security ratio

RECOMMENDATIONS (NIST):
───────────────────────────────────────────────────────────────────────────────────────────
• 2020-2030: Use ECC-256 or ECC-384 for new systems
• 2030+: Prepare for post-quantum migration
• Avoid: ECC-160 and below (deprecated)
• Prefer: Curve25519, Ed25519, NIST P-256

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                    🌀 ECC: THE FUTURE OF PUBLIC KEY CRYPTOGRAPHY 🌀
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        
        security_text.insert('1.0', content)
        security_text.config(state='disabled')

def main():
    root = tk.Tk()
    app = EllipticCurveSuite(root)
    root.mainloop()

if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════════════════════════════════════╗
    ║         ELLIPTIC CURVE CRYPTOGRAPHY SUITE - INITIALIZING...          ║
    ║                                                                       ║
    ║     Features:                                                         ║
    ║     ✓ Pedagogical curve (y² = x³ + 7 mod 97)                         ║
    ║     ✓ Point addition and scalar multiplication                       ║
    ║     ✓ ECDH on NIST P-256 with key derivation                        ║
    ║     ✓ ECIES hybrid encryption (ECDH + AES-256)                       ║
    ║     ✓ ECDLP vs RSA security comparison                               ║
    ║                                                                       ║
    ║     Starting GUI...                                                  ║
    ╚═══════════════════════════════════════════════════════════════════════╝
    """)
    main()