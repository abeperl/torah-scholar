#!/usr/bin/env python3
"""
Torah Scholar Pro - License Validation
Validates license keys against LemonSqueezy API
"""

import os
import sys
import json
import urllib.request
import urllib.error

# Configuration
LICENSE_FILE = os.path.expanduser("~/.torah-scholar-license")
VARIANT_ID = "1350890"
STORE_ID = "302758"

def load_license():
    """Load saved license key from file"""
    if os.path.exists(LICENSE_FILE):
        with open(LICENSE_FILE, 'r') as f:
            return f.read().strip()
    return None

def save_license(key):
    """Save license key to file"""
    with open(LICENSE_FILE, 'w') as f:
        f.write(key)
    os.chmod(LICENSE_FILE, 0o600)  # Secure permissions

def validate_license(license_key):
    """Validate license key against LemonSqueezy API"""
    url = "https://api.lemonsqueezy.com/v1/licenses/validate"
    
    data = json.dumps({
        "license_key": license_key,
        "instance_name": os.uname().nodename
    }).encode('utf-8')
    
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json"
        },
        method="POST"
    )
    
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            result = json.loads(response.read().decode())
            
            if result.get("valid"):
                # Check if it's for our product
                meta = result.get("meta", {})
                if str(meta.get("variant_id")) == VARIANT_ID:
                    return True, "License valid ✓"
                else:
                    return False, "License is for a different product"
            else:
                return False, result.get("error", "Invalid license key")
                
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False, "License key not found"
        return False, f"Validation error: {e.code}"
    except Exception as e:
        return False, f"Connection error: {str(e)}"

def activate_license(license_key):
    """Activate a new license key"""
    valid, message = validate_license(license_key)
    
    if valid:
        save_license(license_key)
        print(f"✅ {message}")
        print(f"   License saved to {LICENSE_FILE}")
        return True
    else:
        print(f"❌ {message}")
        return False

def check_pro():
    """Check if user has Pro license - used by other scripts"""
    key = load_license()
    if not key:
        return False
    
    valid, _ = validate_license(key)
    return valid

def main():
    if len(sys.argv) < 2:
        print("Torah Scholar Pro - License Manager")
        print("")
        print("Usage:")
        print("  torah license activate <KEY>  - Activate a license key")
        print("  torah license status          - Check license status")
        print("  torah license deactivate      - Remove license")
        print("")
        print("Purchase Pro: https://heimishtech.lemonsqueezy.com/buy/1350890")
        return
    
    command = sys.argv[1]
    
    if command == "activate" and len(sys.argv) > 2:
        activate_license(sys.argv[2])
        
    elif command == "status":
        key = load_license()
        if key:
            valid, message = validate_license(key)
            if valid:
                print(f"✅ Torah Scholar Pro - Active")
                print(f"   License: {key[:8]}...{key[-4:]}")
            else:
                print(f"⚠️  License invalid: {message}")
        else:
            print("📦 Torah Scholar Free")
            print("   Upgrade to Pro: https://heimishtech.lemonsqueezy.com/buy/1350890")
            
    elif command == "deactivate":
        if os.path.exists(LICENSE_FILE):
            os.remove(LICENSE_FILE)
            print("License removed")
        else:
            print("No license found")
            
    else:
        print(f"Unknown command: {command}")

if __name__ == "__main__":
    main()
