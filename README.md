# ares_stair_climb

ROS 2 Humble / Jazzy 单包控制器，负责 BR 从红方黄色中转台进入 L1，再侧向登上 L2。伸缩腿先到位，停车收右腿，横移后停车收左腿。斜坡调平和定位由外部完成。

## 安装

在仓库根目录使用 ROS 系统 Python，预先安装 ROS 2、colcon 和 rosdep。Jazzy 环境把下面的 humble 换成 jazzy。

```bash
source /opt/ros/humble/setup.bash
./scripts/setup.sh
source install/setup.bash
```

已安装依赖时可用 `./scripts/setup.sh --build-only`。脚本只构建，不启动控制器。

## 启动

机器人应停在中转台中心附近，车头朝西。先关闭坡道调平节点，确认关节位置反馈包含 joint1–4 和 joint13，且底盘与关节指令由本节点独占。启动后会自动运动。

```bash
ros2 launch ares_stair_climb stair_climb.launch.py
```

默认使用安装目录中的 ROS 参数文件和 `/ares/env/clock`。指定其他配置可追加 `config:=/绝对路径/stair_climb.yaml`。修改 YAML 后重启节点，非符号链接安装还需重新构建。使用系统时间时追加 `use_sim_time:=false`。

[接口、配置与验证](docs/controller.md)
