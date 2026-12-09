
#!/bin/bash

OS=$(uname)

if [ "$OS" = "Linux" ]; then

    if [ "$1" = "status" ]; then
        if [ -z "$2" ]; then
            echo "Please enter a service name"
        else
            systemctl status "$2" --no-pager
        fi
    else
        echo "Operating System: Ubuntu"
        echo "----------------------------"
        echo "Available Services:"
        systemctl list-units --type=service --all --no-pager
    fi

elif [ "$OS" = "Darwin" ]; then

    if [ "$1" = "status" ]; then
        if [ -z "$2" ]; then
            echo "Please enter a service name"
        else
            launchctl list | grep "$2"
        fi
    else
        echo "Operating System: macOS"
        echo "----------------------------"
        echo "Available Services:"
        launchctl list
    fi

else
    echo "Unsupported Operating System"
fi

