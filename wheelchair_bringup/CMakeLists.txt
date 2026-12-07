cmake_minimum_required(VERSION 3.8)
project(wheelchair_bringup)

find_package(ament_cmake REQUIRED)

install(DIRECTORY
  launch
  config
  rviz
  urdf
  meshes
  DESTINATION share/${PROJECT_NAME}
)

install(PROGRAMS
  scripts/invert_lidar.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()