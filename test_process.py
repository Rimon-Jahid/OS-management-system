from process_management.process_management import get_processes

processes = get_processes()

print("Total Processes:", len(processes))

for process in processes[:10]:
    print(process)
