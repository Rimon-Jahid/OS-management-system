
#!/bin/bash


printf "PID\tNAME\tUSER\tCPU\tMEMORY\tSTATUS\n"

OS_TYPE="$(uname -s)"

if [ "$OS_TYPE" = "Darwin" ]; then

    # macOS
    ps -axo pid=,comm=,user=,%cpu=,%mem=,state= |
    awk '
    BEGIN {
        OFS = "\t"
    }

    {
        pid = $1
        cpu = $(NF-2)
        memory = $(NF-1)
        status = $NF
        user = $3

        name = $2

        for (i = 4; i < NF-2; i++) {
            name = name " " $i
        }

        print pid, name, user, cpu, memory, status
    }
    '

else

    # Linux / Ubuntu
    ps -eo pid=,comm=,euser=,pcpu=,pmem=,stat= |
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

fi
