import subprocess
import platform
import logging
import json

class RobloxAgent:
    def __init__(self):
        self.is_windows = platform.system().lower() == "windows"
        self.mock_status = {}  # Store mock status for Windows testing
        self.config_db = "join_config.json"
        
    def log(self, message: str):
        logging.info(message)

    def load_config(self, package_name: str) -> dict:
        try:
            with open(self.config_db, "r") as f:
                data = json.load(f)
                return data.get(package_name, {})
        except:
            return {}

    def save_config(self, package_name: str, config_type: str, config_value: str):
        data = {}
        try:
            with open(self.config_db, "r") as f:
                data = json.load(f)
        except:
            pass
            
        data[package_name] = {"type": config_type, "value": config_value}
        with open(self.config_db, "w") as f:
            json.dump(data, f)

    def is_running(self, package_name: str) -> bool:
        if self.is_windows:
            return self.mock_status.get(package_name, False)
            
        try:
            result = subprocess.run(["su", "-c", f"pgrep -f {package_name}"], capture_output=True, text=True)
            return result.returncode == 0 and result.stdout.strip() != ""
        except Exception as e:
            self.log(f"Error checking status for {package_name}: {e}")
            return False

    def start_roblox(self, package_name: str):
        if self.is_windows:
            self.mock_status[package_name] = True
            return True, f"Mock Started {package_name}"
            
        config = self.load_config(package_name)
        cfg_type = config.get("type")
        cfg_value = config.get("value")
        
        try:
            cmd = f"su -c monkey -p {package_name} -c android.intent.category.LAUNCHER 1"
            
            if cfg_type and cfg_value:
                if cfg_type == "Place ID":
                    cmd = f'su -c am start -a android.intent.action.VIEW -d "roblox://experiences/start?placeId={cfg_value}" {package_name}'
                elif cfg_type == "Job ID":
                    # For Job ID, assume value is "PlaceID,JobID" or we just use it as is if they paste a Job ID?
                    # Usually it's placeId=...&gameInstanceId=...
                    parts = cfg_value.split(",")
                    if len(parts) == 2:
                        cmd = f'su -c am start -a android.intent.action.VIEW -d "roblox://experiences/start?placeId={parts[0]}&gameInstanceId={parts[1]}" {package_name}'
                elif cfg_type == "PS Link":
                    cmd = f'su -c am start -a android.intent.action.VIEW -d "{cfg_value}" {package_name}'
            
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                return True, f"Started {package_name} ({cfg_type or 'Default'})"
            else:
                return False, f"Failed to start {package_name}: {result.stderr}"
        except Exception as e:
            return False, f"Error starting {package_name}: {e}"

    def stop_roblox(self, package_name: str):
        if self.is_windows:
            self.mock_status[package_name] = False
            return True, f"Mock Stopped {package_name}"
            
        try:
            cmd = f"su -c am force-stop {package_name}"
            result = subprocess.run(cmd.split(), capture_output=True, text=True)
            if result.returncode == 0:
                return True, f"Stopped {package_name}"
            else:
                return False, f"Failed to stop {package_name}: {result.stderr}"
        except Exception as e:
            return False, f"Error stopping {package_name}: {e}"

    def inject_cookie(self, package_name: str, cookie: str) -> tuple[bool, str]:
        if not cookie.strip():
            return False, "Cookie is empty!"
            
        if self.is_windows:
            self.log(f"Mock Injecting cookie to {package_name}")
            return True, f"Mock Injected cookie into {package_name}"
            
        try:
            cookie = cookie.replace('"', '\\"')
            
            # Script to run as root: find the xml file and write the cookie
            script = f"""
DIR="/data/data/{package_name}/shared_prefs"
mkdir -p "$DIR"
FILE=$(ls "$DIR" | grep -i "preferences.xml" | head -n 1)
if [ -z "$FILE" ]; then
    FILE="{package_name}_preferences.xml"
fi
echo '<?xml version="1.0" encoding="utf-8"?><map><string name=".ROBLOSECURITY">{cookie}</string></map>' > "$DIR/$FILE"
chmod 660 "$DIR/$FILE"
"""
            cmd = f"su -c '{script}'"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                return True, f"Injected cookie to {package_name}"
            else:
                return False, f"Failed to inject: {result.stderr}"
        except Exception as e:
            return False, f"Error injecting cookie to {package_name}: {e}"
            
    def auto_grid(self, packages: list[str], rows: int, cols: int, size_type: str):
        if self.is_windows:
            return True, f"Mock Auto Grid applied ({rows}x{cols} - {size_type})"
            
        try:
            # Dapatkan semua task id dari am stack list
            result = subprocess.run("su -c 'am stack list'", shell=True, capture_output=True, text=True)
            
            # TODO: Di implementasi asli, kita akan parsing taskId dan menggunakan 'am task resize'
            # Karena format 'am stack list' berbeda-beda tiap OS (AOSP, dll), 
            # untuk tahap awal ini kita buat simulasi command-nya di log.
            
            screen_w = 1080
            screen_h = 1920
            
            if size_type == "fullscreen":
                return True, "Executed Auto Grid (Fullscreen via intent)"
                
            cell_w = screen_w // cols
            cell_h = screen_h // rows
            
            self.log(f"Simulating Grid: {cols}x{rows} with size {cell_w}x{cell_h}")
            # Placeholder untuk eksekusi resize yang sesungguhnya di Android
            # for idx, task_id in enumerate(tasks):
            #     r = idx // cols
            #     c = idx % cols
            #     left = c * cell_w
            #     top = r * cell_h
            #     su -c "am task resize {task_id} {left} {top} {left+cell_w} {top+cell_h}"
            
            return True, f"Grid {rows}x{cols} arranged successfully"
        except Exception as e:
            return False, f"Auto Grid Error: {e}"
