#!/bin/bash

alias wss="source /home/ubuntu/wheelchair_lite/install/setup.bash && echo \"Sourced RRC Data workspace.\""
alias wsb="cd /home/ubuntu/wheelchair_lite && colcon build --symlink-install --cmake-args -DCMAKE_EXPORT_COMPILE_COMMANDS=ON && wss"
alias wsd="rm -rf /home/ubuntu/wheelchair_lite/build /home/ubuntu/wheelchair_lite/install /home/ubuntu/wheelchair_lite/log && echo \"Deleted build, install, and log directories.\""