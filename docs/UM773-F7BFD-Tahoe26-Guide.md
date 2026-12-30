# Minisforum UM773 Lite (F7BFD) — macOS Tahoe 26.7.3 双系统安装计划、排障分析与软件/设置复用清单

> **实机落地更新**：当前 UM773 Lite 已成功稳定运行 **macOS Sequoia 15.8.3 (`24H241`)**，完整实机状态、AX210 蓝牙/I225-V 有线/风扇 iCloud 照片扫描踩坑解决、Windows 跨系统迁移与参考资料请见：[UM773-Lite-Sequoia15-实战经验与踩坑指南.md](./UM773-Lite-Sequoia15-实战经验与踩坑指南.md)。

> 更新时间：2026-12-29  
> 用途：供晚上回到家中继续在 **Minisforum UM773 Lite (F7BFD)** 上排查 `CoreAnalyticsHub start completed` 卡点、完成 macOS Tahoe 26.7.3 双系统安装，并按本机（RedmiBook Pro 15S, macOS 15.8.3 / 24H241）快照快速复用软件与系统设置。  
> 本文档不含任何真实 SMBIOS 序列号、MLB、UUID、ROM、密码或 Token。

## 一、目标主机硬件基线与实测磁盘布局

### 1. 硬件基线

| 项目 | 实测配置 / 目标方案 |
| --- | --- |
| 主机 / 主板 / BIOS | Minisforum Venus 系列（UM773 Lite）/ Shenzhen Meigao `F7BFD` / AMI `1.15`（`2.22.1289` 简化版 BIOS） |
| CPU | AMD Ryzen 7 7735HS（Rembrandt-R, Zen 3+, 8 核 16 线程，核心数十六进制 `08`） |
| 核显 | AMD Radeon 680M（RDNA 2, `1002:1681`, BIOS 已分 4 GB UMA） |
| 内存 | 32 GB DDR5-4800（2 × 16 GB Crucial `CT16G48C40S5.C8A1`） |
| 网络 | 有线 Intel I225-V（`8086:15F3`）；无线/蓝牙 Intel Wi-Fi 6E AX210 |
| 音频 | Realtek HDA 板载 3.5mm + 外接 USB 音频 2.0 |
| 显示器 | 单屏 1080p，**仅 HDMI 接口**（Phase 5 开启 680M 加速后需前置 USB4 + USB-C 转 HDMI 线） |
| BIOS 可见项 | `SATA controller = Enabled`、`OnBoard Audio = Enabled`、`SR-IOV Support = Disabled`、`GFX Configuration`；**简化 BIOS 未暴露 `Above 4G Decoding`、`SVM` 开关** |
| 目标系统 | **macOS Tahoe 26.7.3** + OpenCore `1.0.8`（`REL-108-2026-09-27`）+ SMBIOS `MacPro7,1` |

### 2. 实测磁盘分区布局（DiskGenius / EasyUEFI 截图核对）

