
import subprocess
from pathlib import Path


# Locate the Bash script relative to this Python file.
SCRIPT_PATH = (
    Path(__file__).resolve().parent
    / "scripts"
    / "list_processes.sh"
)


def get_processes():
    """
    Retrieve process information by executing the Bash script.

    Returns:
        list: A list of dictionaries containing process information.
    """

    try:
        result = subprocess.run(
            ["bash", str(SCRIPT_PATH)],
            capture_output=True,
            text=True,
            check=True,
            timeout=15
        )

        processes = []

        for line in result.stdout.splitlines():

            # Skip the column header.
            if line.strip().startswith("PID"):
                continue

            if not line.strip():
                continue

            # Split into seven fields.
            # maxsplit=6 preserves spaces in the command name.
            fields = line.split(maxsplit=6)

            if len(fields) != 7:
                continue

            pid, ppid, user, status, cpu, memory, command = fields

            process = {
                "pid": int(pid),
                "ppid": int(ppid),
                "user": user,
                "status": status,
                "cpu_percent": float(cpu),
                "memory_percent": float(memory),
                "command": command
            }

            processes.append(process)

        return processes

    except subprocess.TimeoutExpired:
        raise RuntimeError("Process listing script timed out.")

    except subprocess.CalledProcessError as error:
        raise RuntimeError(
            f"Process listing failed: {error.stderr}"
        )

    except (ValueError, OSError) as error:
        raise RuntimeError(
            f"Unable to retrieve process information: {error}"
        )
