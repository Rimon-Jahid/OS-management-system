"""
Public interface for the Process Control module.

Other modules, including the Dashboard, should use
this file to access process management functionality.
"""

from .process_manager import (
    get_processes,
    search_processes,
    terminate_process,
    get_process_details,
    monitor_process,
    suspend_process,
    resume_process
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

def get_process_info(pid):
    """
    Retrieve detailed information about a process.

    Args:
        pid (int): Process ID.

    Returns:
        dict: Detailed process information.
    """
    return get_process_details(pid)

def monitor_process_usage(pid, interval=1):
    """
    Monitor CPU and memory usage of a process.

    Args:
        pid (int): Process ID.
        interval (int): Sampling interval in seconds.

    Returns:
        dict: Process resource usage information.
    """
    return monitor_process(pid, interval)

def suspend_process_by_id(pid):
    """
    Suspend a process.

    Args:
        pid (int): Process ID.

    Returns:
        dict: Suspension result.
    """
    return suspend_process(pid)


def resume_process_by_id(pid):
    """
    Resume a suspended process.

    Args:
        pid (int): Process ID.

    Returns:
        dict: Resumption result.
    """
    return resume_process(pid)
