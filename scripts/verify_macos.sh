#!/usr/bin/env bash
# RedmiBook Pro 15S (5600H / RTL8852AE / Lexar NVMe) macOS 只读验机脚本
# 用途：在 macOS 终端采集系统、核显、Wi-Fi/蓝牙、USB(含指纹)、S3睡眠、声卡/麦克风与硬盘状态
set -u

echo "============================================================"
echo " RedmiBook Pro 15S (5600H) macOS 验机汇总"
echo " 时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo "============================================================"

echo -e "\n[1] 系统版本与启动参数"
sw_vers
nvram boot-args 2>/dev/null || echo "boot-args: (未读取或为空)"
csrutil status 2>/dev/null || true

echo -e "\n[2] CPU 与核显 / 显示器"
sysctl -n machdep.cpu.brand_string 2>/dev/null || true
system_profiler SPDisplaysDataType 2>/dev/null | grep -E "Chipset Model|Metal|Resolution|Refresh Rate|Main Display" || true

echo -e "\n[3] 已加载关键驱动 (kmutil / kextstat)"
if command -v kmutil >/dev/null 2>&1; then
  kmutil showloaded 2>/dev/null | grep -Ei "Lilu|AMFIPass|AirportRTW|NootedRed|NVMeFix|AppleALC|AMDMicrophone|BlueToolFixup|RealtekBluetooth|VoodooI2C|VoodooPS2|USBToolBox|SMCBattery" || true
else
  kextstat 2>/dev/null | grep -Ei "Lilu|AMFIPass|AirportRTW|NootedRed|NVMeFix|AppleALC|AMDMicrophone|BlueToolFixup|RealtekBluetooth|VoodooI2C|VoodooPS2|USBToolBox|SMCBattery" || true
fi

echo -e "\n[4] Wi-Fi 与蓝牙状态"
networksetup -listallhardwareports 2>/dev/null | grep -A2 -E "Wi-Fi|Ethernet|USB" || true
ifconfig en0 2>/dev/null | grep -E "status:|inet " || true
system_profiler SPBluetoothDataType 2>/dev/null | grep -E "State:|Chipset:|Transport:|Firmware Version:|Connected:" | head -n 20 || true

echo -e "\n[5] USB 内部设备核对 (蓝牙 0cb8:c549 / 摄像头 1bcf:2cdd / 指纹 27c6:581a)"
ioreg -p IOUSB -l -w 0 2>/dev/null | grep -E "\+-o |idVendor|idProduct|USB Product Name" | grep -B1 -A3 -Ei "0cb8|c549|1bcf|2cdd|27c6|581a|Bluetooth|Camera|Webcam|Goodix|Finger" || true

echo -e "\n[6] S3 睡眠配置 (pmset) 与最近 30 分钟唤醒日志"
pmset -g 2>/dev/null || true
echo "--- 最近 30 分钟 Wake reason ---"
log show --last 30m --predicate 'eventMessage CONTAINS "Wake reason" OR eventMessage CONTAINS "Sleep"' --info 2>/dev/null | tail -n 20 || true

echo -e "\n[7] 声卡与麦克风输入设备"
system_profiler SPAudioDataType 2>/dev/null | grep -E "Devices:|Default|Input Channels|Output Channels|Manufacturer|Transport|Microphone|Realtek|AMD" || true

echo -e "\n[8] 硬盘 NVMe 与 TRIM 状态"
system_profiler SPNVMeDataType 2>/dev/null | grep -E "Model:|Revision:|TRIM Support:|BSD Name:|Capacity:" || true

echo -e "\n[9] 电池状态"
pmset -g batt 2>/dev/null || true

echo -e "\n============================================================"
echo " 采集完成。请结合 docs/升级与验证手册.md 逐项确认手测项。"
echo "============================================================"
