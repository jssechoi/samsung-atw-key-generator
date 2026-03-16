#!/usr/bin/env python3
"""
Certificate generation test script
"""

import os
import subprocess
import tempfile
import sys

def test_openssl_installation():
    """Check OpenSSL installation"""
    try:
        result = subprocess.run(["openssl", "version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ OpenSSL check: {result.stdout.strip()}")
            return True
        else:
            print("❌ OpenSSL is not installed.")
            return False
    except FileNotFoundError:
        print("❌ OpenSSL is not installed.")
        return False

def test_private_key_generation():
    """Test private key generation"""
    try:
        with tempfile.NamedTemporaryFile(suffix='.key', delete=False) as temp_key:
            key_file = temp_key.name
        
        # Generate 2048-bit RSA key
        cmd = ["openssl", "genpkey", "-out", key_file, "-algorithm", "RSA", 
               "-pkeyopt", "rsa_keygen_bits:2048"]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0 and os.path.exists(key_file):
            print("✅ Private key generation test passed")
            os.unlink(key_file)  # Remove temp file
            return True
        else:
            print(f"❌ Private key generation test failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Private key generation test error: {str(e)}")
        return False

def test_csr_generation():
    """Test CSR generation"""
    try:
        with tempfile.NamedTemporaryFile(suffix='.key', delete=False) as temp_key:
            key_file = temp_key.name
        with tempfile.NamedTemporaryFile(suffix='.csr', delete=False) as temp_csr:
            csr_file = temp_csr.name
        
        # Generate key first
        key_cmd = ["openssl", "genpkey", "-out", key_file, "-algorithm", "RSA", 
                   "-pkeyopt", "rsa_keygen_bits:2048"]
        
        key_result = subprocess.run(key_cmd, capture_output=True, text=True)
        
        if key_result.returncode != 0:
            print("❌ Key generation failed")
            return False
        
        # Generate CSR
        csr_cmd = ["openssl", "req", "-out", csr_file, "-key", key_file, "-new", "-sha256"]
        
        # Write CSR info to temp config file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as config_file:
            config_content = """[req]
distinguished_name = req_distinguished_name
req_extensions = v3_req
prompt = no

[req_distinguished_name]
C = KR
ST = Seoul
L = Sample City
O = Sample Company
OU = Sample Section
CN = test.domain.com
emailAddress = test@example.com

[v3_req]
keyUsage = keyEncipherment, dataEncipherment
extendedKeyUsage = serverAuth
subjectAltName = @alt_names

[alt_names]
DNS.1 = test.domain.com
"""
            config_file.write(config_content)
            config_file_path = config_file.name
        
        csr_cmd.extend(["-config", config_file_path])
        
        csr_result = subprocess.run(csr_cmd, capture_output=True, text=True)
        
        # Remove temp files
        os.unlink(config_file_path)
        os.unlink(key_file)
        
        if csr_result.returncode == 0 and os.path.exists(csr_file):
            print("✅ CSR generation test passed")
            os.unlink(csr_file)  # Remove temp file
            return True
        else:
            print(f"❌ CSR generation test failed: {csr_result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ CSR generation test error: {str(e)}")
        return False

def test_self_signed_certificate():
    """Test self-signed certificate generation"""
    try:
        with tempfile.NamedTemporaryFile(suffix='.crt', delete=False) as temp_cert:
            cert_file = temp_cert.name
        
        # Generate self-signed certificate
        cert_cmd = ["openssl", "req", "-x509", "-newkey", "rsa:2048", 
                   "-keyout", "temp_key.key", "-out", cert_file, "-days", "365", 
                   "-nodes", "-sha256"]
        
        # Write certificate info to temp config file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as config_file:
            config_content = """[req]
distinguished_name = req_distinguished_name
req_extensions = v3_req
prompt = no

[req_distinguished_name]
C = KR
ST = Seoul
L = Sample City
O = Sample Company
OU = Sample Section
CN = test.domain.com
emailAddress = test@example.com

[v3_req]
keyUsage = keyEncipherment, dataEncipherment
extendedKeyUsage = serverAuth
subjectAltName = @alt_names

[alt_names]
DNS.1 = test.domain.com
"""
            config_file.write(config_content)
            config_file_path = config_file.name
        
        cert_cmd.extend(["-config", config_file_path])
        
        cert_result = subprocess.run(cert_cmd, capture_output=True, text=True)
        
        # Remove temp files
        os.unlink(config_file_path)
        if os.path.exists("temp_key.key"):
            os.unlink("temp_key.key")
        
        if cert_result.returncode == 0 and os.path.exists(cert_file):
            print("✅ Self-signed certificate generation test passed")
            os.unlink(cert_file)  # Remove temp file
            return True
        else:
            print(f"❌ Self-signed certificate generation test failed: {cert_result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Self-signed certificate generation test error: {str(e)}")
        return False

def main():
    """Main test runner"""
    print("🔒 Security Certificate Manager test suite")
    print("=" * 50)
    
    tests = [
        ("OpenSSL installation", test_openssl_installation),
        ("Private key generation", test_private_key_generation),
        ("CSR generation", test_csr_generation),
        ("Self-signed certificate generation", test_self_signed_certificate),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 Running {test_name}...")
        if test_func():
            passed += 1
        else:
            print(f"❌ {test_name} failed")
    
    print("\n" + "=" * 50)
    print(f"📊 Result: {passed}/{total} passed")
    
    if passed == total:
        print("🎉 All tests passed!")
        print("✅ Application is ready to run.")
        return True
    else:
        print("⚠️  Some tests failed.")
        print("🔧 Please check OpenSSL installation and configuration.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
