# Comb Simulation

Gazebo simulation of the Comb Rover. Not needed on the robot computer.

## Usage

```bash
ros2 launch comb_simulation sim.launch.py
ros2 launch comb_simulation sim.launch.py world:=empty gui:=false
ros2 launch comb_simulation sim.launch.py rviz:=true
```

To drive through CAN and the simulated IO board, as on the robot:

```bash
bash comb_robot/scripts/setup.sh can   # once after every container start
ros2 launch comb_simulation sim.launch.py can_interface:=vcan0
```

The `comb_robot` dev container clones and builds this repository.

## Files

- **launch/sim.launch.py**: Starts Gazebo, the robot and the controllers
- **urdf/robot_gz.urdf.xacro**: Adds the Gazebo sensors and wheel contact to the robot model
- **config/**: Sensor bridge and simulation settings

The worlds come from `sbrobotics_worlds` in [sbrobotics_simulation](https://github.com/SupersonicBeeRobotics/sbrobotics_simulation).
