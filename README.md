# Comb Simulation

Gazebo simulation of the Comb Rover. Not needed on the robot computer.

## Usage

```bash
ros2 launch comb_simulation comb_simple_world.launch.py
ros2 launch comb_simulation comb_empty_world.launch.py headless:=true
```

The `comb_robot` dev container clones and builds this repository.

## Files

- **launch/**: Empty and simple world launch files, and robot spawning
- **media/worlds/**: World files
- **config/sensor_bridge.yaml**: Gazebo to ROS topic bridge
- **config/server.config**: Gazebo server configuration
