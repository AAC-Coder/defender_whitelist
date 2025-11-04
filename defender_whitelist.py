# defender_whitelist.py
import os
import sys
import subprocess
import ctypes

def is_admin():
    """Check if the script is running with administrator privileges"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception as e:
        print(f"Error checking admin rights: {e}")
        return False

def add_defender_exclusion(folder_path):
    """Add a folder to Windows Defender exclusions"""
    
    # Validate input
    if not folder_path or not folder_path.strip():
        print("Error: Folder path cannot be empty!")
        return False
    
    folder_path = folder_path.strip()
    
    if not os.path.exists(folder_path):
        print(f"Error: Folder '{folder_path}' does not exist!")
        return False
    
    # Convert to absolute path and normalize
    folder_path = os.path.abspath(folder_path)
    
    # Ensure it's a directory, not a file
    if not os.path.isdir(folder_path):
        print(f"Error: '{folder_path}' is not a directory!")
        return False
    
    try:
        # Use PowerShell to add exclusion
        ps_command = f'Add-MpPreference -ExclusionPath "{folder_path}"'
        
        result = subprocess.run(
            ["powershell", "-Command", ps_command],
            capture_output=True, 
            text=True, 
            shell=True,
            timeout=30  # Add timeout to prevent hanging
        )
        
        if result.returncode == 0:
            print(f"✅ Successfully added '{folder_path}' to Defender exclusions")
            return True
        else:
            # More detailed error reporting
            if "Access is denied" in result.stderr:
                print("❌ Access denied. Please run as Administrator.")
            elif "The operation completed successfully" in result.stderr:
                # Sometimes this command returns success in stderr
                print(f"✅ Successfully added '{folder_path}' to Defender exclusions")
                return True
            else:
                print(f"❌ PowerShell command failed: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ Operation timed out. PowerShell command took too long.")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def list_defender_exclusions():
    """List current Defender exclusions"""
    try:
        ps_command = "(Get-MpPreference).ExclusionPath"
        result = subprocess.run(
            ["powershell", "-Command", ps_command],
            capture_output=True, 
            text=True, 
            shell=True,
            timeout=15
        )
        
        if result.returncode == 0:
            exclusions = [path.strip() for path in result.stdout.split('\n') if path.strip()]
            print("📋 Current Defender Exclusions:")
            if exclusions:
                for exclusion in exclusions:
                    print(f"  - {exclusion}")
            else:
                print("  No exclusions found")
        else:
            print(f"❌ Failed to list exclusions: {result.stderr}")
            
    except subprocess.TimeoutExpired:
        print("❌ Timeout while listing exclusions")
    except Exception as e:
        print(f"Error listing exclusions: {e}")

def verify_exclusion_added(folder_path):
    """Verify the exclusion was actually added"""
    try:
        ps_command = "(Get-MpPreference).ExclusionPath"
        result = subprocess.run(
            ["powershell", "-Command", ps_command],
            capture_output=True, 
            text=True, 
            shell=True,
            timeout=15
        )
        
        if result.returncode == 0:
            exclusions = [path.strip() for path in result.stdout.split('\n') if path.strip()]
            folder_path = os.path.abspath(folder_path)
            return any(folder_path == os.path.abspath(excl) for excl in exclusions)
        return False
        
    except Exception as e:
        print(f"Error verifying exclusion: {e}")
        return False

if __name__ == "__main__":
    print("🛡️  Microsoft Defender Folder Whitelist Tool")
    print("=" * 50)
    print("⚠️  WARNING: This disables security scanning in the specified folder!")
    print("=" * 50)
    
    if not is_admin():
        print("❌ This script requires Administrator privileges!")
        print("\nHow to run as Administrator:")
        print("1. Right-click Command Prompt or PowerShell")
        print("2. Select 'Run as administrator'")
        print("3. Navigate to this script and run: python defender_whitelist.py")
        sys.exit(1)
    
    # Get folder path
    if len(sys.argv) > 1:
        folder_path = sys.argv[1]
    else:
        folder_path = input("Enter the folder path to whitelist: ").strip()
        if not folder_path:
            print("Using current directory...")
            folder_path = os.getcwd()
    
    print(f"\nTarget folder: {os.path.abspath(folder_path)}")
    
    # Show current exclusions first
    print("\nCurrent exclusions:")
    list_defender_exclusions()
    
    confirm = input(f"\nAre you sure you want to disable Defender scanning in '{folder_path}'? (yes/NO): ")
    
    if confirm.lower() == 'yes':
        print("\nAdding exclusion...")
        if add_defender_exclusion(folder_path):
            print("\nVerifying...")
            if verify_exclusion_added(folder_path):
                print("✅ Exclusion verified successfully!")
            else:
                print("⚠️  Exclusion may not have been added. Please check manually.")
            
            print("\nUpdated exclusions list:")
            list_defender_exclusions()
        else:
            print("❌ Failed to add exclusion")
    else:
        print("Operation cancelled.")
