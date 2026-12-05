
#!/bin/bash

printf "PID\tNAME\tUSER\tCPU\tMEMORY\tSTATUS\n"

ps -eo pid=,comm=,euser:32=,pcpu=,pmem=,stat= --sort=-pcpu |
awk '
BEGIN {
    OFS = "\t"
}

{
    pid = $1
    name = $2
    user = $3
    cpu = $4
    memory = $5
    status = $6

    print pid, name, user, cpu, memory, status
}
'

