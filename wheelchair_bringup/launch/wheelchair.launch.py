from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    RegisterEventHandler,
)
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit, OnProcessStart
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import (
    Command,
    FindExecutable,
    LaunchConfiguration,
    PathJoinSubstitution,
)
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    launch_arguments = [
        DeclareLaunchArgument(
            "use_joy",
            default_value="True",
            description="Use joystick control",
        ),
        DeclareLaunchArgument(
            "use_rviz",
            default_value="False",
            description="Launch RViz2",
        ),
    ]

    use_joy = LaunchConfiguration("use_joy")
    use_rviz = LaunchConfiguration("use_rviz")

    # ROBOT DESCRIPTION
    robot_description = {
        "robot_description": ParameterValue(
            Command(
                [
                    PathJoinSubstitution([FindExecutable(name="xacro")]),
                    " ",
                    PathJoinSubstitution(
                        [FindPackageShare("wheelchair_bringup"), "urdf", "wheelchair.urdf.xacro"]
                    ),
                ]
            ),
            value_type=str,
        )
    }

    # ROBOT STATE PUBLISHER
    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="screen",
        parameters=[robot_description],
    )

    # CONTROLLER MANAGER NODE
    ros2_control = Node(
        package="controller_manager",
        executable="ros2_control_node",
        parameters=[
            robot_description,
            PathJoinSubstitution(
                [FindPackageShare("wheelchair_bringup"), "config", "wheelchair_controller.yaml"]
            ),
        ],
        remappings=[
            ("/wheelchair_base_controller/cmd_vel", "/cmd_vel"),
            ("/wheelchair_base_controller/odom", "/odom"),
        ],
        output="screen",
    )

    # JOINT STATE BROADCASTER
    joint_state_broadcaster_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=[
            "joint_state_broadcaster",
            "--controller-manager",
            "/controller_manager",
        ],
        output="screen",
    )

    # WHEELCHAIR CONTROLLER
    robot_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=[
            "wheelchair_base_controller",
            "--controller-manager",
            "/controller_manager",
        ],
        output="screen",
    )

    # JOYSTICK TELEOP
    joystick = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [FindPackageShare("wheelchair_bringup"), "launch", "wheelchair_teleop.launch.py"]
            )
        ),
        condition=IfCondition(use_joy),
    )

    # delay start of joint_state_broadcaster_spawner after robot_state_publisher
    delay_joint_state_broadcaster_spawner = RegisterEventHandler(
        event_handler=OnProcessStart(
            target_action=robot_state_publisher,
            on_start=[joint_state_broadcaster_spawner],
        )
    )

    # delay start of robot_controller_spawner after joint_state_broadcaster_spawner
    delay_robot_controller_spawner = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=joint_state_broadcaster_spawner,
            on_exit=[robot_controller_spawner],
        )
    )

    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="log",
        arguments=[
            "-d",
            PathJoinSubstitution(
                [FindPackageShare("wheelchair_bringup"), "rviz", "default.rviz"]
            ),
        ],
        condition=IfCondition(use_rviz),
    )

    nodes = [
        robot_state_publisher,
        ros2_control,
        joystick,
        delay_joint_state_broadcaster_spawner,
        delay_robot_controller_spawner,
        rviz_node,
    ]

    return LaunchDescription(launch_arguments + nodes)