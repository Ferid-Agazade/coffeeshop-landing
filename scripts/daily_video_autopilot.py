import subprocess
import sys
import os

script = os.path.join(r"C:\Users\Fuad\Desktop\Coffeeshop landing", "scripts", "auto_publisher_4x.py")
subprocess.run([sys.executable, script], check=True)
