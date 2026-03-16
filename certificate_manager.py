import sys
import os
import tempfile
import subprocess
from datetime import datetime, timedelta
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QLineEdit, 
                             QTextEdit, QTabWidget, QGroupBox, QFormLayout,
                             QMessageBox, QFileDialog, QCheckBox, QSpinBox,
                             QComboBox, QInputDialog)
from PySide6.QtCore import Qt
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import load_pem_private_key


class CertificateManager(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Security Certificate Manager")
        self.setGeometry(100, 100, 800, 600)
        
        # Initialize certificate storage folders
        self.init_certificate_folders()
        
        # Main widget setup
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout setup
        layout = QVBoxLayout(central_widget)
        
        # Create tab widget
        self.tab_widget = QTabWidget()
        layout.addWidget(self.tab_widget)
        
        # Create tabs
        self.create_private_key_tab()
        self.create_csr_tab()
        self.create_self_signed_tab()
        self.create_combined_tab()
        
        # Status display
        self.status_label = QLabel("Ready")
        layout.addWidget(self.status_label)
    
    def init_certificate_folders(self):
        """Set certificate storage folder paths"""
        # Main certificate folder
        self.cert_base_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "certificates")
        
        # Sub folders
        self.private_key_dir = os.path.join(self.cert_base_dir, "private_keys")
        self.csr_dir = os.path.join(self.cert_base_dir, "csr_requests")
        self.cert_dir = os.path.join(self.cert_base_dir, "self_signed_certs")
        self.combined_dir = os.path.join(self.cert_base_dir, "combined_keys_csr")
    
    def ensure_folder_exists(self, folder_path):
        """Create folder if it doesn't exist"""
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)
    
    def create_private_key_tab(self):
        """RSA Private Key Generation Tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Title
        title = QLabel("RSA Private Key Generation")
        title.setStyleSheet("font-size: 16px; font-weight: bold; margin: 10px;")
        layout.addWidget(title)
        
        # Settings group
        settings_group = QGroupBox("Key Settings")
        settings_layout = QFormLayout(settings_group)
        
        # Key type setting
        self.key_type_combo = QComboBox()
        self.key_type_combo.addItems(["RSA"])  # "ECDSA", "Ed25519" - commented out
        # self.key_type_combo.currentTextChanged.connect(self.on_key_type_changed)  # commented out
        settings_layout.addRow("Key Type:", self.key_type_combo)
        
        # Key size setting
        self.key_size_spin = QComboBox()
        self.key_size_spin.addItems(["2048", "4096"])
        self.key_size_spin.setCurrentText("2048")
        settings_layout.addRow("Key Size:", self.key_size_spin)
        
        # ECDSA curve setting (commented out)
        # self.ecdsa_curve_combo = QComboBox()
        # self.ecdsa_curve_combo.addItems(["secp256r1 (P-256)", "secp384r1 (P-384)", "secp521r1 (P-521)"])
        # self.ecdsa_curve_combo.setVisible(False)
        # settings_layout.addRow("ECDSA Curve:", self.ecdsa_curve_combo)
        
        # Encryption option
        self.encrypt_key_check = QCheckBox("Encrypt key (AES-256)")
        settings_layout.addRow("", self.encrypt_key_check)
        
        # Output file setting
        default_key_path = os.path.join(self.private_key_dir, "domain.key")
        self.key_output_edit = QLineEdit(default_key_path)
        settings_layout.addRow("Output File:", self.key_output_edit)
        
        layout.addWidget(settings_group)
        
        # Generate button
        generate_btn = QPushButton("Generate Private Key")
        generate_btn.clicked.connect(self.generate_private_key)
        layout.addWidget(generate_btn)
        
        # Result display
        self.key_result_text = QTextEdit()
        self.key_result_text.setMaximumHeight(150)
        layout.addWidget(QLabel("Result:"))
        layout.addWidget(self.key_result_text)
        
        layout.addStretch()
        self.tab_widget.addTab(tab, "Private Key")
        
        # Connect key type change event (commented out since function is not implemented)
        # self.key_type_combo.currentTextChanged.connect(self.on_key_type_changed)
    
    def create_csr_tab(self):
        """CSR generation tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Title
        title = QLabel("Certificate Signing Request (CSR) Generation")
        title.setStyleSheet("font-size: 16px; font-weight: bold; margin: 10px;")
        layout.addWidget(title)
        
        # CSR information group
        csr_group = QGroupBox("CSR Information")
        csr_layout = QFormLayout(csr_group)
        
        # CSR fields
        self.country_edit = QLineEdit("KR")
        csr_layout.addRow("Country (2-letter code):", self.country_edit)
        
        self.state_edit = QLineEdit("Seoul")
        csr_layout.addRow("State/Province:", self.state_edit)
        
        self.city_edit = QLineEdit("Sample City")
        csr_layout.addRow("City:", self.city_edit)
        
        self.org_edit = QLineEdit("Sample Company")
        csr_layout.addRow("Organization:", self.org_edit)
        
        self.org_unit_edit = QLineEdit("Sample Section")
        csr_layout.addRow("Organizational Unit:", self.org_unit_edit)
        
        self.common_name_edit = QLineEdit("domain")
        csr_layout.addRow("Common Name (FQDN):", self.common_name_edit)
        
        self.email_edit = QLineEdit("email@email.com")
        csr_layout.addRow("Email:", self.email_edit)
        
        layout.addWidget(csr_group)
        
        # Key file selection
        key_group = QGroupBox("Private Key")
        key_layout = QHBoxLayout(key_group)
        
        self.key_file_edit = QLineEdit()
        key_layout.addWidget(self.key_file_edit)
        
        browse_btn = QPushButton("Browse")
        browse_btn.clicked.connect(self.browse_key_file)
        key_layout.addWidget(browse_btn)
        
        layout.addWidget(key_group)
        
        # Hash algorithm selection
        hash_group = QGroupBox("Security Settings")
        hash_layout = QFormLayout(hash_group)
        
        self.hash_algorithm_combo = QComboBox()
        self.hash_algorithm_combo.addItems(["SHA-256", "SHA-512"])
        hash_layout.addRow("Hash Algorithm:", self.hash_algorithm_combo)
        
        layout.addWidget(hash_group)
        
        # Output file setting
        output_group = QGroupBox("Output Settings")
        output_layout = QFormLayout(output_group)
        
        default_csr_path = os.path.join(self.csr_dir, "domain.csr")
        self.csr_output_edit = QLineEdit(default_csr_path)
        output_layout.addRow("CSR Output File:", self.csr_output_edit)
        
        layout.addWidget(output_group)
        
        # Generate button
        generate_csr_btn = QPushButton("Generate CSR")
        generate_csr_btn.clicked.connect(self.generate_csr)
        layout.addWidget(generate_csr_btn)
        
        # Result display
        self.csr_result_text = QTextEdit()
        self.csr_result_text.setMaximumHeight(150)
        layout.addWidget(QLabel("Result:"))
        layout.addWidget(self.csr_result_text)
        
        layout.addStretch()
        self.tab_widget.addTab(tab, "CSR Generation")
    
    def create_self_signed_tab(self):
        """Self-Signed Certificate Generation Tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Title
        title = QLabel("Self-Signed Certificate Generation")
        title.setStyleSheet("font-size: 16px; font-weight: bold; margin: 10px;")
        layout.addWidget(title)
        
        # Certificate information group
        cert_group = QGroupBox("Certificate Information")
        cert_layout = QFormLayout(cert_group)
        
        # Certificate fields
        self.cert_country_edit = QLineEdit("KR")
        cert_layout.addRow("Country (2-letter code):", self.cert_country_edit)
        
        self.cert_state_edit = QLineEdit("Seoul")
        cert_layout.addRow("State/Province:", self.cert_state_edit)
        
        self.cert_city_edit = QLineEdit("Sample City")
        cert_layout.addRow("City:", self.cert_city_edit)
        
        self.cert_org_edit = QLineEdit("Sample Company")
        cert_layout.addRow("Organization:", self.cert_org_edit)
        
        self.cert_org_unit_edit = QLineEdit("Sample Section")
        cert_layout.addRow("Organizational Unit:", self.cert_org_unit_edit)
        
        self.cert_common_name_edit = QLineEdit("domain")
        cert_layout.addRow("Common Name (FQDN):", self.cert_common_name_edit)
        
        self.cert_email_edit = QLineEdit("email@email.com")
        cert_layout.addRow("Email:", self.cert_email_edit)
        
        layout.addWidget(cert_group)
        
        # Private Key selection
        key_group = QGroupBox("Private Key")
        key_layout = QHBoxLayout(key_group)
        
        self.cert_key_file_edit = QLineEdit()
        key_layout.addWidget(self.cert_key_file_edit)
        
        browse_key_btn = QPushButton("Browse")
        browse_key_btn.clicked.connect(self.browse_cert_key_file)
        key_layout.addWidget(browse_key_btn)
        
        layout.addWidget(key_group)
        
        # CSR selection
        csr_group = QGroupBox("CSR File (Optional)")
        csr_layout = QHBoxLayout(csr_group)
        
        self.cert_csr_file_edit = QLineEdit()
        csr_layout.addWidget(self.cert_csr_file_edit)
        
        browse_csr_btn = QPushButton("Browse")
        browse_csr_btn.clicked.connect(self.browse_cert_csr_file)
        csr_layout.addWidget(browse_csr_btn)
        
        layout.addWidget(csr_group)
        
        # Security settings group
        security_group = QGroupBox("Security Settings")
        security_layout = QFormLayout(security_group)
        
        # Hash algorithm selection
        self.cert_hash_combo = QComboBox()
        self.cert_hash_combo.addItems(["SHA-256", "SHA-512"])
        security_layout.addRow("Hash Algorithm:", self.cert_hash_combo)
        
        layout.addWidget(security_group)
        
        # Validity period setting
        validity_group = QGroupBox("Validity Period")
        validity_layout = QFormLayout(validity_group)
        
        self.validity_days_spin = QSpinBox()
        self.validity_days_spin.setRange(1, 3650)
        self.validity_days_spin.setValue(365)
        self.validity_days_spin.setSuffix(" days")
        validity_layout.addRow("Validity Period:", self.validity_days_spin)
        
        layout.addWidget(validity_group)
        
        # Output file setting
        output_group = QGroupBox("Output Settings")
        output_layout = QFormLayout(output_group)
        
        default_cert_path = os.path.join(self.cert_dir, "domain.crt")
        self.cert_output_edit = QLineEdit(default_cert_path)
        output_layout.addRow("Certificate Output File:", self.cert_output_edit)
        
        layout.addWidget(output_group)
        
        # Generate button
        generate_cert_btn = QPushButton("Generate Self-Signed Certificate")
        generate_cert_btn.clicked.connect(self.generate_self_signed_cert)
        layout.addWidget(generate_cert_btn)
        
        # Result display
        self.cert_result_text = QTextEdit()
        self.cert_result_text.setMaximumHeight(150)
        layout.addWidget(QLabel("Result:"))
        layout.addWidget(self.cert_result_text)
        
        layout.addStretch()
        self.tab_widget.addTab(tab, "Self-Signed Certificate")
    
    def create_combined_tab(self):
        """Key and CSR Generation Tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Title
        title = QLabel("Generate Key and CSR Together")
        title.setStyleSheet("font-size: 16px; font-weight: bold; margin: 10px;")
        layout.addWidget(title)
        
        # Settings group
        settings_group = QGroupBox("Settings")
        settings_layout = QFormLayout(settings_group)
        
        # Key type setting
        self.combined_key_type_combo = QComboBox()
        self.combined_key_type_combo.addItems(["RSA"])  # "ECDSA", "Ed25519" - commented out
        # self.combined_key_type_combo.currentTextChanged.connect(self.on_combined_key_type_changed)  # commented out
        settings_layout.addRow("Key Type:", self.combined_key_type_combo)
        
        # Key size
        self.combined_key_size_spin = QComboBox()
        self.combined_key_size_spin.addItems(["2048", "4096"])
        self.combined_key_size_spin.setCurrentText("2048")
        settings_layout.addRow("Key Size:", self.combined_key_size_spin)
        
        # ECDSA curve setting (commented out)
        # self.combined_ecdsa_curve_combo = QComboBox()
        # self.combined_ecdsa_curve_combo.addItems(["secp256r1 (P-256)", "secp384r1 (P-384)", "secp521r1 (P-521)"])
        # self.combined_ecdsa_curve_combo.setVisible(False)
        # settings_layout.addRow("ECDSA Curve:", self.combined_ecdsa_curve_combo)
        
        # Encryption option
        self.combined_encrypt_check = QCheckBox("Encrypt key (AES-256)")
        settings_layout.addRow("", self.combined_encrypt_check)
        
        # Output files
        default_combined_key_path = os.path.join(self.combined_dir, "domain.key")
        self.combined_key_output_edit = QLineEdit(default_combined_key_path)
        settings_layout.addRow("Key Output File:", self.combined_key_output_edit)
        
        default_combined_csr_path = os.path.join(self.combined_dir, "domain.csr")
        self.combined_csr_output_edit = QLineEdit(default_combined_csr_path)
        settings_layout.addRow("CSR Output File:", self.combined_csr_output_edit)
        
        layout.addWidget(settings_group)
        
        # CSR information group
        csr_info_group = QGroupBox("CSR Information")
        csr_info_layout = QFormLayout(csr_info_group)
        
        self.combined_country_edit = QLineEdit("KR")
        csr_info_layout.addRow("Country:", self.combined_country_edit)
        
        self.combined_state_edit = QLineEdit("Seoul")
        csr_info_layout.addRow("State/Province:", self.combined_state_edit)
        
        self.combined_city_edit = QLineEdit("Sample City")
        csr_info_layout.addRow("City:", self.combined_city_edit)
        
        self.combined_org_edit = QLineEdit("Sample Company")
        csr_info_layout.addRow("Organization:", self.combined_org_edit)
        
        self.combined_org_unit_edit = QLineEdit("Sample Section")
        csr_info_layout.addRow("Organizational Unit:", self.combined_org_unit_edit)
        
        self.combined_common_name_edit = QLineEdit("domain")
        csr_info_layout.addRow("Common Name:", self.combined_common_name_edit)
        
        self.combined_email_edit = QLineEdit("email@email.com")
        csr_info_layout.addRow("Email:", self.combined_email_edit)
        
        layout.addWidget(csr_info_group)
        
        # Generate button
        generate_combined_btn = QPushButton("Generate Key and CSR Together")
        generate_combined_btn.clicked.connect(self.generate_combined)
        layout.addWidget(generate_combined_btn)
        
        # Result display
        self.combined_result_text = QTextEdit()
        self.combined_result_text.setMaximumHeight(150)
        layout.addWidget(QLabel("Result:"))
        layout.addWidget(self.combined_result_text)
        
        layout.addStretch()
        self.tab_widget.addTab(tab, "Key+CSR Together")
        
        # Connect key type change event (commented out since function is not implemented)
        # self.key_type_combo.currentTextChanged.connect(self.on_combined_key_type_changed)
    
    # def on_key_type_changed(self, key_type):
    #     """Update UI when key type changes"""
    #     if key_type == "ECDSA":
    #         self.key_size_spin.setVisible(False)
    #         self.ecdsa_curve_combo.setVisible(True)
    #     elif key_type == "Ed25519":
    #         self.key_size_spin.setVisible(False)
    #         self.ecdsa_curve_combo.setVisible(False)
    #     else:  # RSA
    #         self.key_size_spin.setVisible(True)
    #         self.ecdsa_curve_combo.setVisible(False)
    
    # def on_combined_key_type_changed(self, key_type):
    #     """Update UI when key type changes in combined tab"""
    #     if key_type == "ECDSA":
    #         self.combined_key_size_spin.setVisible(False)
    #         self.combined_ecdsa_curve_combo.setVisible(True)
    #     elif key_type == "Ed25519":
    #         self.combined_key_size_spin.setVisible(False)
    #         self.combined_ecdsa_curve_combo.setVisible(False)
    #     else:  # RSA
    #         self.key_size_spin.setVisible(True)
    #         self.combined_ecdsa_curve_combo.setVisible(False)
    
    def generate_private_key(self):
        """Generate Private Key (using cryptography library, no OpenSSL required)"""
        try:
            key_type = self.key_type_combo.currentText()
            output_file = self.key_output_edit.text().strip()
            encrypt_key = self.encrypt_key_check.isChecked()
            
            # Check and create output folder
            output_dir = os.path.dirname(output_file)
            if output_dir:
                self.ensure_folder_exists(output_dir)
            
            if key_type == "RSA":
                key_size = int(self.key_size_spin.currentText())
                # Generate RSA key with cryptography (no OpenSSL)
                private_key = rsa.generate_private_key(public_exponent=65537, key_size=key_size)
            else:
                self.key_result_text.setText(f"❌ Unsupported key type: {key_type}")
                return
            
            # Serialize to PEM
            encryption_algorithm = serialization.NoEncryption()
            if encrypt_key:
                password, ok = QInputDialog.getText(
                    self, "Encrypt Key", "Enter passphrase for private key:",
                    QLineEdit.Password, ""
                )
                if not ok or not password:
                    self.key_result_text.setText("❌ Key generation cancelled (no passphrase).")
                    return
                encryption_algorithm = serialization.BestAvailableEncryption(password.encode("utf-8"))
            
            pem = private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=encryption_algorithm,
            )
            
            with open(output_file, "wb") as f:
                f.write(pem)
            
            key_info = f"Key Type: {key_type}"
            if key_type == "RSA":
                key_info += f"\nKey Size: {key_size} bits"
            encryption_info = "\nEncryption: AES-256" if encrypt_key else ""
            
            self.key_result_text.setText(
                f"✅ {key_type} Private Key generated successfully!\n"
                f"File: {output_file}\n"
                f"{key_info}{encryption_info}"
            )
            self.status_label.setText(f"{key_type} Private Key generation completed: {output_file}")
                
        except Exception as e:
            self.key_result_text.setText(f"❌ Exception occurred:\n{str(e)}")
            self.status_label.setText("Error occurred")
    
    def browse_key_file(self):
        """Browse for key file"""
        file_name, _ = QFileDialog.getOpenFileName(self, "Select Private Key File", "", "Key files (*.key *.pem)")
        if file_name:
            self.key_file_edit.setText(file_name)
    
    def browse_cert_key_file(self):
        """Browse for certificate key file"""
        file_name, _ = QFileDialog.getOpenFileName(self, "Select Private Key File for Certificate", "", "Key files (*.key *.pem)")
        if file_name:
            self.cert_key_file_edit.setText(file_name)
    
    def browse_cert_csr_file(self):
        """Browse for certificate CSR file"""
        file_name, _ = QFileDialog.getOpenFileName(self, "Select CSR File for Certificate", "", "CSR files (*.csr *.pem)")
        if file_name:
            self.cert_csr_file_edit.setText(file_name)
    
    def generate_csr(self):
        """Generate CSR"""
        try:
            key_file = self.key_file_edit.text()
            output_file = self.csr_output_edit.text()
            
            if not key_file or not os.path.exists(key_file):
                QMessageBox.warning(self, "Warning", "Please select a Private Key file.")
                return
            
            # Check and create output folder
            output_dir = os.path.dirname(output_file)
            if output_dir:
                self.ensure_folder_exists(output_dir)
            
            # Hash algorithm selection
            hash_algorithm = self.hash_algorithm_combo.currentText()
            if hash_algorithm == "SHA-256":
                hash_flag = "-sha256"
            elif hash_algorithm == "SHA-512":
                hash_flag = "-sha512"
            
            # Build OpenSSL command
            cmd = ["openssl", "req", "-out", output_file, "-key", key_file, "-new", hash_flag]
            
            # Save CSR information to temporary file
            with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as config_file:
                config_content = f"""[req]
distinguished_name = req_distinguished_name
req_extensions = v3_req
prompt = no

[req_distinguished_name]
C = {self.country_edit.text()}
ST = {self.state_edit.text()}
L = {self.city_edit.text()}
O = {self.org_edit.text()}
OU = {self.org_unit_edit.text()}
CN = {self.common_name_edit.text()}
emailAddress = {self.email_edit.text()}

[v3_req]
keyUsage = keyEncipherment, dataEncipherment
extendedKeyUsage = serverAuth
subjectAltName = @alt_names

[alt_names]
DNS.1 = {self.common_name_edit.text()}
"""
                config_file.write(config_content)
                config_file_path = config_file.name
            
            # Use config file to generate CSR
            cmd.extend(["-config", config_file_path])
            
            # Execute command
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            # Delete temporary file
            os.unlink(config_file_path)
            
            if result.returncode == 0:
                self.csr_result_text.setText(f"✅ CSR generated successfully!\n"
                                           f"File: {output_file}\n"
                                           f"Key file: {key_file}\n"
                                           f"Hash algorithm: {hash_algorithm}")
                self.status_label.setText(f"CSR generation completed: {output_file}")
            else:
                self.csr_result_text.setText(f"❌ Error occurred:\n{result.stderr}")
                self.status_label.setText("CSR generation failed")
                
        except Exception as e:
            self.csr_result_text.setText(f"❌ Exception occurred:\n{str(e)}")
            self.status_label.setText("Error occurred")
    
    def generate_self_signed_cert(self):
        """Generate Self-Signed Certificate"""
        try:
            key_file = self.cert_key_file_edit.text()
            csr_file = self.cert_csr_file_edit.text()
            output_file = self.cert_output_edit.text()
            validity_days = self.validity_days_spin.value()
            
            if not key_file or not os.path.exists(key_file):
                QMessageBox.warning(self, "Warning", "Please select a Private Key file.")
                return
            
            # Check and create output folder
            output_dir = os.path.dirname(output_file)
            if output_dir:
                self.ensure_folder_exists(output_dir)
            
            # Hash algorithm selection
            hash_algorithm = self.cert_hash_combo.currentText()
            if hash_algorithm == "SHA-256":
                hash_flag = "-sha256"
            elif hash_algorithm == "SHA-512":
                hash_flag = "-sha512"
            
            # Check if CSR file is provided
            if csr_file and os.path.exists(csr_file):
                # Use existing CSR file to generate certificate
                cert_cmd = ["openssl", "x509", "-req", "-in", csr_file,
                           "-signkey", key_file, "-out", output_file,
                           "-days", str(validity_days), hash_flag]
                
                cert_result = subprocess.run(cert_cmd, capture_output=True, text=True)
                
                if cert_result.returncode == 0:
                    self.cert_result_text.setText(f"✅ Self-signed certificate generated successfully from CSR!\n"
                                               f"File: {output_file}\n"
                                               f"CSR file: {csr_file}\n"
                                               f"Validity period: {validity_days} days\n"
                                               f"Hash algorithm: {hash_algorithm}")
                    self.status_label.setText(f"Self-signed certificate generation completed: {output_file}")
                else:
                    self.cert_result_text.setText(f"❌ Certificate generation error:\n{cert_result.stderr}")
                    self.status_label.setText("Self-signed certificate generation failed")
            else:
                # Generate certificate using form data (existing method)
                cert_cmd = ["openssl", "req", "-x509", "-key", key_file,
                           "-out", output_file, "-days", str(validity_days), hash_flag]
                
                # Save certificate information to temporary file
                with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as config_file:
                    config_content = f"""[req]
distinguished_name = req_distinguished_name
req_extensions = v3_req
prompt = no

[req_distinguished_name]
C = {self.cert_country_edit.text()}
ST = {self.cert_state_edit.text()}
L = {self.cert_city_edit.text()}
O = {self.cert_org_edit.text()}
OU = {self.cert_org_unit_edit.text()}
CN = {self.cert_common_name_edit.text()}
emailAddress = {self.cert_email_edit.text()}

[v3_req]
keyUsage = keyEncipherment, dataEncipherment
extendedKeyUsage = serverAuth
subjectAltName = @alt_names

[alt_names]
DNS.1 = {self.cert_common_name_edit.text()}
"""
                    config_file.write(config_content)
                    config_file_path = config_file.name
                
                cert_cmd.extend(["-config", config_file_path])
                
                cert_result = subprocess.run(cert_cmd, capture_output=True, text=True)
                
                # Delete temporary file
                os.unlink(config_file_path)
                
                if cert_result.returncode == 0:
                    self.cert_result_text.setText(f"✅ Self-signed certificate generated successfully!\n"
                                               f"File: {output_file}\n"
                                               f"Validity period: {validity_days} days\n"
                                               f"Hash algorithm: {hash_algorithm}")
                    self.status_label.setText(f"Self-signed certificate generation completed: {output_file}")
                else:
                    self.cert_result_text.setText(f"❌ Certificate generation error:\n{cert_result.stderr}")
                    self.status_label.setText("Self-signed certificate generation failed")
                
        except Exception as e:
            self.cert_result_text.setText(f"❌ Exception occurred:\n{str(e)}")
            self.status_label.setText("Error occurred")
    
    def generate_combined(self):
        """Generate Key and CSR Together"""
        try:
            key_output = self.combined_key_output_edit.text()
            csr_output = self.combined_csr_output_edit.text()
            key_type = self.combined_key_type_combo.currentText()
            encrypt_key = self.combined_encrypt_check.isChecked()
            
            # Check and create output folders
            key_output_dir = os.path.dirname(key_output)
            csr_output_dir = os.path.dirname(csr_output)
            
            if key_output_dir:
                self.ensure_folder_exists(key_output_dir)
            if csr_output_dir:
                self.ensure_folder_exists(csr_output_dir)
            
            # Build OpenSSL command
            if key_type == "RSA":
                key_size = int(self.combined_key_size_spin.currentText())
                cmd = ["openssl", "req", "-newkey", f"rsa:{key_size}", "-keyout", key_output, 
                       "-out", csr_output]
            # elif key_type == "ECDSA":
            #     curve_map = {
            #         "secp256r1 (P-256)": "P-256",
            #         "secp384r1 (P-384)": "P-384", 
            #         "secp521r1 (P-521)": "P-521"
            #     }
            #     curve = curve_map[self.combined_ecdsa_curve_combo.currentText()]
            #     cmd = ["openssl", "req", "-newkey", f"ec:{curve}", "-keyout", key_output, 
            #            "-out", csr_output]
            # elif key_type == "Ed25519":
            #     cmd = ["openssl", "req", "-newkey", "ed25519", "-keyout", key_output, 
            #            "-out", csr_output]
            
            # Apply encryption
            if not encrypt_key:
                cmd.append("-nodes")
            # AES-256 is default when encrypting, so no additional option needed
            
            # Save CSR information to temporary file
            with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as config_file:
                config_content = f"""[req]
distinguished_name = req_distinguished_name
req_extensions = v3_req
prompt = no

[req_distinguished_name]
C = {self.combined_country_edit.text()}
ST = {self.combined_state_edit.text()}
L = {self.combined_city_edit.text()}
O = {self.combined_org_edit.text()}
OU = {self.combined_org_unit_edit.text()}
CN = {self.combined_common_name_edit.text()}
emailAddress = {self.combined_email_edit.text()}

[v3_req]
keyUsage = keyEncipherment, dataEncipherment
extendedKeyUsage = serverAuth
subjectAltName = @alt_names

[alt_names]
DNS.1 = {self.combined_common_name_edit.text()}
"""
                config_file.write(config_content)
                config_file_path = config_file.name
            
            cmd.extend(["-config", config_file_path])
            
            # Execute command
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            # Delete temporary file
            os.unlink(config_file_path)
            
            if result.returncode == 0:
                key_info = f"Key Type: {key_type}"
                if key_type == "RSA":
                    key_info += f"\nKey Size: {key_size} bits"
                # elif key_type == "ECDSA":
                #     curve_name = self.combined_ecdsa_curve_combo.currentText()
                #     key_info += f"\nCurve: {curve_name}"
                
                encryption_info = ""
                if encrypt_key:
                    encryption_info = f"\nEncryption: AES-256"
                
                self.combined_result_text.setText(f"✅ {key_type} key and CSR generated successfully!\n"
                                               f"Key file: {key_output}\n"
                                               f"CSR file: {csr_output}\n"
                                               f"{key_info}{encryption_info}")
                self.status_label.setText(f"{key_type} key+CSR generation completed: {key_output}, {csr_output}")
            else:
                self.combined_result_text.setText(f"❌ Error occurred:\n{result.stderr}")
                self.status_label.setText(f"{key_type} key+CSR generation failed")
                
        except Exception as e:
            self.combined_result_text.setText(f"❌ Exception occurred:\n{str(e)}")
            self.status_label.setText("Error occurred")


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Apply modern style
    
    # Apply stylesheet
    app.setStyleSheet("""
        QMainWindow {
            background-color: #f0f0f0;
        }
        QTabWidget::pane {
            border: 1px solid #c0c0c0;
            background-color: white;
        }
        QTabBar::tab {
            background-color: #e0e0e0;
            padding: 8px 16px;
            margin-right: 2px;
        }
        QTabBar::tab:selected {
            background-color: white;
        }
        QPushButton {
            background-color: #0078d4;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #106ebe;
        }
        QPushButton:pressed {
            background-color: #005a9e;
        }
        QGroupBox {
            font-weight: bold;
            border: 1px solid #c0c0c0;
            border-radius: 4px;
            margin-top: 8px;
            padding-top: 8px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 8px;
            padding: 0 4px 0 4px;
        }
        QLineEdit, QTextEdit, QSpinBox, QComboBox {
            border: 1px solid #c0c0c0;
            border-radius: 4px;
            padding: 4px;
        }
        QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, QComboBox:focus {
            border-color: #0078d4;
        }
    """)
    
    window = CertificateManager()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    # Hide console window only on Windows (after app runs, so errors are visible first)
    import platform
    try:
        if platform.system() == "Windows":
            import ctypes
            if hasattr(ctypes, 'windll'):
                try:
                    ctypes.windll.user32.ShowWindow(ctypes.windll.kernel32.GetConsoleWindow(), 0)
                except Exception:
                    pass
        main()
    except Exception as e:
        # Show error in GUI when console is hidden (e.g. double-click on Windows)
        try:
            app = QApplication(sys.argv)
            QMessageBox.critical(
                None,
                "Certificate Manager Error",
                f"Failed to start:\n\n{type(e).__name__}: {e}"
            )
            sys.exit(1)
        except Exception:
            print(f"Error: {type(e).__name__}: {e}")
            raise 