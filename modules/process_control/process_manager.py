
import subprocess
from pathlib import Path


# Locate the Bash script relative to this Python file.
SCRIPT_PATH = (
    Path(__file__).resolve().parent
    / "scripts"
    / "list_processes.sh"
)

SEARCH_SCRIPT_PATH = (
    Path(__file__).resolve().parent
    / "scripts"
    / "search_process.sh"
)

TERMINATE_SCRIPT_PATH = (
    Path(__file__).resolve().parent
    / "scripts"
    / "terminate_process.sh"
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

def search_processes(process_name):
    """
    Search running processes by process name using the Bash script.

    Args:
        process_name (str): Process name to search for.

    Returns:
        list: A list of matching process dictionaries.
    """

    if not isinstance(process_name, str) or not process_name.strip():
        raise ValueError("Process name cannot be empty.")

    try:
        result = subprocess.run(
            ["bash", str(SEARCH_SCRIPT_PATH), process_name.strip()],
            capture_output=True,
            text=True,
            check=True,
            timeout=15
        )

        processes = []

        for line in result.stdout.splitlines():

            if line.strip().startswith("PID"):
                continue

            if not line.strip():
                continue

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
        raise RuntimeError("Process search script timed out.")

    except subprocess.CalledProcessError as error:
        raise RuntimeError(
            f"Process search failed: {error.stderr}"
        )

    except (ValueError, OSError) as error:
        raise RuntimeError(
            f"Unable to search processes: {error}"
        )

def terminate_process(pid):
    """
    Request graceful termination of a process using SIGTERM.

    Args:
        pid (int): Process ID to terminate.

    Returns:
        dict: Result containing PID, success status, and message.

    Raises:
        ValueError: If PID is invalid.
        RuntimeError: If the termination request fails.
    """

    # Validate PID.
    if isinstance(pid, bool) or not isinstance(pid, int) or pid <= 0:
        raise ValueError("PID must be a positive integer.")

    try:
        result = subprocess.run(
            ["bash", str(TERMINATE_SCRIPT_PATH), str(pid)],
            capture_output=True,
            text=True,
            timeout=15
        )

        if result.returncode != 0:
            error_message = result.stderr.strip()

            raise RuntimeError(
                error_message or "Process termination request failed."
            )

        return {
            "pid": pid,
            "success": True,
            "message": result.stdout.strip()
        }

    except subprocess.TimeoutExpired:
        raise RuntimeError("Process termination script timed out.")

    except OSError as error:
        raise RuntimeError(
            f"Unable to execute termination script: {error}"
        )
