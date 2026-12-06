# Kurulum ve Çalıştırma Dokümantasyonu

Bu doküman, **Ubuntu 22.04 LTS** üzerinde **ROS 2 Humble**, **PX4 SITL**, **Gazebo** ve **Micro XRCE-DDS** altyapısının sıfırdan kurulmasını ve sabit kanatlı İHA (`rc_cessna`) otonom kontrol sisteminin çalıştırılmasını adım adım açıklamaktadır.

---

## Sistem Gereksinimleri

* **İşletim Sistemi:** Ubuntu 22.04 LTS (64-bit)
* **ROS 2 Sürümü:** ROS 2 Humble Hawksbill
* **Otopilot & Simülasyon:** PX4-Autopilot (Gazebo SITL)
* **Haberleşme Köprüsü:** Micro XRCE-DDS Agent (UDP 8888)
* **Python:** Python 3.10+

---

## 1. ROS 2 Humble Kurulumu

Sistem yerel ayarlarını (UTF-8) yapılandırın ve ROS 2 depolarını ekleyerek temel paketleri kurun:

```bash
sudo apt update && sudo apt install -y locales
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
export LANG=en_US.UTF-8

sudo apt install -y software-properties-common curl git build-essential cmake
sudo add-apt-repository -y universe
sudo curl -sSL [https://raw.githubusercontent.com/ros/rosdistro/master/ros.key](https://raw.githubusercontent.com/ros/rosdistro/master/ros.key) -o /usr/share/keyrings/ros-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] [http://packages.ros.org/ros2/ubuntu](http://packages.ros.org/ros2/ubuntu) $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null

sudo apt update
sudo apt install -y ros-humble-desktop ros-dev-tools python3-pip python3-colcon-common-extensions
```

PX4 mesajlarının (`px4_msgs`) hatasız derlenmesi için gerekli Python paketlerini kurun ve ROS 2 ortamını kalıcı hale getirin:

```bash
pip install --user -U empy==3.3.4 pyros-genmsg setuptools
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

---

## 2. PX4-Autopilot ve Gazebo Kurulumu

PX4 kaynak kodlarını alt modülleriyle birlikte klonlayın ve resmi Ubuntu kurulum betiğini çalıştırın *(internet hızına bağlı olarak 10–15 dakika sürebilir; kurulum sonunda bilgisayarı yeniden başlatmanız önerilir)*:

```bash
cd ~
git clone [https://github.com/PX4/PX4-Autopilot.git](https://github.com/PX4/PX4-Autopilot.git) --recursive
bash ./PX4-Autopilot/Tools/setup/ubuntu.sh
```

Gazebo kurulumunu doğrulamak için:

```bash
gz sim --version
```

---

## 3. Micro XRCE-DDS Agent Kurulumu

PX4 ile ROS 2 arasında MAVLink/MAVSDK kullanmadan doğrudan uORB ↔ DDS iletişimi kuracak olan Agent yazılımını derleyip kurun:

```bash
cd ~
git clone [https://github.com/eProsima/Micro-XRCE-DDS-Agent.git](https://github.com/eProsima/Micro-XRCE-DDS-Agent.git)
cd Micro-XRCE-DDS-Agent
mkdir build && cd build
cmake ..
make -j$(nproc)
sudo make install
sudo ldconfig /usr/local/lib/
```

---

## 4. ROS 2 Çalışma Alanı (`ws_px4_ros2`) ve Paketlerin Derlenmesi

Çalışma alanını oluşturun, `px4_msgs` paketini klonlayın ve bu depodaki `fixed_wing_control` paketini `src/` dizinine yerleştirin:

```bash
mkdir -p ~/ws_px4_ros2/src
cd ~/ws_px4_ros2/src
git clone [https://github.com/PX4/px4_msgs.git](https://github.com/PX4/px4_msgs.git)
```

> **Not:** Bu GitHub deposundaki `fixed_wing_control` klasörünü `~/ws_px4_ros2/src/` dizininin içine kopyalayın.

Ardından tüm çalışma alanını derleyin:

```bash
cd ~/ws_px4_ros2
source /opt/ros/humble/setup.bash
colcon build
```

*(Yalnızca uçuş kontrol paketini yeniden derlemek için `colcon build --packages-select fixed_wing_control` komutunu kullanabilirsiniz.)*

---

## 5. Sistemin Çalıştırılması (4 Terminal Yapısı)

Simülasyonun ve otonom uçuşun sorunsuz çalışması için aşağıdaki 4 terminal penceresini sırasıyla başlatın:

### Terminal 1 — PX4 SITL ve Gazebo (Sabit Kanatlı İHA: `rc_cessna`)

```bash
cd ~/PX4-Autopilot
env -u WAYLAND_DISPLAY QT_QPA_PLATFORM=xcb make px4_sitl gz_rc_cessna
```

Gazebo penceresi açılıp terminalde `pxh>` komut istemi göründüğünde, kumanda (RC) olmadan otonom kalkışa izin vermek için `pxh>` satırına şu parametreleri girin:

```bash
param set COM_RC_IN_MODE 4
param set COM_RCL_EXCEPT 4
param set NAV_DLL_ACT 0
```

### Terminal 2 — Micro XRCE-DDS Agent

```bash
MicroXRCEAgent udp4 -p 8888
```

### Terminal 3 — Telemetri Okuma Node'u (`telemetry_node`)

```bash
source /opt/ros/humble/setup.bash
source ~/ws_px4_ros2/install/setup.bash
ros2 run fixed_wing_control telemetry_node
```

### Terminal 4 — Sabit Kanatlı Uçuş Kontrol Node'u (`flight_controller`)

```bash
source /opt/ros/humble/setup.bash
source ~/ws_px4_ros2/install/setup.bash
ros2 run fixed_wing_control flight_controller
```

### Beklenen Davranış
1. Uçak otomatik olarak `ARM` olur ve `AUTO.TAKEOFF` modunda pistten hızlanarak havalanır.
2. **30 metre** irtifaya ulaştığında otomatik olarak `OFFBOARD` moda geçiş yapar.
3. **50 metre** irtifada tanımlanan 4 noktalı dikdörtgen rota (waypoint) boyunca otonom uçuş gerçekleştirir.
4. Terminal 3'te anlık `ARM` durumu, uçuş modu, Kuzey-Doğu konumu, irtifa ve hız verileri 1 Hz frekansla akar.

---

## 6. Sık Karşılaşılan Sorunlar ve Çözümleri

| Sorun | Olası Neden | Çözüm |
| :--- | :--- | :--- |
| **Gazebo penceresi açılmıyor** | Ubuntu Wayland / Qt arayüz çakışması | Terminal 1'de `env -u WAYLAND_DISPLAY QT_QPA_PLATFORM=xcb` önekiyle başlatın veya yeni terminalde `env -u WAYLAND_DISPLAY QT_QPA_PLATFORM=xcb gz sim -g` çalıştırın. |
| **Gazebo siyah ekranda kalıyor** | OpenGL / GPU sürücü uyumsuzluğu | Komutun başına `LIBGL_ALWAYS_SOFTWARE=1` ekleyerek yazılımsal grafikle başlatın. |
| **Uçak pistte kalıyor, arm olmuyor** | RC kumanda güvenlik kilidi veya duraklatılmış simülasyon | Gazebo sol alt köşesinden simülasyonun oynatıldığına (`⏸`) emin olun ve `pxh>` satırında `COM_RC_IN_MODE`, `COM_RCL_EXCEPT`, `NAV_DLL_ACT` parametrelerini ayarlayın. |
| **Telemetri değerleri `0.0` görünüyor** | PX4 sürümüne bağlı `_v1` topic adı farkı | `ros2 topic list \| grep fmu/out` ile aktif topic adlarını doğrulayın; `telemetry_node.py` ve `flight_controller.py` hem standart hem `_v1` topic'lerini desteklemektedir. |
