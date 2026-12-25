# Comb simulation

Gazebo Ionic worlds, server configuration, ROS sensor bridge settings and the existing Comb Rover V1 launch files. The V1 description and controller configuration are separate dependencies. The headless entry point is:

```bash
ros2 launch comb_simulation comb_empty_world.launch.py headless:=true
```

The build baseline checks installed resources. Dynamic motion, odometry and TF validation belong to the simulation phase.