| 磁盘 | 分区 | 容量 | 说明 |
| --- | --- | --- | --- |
| `HD0: CT240BX500SSD1`（224 GB, GPT） | `杂七杂八 (C:)` | 223.57 GB NTFS | **数据盘，严禁触碰** |
| `HD1: Lexar 512GB SSD`（477 GB, GPT） | `Z(0)` | 300 MB FAT32 | **Windows Boot Manager EFI（切勿整盘格式化！）** |
| | `MSR(1)` | 128 MB | Windows MSR 保留分区 |
| | `系统 (D:)` | 150.00 GB NTFS | Windows 11 系统盘 |
| | `软件 (E:)` | 226.52 GB NTFS | 工作目录 `E:\DSwork\um773-hackintosh\` |
| | `OPENCORE(4)`（`W:\`） | 300 MB FAT32 | 独立 OpenCore 引导分区 |
| | `未分配` | 99.70 GB | **macOS Tahoe 目标安装空间** |
| `RD2: Samsung Flash Drive`（60 GB, GPT） | `EFI (U:)` | 200 MB FAT32 | OpenCore 安装期引导 EFI（含 `BOOTx64.efi` / `OpenCore.efi` / `config.plist`） |
| | `PE (V:)` | 666 MB FAT32 | WinPE（OpenCore 菜单中显示为 `1. Windows (external)`） |
| | `分区 (W:)` | 19.52 GB HFS+ | Tahoe `26.7.3` 离线安装镜像 |

> **关键安全提醒**：Windows 引导位于 **Lexar 512GB 的 `Z(0)` 分区**，并非 `CT240BX500SSD1`。安装 macOS 时只能将 Lexar 上的 **99.70 GB 未分配空间**抹为 APFS，**严禁抹除整块物理磁盘**。

## 二、排查进展时间线与当前卡点

| 阶段 | 改动 | 结果 | 结论 |
| --- | --- | --- | --- |
| 初始启动 | `SetupVirtualMap=False`、`DevirtualiseMmio=False`、`AMD_Vanilla` 旧 master（25 条） | 卡死在 `#[EB|LOG:EXITBS:START]`，零跑码 | `opencore-2026-12-29-000153.txt` 实为 262,144 字节全 `0x00`（硬关机前 FAT32 未刷盘） |
| PR #215 更新 | 替换为 `AMD_Vanilla` **PR #215**（`laobamac`, `a174cca`, 27 条，含 `26.4+` `thread_invoke` `0x490` 修复与 `probeBusGated 26.0+`） | 仍卡死在 `#[EB|LOG:EXITBS:START]` | PR #215 是必需项，但单独不足以越过 `EXITBS:START` |
| A 组 | `SetupVirtualMap=True`（暂关 `AirportItlwm`、`SimpleHDA`） | 仍卡死在 `#[EB|LOG:EXITBS:START]` | 排除 `SetupVirtualMap=True` |
| **B 组（重大突破）** | `SetupVirtualMap=False` + **`DevirtualiseMmio=True`**（确认 Windows Fast Startup `HiberbootEnabled=0`） | **成功越过 `EXITBS:START` 并进入 verbose 跑码！** 跑过 `AppleCredentialManager`、`AppleKeyStore`、`AppleLockdownMode`，停在 **`CoreAnalyticsHub start completed`** | **AMD Rembrandt 在 Tahoe 26.7.3 下必须开启 `DevirtualiseMmio=True`** |
| 最小 Kext + MCE | 仅留 6 个 kext + 补装 `AppleMCEReporterDisabler.kext` v1.2（含 `Mac-27AD2F918AE68F61`），其余 9 个 kext 暂关 | 仍停在 **`CoreAnalyticsHub start completed`** | 已排除 9 个外设 kext 与 MCE 报错干扰（`AppleMCEReporterDisabler` 保留） |

### 当前 `EFI/OC/config.plist` 已生效的关键状态

- **Booter -> Quirks**：`DevirtualiseMmio=True`、`SetupVirtualMap=False`、`EnableWriteUnprotector=False`、`RebuildAppleMemoryMap=True`、`SyncRuntimePermissions=True`、`AvoidRuntimeDefrag=True`、`EnableSafeModeSlide=True`、`FixupAppleEfiImages=True`、`ProvideCustomSlide=True`、`ProvideMaxSlide=0`、`ResizeAppleGpuBars=-1`。
- **Kernel -> Quirks**：`DisableLinkeditJettison=True`、`PanicNoKextDump=True`、`PowerTimeoutKernelPanic=True`、`ProvideCurrentCpuInfo=True`、`SetApfsTrimTimeout=0`、`DisableIoMapper=False`。
- **Kernel -> Emulate**：`DummyPowerManagement=True`。
- **Kernel -> Patch**：27 条（`AMD_Vanilla` PR #215，4 处 `Force cpuid_cores_per_package` 均为 `08`）。
- **Kernel -> Add（当前 7 个启用）**：`Lilu`、`VirtualSMC`、`ForgedInvariant`、`RestrictEvents`、`AppleMCEReporterDisabler`、`USBToolBox`（1.2.0 Tahoe WIP）、`UTBMap`（非原生模式，无 `model` 绑定）。
- **ACPI -> Add**：仅 `SSDT-EC.aml`、`SSDT-USBX.aml`；`ACPI -> Patch` 全为 `False`。
- **SMBIOS**：`MacPro7,1`（`Automatic=True`、`UpdateSMBIOSMode=Create`）。
- **UEFI -> Drivers**：`OpenRuntime.efi`、`HfsPlus.efi`、`ResetNvramEntry.efi`。
- **NVRAM**：`boot-args = -v debug=0x100 keepsyms=1 e1000=0`、`csr-active-config = 03080000`。

