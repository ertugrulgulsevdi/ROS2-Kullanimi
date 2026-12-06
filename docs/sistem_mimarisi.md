## Sistem Mimarisi

```mermaid
flowchart TB
    subgraph L1["1. Simülasyon Katmanı (Terminal 1)"]
        GZ["Gazebo Simülasyonu<br/>(rc_cessna Sabit Kanatlı İHA)<br/>• Fizik & Aerodinamik<br/>• Sanal Sensörler (IMU, GPS, Baro)"]
    end

    subgraph L2["2. Otopilot Katmanı (Terminal 1)"]
        PX4["PX4 SITL<br/>• Uçuş Kontrolcüleri (uORB)<br/>• uXRCE-DDS Client"]
    end

    subgraph L3["3. Haberleşme Köprüsü (Terminal 2)"]
        AGENT["Micro XRCE-DDS Agent<br/>(UDP Port: 8888)<br/>• uORB ↔ ROS 2 DDS Dönüşümü"]
    end

    subgraph L4["4. ROS 2 Uygulama Katmanı (fixed_wing_control)"]
        TEL["telemetry_node (Terminal 3)<br/>• Subscriber (1 Hz)<br/>• Canlı Konum, İrtifa, Hız & Mod İzleme"]
        FC["fixed_wing_controller (Terminal 4)<br/>• Publisher + Subscriber (10 Hz)<br/>• Durum Makinesi: INIT → TAKEOFF → OFFBOARD"]
    end

    GZ <-->|"Sensör Verileri / Aktüatör Komutları"| PX4
    PX4 <-->|"XRCE-DDS (UDP 8888)"| AGENT
    AGENT -->|"/fmu/out/vehicle_local_position(_v1)<br/>/fmu/out/vehicle_status(_v1)"| TEL
    AGENT -->|"/fmu/out/vehicle_local_position(_v1)<br/>/fmu/out/vehicle_status(_v1)"| FC
    FC -->|"/fmu/in/offboard_control_mode<br/>/fmu/in/trajectory_setpoint<br/>/fmu/in/vehicle_command"| AGENT
```
