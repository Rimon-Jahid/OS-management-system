"""
Public interface for the Process Control module.

Other modules, including the Dashboard, should use
this file to access process management functionality.
"""

from .process_manager import get_processes, search_processes
from .process_manager import (
    get_processes,
    search_processes,
    terminate_process
)

def get_all_processes():
    """
    Retrieve all running processes.

    Returns:
        list: Process information.
    """
    return get_processes()


def find_processes(process_name):
    """
    Search running processes by name.

    Args:
        process_name (str): Name of the process.

    Returns:
        list: Matching process information.
    """
    return search_processes(process_name)

def stop_process(pid):
    """
    Request graceful termination of a process.

    Args:
        pid (int): Process ID.

    Returns:
        dict: Termination request result.
    """
    return terminate_process(pid)