## 三、`CoreAnalyticsHub start completed` 深度原因分析与排查清单

在 macOS Tahoe 26（Darwin 25.x）启动顺序中，`CoreAnalyticsHub::start(IOService *)::229: CoreAnalyticsHub start completed` 之后立刻进入 **ACPI CPU 对象/电源管理初始化、IOMMU/DMA 映射、PCIe 资源分配与 USB 控制器枚举**。在无 verbose 报错且硬卡死的场景下，按可能性从高到低排列如下：

### P0（晚上回到家第一步立刻验证）

1. **PCIe 资源分配与 `Above 4G Decoding` 缺失 → `npci=0x2000`（不行再试 `npci=0x3000`）**
   - 原因：UM773 Lite 的简化 AMI `2.22.1289` BIOS 没有暴露 `Above 4G Decoding` 开关。同平台 **Ryzen 5 7535HS + Tahoe 26.7.3** 成功案例（`Acer-Nitro-V15-Ryzen-7535HS-Radeon660M`）明确在 `boot-args` 中使用了 `npci=0x2000`。
   - 改法：`NVRAM -> boot-args` 追加 `npci=0x2000`（若仍卡，下次改试 `npci=0x3000`）。

2. **IOMMU / DMA 映射冲突 → `DisableIoMapper = True`**
   - 原因：当前 `Kernel -> Quirks -> DisableIoMapper = False`，且 BIOS 未提供 IOMMU/VT-d 相关手动选项。同平台 Tahoe 26.7.3 成功案例同样启用了 `DisableIoMapper = True`。
   - 改法：`Kernel -> Quirks -> DisableIoMapper = True`。

3. **排除 `USBToolBox.kext` 1.2.0（Tahoe WIP）与 `UTBMap.kext`**
   - 原因：目前挂载的 `USBToolBox 1.2.0` 来自 `tahoe` WIP 分支，且 UM773 的 `UTBMap` 包含 5 个控制器（`XHC0`–`XHC4`）。在 `CoreAnalyticsHub` 后进入 USB 枚举时也可能直接卡死控制器。
   - 改法：安装排查阶段先把 `USBToolBox.kext` 与 `UTBMap.kext` 也改为 `Enabled = False`，仅保留 **`Lilu`、`VirtualSMC`、`ForgedInvariant`、`RestrictEvents`、`AppleMCEReporterDisabler`** 5 个核心 kext。

### P1（如果 P0 三项组合后仍卡在同一行，逐个测试）

4. **缺少 `SSDT-PLUG-ALT.aml` / `SSDT-CPUR.aml`（高度疑似！）**
   - 证据：多起 **AMD + Tahoe 26** 卡死在 `CoreAnalyticsHub start completed` 的社区案例（`nullmoth/1401#178`、AMD OS X 论坛 `errors-booting-macos-26`）都指向 **缺少 `SSDT-PLUG-ALT.aml`（用 `corpnewt/SSDTTime` 从本机 DSDT 生成 `PluginType`）**。当前 `ACPI -> Add` 只有 `SSDT-EC.aml` 和 `SSDT-USBX.aml`，没有 `SSDT-PLUG-ALT.aml`。
   - 改法：用 `SSDTTime` 从 UM773 本机 DSDT 生成 `SSDT-PLUG-ALT.aml`（必要时查看工具是否提示 `SSDT-CPUR.aml`），放入 `EFI/OC/ACPI/` 并在 `config.plist` 中启用。

