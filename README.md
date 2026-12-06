# PX4 SITL & Gazebo Sabit Kanatlı İHA — ROS 2 Otonom Kontrol Sistemi

Bu proje, **MAVSDK kullanmadan** doğrudan **ROS 2 Humble** ve **Micro XRCE-DDS** altyapısı üzerinden PX4 SITL ve Gazebo ortamındaki sabit kanatlı (`rc_cessna`) bir İHA'yı otonom olarak kontrol eden modüler yazılım sistemini içerir.

---

## Proje Özeti

* **Amaç:** Sabit kanatlı bir İHA'nın arm edilmesi, pistten otonom kalkışı (`AUTO.TAKEOFF`), 30 metre irtifada `OFFBOARD` moda geçişi ve 50 metre irtifada 4 noktalı (waypoint) dikdörtgen rota boyunca otonom uçuşunun ROS 2 node mimarisiyle gerçekleştirilmesi.
* **Altyapı:** Ubuntu 22.04 • ROS 2 Humble • PX4 SITL • Gazebo • Micro XRCE-DDS (`UDP 8888`) • Python (`rclpy`, `px4_msgs`).

---

## Depo Yapısı ve Dokümantasyon

| Bölüm | Açıklama | Dosya / Klasör |
| :--- | :--- | :--- |
| **ROS 2 Python Paketi** | `telemetry_node` ve `flight_controller` kaynak kodları | [`fixed_wing_control/`](fixed_wing_control/) |
| **Kurulum Rehberi** | ROS 2, PX4, Gazebo, Agent kurulumu ve sorun giderme | [`docs/kurulum_dokumantasyonu.md`](docs/kurulum_dokumantasyonu.md) |
| **Sistem Mimarisi** | Katmanlar arası veri akışı ve mimari diyagram | [`docs/sistem_mimarisi.md`](docs/sistem_mimarisi.md) |
| **Node ve Topic Yapısı** | Geliştirilen node'lar, `/fmu/in/*` ve `/fmu/out/*` topic detayları | [`docs/nodes_and_topics.md`](docs/nodes_and_topics.md) |
| **Teknik Rapor** | MAVSDK ve ROS 2 (uXRCE-DDS) karşılaştırması | [`docs/MAVSDK_vs_ROS2_Rapor.md`](docs/MAVSDK_vs_ROS2_Rapor.md) |

---

## Geliştirilen Node'lar ve Veri Akışı

Sistem, modülerlik gereği iki bağımsız ROS 2 Python node'una ayrılmıştır:

1. **`telemetry_node` (Subscriber — 1 Hz):**  
   `/fmu/out/vehicle_local_position(_v1)` ve `/fmu/out/vehicle_status(_v1)` topic'lerini dinleyerek uçağın `ARM` durumunu, uçuş modunu, konumunu $(N, E)$, irtifasını $(-z)$ ve hızını canlı olarak raporlar.
2. **`fixed_wing_controller` (Publisher & Subscriber — 10 Hz):**  
   `/fmu/in/offboard_control_mode`, `/fmu/in/trajectory_setpoint` ve `/fmu/in/vehicle_command` topic'leri üzerinden `INIT → TAKEOFF → OFFBOARD_MISSION` durum makinesini yöneterek otonom uçuşu yürütür.

```text
Gazebo (rc_cessna) ◄──► PX4 SITL (uORB) ◄──► Micro XRCE-DDS Agent (UDP 8888) ◄──► ROS 2 Nodes
