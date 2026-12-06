# MAVSDK vs ROS 2 (uXRCE-DDS) — Temel Mantık Özeti

> **Temel Fark:** **MAVSDK**, İHA'ya dışarıdan emir veren bir **komuta arayüzüdür**; **ROS 2** ise İHA'yı sensörler, yapay zekâ ve kontrol algoritmalarıyla birlikte tek bir bütün olarak yöneten bir **robotik sinir sistemidir**.

---

## 1. MAVSDK Mantığı: 
Arkasında **MAVLink** protokolünü kullanır. Amacı karmaşıklığı gizleyip geliştiriciye hazır üst seviye komutlar (`arm()`, `takeoff()`, `goto_location()`) sunmaktır.

* **Nasıl konuşur?** PX4 içindeki veriler önce MAVLink paketlerine çevrilir, ardından MAVSDK üzerinden koda ulaşır.
* **Ne zaman mantıklıdır?** Tek bir Python betiğiyle hızlıca kalkış yaptırmak, basit waypoint görevleri koşmak veya yer kontrol istasyonu (GCS) geliştirmek için en pratik yöntemdir.
* **Sınırı nedir?** Kamera, LiDAR, engel sakınma veya görüntü işleme gibi bileşenler eklendiğinde aradaki veri akışını sıfırdan manuel kurmak gerekir.

---

## 2. ROS 2 (uXRCE-DDS) Mantığı: 
Uçuşu tek bir kod bloğu olarak değil, birbiriyle haberleşen bağımsız düğümler (**node**) ağı olarak ele alır.

* **Nasıl konuşur?** Arada MAVLink çevirisi yoktur. PX4'ün dahili mesajlaşma sistemi (**uORB**), **uXRCE-DDS** köprüsüyle doğrudan ROS 2 topic'lerine aktarılır. PX4, ağın doğal bir üyesi gibi çalışır.
* **Ne zaman mantıklıdır?** Gerçek ve genişletilebilir otonomi hedeflendiğinde. Telemetri ve uçuş kontrol düğümleri birbirinden bağımsızdır; sisteme yeni bir kamera veya yapay zekâ düğümü mevcut kodu bozmadan doğrudan eklenebilir.
* **Avantajları nelerdir?** Düşük gecikme, özelleştirilebilir veri akış kuralları (QoS) ve hazır robotik ekosistemi (OpenCV, SLAM, Nav2, RViz2, `rosbag2`).

---

## HKarşılaştırma

| Kriter | MAVSDK | ROS 2 + uXRCE-DDS |
| :--- | :--- | :--- |
| **Temel Protokol** | MAVLink | DDS / RTPS (Doğrudan uORB köprüsü) |
| **Mimari** | Merkezi, tekil istemci API'si | Dağıtık, modüler Node / Topic ağı |
| **Ekosistem** | İHA kontrol ve telemetri odaklı | Tam robotik ekosistemi (sensör, SLAM, görüntü işleme) |
| **Kullanım Amacı** | Hızlı prototipleme ve basit görevler | Ölçeklenebilir, modüler ve ileri düzey otonomi |

---

Kısacası amaç yalnızca İHA'yı hızlıca bir noktadan diğerine uçurmaksa **MAVSDK**; sensör işleyen, genişletilebilir ve modüler bir otonom sistem kurmaksa **ROS 2** tercih edilir.