5. **SMBIOS 切换对照：`MacPro7,1` → `MacBookPro16,2`**
   - 原因：UM773 Lite 本质上是**移动端 Rembrandt APU（Ryzen 7 7735HS + Radeon 680M）**。近期两份 **Rembrandt + Tahoe 26.7.3** 公开成功案例（`Acer Nitro V 15 7535HS` 与 `Lenovo IdeaPad 5 Pro 16ARH7 6800HS`）均使用笔记本 SMBIOS（如 `MacBookPro16,2`）。
   - 改法：临时用 `GenSMBIOS` 生成 `MacBookPro16,2` 测试是否越过 `CoreAnalyticsHub`。

6. **检查 `ReleaseUsbOwnership`、`ResizeAppleGpuBars` 与 `CustomSMBIOSGuid`**
   - `UEFI -> Quirks -> ReleaseUsbOwnership = True`（防止 BIOS 没释放 USB 控制器）；
   - `Booter -> Quirks -> ResizeAppleGpuBars = 0`（当前 `-1`，若 UEFI 固件 Resizable BAR 表项异常可切 `0`）；
   - `Kernel -> Quirks -> CustomSMBIOSGuid = True` + `PlatformInfo -> UpdateSMBIOSMode = Custom`。

7. **补丁对比与早期调试**
   - 当前启用 #23（`algrey/Zormeister Fix PAT 15.0+`），#24（`Shaneee/Zormeister`）关闭。`Radeonized v2.0` 会在 Tahoe 上处理 PAT WC，因此安装期仅在 P0/P1 其他项无效时做单变量 A/B。
   - **禁止**在 `boot-args` 中加入 `msgbuf=1048576` 或 `slide=0`（同平台 Tahoe + AMD 实测这两个参数会破坏启动）。
   - 每次改完 `boot-args` 务必先执行 `4. Reset NVRAM`（或确认 `NVRAM -> Delete` 包含 `boot-args`）。

### P2（兜底方案）

8. **核验离线安装镜像完整性 & 备选“Sequoia 先装后升 Tahoe”**
   - 确认 19.52 GB HFS+ 离线镜像写入无坏块、无文件截断；
   - 如果 Tahoe `26.7.3` 在 UM773 简化 BIOS 上持续卡死，可参考 AMD OS X 社区建议：先用 **macOS Sequoia 15.8** 跑通安装与 EFI 调优，再评估是否原地升级到 Tahoe 26。

### 装完后的 Tahoe 26 特有避坑提醒

- **FileVault 陷阱**：Tahoe 26 在安装/登录 iCloud 时可能自动开启 FileVault，导致 OpenCore 预引导不认密码。建议装机时**先跳过登录 iCloud**，进系统后确认 FileVault 关闭；若确实需要 FileVault，必须添加 `apfs_aligned.efi` 驱动并将 `UEFI -> APFS -> EnableJumpstart` 设为 `False`。
- **Wi-Fi**：安装期及进系统初期建议使用 `itlwm.kext` + `HeliPort`（或先插网线走 `AppleIGC`），确认稳定后再评估 `AirportItlwm`。

## 四、完整双系统实施计划（Phase 1–6）

### Phase 1：硬件采集、ACPI 与 USB（已完成主体，待按 P1 补 `SSDT-PLUG-ALT`）
1. Windows 11 下采集 Display / Net / Media ID 与磁盘 GPT 分区（已完成）。
2. `SSDTTime` 生成 `SSDT-EC.aml`、`SSDT-USBX.aml`（建议补生成 `SSDT-PLUG-ALT.aml`）。
3. `USBToolBox` 定制 `UTBMap.kext`（已生成 `XHC0`–`XHC4`）。

### Phase 2：OpenCore 1.0.8 + Tahoe 26 安装期 EFI（进行中）
- 暂不放入 `Radeonized`，先走主板后置原生 HDMI 无加速装完系统。
- `AMD_Vanilla` **PR #215**（27 条，4 处核心数 `08`）。
- `Booter -> Quirks` 保持 **B 组**（`DevirtualiseMmio=True`、`SetupVirtualMap=False`）。
- `AppleMCEReporterDisabler.kext` 必须保留（`MacPro7,1` 时）。
- 每次修改 `config.plist` 后必须通过同版本 `ocvalidate`（`0 issues`），并同时同步 U 盘 `EFI` 与 Lexar `W:\EFI`。

