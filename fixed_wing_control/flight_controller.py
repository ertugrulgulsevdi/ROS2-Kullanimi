import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy, DurabilityPolicy
from px4_msgs.msg import (
    OffboardControlMode,
    TrajectorySetpoint,
    VehicleCommand,
    VehicleLocalPosition,
    VehicleStatus,
)
import math


class FixedWingController(Node):
    def __init__(self):
        super().__init__('fixed_wing_controller')

        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            history=HistoryPolicy.KEEP_LAST,
            depth=1
        )

        # Publishers
        self.offboard_mode_pub = self.create_publisher(
            OffboardControlMode, '/fmu/in/offboard_control_mode', qos_profile)
        self.trajectory_pub = self.create_publisher(
            TrajectorySetpoint, '/fmu/in/trajectory_setpoint', qos_profile)
        self.vehicle_cmd_pub = self.create_publisher(
            VehicleCommand, '/fmu/in/vehicle_command', qos_profile)

        # Subscribers (PX4 v1.14 ve v1.15/v1.16 _v1 topic uyumlu)
        self.create_subscription(
            VehicleLocalPosition, '/fmu/out/vehicle_local_position', self.pos_callback, qos_profile)
        self.create_subscription(
            VehicleLocalPosition, '/fmu/out/vehicle_local_position_v1', self.pos_callback, qos_profile)
        self.create_subscription(
            VehicleStatus, '/fmu/out/vehicle_status', self.status_callback, qos_profile)
        self.create_subscription(
            VehicleStatus, '/fmu/out/vehicle_status_v1', self.status_callback, qos_profile)

        self.x = 0.0
        self.y = 0.0
        self.z = 0.0
        self.arming_state = 0
        self.nav_state = 0
        self.status_received = False

        self.stage = 'INIT'
        self.tick_count = 0

        # 50m irtifada dikdortgen rota (NED: z=-50)
        self.waypoints = [
            (250.0, 0.0, -50.0),
            (250.0, 250.0, -50.0),
            (0.0, 250.0, -50.0),
            (0.0, 0.0, -50.0),
        ]
        self.wp_index = 0

        self.timer = self.create_timer(0.1, self.control_loop)  # 10 Hz
        self.get_logger().info('Sabit Kanatli Ucus Kontrol Node baslatildi.')

    def pos_callback(self, msg):
        self.x = msg.x
        self.y = msg.y
        self.z = msg.z

    def status_callback(self, msg):
        self.arming_state = msg.arming_state
        self.nav_state = msg.nav_state
        self.status_received = True

    def get_timestamp(self):
        return int(self.get_clock().now().nanoseconds / 1000)

    def publish_vehicle_command(self, command, param1=0.0, param2=0.0, param3=0.0):
        msg = VehicleCommand()
        msg.timestamp = self.get_timestamp()
        msg.command = command
        msg.param1 = float(param1)
        msg.param2 = float(param2)
        msg.param3 = float(param3)
        msg.target_system = 1
        msg.target_component = 1
        msg.source_system = 1
        msg.source_component = 1
        msg.from_external = True
        self.vehicle_cmd_pub.publish(msg)

    def publish_offboard_heartbeat(self):
        msg = OffboardControlMode()
        msg.timestamp = self.get_timestamp()
        msg.position = True
        msg.velocity = False
        msg.acceleration = False
        msg.attitude = False
        msg.body_rate = False
        self.offboard_mode_pub.publish(msg)

    def publish_trajectory_setpoint(self, x, y, z):
        msg = TrajectorySetpoint()
        msg.timestamp = self.get_timestamp()
        msg.position = [float(x), float(y), float(z)]
        msg.yaw = float('nan')
        self.trajectory_pub.publish(msg)

    def control_loop(self):
        self.publish_offboard_heartbeat()
        target_x, target_y, target_z = self.waypoints[self.wp_index]
        self.publish_trajectory_setpoint(target_x, target_y, target_z)

        self.tick_count += 1

        if self.stage == 'INIT':
            if self.arming_state == VehicleStatus.ARMING_STATE_ARMED:
                self.get_logger().info('Ucak ARM oldu! AUTO TAKEOFF modunda kalkis basliyor...')
                self.publish_vehicle_command(
                    VehicleCommand.VEHICLE_CMD_DO_SET_MODE, param1=1.0, param2=4.0, param3=2.0
                )
                self.stage = 'TAKEOFF'
            elif self.tick_count % 10 == 0:  # Her 1 saniyede bir dene
                if not self.status_received:
                    self.get_logger().warn(
                        'PX4 durum verisi henuz gelmedi! Terminal 2 (MicroXRCEAgent) acik mi?'
                    )
                else:
                    self.get_logger().info('AUTO TAKEOFF + ARM komutu gonderiliyor...')
                # Once AUTO TAKEOFF modu, ardindan ARM
                self.publish_vehicle_command(
                    VehicleCommand.VEHICLE_CMD_DO_SET_MODE, param1=1.0, param2=4.0, param3=2.0
                )
                self.publish_vehicle_command(
                    VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM, param1=1.0
                )

        elif self.stage == 'TAKEOFF':
            altitude = -self.z
            if altitude >= 30.0:
                self.get_logger().info(f'{altitude:.1f}m irtifaya ulasildi. OFFBOARD moda geciliyor!')
                self.publish_vehicle_command(
                    VehicleCommand.VEHICLE_CMD_DO_SET_MODE, param1=1.0, param2=6.0
                )
                self.stage = 'OFFBOARD_MISSION'
            elif self.tick_count % 20 == 0:
                self.get_logger().info(f'Tirmanis devam ediyor... Irtifa: {altitude:.1f}m')
                if self.nav_state != VehicleStatus.NAVIGATION_STATE_AUTO_TAKEOFF:
                    self.publish_vehicle_command(
                        VehicleCommand.VEHICLE_CMD_DO_SET_MODE, param1=1.0, param2=4.0, param3=2.0
                    )

        elif self.stage == 'OFFBOARD_MISSION':
            dist = math.hypot(target_x - self.x, target_y - self.y)
            if dist < 45.0:
                self.wp_index = (self.wp_index + 1) % len(self.waypoints)
                nx, ny, nz = self.waypoints[self.wp_index]
                self.get_logger().info(
                    f'Waypoint ulasildi! Yeni hedef -> N:{nx:.0f}m, E:{ny:.0f}m, Irtifa:{-nz:.0f}m'
                )


def main(args=None):
    rclpy.init(args=args)
    node = FixedWingController()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
