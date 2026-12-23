# RedmiBook Pro 15S 2021 (5600H) Sequoia EFI 使用说明

基于 `cssn12333` 同机型 5600H / RTL8852AE Sequoia 15.7.5 EFI (v1.0.3) 适配，与本机实测硬件（详见 [docs/本机硬件配置.md](本机硬件配置.md)）核心部件完全匹配：
- AMD 内核补丁保持 **6 核（`06`）**（对应本机 R5-5600H 6 核 12 线程）
- 公开版已清空 SMBIOS 三码与 `ROM`（保留 `MacBookPro16,3` 机型定义），使用前需自行生成
- 保留上游实测配置：`weachy NootedRed 1.2.4`、`AirportRTW 2.3.0`（Sequoia 原生前端 + 蓝牙共存内存补丁）、`RealtekBluetoothFirmware 1.0.2` + `BlueToolFixup 2.7.2` + `-btlfxboardid`、`AMFIPass 1.4.1`、`NVMeFix 1.1.3`、`SetApfsTrimTimeout=0`、`csr-active-config=01000000`

## 用哪个包

- **本机唯一推荐**：`efi/RedmiBookPro15S-5600H-Sequoia-EFI-RTL8852AE.zip`
  - 实机已确认 CPU 为 R5-5600H（6 核）、Wi-Fi 为 Realtek RTL8852AE（`10EC:8852`）、蓝牙为 Realtek USB（`0CB8:C549`）。
- **切勿使用旧包**：`RedmiBookPro15S-5800H-Sequoia-EFI-*.zip` 为此前误判 5800H 生成的 8 核（`08`）配置，直接引导会导致 AMD 内核补丁核心数不匹配而卡死。

## 用法（双系统，不动 Windows）

1. 在 Windows 磁盘管理中从 **D 盘**（当前可用 `108.33 GB`）压缩出 ≥80 GB（建议 90–100 GB）未分配空间，不要格式化。
2. 制作 macOS Sequoia 15.7.x 安装 U 盘，把 `RedmiBookPro15S-5600H-Sequoia-EFI-RTL8852AE.zip` 解压后的 `EFI` 文件夹放进 U 盘 EFI 分区根目录。
3. 进 BIOS：先设置 Supervisor Password，再将 **Secure Boot 设为 Disabled**（本机实测当前为开启状态）；UMA 显存如有选项设 ≥1 GB。
4. U 盘引导进 OpenCore，选 `Install macOS Sequoia`，将未分配空间抹掉为 APFS（GUID）后安装。
5. 进系统后把 `EFI` 复制到内置硬盘 260 MB 的 ESP 分区（空间已实测足够，无需扩容），将 OpenCore 设为默认引导。
6. 内置麦克风（AMD ACP `1022:15E2 rev 01`）：按上游说明将 `AMDMicrophone.kext` 安装到 `/Library/Extensions` 并到“隐私与安全性”允许加载后重启（`csr-active-config=01000000` 已配好）。

## 注意事项

- **SMBIOS 三码与 `ROM`（必做）**：本仓库公开的 EFI 包已清空 `SystemSerialNumber`、`MLB`、`SystemUUID` 与 `ROM`。使用前必须用 [GenSMBIOS](https://github.com/corpnewt/GenSMBIOS) 生成 `MacBookPro16,3` 三码，并将 `ROM` 填入本机 `en0` 网卡 MAC 地址（去冒号），否则 App Store / iCloud 无法登录。
- **硬盘兼容提示**：本机为 Lexar 512GB NVMe（`1D97:2263`，慧荣 SM2263EN/XT DRAM-less 主控，固件 `V2.10`），已启用 `NVMeFix 1.1.3` 且 `SetApfsTrimTimeout=0`（避免无缓存主控开机 TRIM 超时卡顿），如安装器或运行期仍遇盘异常再排查。
- **Wi-Fi / 蓝牙共存补丁**：`config.plist` 中针对 `AirportRTW 2.3.0` 跳过了 `rtw88_force_wifi_only()`，升级 `AirportRTW`（如升至 2.3.3+）前**必须**重新审查或禁用该内存补丁，不可直接沿用。
- **系统更新**：macOS 小版本更新前先确认 NootedRed 支持目标版本，并提前备份 EFI。
- **已知弱项**：Goodix 指纹（`27C6:581A`）不可用、无深度休眠、不支持嵌套虚拟化（Docker/VM 受限）、AirDrop/连续互通不保证完整可用。