### Phase 3–4：分区与安装 macOS Tahoe 26.7.3
1. 仅操作 `Lexar 512GB SSD` 上已划出的 **99.70 GB 未分配空间**（绝不触碰 `Z(0)` Windows EFI 与 `CT240BX500SSD1`）。
2. 在磁盘工具中将 99.70 GB 抹为 **APFS**，安装 macOS Tahoe 26.7.3。
3. 装完后确认 `Lexar 300 MB OPENCORE(4)` 可独立双引导 Windows 11 与 macOS；**保留 U 盘上的无 `Radeonized` 急救 EFI**。

### Phase 5：部署 `Radeonized v2.0` 开启 Radeon 680M Metal 3 加速
1. 下载 [`FranciumOS-org/Radeonized`](https://github.com/FranciumOS-org/Radeonized) v2.0，运行 `Radeonize.app`（自动提取 VBIOS、打包 `RembrandtGPU.kext`、安装 `/Library/Extensions/RBAMDFramebuffer.kext` 并重建 AuxKC）。
2. 在 Lexar EFI `config.plist` 的 `boot-args` 中追加 `-rbgpuextdisp`（`ocvalidate` 校验）。
3. 关机，显示器改用 **USB-C 转 HDMI 线接前置 USB4 口**，开机验证“关于本机”显示 `AMD Radeon 680M` + 4 GB + `Metal 3`。
4. 若无信号：用急救 U 盘从后置 HDMI 启动，依次测试 `rbgpuport=1`、`2`、`3`、`4`，并用 `ioreg -rl -c RembrandtGPUPeer | tr ',' '\n' | grep port_` 排查端口。

### Phase 6：系统调优与驱动补齐
- 逐个恢复安装期暂关的 kext：`AMDRyzenCPUPowerManagement`、`SMCAMDProcessor`、`NVMeFix`、`AppleIGC`、`IntelBluetoothFirmware`/`IntelBTPatcher`/`BlueToolFixup`、`SimpleHDA`（`MinKernel=25.0.0`，无效时试 `-shdavd`）、`USBToolBox`/`UTBMap`、Wi-Fi（`itlwm` + `HeliPort` 或 `AirportItlwm`）。
- 关闭静默自动更新、配置 CoreMedia 防崩溃、Spotlight 排除开发目录、免密 `sudo` 与软件/设置迁移（见第五节）。
- 全部稳定后去掉 `boot-args` 中的 `-v`。

## 五、本机（RedmiBook Pro 15S）软件与设置复用清单

> 以下数据采集自 `@LocalMCP Wahahas MacBook Pro Local`（**macOS 15.8.3 / 24H241**，2026-12-29 实测）。

### 1. 已安装应用（`/Applications`）

| 分类 | 应用 | 版本 | 铭凡复用建议 |
| --- | --- | --- | --- |
| 效率与窗口 | AltTab | 11.7.1 | 必装 |
| 效率与窗口 | Clippi | 0.5.6 | 必装 |
| 效率与窗口 | LockIME | 1.7.2 | 必装 |
| 效率与窗口 | MaxMouse | 1.0.3 | 按需（接外接鼠标必装） |
| 效率与窗口 | BetterDisplay | 4.3.7 | 必装（HiDPI / 显示器配置） |
| 系统监控 | Stats | 3.1.5 | 必装（配合 `SMCAMDProcessor` 读真实 CPU 温度，启用 `CPU`/`RAM`/`Sensors`） |
| 系统监控 | AMD Power Gadget | 1.7.2 | 按需校验，关闭开机自启 |
| 网络与远程 | FlClash | 0.9.6 | 必装 |
| 网络与远程 | LocalMCP | 0.2.40-go | 必装 |
| 浏览器与沟通 | Google Chrome | 159.0.8154.113 | 必装，开启 `chrome://flags/#skia-graphite` |
| 浏览器与沟通 | Safari | 18.6 | 系统自带 |
| 浏览器与沟通 | WeChat | 4.2.1 | 必装 |
| AI / 开发 | Orca | 1.4.318 | 必装（可同步插件配置） |
| AI / 开发 | Alma | 0.4.3153 | 按需 |
| AI / 开发 | Antigravity | 2.42.0 | 必装 |

- **用户目录应用**（`~/Applications`）：`Claude Code URL Handler.app`
- **第三方输入法**（`/Library/Input Methods`）：`WeType.app`（微信输入法）
- **屏保**（`/Library/Screen Savers`）：`ScreenClock.saver`（等待时间 `1200` 秒 / 20 分钟）

### 2. CLI 工具与开发环境（本机无 Homebrew）

- **Node 全局**（`~/.local/node`）：`npm 11.21.3`、`@tencent-ai/codebuddy-code@2.191.3`
- **`~/.local/bin`**：`claude`、`agy`、`alma`、`orca`、`gh`、`go` / `gofmt`、`python3.12` / `pip3.12`、`rg`、`hc` / `herdr-core`
- **Shell PATH**（`~/.zshrc` & `~/.zprofile`）：
  ```zsh
  export PATH="$HOME/.local/node/bin:$PATH"
  export PATH="$HOME/.local/bin:$PATH"
  ```
- **Git 全局配置**：
  - `http.https://github.com.proxy=http://127.0.0.1:7890`
  - `credential.https://github.com.helper=!/Users/wahaha/.local/bin/gh auth git-credential`
  - `http.sslbackend=openssl`、`http.sslverify=false`、`https.sslverify=false`
- **Sudo 免密**：`/etc/sudoers.d/<用户名>`（经 `visudo -cf` 校验）

### 3. 登录项与用户级 LaunchAgents

- **登录项**：`LockIME`、`FlClash`、`Fliqlo`（按需核对是否保留）、`Stats`
- **LaunchAgents**（`~/Library/LaunchAgents`）：
  - `com.clippi.launcher.plist`
  - `com.lwouis.alt-tab-macos.plist`
  - `com.x500x.localmcp.plist`
  - `com.local.file-transfer-smtp.plist`
  - Google 更新相关（`com.google.GoogleUpdater.wake.plist`、`com.google.keystone.*.plist`）

### 4. 系统设置与偏好（含铭凡一键复刻脚本）

#### 关键差异与补充项
- **电源（`pmset`）**：本机有电池与 AC 两套；铭凡 UM773 是**台式机**，仅需复刻 `AC Power` 段（`displaysleep 30`、`sleep 0`、`hibernatemode 0`、`standby 0`、`powernap 0`、`tcpkeepalive 0`、`proximitywake 0`、`womp 0`、`networkoversleep 0`）。
- **键位与锁屏**：外接 Windows 键盘在“系统设置 → 键盘 → 修饰键”中互换左右 `Option (Alt) ↔ Command (Win)`，再添加 `Win + L` 锁屏快捷键。
- **显示器与字体**：色彩配置文件选 `sRGB Profile.icc`；1080p 外接屏若字体发虚可按需开启 `AppleFontSmoothing = 1`。
- **CoreMedia 防崩溃**（AMD 核显建议在铭凡开启）：`sudo defaults write /Library/Preferences/com.apple.coremedia allowMetalTransferSession -bool NO`。

#### 一键复刻脚本（铭凡 macOS 桌面执行）

```zsh
# 1) 外观、菜单栏与键盘速度
defaults write -g AppleInterfaceStyle -string "Dark"
defaults write -g _HIHideMenuBar -int 1
defaults write -g ApplePressAndHoldEnabled -bool false
defaults write -g InitialKeyRepeat -int 15
defaults write -g KeyRepeat -int 2
defaults write -g com.apple.swipescrolldirection -int 1
defaults write -g NSUserKeyEquivalents -dict-add "锁定屏幕" "~l"
# 可选：外接 1080p 屏若发虚再开启
# defaults -currentHost write -g AppleFontSmoothing -int 1

# 2) Dock 与 Finder
defaults write com.apple.dock autohide -bool true
defaults write com.apple.dock tilesize -int 38
defaults write com.apple.dock magnification -bool true
defaults write com.apple.dock largesize -int 69
defaults write com.apple.dock show-recents -bool false
defaults write com.apple.dock mineffect -string "scale"
defaults write com.apple.dock wvous-bl-corner -int 1
defaults write com.apple.dock wvous-br-corner -int 1

defaults write com.apple.finder FXPreferredViewStyle -string "icnv"
defaults write com.apple.finder FXDefaultSearchScope -string "SCcf"
defaults write com.apple.finder ShowHardDrivesOnDesktop -bool false
defaults write com.apple.finder ShowExternalHardDrivesOnDesktop -bool true
defaults write com.apple.finder ShowRemovableMediaOnDesktop -bool true

# 3) 屏保（20 分钟，与 30 分钟息屏衔接）
defaults -currentHost write com.apple.screensaver idleTime -int 1200

# 4) 台式机电源策略（禁用真睡眠与后台唤醒）
sudo pmset -a sleep 0 displaysleep 30 disksleep 10 hibernatemode 0 standby 0 autopoweroff 0 powernap 0 proximitywake 0 tcpkeepalive 0 womp 0 networkoversleep 0

# 5) AMD CoreMedia 防崩溃与关闭自动更新
sudo defaults write /Library/Preferences/com.apple.coremedia allowMetalTransferSession -bool NO
sudo chmod 644 /Library/Preferences/com.apple.coremedia.plist

sudo defaults write /Library/Preferences/com.apple.SoftwareUpdate AutomaticCheckEnabled -bool FALSE
sudo defaults write /Library/Preferences/com.apple.SoftwareUpdate AutomaticDownload -bool FALSE
sudo defaults write /Library/Preferences/com.apple.SoftwareUpdate AutomaticallyInstallMacOSUpdates -bool FALSE
sudo defaults write /Library/Preferences/com.apple.SoftwareUpdate ConfigDataInstall -bool FALSE
sudo defaults write /Library/Preferences/com.apple.SoftwareUpdate CriticalUpdateInstall -bool FALSE
sudo defaults write /Library/Preferences/com.apple.commerce AutoUpdate -bool FALSE

# 6) Spotlight 排除开发 / AI 目录
for d in "$HOME/Documents/coding" "$HOME/.claude" "$HOME/.omp" "$HOME/.orca"; do
  mkdir -p "$d" && touch "$d/.metadata_never_index"
done

# 7) 免密 sudo（带语法校验）
USER_NAME=$(whoami)
echo "$USER_NAME ALL=(ALL) NOPASSWD: ALL" | sudo tee "/etc/sudoers.d/$USER_NAME" > /dev/null
sudo chmod 440 "/etc/sudoers.d/$USER_NAME"
sudo visudo -cf "/etc/sudoers.d/$USER_NAME"

killall Dock Finder
```

## 六、晚上回家快速行动 Checklist

- [ ] **P0 测试**：在 `E:\DSwork\um773-hackintosh\EFI\OC\config.plist` 中同时应用：`boot-args` 加 `npci=0x2000`、`DisableIoMapper=True`、暂关 `USBToolBox` + `UTBMap`（保留 5 个核心 kext）→ `ocvalidate` 0 issues → 同步 U 盘与 `W:` → `4. Reset NVRAM` → 启动 `3. Install macOS Tahoe (external)`。
- [ ] **若仍卡 `CoreAnalyticsHub`**：用 `SSDTTime` 从本机 DSDT 生成并挂载 **`SSDT-PLUG-ALT.aml`**（P1-4）重试；再不行依次测 `npci=0x3000` 与 SMBIOS `MacBookPro16,2`（P1-5）。
- [ ] **越过后**：安装 Tahoe 26.7.3 到 Lexar **99.70 GB 未分配空间**（先跳过登录 iCloud 防 FileVault）。
- [ ] **进桌面后**：跑 Phase 5（`Radeonized v2.0` + `-rbgpuextdisp` + 前置 USB4 转 HDMI），再逐个恢复 kext 并执行第五节脚本与软件安装。
