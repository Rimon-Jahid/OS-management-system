
import subprocess
import csv
import io
from pathlib import Path


SCRIPT_PATH = (
    Path(__file__).parent
    / "scripts"
    / "get_processes.sh"
)


def get_processes():
    try:
        
        result = subprocess.run(
            ["bash", str(SCRIPT_PATH)],
            capture_output=True,
            text=True,
            check=True
        )

        
        reader = csv.DictReader(
            io.StringIO(result.stdout),
            delimiter="\t"
        )

        processes = []

        for row in reader:
            processes.append({
                "pid": row["PID"].strip(),
                "name": row["NAME"].strip(),
                "user": row["USER"].strip(),
                "cpu": row["CPU"].strip(),
                "memory": row["MEMORY"].strip(),
                "status": row["STATUS"].strip()
            })

        return processes

    except subprocess.CalledProcessError as error:
        print("Bash script error:", error.stderr)
        return []

    except Exception as error:
        print("Error:", error)
        return []
