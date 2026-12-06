import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy, DurabilityPolicy
from px4_msgs.msg import VehicleLocalPosition, VehicleStatus
import math


class TelemetryNode(Node):
    def __init__(self):
        super().__init__('telemetry_node')

        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            history=HistoryPolicy.KEEP_LAST,
            depth=1
        )

        # Hem standart hem de _v1 PX4 topic'lerini dinle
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
        self.altitude = 0.0
        self.speed = 0.0
        self.arming_state = 0
        self.nav_state = 0

        self.timer = self.create_timer(1.0, self.print_telemetry)
        self.get_logger().info('Telemetri Node baslatildi. PX4 verileri dinleniyor...')

    def pos_callback(self, msg):
        self.x = msg.x
        self.y = msg.y
        self.altitude = -msg.z
        self.speed = math.sqrt(msg.vx**2 + msg.vy**2 + msg.vz**2)

    def status_callback(self, msg):
        self.arming_state = msg.arming_state
        self.nav_state = msg.nav_state

    def print_telemetry(self):
        arm_str = "ARMED" if self.arming_state == VehicleStatus.ARMING_STATE_ARMED else "DISARMED"
        self.get_logger().info(
            f"[TELEMETRI] Durum: {arm_str} | Mod(Nav): {self.nav_state} | "
            f"Konum(N,E): ({self.x:.1f}m, {self.y:.1f}m) | "
            f"Irtifa: {self.altitude:.1f}m | Hiz: {self.speed:.1f} m/s"
        )


def main(args=None):
    rclpy.init(args=args)
    node = TelemetryNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
