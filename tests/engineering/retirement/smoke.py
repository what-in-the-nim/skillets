import subprocess
import sys


if __name__ == "__main__":
    subprocess.run([sys.executable, "export.py", "--packed", "3", "5"], check=True)
