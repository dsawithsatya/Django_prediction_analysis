import os
import time
import shutil
import sys

filepath = r"Dataset\Dataset.csv"
temp_path = r"Dataset\Dataset_temp.csv"
backup_path = r"Dataset\Dataset.bak"

# Wait longer for OneDrive to release lock
print("Waiting for file lock to be released...")
time.sleep(5)

for attempt in range(10):
    try:
        print(f"Attempt {attempt + 1}/10...")
        
        # Read the file with explicit encoding
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print(f"Read {len(content)} bytes from file")
        
        # Replace years
        new_content = content.replace(',2014,', ',2026,')
        print(f"Replaced {content.count(',2014,')} occurrences")
        
        # Write to temp file
        with open(temp_path, 'w', encoding='utf-8', newline='') as f:
            f.write(new_content)
        
        print("Created temp file, attempting to replace...")
        
        # Create backup
        if os.path.exists(filepath):
            shutil.copy2(filepath, backup_path)
            os.remove(filepath)
        
        # Move temp to original
        shutil.move(temp_path, filepath)
        
        print("SUCCESS: Dataset updated!")
        
        # Verify
        with open(filepath, 'r') as f:
            lines = f.readlines()
            if ',2026,' in lines[1]:
                print(f"Verification PASSED: Year updated to 2026")
            else:
                print(f"View: {lines[1][:80]}")
        break
        
    except PermissionError as e:
        print(f"PermissionError: {e}")
        if attempt < 9:
            wait_secs = 3 + (attempt * 2)
            print(f"Waiting {wait_secs} seconds before retry...")
            time.sleep(wait_secs)
        else:
            print("Failed after all retries")
            sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
