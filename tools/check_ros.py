"""Exercise the installed launch file in an isolated ROS domain."""

import math
import os
import signal
import subprocess
import time

import rclpy
from nav_msgs.msg import Odometry
from rosgraph_msgs.msg import Clock
from sensor_msgs.msg import JointState
from std_msgs.msg import Float32MultiArray, Float64


def main():
    os.environ["ROS_DOMAIN_ID"] = "97"
    os.environ["ROS_LOCALHOST_ONLY"] = "1"
    rclpy.init()
    node = rclpy.create_node("climb_probe")
    clock = node.create_publisher(Clock, "/ares/env/clock", 1)
    odom = node.create_publisher(Odometry, "/ares/br/chassis/odom", 1)
    joints = node.create_publisher(JointState, "/ares/br/joint/states", 1)
    beams = node.create_publisher(Float32MultiArray, "/ares/br/bt08m/distance", 1)
    targets = {}
    velocities = []
    node.create_subscription(Float32MultiArray, "/ares/br/chassis/vel",
                             lambda msg: velocities.append(list(msg.data)), 1)
    for name in ("joint1", "joint4", "joint13"):
        node.create_subscription(Float64, f"/ares/br/{name}/cmd_pos",
                                 lambda msg, key=name: targets.update({key: msg.data}), 1)
    pose = Odometry()
    pose.pose.pose.position.x = -2.3
    pose.pose.pose.orientation.w = pose.pose.pose.orientation.z = math.sqrt(0.5)
    state = JointState(name=["joint13", "joint4", "joint3", "joint2", "joint1"],
                       position=[0.0, 0.34, 0.34, 0.34, 0.34])
    process = subprocess.Popen(["ros2", "launch", "ares_stair_climb", "stair_climb.launch.py"],
                               start_new_session=True)
    try:
        deadline = time.monotonic() + 20
        tick = 0
        while time.monotonic() < deadline and process.poll() is None:
            tick += 1
            stamp = Clock()
            stamp.clock.sec, stamp.clock.nanosec = divmod(tick * 20_000_000, 10**9)
            odom.publish(pose)
            beams.publish(Float32MultiArray(data=[0.08] * 8))
            joints.publish(state)
            clock.publish(stamp)
            end = time.monotonic() + 0.01
            while time.monotonic() < end:
                rclpy.spin_once(node, timeout_sec=0.001)
            if targets.get("joint13", 0.0) <= -0.085:
                state.position[0] = targets["joint13"]
            if all(targets.get(j, 1.0) < 0.33 for j in ("joint1", "joint4")):
                assert state.position[0] <= -0.085
                assert velocities and all(v == [0.0, 0.0, 0.0] for v in velocities[-5:])
                print("ROS check passed", targets)
                return
        raise RuntimeError(f"No right-leg retraction after extension: {targets}")
    finally:
        if process.poll() is None:
            process.send_signal(signal.SIGINT)
        process.wait(timeout=12)
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
