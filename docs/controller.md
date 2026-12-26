# 控制与部署

## 模块和配置

`ares_stair_climb/fsm.py` 只处理观测和动作。`stair_climb_node.py` 负责 ROS 参数、消息、50 Hz 控制循环和位置指令限速。启动文件加载包内 `config/stair_climb.yaml` 或 `config` 指定的完整参数文件，节点名保持为 `ares_stair_climb`。算法参数均为浮点数，单位为米、秒、弧度及相应速率。原 entry_y 和 entry_yaw 仅描述初始位姿，不参与控制，已从配置移除。

使用场地坐标，东为 +x，北为 +y，逆时针偏航为正。推荐从 (-3.50, -1.30) m、偏航 π 起步。经西侧缺口进入 L1 后向北对准，右侧测距触发停车。按以下顺序执行。

1. LIFT 四腿伸至 lift_height。EXTEND 保持高度，joint13 向右伸至 extension_target，误差进入 extension_tol 且四腿到位才继续。限速共用 leg_rate。无需支撑力、接触真值或微降。
2. RIGHT 停车收 joint1、joint4，目标为 lift_height 减 step_height，需落在关节行程 [0, 0.36] m 内。四腿误差均不超过 leg_tol 才开始 CROSS 横移。
3. 左光电门检测到台面后进入 LEFT 停车收 joint2、joint3。FINAL 在左光电门有效时按场地 x 位移补足 final_margin，使轮子落台。保留 joint13 位置目标。
4. 接近、伸出、横移和末段受 move_timeout 限制。接近至末段监测横滚和俯仰，超过 max_tilt 则中止。中止后先排查姿态及反馈，再复位重启。

## ROS 接口

除时钟外，以下话题均使用 reliable、volatile、keep last 1。仿真时间由 ROS TimeSource 按时钟 QoS 订阅，默认把 /clock 映射至 /ares/env/clock。旧仿真可传 `clock_topic:=/clock`。实机使用定位和编码器反馈，不依赖仿真真值。

|方向|话题|消息类型|约定|
|---|---|---|---|
|订阅|/ares/env/clock|rosgraph_msgs/Clock|仿真时间，秒和纳秒，best effort、volatile、深度 1|
|订阅|/ares/br/chassis/odom|nav_msgs/Odometry|场地系位置 m，姿态四元数 xyzw|
|订阅|/ares/br/bt08m/distance|std_msgs/Float32MultiArray|8 路 m，索引 6、7 朝右，−1 无回波|
|订阅|/ares/br/photogate|std_msgs/UInt8MultiArray|前、左、后、右，0 有台面，1 悬空|
|订阅|/ares/br/joint/states|sensor_msgs/JointState|按 name 查 position，五个滑动关节单位 m|
|发布|/ares/br/chassis/vel|std_msgs/Float32MultiArray|车体系前向、左向、逆时针角速度，m/s、m/s、rad/s|
|发布|/ares/br/joint{1,2,3,4,13}/cmd_pos|std_msgs/Float64|位置 m，1–4 依次为右前、左前、左后、右后，13 右伸为负|

若仿真使用门控速度输入，追加 `chassis_vel_topic:=/ares/br/chassis/level_vel`。仿真适配器须实现上述指令、保持最后位置目标、收到升降指令时释放对应腿锁。已有 MuJoCo 测试将四腿力限设为 ±200 N。控制器不启动仿真或调平服务。

## 验证

在仓库根目录构建并加载环境后运行以下命令。探针在本机 ROS 域 97 发布模拟传感器数据，运行前确保该域没有机器人或其他控制节点。

```bash
colcon test --packages-select ares_stair_climb
colcon test-result --verbose
python3 tools/check_ros.py
```

单测覆盖状态转换、限速、倾角和超时。探针启动安装后的节点，检查时钟映射、关节反馈、伸出指令和右腿收起时的停车指令。在 Humble 和 Jazzy 各自的独立环境安装依赖后，运行 `./scripts/verify.sh` 可依次构建、执行单测和探针。当前已验证 Humble，Jazzy 待验证。独立 MuJoCo 回放只验证控制逻辑与动力学，不覆盖仿真 ROS 桥、斜坡段或真实设备。
