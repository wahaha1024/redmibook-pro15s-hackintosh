# RedmiBook Pro 15S 2021 黑苹果指南（macOS Sequoia）

[![macOS](https://img.shields.io/badge/macOS-Sequoia%2015.8.3-blue)](https://support.apple.com/macos)
[![OpenCore](https://img.shields.io/badge/OpenCore-NootedRed%201.2.4-green)](https://github.com/weachy/NootedRed)
[![SMBIOS](https://img.shields.io/badge/SMBIOS-MacBookPro16%2C3-orange)](#快速上手必读)
[![EFI](https://img.shields.io/badge/EFI-已脱敏公开-success)](#efi-包选择)

小米 **RedmiBook Pro 15S 2021 锐龙版**（R5-5600H 实机完整验证，附 R7-5800H 8 核适配包）安装 **macOS Sequoia 15.8.3** 的全流程资料：含脱敏 EFI、硬件实测表、避坑指南、双系统性能对比、进阶优化与一键验机脚本。

> **隐私与安全说明**：本仓库已彻底清空所有 EFI 包与历史提交中的 `SystemSerialNumber`、`MLB`、`SystemUUID` 与 `ROM`。下载后登录 Apple ID / App Store 前，请务必自行生成三码并填写本机 `en0` MAC 地址。

---

## 硬件支持状态（R5-5600H 实机验证）

| 部件 | 实机规格 | 状态 | 驱动 / 说明 |
| --- | --- | :---: | --- |
| CPU | AMD Ryzen 5 5600H（6C12T） | ✅ | AMD 6 核内核补丁 + `AMDRyzenCPUPowerManagement 0.7.2` + `ForgedInvariant 1.5.0` |
| 核显 | AMD Radeon Vega（BIOS 显存推荐 `1 GB`） | ✅ | `weachy NootedRed 1.2.4`（Metal 3 透明加速正常） |
| 屏幕 | 天马 `TL156MDMP01-0`（`3200×2000 @ 90Hz`） | ✅ | 原生 `1600×1000 @ 60Hz` 最稳；`BetterDisplay v4.3.7` 可开 `1792×1120 @ 90Hz` |
| Wi-Fi | Realtek RTL8852AE（`10EC:8852`） | ✅ | `AirportRTW 2.3.0` + 蓝牙共存内存补丁 |
| 蓝牙 | Realtek USB（`0CB8:C549`） | ✅ | `RealtekBluetoothFirmware 1.0.2` + `BlueToolFixup 2.7.2` + `-btlfxboardid` |
| 声卡 | Realtek ALC256 | ✅ | `AppleALC 1.9.8`（内置麦克风需按上游说明安装 `AMDMicrophone.kext`） |
| 触控板 | 汇顶 Goodix `ACPI\GXT7863` | ✅ | `VoodooI2C 2.9.1` + `VoodooI2CHID` |
| 电池 / 亮度 | 标准 EC / 屏幕背光 | ✅ | `SMCBatteryManager 1.3.8` + `ECEnabler 1.0.6` + `BrightnessKeys` |
| 硬盘 | Lexar 512GB NVMe（`1D97:2263`） | ✅ | `NVMeFix 1.1.3` + `SetApfsTrimTimeout=0` |
| 睡眠 / 待机 | S3 `Idle Sleep` | ✅ | 实测过夜掉电约 **`0.53%/h`**，零 Kernel Panic |
| App Store / iCloud | — | ✅ | 需将 `ROM` 改为本机 `en0` 实际 MAC 地址 |
| 关机 | — | ⚠️ | 偶发 `shutdownStall`（多由代理内核或蓝牙假死引起，退出代理后正常） |
| 指纹 | Goodix `27C6:581A` | ❌ | macOS 不可用（社区方案仅支持 FPC `10A5:9200`），保留给 Windows Hello |
| 虚拟化 | 嵌套虚拟化 | ❌ | AMD 黑苹果通病，Docker Desktop / VM 受限 |

---

## EFI 包选择

| 文件 | CPU 核心补丁 | 无线网卡 | 验证状态 |
| --- | :---: | --- | --- |
| `efi/RedmiBookPro15S-5600H-Sequoia-EFI-RTL8852AE.zip` | 6 核（`06`） | Realtek RTL8852AE | ✅ **R5-5600H 实机已验证**（Sequoia 15.8.3 + 免 U 盘引导） |
| `efi/RedmiBookPro15S-5800H-Sequoia-EFI-RTL8852AE.zip` | 8 核（`08`） | Realtek RTL8852AE | ⚠️ 基于上游适配，未在 5800H 实机验证 |
| `efi/RedmiBookPro15S-5800H-Sequoia-EFI-AX200.zip` | 8 核（`08`） | Intel AX200（`itlwm`） | ⚠️ 基于上游适配，需配合 HeliPort 连接 Wi-Fi |

> **切勿混用核心数**：5600H 必须用 `6 核` 包，5800H 必须用 `8 核` 包，否则 AMD 内核补丁不匹配会卡死。

---

## 快速上手（必读）

1. **BIOS 设置**：先设 Supervisor Password，再关闭 **Secure Boot**；建议将核显显存调至 **`1 GB`**（修改显存无需 Reset NVRAM）。
2. **补全 SMBIOS 三码与 `ROM`**：
   - 使用 [GenSMBIOS](https://github.com/corpnewt/GenSMBIOS) 生成 `MacBookPro16,3` 的 `Serial`、`MLB`、`SystemUUID` 填入 `EFI/OC/config.plist`。
   - 将本机 `en0` 网卡 MAC 地址（去冒号，12 位十六进制）填入 `PlatformInfo.Generic.ROM`。
3. **双系统安装**：在 Windows 磁盘管理压缩出 ≥80 GB（建议 90–100 GB）未分配空间，用安装 U 盘引导进 OpenCore 安装 macOS Sequoia，进系统后将 EFI 复制到内置硬盘 ESP 分区。
4. **详细步骤与验收**：按 [docs/安装清单.md](docs/安装清单.md) 和 [docs/升级与验证手册.md](docs/升级与验证手册.md) 操作，装完可运行 `bash scripts/verify_macos.sh` 一键只读验机。

---

## Top 7 避坑速查

1. **App Store 无法登录**：`ROM` 随机填写导致校验失败，必须改成 `en0` 实际 MAC 地址并 `Reset NVRAM`。
2. **`Reset NVRAM` 后首次启动卡 5%**：AMD + NootedRed 常见现象，重启在 OpenCore 界面按 **`Win + V`** 进 Verbose 模式即可顺利进入系统。
3. **512 MB 显存在高分屏 HiDPI 90Hz 下吃紧**：`3584×2240 @ 90Hz` 下可用显存仅约 `16 MB`；BIOS 改 **`1 GB`** 后可用显存升至 **`~259 MB`**，显存驱逐等待从 `15,046,780` 降为 **`0`**，`gartUsedBytes` 下降 **`86%`**。
4. **BetterDisplay 版本限制**：`v5.4.1` 要求 macOS 26.3，Sequoia 下启动报 `-10825`，请使用 **`v4.3.7`**。
5. **NootedRed 必做稳定补丁（`allowMetalTransferSession`）**：执行 `sudo defaults write /Library/Preferences/com.apple.coremedia allowMetalTransferSession -bool NO && sudo chmod 644 /Library/Preferences/com.apple.coremedia.plist` 并重启，避免 VideoToolbox / CoreMedia 触发卡死或编解码崩溃（壁纸使用静态图）。
6. **Chrome 与睡眠稳定**：`Skia Graphite` 保持 `Enabled`；`pmset` 建议关闭 `standby 0`、`autopoweroff 0`、`womp 0` 与 `hibernatemode 0`；多日长睡后若偶发 `gpuRestart` 或 `SIGBUS`，重启系统即可恢复。
7. **「辅助功能」打不开**：重建 LaunchServices 数据库（`lsregister -delete` + `-seed`）后重启即可恢复。

完整排障过程与实测数据见：
- [docs/问题排查与优化记录-20261219.md](docs/问题排查与优化记录-20261219.md)
- [docs/进阶优化与踩坑汇总.md](docs/进阶优化与踩坑汇总.md)

---

## 双系统实测数据（90Hz 无痕模式）

| 指标 | Windows 11 | macOS Sequoia 15.8.3 |
| --- | :---: | :---: |
| Speedometer 3.0 | `16.9 ± 0.80` | **`18.7 ± 0.36`** |
| MotionMark 1.3 | `1252.43 @ 90fps` | `994.29 @ 90fps` |
| 过夜待机掉电（`Idle Sleep`） | — | **`~0.53%/h`** |

---

## 文档与脚本索引

- **硬件与调研**
  - [docs/本机硬件配置.md](docs/本机硬件配置.md) — 实机设备 ID、固件与驱动兼容总表
  - [docs/资料收集.md](docs/资料收集.md) — 同机型 EFI、出厂混用调查与 NootedRed fork 格局
- **安装与维护**
  - [docs/EFI使用说明.md](docs/EFI使用说明.md) — EFI 包说明、关键补丁与注意事项
  - [docs/安装清单.md](docs/安装清单.md) — 双系统动手前检查与安装步骤
  - [docs/升级与验证手册.md](docs/升级与验证手册.md) — 验机清单与大小版本升级规范
- **排查与优化**
  - [docs/问题排查与优化记录-20261219.md](docs/问题排查与优化记录-20261219.md) — 装机当日排障与基准对比
  - [docs/进阶优化与踩坑汇总.md](docs/进阶优化与踩坑汇总.md) — 睡眠实测、色彩/字体、Chrome 避坑、NTFS 与三码填写教程
  - [docs/macOS流畅度优化.md](docs/macOS流畅度优化.md) — 通用流畅度与动画即时化 `defaults` 优化
- **自动化脚本**
  - `scripts/build_efi.py` — EFI 适配与校验脚本
  - `scripts/verify_macos.sh` — macOS 端一键只读验机脚本

---

## 上游与致谢

- [cssn12333/RedmiBook-Pro-15S-2021-Hackintosh](https://github.com/cssn12333/RedmiBook-Pro-15S-2021-Hackintosh) — 同机型 5600H/RTL8852AE Sequoia EFI 底座
- [qhuyduong/RedmiBook-Pro-15S-hackintosh](https://github.com/qhuyduong/RedmiBook-Pro-15S-hackintosh) — 同系列 Ventura EFI
- [weachy/NootedRed](https://github.com/weachy/NootedRed) — AMD Vega 核显驱动
- [souissiak1-maker/AirportRTW](https://github.com/souissiak1-maker/AirportRTW) — Realtek RTW89 原生 Wi-Fi 驱动
- [GenSMBIOS](https://github.com/corpnewt/GenSMBIOS) — SMBIOS 三码生成工具

第三方 kext / OpenCore 二进制文件版权归各自作者所有；本仓库仅供学习交流与同机型适配参考，如对你有帮助欢迎点个 **Star** ⭐。
