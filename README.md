<div align="center">

# AMD Hackintosh Guide（AMD 锐龙黑苹果实战指南）

[![macOS](https://img.shields.io/badge/macOS-Sequoia%2015.8.3-007AFF?style=flat-square&logo=apple&logoColor=white)](https://support.apple.com/macos)
[![Platform](https://img.shields.io/badge/AMD-Ryzen%205000%20%2F%207000-ED1C24?style=flat-square&logo=amd&logoColor=white)](https://github.com/AMD-OSX/AMD_Vanilla)
[![OpenCore](https://img.shields.io/badge/Bootloader-OpenCore-2E8B57?style=flat-square)](https://github.com/acidanthera/OpenCorePkg)
[![Machines](https://img.shields.io/badge/实机验证-2%20台机型-blueviolet?style=flat-square)](#一已适配机型总览)
[![Privacy](https://img.shields.io/badge/EFI-已脱敏公开-success?style=flat-square)](#隐私与安全说明)

**面向 AMD 锐龙笔记本与迷你主机的 macOS Sequoia 15.8.3 黑苹果全流程实战仓库**  
覆盖 **RedmiBook Pro 15S 2021（5600H / 5800H）** 与 **Minisforum UM773 Lite（7735HS / Radeon 680M）**  
包含脱敏 EFI、硬件实测表、高频避坑速查、Windows → macOS 跨系统迁移经验、系统调优与一键验机脚本

[机型总览](#一已适配机型总览) · [按问题速查](#二按场景与症状快速检索) · [RedmiBook Pro 15S](#三机型一redmibook-pro-15s-20215600h--5800h) · [Minisforum UM773 Lite](#四机型二minisforum-um773-litef7bfd--7735hs--680m) · [避坑 Top 10](#五高频避坑速查top-10) · [文档索引](#六完整文档与脚本索引) · [上游参考](#七上游项目与致谢)

</div>

---

### 隐私与安全说明
> 本仓库所有 EFI 包、文档与历史提交均已脱敏，不包含真实 `SystemSerialNumber`、`MLB`、`SystemUUID`、`ROM`、MAC 地址、账号密钥或私域配置。下载 EFI 后、登录 Apple ID / App Store 前，请务必使用 [GenSMBIOS](https://github.com/corpnewt/GenSMBIOS) 重新生成三码并填写本机 `en0` 实际 MAC 地址。

---

## 一、已适配机型总览

| 机型 | 形态 | CPU / 核显 | 无线 / 有线网卡 | 系统版本 | 验证状态 | 专属文档入口 |
| --- | :---: | --- | --- | :---: | :---: | --- |
| **RedmiBook Pro 15S 2021** | 笔记本 | Ryzen 5 5600H（6C12T）<br>Radeon Vega（`NootedRed 1.2.4`）<br>*(附 R7-5800H 8 核适配包)* | Realtek RTL8852AE（`AirportRTW 2.3.0`）<br>*(附 AX200 适配包)* | macOS Sequoia `15.8.3` | ✅ 完整实机验证<br>含脱敏 EFI | [安装清单](docs/安装清单.md) · [排障记录](docs/问题排查与优化记录-20261219.md) |
| **Minisforum UM773 Lite (F7BFD)** | 迷你主机 | Ryzen 7 7735HS（8C16T）<br>Radeon 680M（RDNA2 Metal 3） | Intel AX210 Wi-Fi + 蓝牙<br>Intel I225-V B3（`8086:15f3`） | macOS Sequoia `15.8.3` | ✅ 完整实机验证<br>双系统主力运行 | [UM773 实战与踩坑指南](docs/UM773-Lite-Sequoia15-实战经验与踩坑指南.md) |

---

## 二、按场景与症状快速检索

如果你是带着具体问题搜进来的，可直接按症状跳转：

| 你遇到的问题 / 需求 | 关键词 | 直达文档 / 章节 |
| --- | --- | --- |
| 刚装完黑苹果**风扇时不时狂转、CPU 飙到 200%+** | `mediaanalysisd`、`VTDecoderXPCService`、iCloud 照片端侧识别 | [UM773 实战指南 · 问题 3](docs/UM773-Lite-Sequoia15-实战经验与踩坑指南.md#3-刚装完系统风扇时不时狂转cpu-飙到-200) |
| **黑苹果风扇能否在 macOS 下调速？** | `SuperIO`、`SBRG → SIO1`、BIOS Smart Fan / 功耗墙 | [UM773 实战指南 · 问题 4](docs/UM773-Lite-Sequoia15-实战经验与踩坑指南.md#4-风扇能否在-macos-下手动调速) |
| **Intel AX210 蓝牙打不开 / 固件加载失败** | `bluetoothInternalControllerInfo`、NVRAM、断电冷启动 | [UM773 实战指南 · 问题 1](docs/UM773-Lite-Sequoia15-实战经验与踩坑指南.md#1-intel-ax210-蓝牙无法开启--固件异常) |
| **Intel I225-V B3 (`8086:15f3`) 有线网卡假死/无载波** | `AppleIGC`、`e1000=0`、`DriverKit-AppleEthernetE1000` | [UM773 实战指南 · 问题 2](docs/UM773-Lite-Sequoia15-实战经验与踩坑指南.md#2-intel-i225-v-808615f3-rev-03--b3-有线网卡排查记录) |
| **Windows 双系统无缝迁移到 macOS** | SSH、Git/GH、Chrome 插件与油猴 LevelDB、Claude Code/字体、FlClash | [UM773 实战指南 · 第三章](docs/UM773-Lite-Sequoia15-实战经验与踩坑指南.md#三windows--macos-同机跨系统迁移经验) |
| **App Store / iCloud 无法登录** | `ROM`、`en0` MAC、`Reset NVRAM`、GenSMBIOS | [进阶优化与踩坑汇总](docs/进阶优化与踩坑汇总.md) |
| **`Reset NVRAM` 后首次启动卡在 ~5%** | `Win + V`、Verbose、NootedRed | [避坑 Top 10 · #2](#五高频避坑速查top-10) |
| **高分屏 HiDPI 显存爆满 / 90Hz 掉帧 / BetterDisplay 报错** | BIOS 1GB 显存、`BetterDisplay v4.3.7`、`-10825` | [问题排查与优化记录](docs/问题排查与优化记录-20261219.md) |
| **AMD 核显防卡死、动画提速、电源与睡眠调优** | `allowMetalTransferSession`、`pmset`、`.metadata_never_index` | [macOS 流畅度优化](docs/macOS流畅度优化.md) · [进阶优化](docs/进阶优化与踩坑汇总.md) |
| **装完机如何做全面体检 & 安全升级系统** | `verify_macos.sh`、验机清单、大小版本升级 | [升级与验证手册](docs/升级与验证手册.md) |

---

## 三、机型一：RedmiBook Pro 15S 2021（5600H / 5800H）

### 1. 硬件支持状态（R5-5600H 实机完整验证）

| 部件 | 实机规格 | 状态 | 驱动 / 说明 |
| --- | --- | :---: | --- |
| CPU | AMD Ryzen 5 5600H（6C12T） | ✅ | AMD 6 核内核补丁 + `AMDRyzenCPUPowerManagement 0.7.2` + `ForgedInvariant 1.5.0` |
| 核显 | AMD Radeon Vega（BIOS 显存推荐 `1 GB`） | ✅ | `weachy NootedRed 1.2.4`（Metal 3 加速正常） |
| 屏幕 | 天马 `TL156MDMP01-0`（`3200×2000 @ 90Hz`） | ✅ | 原生 `1600×1000 @ 60Hz` 最稳；`BetterDisplay v4.3.7` 可开 `1792×1120 @ 90Hz` |
| Wi-Fi | Realtek RTL8852AE（`10EC:8852`） | ✅ | `AirportRTW 2.3.0` + 蓝牙共存内存补丁 |
| 蓝牙 | Realtek USB（`0CB8:C549`） | ✅ | `RealtekBluetoothFirmware 1.0.2` + `BlueToolFixup 2.7.2` + `-btlfxboardid` |
| 声卡 | Realtek ALC256 | ✅ | `AppleALC 1.9.8`（内置麦克风按上游说明加 `AMDMicrophone.kext`） |
| 触控板 | 汇顶 Goodix `ACPI\GXT7863` | ✅ | `VoodooI2C 2.9.1` + `VoodooI2CHID` |
| 电池 / 亮度 | 标准 EC / 屏幕背光 | ✅ | `SMCBatteryManager 1.3.8` + `ECEnabler 1.0.6` + `BrightnessKeys` |
| 硬盘 | Lexar 512GB NVMe（`1D97:2263`） | ✅ | `NVMeFix 1.1.3` + `SetApfsTrimTimeout=0` |
| 睡眠 / 待机 | S3 `Idle Sleep` | ✅ | 实测过夜掉电约 **`0.53%/h`**，零 Kernel Panic |
| App Store / iCloud | — | ✅ | 需将 `ROM` 改为本机 `en0` 实际 MAC 地址 |
| 关机 | — | ⚠️ | 偶发 `shutdownStall`（多由代理内核或蓝牙引起，退出代理后正常） |
| 指纹 / 嵌套虚拟化 | Goodix `27C6:581A` / KVM | ❌ | macOS 不可用，指纹保留给 Windows Hello |

### 2. EFI 包选择

| 文件 | CPU 核心补丁 | 无线网卡 | 验证状态 |
| --- | :---: | --- | --- |
| `efi/RedmiBookPro15S-5600H-Sequoia-EFI-RTL8852AE.zip` | 6 核（`06`） | Realtek RTL8852AE | ✅ **R5-5600H 实机已验证**（Sequoia 15.8.3 + 免 U 盘引导） |
| `efi/RedmiBookPro15S-5800H-Sequoia-EFI-RTL8852AE.zip` | 8 核（`08`） | Realtek RTL8852AE | ⚠️ 基于上游适配，未在 5800H 实机验证 |
| `efi/RedmiBookPro15S-5800H-Sequoia-EFI-AX200.zip` | 8 核（`08`） | Intel AX200（`itlwm`） | ⚠️ 基于上游适配，需配合 HeliPort 连接 Wi-Fi |

> **切勿混用核心数**：5600H 必须用 `6 核` 包，5800H 必须用 `8 核` 包，否则 AMD 内核补丁不匹配会卡死。

### 3. 快速上手与双系统实测数据

1. **BIOS**：先设 Supervisor Password，关闭 **Secure Boot**；将核显显存调至 **`1 GB`**。
2. **补全三码**：用 [GenSMBIOS](https://github.com/corpnewt/GenSMBIOS) 生成 `MacBookPro16,3` 的 `Serial`、`MLB`、`SystemUUID`，并将本机 `en0` MAC（去冒号 12 位十六进制）填入 `PlatformInfo.Generic.ROM`。
3. **安装与验机**：按 [docs/安装清单.md](docs/安装清单.md) 安装，进系统后执行 `bash scripts/verify_macos.sh` 一键只读验机。

| 实测指标（90Hz 无痕模式） | Windows 11 | macOS Sequoia 15.8.3 |
| --- | :---: | :---: |
| Speedometer 3.0 | `16.9 ± 0.80` | **`18.7 ± 0.36`** |
| MotionMark 1.3 | `1252.43 @ 90fps` | `994.29 @ 90fps` |
| 过夜待机掉电（`Idle Sleep`） | — | **`~0.53%/h`** |

---

## 四、机型二：Minisforum UM773 Lite（F7BFD / 7735HS / 680M）

### 1. 硬件支持状态（macOS Sequoia 15.8.3 实机验证）

| 部件 | 实机规格 | 状态 | 驱动 / 实测说明 |
| --- | --- | :---: | --- |
| CPU | AMD Ryzen 7 7735HS（8C16T，Rembrandt） | ✅ | AMD 8 核内核补丁（稳定性优先，未启用 AMD 电源管理传感器 kext） |
| 核显 | AMD Radeon 680M（RDNA2） | ✅ | Metal 3 加速正常（系统显示 `AMD Radeon RX 6600 4 GB`），外接 `1920×1080 @ 60Hz` |
| 内存 | 32 GB DDR5 | ✅ | 正常识别 |
| Wi-Fi | Intel AX210（`en1`） | ✅ | 长期稳定在线，建议排在网络服务顺序首位 |
| 蓝牙 | Intel AX210 USB 蓝牙 | ✅ | `IntelBluetoothFirmware 2.5.3` + `IntelBTPatcher 2.5.3` + `BlueToolFixup 2.7.3` + NVRAM + 断电冷启动修复后完全正常 |
| 有线网卡 | Intel I225-V rev 03 / B3（`8086:15f3`） | ⚠️ | `AppleIGC 1.8.1` 偶发环假死/掉载波；原生 `DriverKit-AppleEthernetE1000` 在 AMD 平台易无载波 |
| 声卡 | Realtek ALC269 | ✅ | `AppleALC 1.9.9` + `alcid=11` |
| 风扇温控 | SuperIO（ACPI `SBRG → SIO1`） | ⚠️ | macOS 无法软件调速，进 BIOS 调 Smart Fan 曲线或 Quiet 功耗墙（双系统生效） |
| 双系统引导 | Windows + macOS Sequoia 15.8.3 | ✅ | OpenCore UEFI 第一启动项，Windows 开启 `RealTimeIsUniversal=1` UTC 同步 |

### 2. 完整实战文档
- 📘 **[UM773 Lite Sequoia 15.8.3 实战经验与踩坑指南](docs/UM773-Lite-Sequoia15-实战经验与踩坑指南.md)** — 含 AX210 蓝牙冷启动修复、I225-V 方案对比、iCloud 照片端侧 AI 识别导致风扇狂转根因与根治、SuperIO 风扇说明、Windows → macOS 跨系统迁移（SSH / Git / GH / Chrome 与油猴脚本 / Claude Code 与字体 / FlClash）。
- 📙 **[UM773 F7BFD 早期装机规划与软件复用清单](docs/UM773-F7BFD-Tahoe26-Guide.md)** — 磁盘分区布局、安装排障历史与常用 macOS 软件/一键个性化脚本。

---

## 五、高频避坑速查（Top 10）

1. **【通用】App Store / iCloud 无法登录**：`ROM` 随机填写会导致校验失败，必须改成 `en0` 实际 MAC 地址并 `Reset NVRAM`。
2. **【AMD / NootedRed】`Reset NVRAM` 后首次启动卡 5%**：重启在 OpenCore 菜单按 **`Win + V`** 进 Verbose 模式即可顺利进系统。
3. **【AMD 通用】CoreMedia 必做稳定补丁**：执行 `sudo defaults write /Library/Preferences/com.apple.coremedia allowMetalTransferSession -bool NO && sudo chmod 644 /Library/Preferences/com.apple.coremedia.plist` 并重启，避免 VideoToolbox / CoreMedia 触发卡死或崩溃。
4. **【Sequoia 15 通用】BetterDisplay 必须锁定 `v4.3.7`**：`v5.4.1` 要求更高系统版本，在 Sequoia 下启动会报 `-10825`。
5. **【黑苹果通病】新装系统风扇时不时狂转（CPU 飙 200%+）**：通常是登录 iCloud 后 `mediaanalysisd` + `VTDecoderXPCService` 在做端侧照片/视频 AI 扫描（x86 无 Neural Engine 走 CPU 软解）。如不需本机同步 iCloud 照片，关掉同步并用 `launchctl disable` 停掉相关进程后 CPU 立降至 2% 以内。
6. **【Intel AX210】蓝牙无法开启**：除 kext 外必须在 NVRAM 写入 `bluetoothExternalDongleFailed=<00>` 与 `bluetoothInternalControllerInfo=<14 字节零>`，然后**彻底关机断电 10–15 秒冷启动**。
7. **【RedmiBook 5600H】512 MB 显存在高分屏 HiDPI 90Hz 下吃紧**：BIOS 显存改 **`1 GB`** 后可用显存由 `~16 MB` 升至 `~259 MB`，显存驱逐等待归零，`gartUsedBytes` 下降 86%。
8. **【外设】Windows 键盘修饰键 & 鼠标侧键**：通过 `com.apple.keyboard.modifiermapping.<VID>-<PID>-0` 对调 `Option ↔ Command`；鼠标侧键需安装 **LinearMouse** 或 **超级鼠标（MaxMouse）** 并授予辅助功能 + 输入监控权限。
9. **【跨系统迁移】Windows Chrome 密码不可直拷，但书签和油猴脚本可以**：`Login Data` / `Cookies` 受 Windows DPAPI 加密，需走 Google 账号同步；`Bookmarks` 与油猴 `Local Extension Settings/dhdgffkkebhmkfjojejmpbldmpobfkfo` 删掉 `LOCK` 文件后可直接迁入 macOS。
10. **【通用】「辅助功能」打不开**：重建 LaunchServices 数据库（`lsregister -delete` + `-seed`）后重启即可恢复。

---

## 六、完整文档与脚本索引

```text
amd-hackintosh-guide/
├── README.md                                        # 多机型总览、症状速查与避坑 Top 10
├── docs/
│   ├── UM773-Lite-Sequoia15-实战经验与踩坑指南.md    # Minisforum UM773 Lite 实机全记录与跨系统迁移
│   ├── UM773-F7BFD-Tahoe26-Guide.md                 # UM773 早期规划、分区布局与软件复用清单
│   ├── 本机硬件配置.md                               # RedmiBook Pro 15S 硬件 ID 与兼容总表
│   ├── 资料收集.md                                   # 同机型 EFI 调研与 NootedRed fork 格局
│   ├── EFI使用说明.md                                # EFI 包选择、核心补丁与三码填写说明
│   ├── 安装清单.md                                   # 双系统动手前检查与安装步骤
│   ├── 升级与验证手册.md                             # 验机清单与系统大小版本升级规范
│   ├── 问题排查与优化记录-20261219.md                # RedmiBook 装机排障与双系统跑分对比
│   ├── 进阶优化与踩坑汇总.md                         # 睡眠实测、色彩字体、Chrome、NTFS 与三码教程
│   └── macOS流畅度优化.md                            # 通用动画即时化与系统减负 defaults 命令
├── efi/
│   ├── RedmiBookPro15S-5600H-Sequoia-EFI-RTL8852AE.zip
│   ├── RedmiBookPro15S-5800H-Sequoia-EFI-RTL8852AE.zip
│   └── RedmiBookPro15S-5800H-Sequoia-EFI-AX200.zip
└── scripts/
    ├── build_efi.py                                 # EFI 适配与校验脚本
    └── verify_macos.sh                              # macOS 端一键只读验机脚本
```

---

## 七、上游项目与致谢

- **引导与内核**：[Dortania OpenCore Guide](https://dortania.github.io/OpenCore-Install-Guide/) · [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg) · [AMD_Vanilla](https://github.com/AMD-OSX/AMD_Vanilla) · [GenSMBIOS](https://github.com/corpnewt/GenSMBIOS)
- **核显与基础驱动**：[weachy/NootedRed](https://github.com/weachy/NootedRed) · [VirtualSMC](https://github.com/acidanthera/VirtualSMC) · [AppleALC](https://github.com/acidanthera/AppleALC) · [NVMeFix](https://github.com/acidanthera/NVMeFix)
- **网卡与蓝牙**：[souissiak1-maker/AirportRTW](https://github.com/souissiak1-maker/AirportRTW) · [OpenIntelWireless / itlwm](https://github.com/OpenIntelWireless/itlwm) · [IntelBluetoothFirmware](https://github.com/OpenIntelWireless/IntelBluetoothFirmware) · [BrcmPatchRAM](https://github.com/acidanthera/BrcmPatchRAM) · [AppleIGC](https://github.com/SongXiaoXi/AppleIGC)
- **同机型底座**：[cssn12333/RedmiBook-Pro-15S-2021-Hackintosh](https://github.com/cssn12333/RedmiBook-Pro-15S-2021-Hackintosh) · [qhuyduong/RedmiBook-Pro-15S-hackintosh](https://github.com/qhuyduong/RedmiBook-Pro-15S-hackintosh)
- **macOS 生态工具**：[BetterDisplay](https://github.com/waydabber/BetterDisplay) · [AltTab](https://github.com/lwouis/alt-tab-macos) · [Stats](https://github.com/exelban/stats) · [LinearMouse](https://github.com/linearmouse/linearmouse) · [FlClash](https://github.com/chen08209/FlClash)

第三方 kext 与 OpenCore 二进制文件版权归各自作者所有；本仓库仅供学习交流与同平台适配参考，如对你有帮助欢迎点个 **Star** ⭐。
