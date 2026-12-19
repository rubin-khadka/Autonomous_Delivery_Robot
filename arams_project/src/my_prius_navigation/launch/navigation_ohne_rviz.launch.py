#!/usr/bin/env python3


import os


from ament_index_python.packages import get_package_share_directory


from launch import LaunchDescription

from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription

from launch.launch_description_sources import PythonLaunchDescriptionSource

from launch.substitutions import LaunchConfiguration


def generate_launch_description():

    # Get the launch directory

    bringup_dir = get_package_share_directory('nav2_bringup')

    launch_dir = os.path.join(bringup_dir, 'launch')

    config_dir = os.path.join((get_package_share_directory('my_prius_navigation')), 'config')


    # Create the launch configuration variables

    use_sim_time = LaunchConfiguration('use_sim_time')

    params_file = LaunchConfiguration('params_file')

    autostart = LaunchConfiguration('autostart')



    # Declare the launch arguments

    declare_use_sim_time_cmd = DeclareLaunchArgument(

        'use_sim_time',

        default_value='True',

        description='Use simulation (Gazebo) clock if true')


    declare_params_file_cmd = DeclareLaunchArgument(

        'params_file',

        default_value=os.path.join(config_dir, 'nav2_params.yaml'),

        description='Full path to the ROS2 parameters file to use for all launched nodes')


    declare_autostart_cmd = DeclareLaunchArgument(

        'autostart', default_value='true',

        description='Automatically startup the nav2 stack')



    # Specify the actions

    nav_cmd = IncludeLaunchDescription(

        PythonLaunchDescriptionSource(os.path.join(launch_dir, 'navigation_launch.py')),

        launch_arguments={'use_sim_time': use_sim_time,

                          'params_file': params_file,

                          'autostart': autostart}.items())


    # Create the launch description and populate

    ld = LaunchDescription()


    # Declare the launch options

    ld.add_action(declare_use_sim_time_cmd)

    ld.add_action(declare_params_file_cmd)

    ld.add_action(declare_autostart_cmd)

    # Add the actions to launch all of the navigation nodes

    ld.add_action(nav_cmd)


    return ld