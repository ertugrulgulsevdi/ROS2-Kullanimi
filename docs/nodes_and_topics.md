# Geliştirilen Node'lar ve Topic'ler

## 1. `telemetry_node` (Subscriber)
* `/fmu/out/vehicle_local_position` — Konum (x, y), irtifa (-z) ve 3 eksenli hız büyüklüğünü okur.
* `/fmu/out/vehicle_local_position_v1` — Konum (x, y), irtifa (-z) ve 3 eksenli hız büyüklüğünü okur.
* `/fmu/out/vehicle_status` — Uçağın ARMED/DISARMED durumunu ve aktif uçuş modunu okur.
* `/fmu/out/vehicle_status_v1` — Uçağın ARMED/DISARMED durumunu ve aktif uçuş modunu okur.

## 2. `fixed_wing_controller` (Publisher & Subscriber)

### Yayınladığı Topic'ler (Publishers)
* `/fmu/in/offboard_control_mode` — Offboard modunun aktif kalması için pozisyon kontrolü tabanlı heartbeat sinyali gönderir.
* `/fmu/in/trajectory_setpoint` — NED koordinat sisteminde hedef (x, y, z) waypoint konumlarını yayınlar.
* `/fmu/in/vehicle_command` — ARM ve uçuş modu değiştirme (`AUTO.TAKEOFF` / `OFFBOARD`) komutlarını gönderir.

### Dinlediği Topic'ler (Subscribers)
* `/fmu/out/vehicle_local_position` — 30 m geçiş irtifasını ve hedef waypoint'e olan mesafeyi takip eder.
* `/fmu/out/vehicle_local_position_v1` — 30 m geçiş irtifasını ve hedef waypoint'e olan mesafeyi takip eder.
* `/fmu/out/vehicle_status` — Uçağın arm olduğunu ve doğru moda geçtiğini doğrular.
* `/fmu/out/vehicle_status_v1` — Uçağın arm olduğunu ve doğru moda geçtiğini doğrular.
