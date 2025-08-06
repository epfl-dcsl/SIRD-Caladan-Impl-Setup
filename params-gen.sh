#!/bin/bash

# Specify the file containing the `servers` variable like this
# servers=(
#   amd107
#   amd112
#   amd122
# )

servers_file="path/to/remotes-list.sh"

# Check if the file exists
if [ ! -f "$servers_file" ]; then
  echo "Error: File '$servers_file' not found!"
  exit 1
fi

# Source the file to load the `servers` variable
source "$servers_file"

# Check if the `servers` variable is defined
if [ -z "${servers[*]}" ]; then
  echo "Error: 'servers' variable not found in $servers_file!"
  exit 1
fi

# Convert the array to a quoted CSV format
printf "\"%s\"" "${servers[0]}"
for server in "${servers[@]:1}"; do
  printf ",\"%s\"" "$server"
done
echo
