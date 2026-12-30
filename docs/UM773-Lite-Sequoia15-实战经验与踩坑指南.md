# Minisforum UM773 Lite (F7BFD) 黑苹果 macOS Sequoia 15.8.3 实战经验与踩坑指南

本文记录 **铭凡 Minisforum UM773 Lite（主板代号 F7BFD，Ryzen 7 7735HS / Radeon 680M）** 在 **macOS Sequoia 15.8.3 (`24H241`) + Windows 双系统**下的实机验证状态、核心问题根因与解决方案、从 Windows 跨系统迁移开发环境与 Chrome 数据的实战方法，以及相关上游参考资料。

> **隐私说明**：本文档不包含任何真实三码（Serial / MLB / UUID / ROM）、MAC 地址、个人账号、密钥或私域域名。

---

## 一、实机硬件基线与工作状态

| 部件 | 实机规格 | 状态 | 驱动 / 实测说明 |
| --- | --- | :---: | --- |
| CPU | AMD Ryzen 7 7735HS（8C16T，Rembrandt） | ✅ | AMD 8 核内核补丁；稳定性优先，暂不启用 `AMDRyzenCPUPowerManagement` / `SMCAMDProcessor` |
| 核显 | AMD Radeon 680M（RDNA2） | ✅ | Metal 加速正常（系统识别为 `AMD Radeon RX 6600 4 GB`），外接 `1920×1080 @ 60Hz` 流畅 |
| 内存 | 32 GB DDR5 | ✅ | 正常识别 |
| Wi-Fi | Intel AX210（`en1`） | ✅ | 长期稳定在线，建议作为主力网络并排在服务顺序首位 |
| 蓝牙 | Intel AX210 USB 蓝牙 | ✅ | `IntelBluetoothFirmware 2.5.3` + `IntelBTPatcher 2.5.3` + `BlueToolFixup 2.7.3` + NVRAM 修复 + 冷启动后完全正常 |
| 有线网卡 | Intel I225-V rev 03 / B3（`8086:15f3`） | ⚠️ | 详见下方「问题 2」：`AppleIGC` 与原生 `DriverKit` 均存在稳定性或链路协商坑 |
| 声卡 | Realtek ALC269 | ✅ | `AppleALC 1.9.9` + `alcid=11` |
| 风扇 / 温控 | SuperIO（ACPI `SBRG → SIO1`） | ⚠️ | macOS 无法软件调速，需进 BIOS 调 Smart Fan 曲线或功耗模式（双系统通用） |
| 双系统引导 | Windows + macOS Sequoia 15.8.3 | ✅ | OpenCore 设为 UEFI 第一启动项；Windows 开启 `RealTimeIsUniversal=1` 统一 UTC 时间 |

---

## 二、典型问题排查与解决方案

### 1. Intel AX210 蓝牙无法开启 / 固件异常

- **现象**：已加载 `IntelBluetoothFirmware`、`IntelBTPatcher`、`BlueToolFixup`，但系统内蓝牙无法打开或搜索不到设备。
- **根因**：Sequoia 下缺少必要的 NVRAM 蓝牙键值，且 Windows 与 macOS 切换时**热重启不会重置 AX210 蓝牙固件状态**。
- **解决**：
  1. 在 `EFI/OC/config.plist` 的 `NVRAM → Add` 与 `NVRAM → Delete` 的 `7C436110-AB2A-4BBB-A880-FE41995C9F82` 下添加：
     - `bluetoothExternalDongleFailed` = `<00>`（Data）
     - `bluetoothInternalControllerInfo` = `<0000000000000000000000000000>`（14 字节零，Data）
  2. 保存后**彻底关机断电 10–15 秒再冷启动**（切勿直接点重启）。
  3. 验机：`system_profiler SPBluetoothDataType` 显示 `State: On`、固件版本正常加载且可同步/配对蓝牙耳机即成功。

---

### 2. Intel I225-V (`8086:15f3` rev 03 / B3) 有线网卡排查记录

实机对两种主流方案进行了对比验证：

- **方案 A：`AppleIGC 1.8.1` + `boot-args` 加 `e1000=0`**
  - 表现：能协商 `1000baseT <full-duplex,flow-control>` 并通过 DHCP 拿到 IP，也能短时收发数据包，但在高并发或空闲一段时间后可能出现 TX/RX 环假死（网关 ARP `incomplete`、100% 丢包）或掉回 `status: inactive`。
- **方案 B：禁用 `AppleIGC` + 移除 `e1000=0` + `DeviceProperties` 伪装 `device-id = <F2150000>`（I225-LM）与 `built-in = <01>`，走 Sequoia 原生 `DriverKit-AppleEthernetE1000.dext`**
  - 表现：DriverKit 驱动可正常匹配并绑定到 `en0`，但在 AMD 平台上容易卡在 `status: inactive`（无载波、收发包为 0）。
- **建议**：
  - 在「系统设置 → 网络 → 设定服务顺序」中始终把 **Wi-Fi（AX210）放第一位**，避免有线异常时整机断网。
  - 若需要继续折腾有线，可测试升级最新 `AppleIGC` 或关闭路由器/网卡的节能以太网（EEE）；追求省心稳定直接用 AX210 Wi-Fi 即可。

---

### 3. 刚装完系统风扇时不时狂转（CPU 飙到 200%+）

- **现象**：桌面空载或轻度浏览时，风扇隔几分钟突然呼地拉高一次。
- **实测抓包元凶**：
  - `VTDecoderXPCService`（~115% CPU）+ `mediaanalysisd`（~86%–118% CPU）
  - `photolibraryd` + `photoanalysisd`
  - `WallpaperVideoExtension`（~6.6% CPU，Sequoia 默认动态航拍视频壁纸解码）
- **核心原理（为什么 iCloud 照片在别的设备识别过了，新电脑还要重算？）**：
  - 苹果采用**端侧隐私计算（On-Device Processing）**架构：iCloud 云端仅同步照片/视频本体、相册结构、编辑记录和手动标注的人物姓名，**不会把视觉特征向量、实况文本（OCR）、物体/场景分类与视频逐帧检索索引上传同步**。
  - 新 Mac 首次登录 iCloud 照片时，系统会把缩略图与视频拉下来重新做全量端侧 AI 扫描。白苹果（Apple Silicon）走低功耗 **Neural Engine + 硬解**，几乎无感；x86 黑苹果没有 Neural Engine，且部分视频抽帧会回退到 `VTDecoderXPCService` 走 **CPU 软解**，瞬间吃满多核并顶到 7735HS 温控墙。
- **根治方法（若主机不需要本机同步 iCloud 照片）**：
  1. 在 **系统设置 → Apple 账户 → iCloud → 照片** 关闭「同步此 Mac」。
  2. 禁用用户级后台分析与图库同步守护进程（立即生效，随时可用 `launchctl enable` 恢复）：
     ```bash
     UID_NUM=$(id -u)
     for svc in com.apple.mediaanalysisd com.apple.photoanalysisd com.apple.photolibraryd com.apple.cloudphotod; do
       launchctl disable "gui/${UID_NUM}/${svc}"
       launchctl bootout "gui/${UID_NUM}/${svc}" 2>/dev/null || true
     done
     ```
  3. 删除本地缓存图库 `~/Pictures/Photos Library.photoslibrary`（仅删除本机缓存，**不影响 iCloud 云端照片**）。
  4. 在「系统设置 → 墙纸」将动态视频壁纸换为静态图片，消除 `WallpaperVideoExtension` 解码开销。
  - **实测效果**：执行后单进程最高 CPU 从 **200%+ 直接降至 2% 以内**，风扇即刻恢复安静。

---

### 4. 风扇能否在 macOS 下手动调速？

- **结论**：**macOS 系统内无法手动调速**。UM773 主板风扇由 LPC 总线下的 **SuperIO（`SBRG → SIO1`）** 独立硬件控温，macOS 下的调速工具（Macs Fan Control / Stats 等）只能操作苹果 SMC 键，无法写 SuperIO PWM 寄存器；即使加载 `SMCSuperIO.kext` 也最多只读转速。
- **正确姿势**：开机按 `Del` 进 BIOS，在 **Smart Fan / Hardware Monitor** 中调高起转温度阈值、拉平中低温 PWM 曲线，或把电源模式调成 **Quiet / 静音（TDP 压至 30–35W）**，**macOS 与 Windows 双系统同时生效**。

---

### 5. 常用软件与外设避坑

- **BetterDisplay 版本锁定**：Sequoia 15.8.3 必须使用 **`v4.3.7`**，`v5.4.1` 会因系统版本不兼容报 `-10825`。
- **Windows 布局键盘修饰键对调**：将 `Option ↔ Command` 映射写入对应 USB 键盘的 `com.apple.keyboard.modifiermapping.<VID>-<PID>-0`，并配置全局快捷键 `NSUserKeyEquivalents` 将「锁定屏幕」映射为 `~l`（即 `Option/Win + L`）。
- **鼠标侧键无反应**：macOS HID 层原生能识别标准 5 键鼠标（含 Button 4 / Button 5），但系统默认不绑定前进/后退。需安装并运行 **LinearMouse**（开源免费）或 **超级鼠标（MaxMouse）**，并在「系统设置 → 隐私与安全性」中授予**辅助功能**与**输入监控**权限。
- **微信输入法（WeType）**：安装后精简 `com.apple.HIToolbox AppleEnabledInputSources`，仅保留 `ABC` + `WeType` + `CharacterPaletteIM`，移除系统自带拼音（`SCIM`），减少切换干扰。
- **台式机电源与稳定性基线**：
  - `pmset -a sleep 0 displaysleep 30 disksleep 10 hibernatemode 0 standby 0 autopoweroff 0 powernap 0 proximitywake 0 tcpkeepalive 0 womp 0 networkoversleep 0`
  - 禁用 CoreMedia 硬件转码兼容雷区：`/Library/Preferences/com.apple.coremedia allowMetalTransferSession = NO`（权限 `644`）
  - 开发与 AI 工具目录（`~/Documents/coding`、`~/.claude`、`~/.omp`、`~/.orca`）放入 `.metadata_never_index` 排除 Spotlight 索引。

---

## 三、Windows → macOS 同机跨系统迁移经验

双系统下 macOS 可直接只读挂载 Windows NTFS 分区（`/Volumes/<系统盘>/Users/<用户名>`），无需网盘中转即可完成大部分开发环境迁移：

### 1. SSH / Git / GitHub CLI / npm
- **`~/.ssh/`**：拷贝 `id_ed25519`、`id_ed25519.pub`、`known_hosts`、`config`，必须做 3 步修正：
  1. 将 `config` 里的 `IdentityFile C:\Users\...\id_ed25519` 改写为 `~/.ssh/id_ed25519`；
  2. 清除 CRLF（`sed 's/\r$//'`）；
  3. 修正权限：`chmod 700 ~/.ssh && chmod 600 ~/.ssh/id_ed25519 ~/.ssh/config`。
- **Git & GitHub CLI**：拷贝 `.gitconfig`、`.git-credentials`（`600`）、`.npmrc`；将 Windows `AppData/Roaming/GitHub CLI/{config.yml,hosts.yml}` 迁至 `~/.config/gh/`（`hosts.yml` 设 `600`），`gh auth status` 即可直接恢复登录态。

### 2. Claude Code / AI CLI 与插件、字体迁移
- **路径与脚本跨平台适配**（直接拷贝 `~/.claude` 后必须处理）：
  1. 将 `plugins/installed_plugins.json` 与 `plugins/known_marketplaces.json` 中的 `C:\Users\<user>` 重写为 `/Users/<user>` 并将反斜杠转为 `/`。
  2. 若使用了 `oh-my-claude` 状态栏（原 Windows 为 `statusline.cmd` 调用 `node.exe`），需新建原生 `statusline.sh`（`chmod +x`）调用 macOS `node` 并更新 `settings.json` 的 `statusLine.command`。
  3. 清理 `settings.json` 中残留的 Windows `cmd.exe` / `*.exe` hooks，避免 macOS 每次对话触发钩子报错。
  4. 将 `scripts/*.mjs`、`commands/*.md` 等文本脚本做 CRLF → LF 转换，防止 `#!/usr/bin/env node\r` 报 `No such file or directory`。
- **编程与 Nerd Font 字体**：将 Windows `AppData/Local/Microsoft/Windows/Fonts/*.ttf`（如 `MapleMono-NF-CN`、`JetBrains Mono`、`SymbolsNerdFont`、`LXGWWenKai`）直接拷贝到 `~/Library/Fonts/`（`chmod 644`），终端和 IDE 选用 `Maple Mono NF CN` 即可完美渲染 HUD 图标。

### 3. Chrome 书签、扩展与油猴（Tampermonkey）脚本
- **可直拷项**（需先完全退出 macOS Chrome）：
  - `Bookmarks` 书签文件
  - `Local Extension Settings/<ext_id>`（**油猴 Tampermonkey 为 `dhdgffkkebhmkfjojejmpbldmpobfkfo`**）、`Sync Extension Settings/<ext_id>` 以及 `IndexedDB/chrome-extension_<ext_id>_0.indexeddb.*`
  - **关键细节**：拷贝后务必删除每个 LevelDB 目录下的 `LOCK` 文件，并建议另留一份备份防止新装扩展覆盖。
- **自动批量安装商店扩展**：在 `~/Library/Application Support/Google/Chrome/External Extensions/` 下为每个扩展 ID 生成 `<ext_id>.json`：
  ```json
  {
    "external_update_url": "https://clients2.google.com/service/update2/crx"
  }
  ```
- **不可跨系统直拷项**：Windows Chrome 的已保存密码（`Login Data`）和 `Cookies` 受 Windows DPAPI / App-Bound 加密绑定，macOS 无法解密，需通过 Chrome 账号同步或导出 CSV 迁移。

### 4. FlClash 代理优化（macOS）
- 核心保持 `unified-delay: true`、`tcp-concurrent: true`、`log-level: error`、`ipv6: false`，规则集使用二进制 `.mrs` 格式，DNS 启用 `respect-rules: true` 与去重 DoH。
- 不看历史流量图表时关闭 `trafficStatistics`（减少 `usage.sqlite-wal` 持续落盘）；在「绕过域」补充个人自建域名与 `::1`。
- 未开 TUN 仅用系统代理时，在 `~/.zshrc` 加入**端口探测型智能代理**（检测到 `127.0.0.1:7890` 监听才自动导出，代理关闭时不影响终端直连）：
  ```zsh
  proxy_on() {
    export http_proxy="http://127.0.0.1:7890" https_proxy="http://127.0.0.1:7890" all_proxy="socks5://127.0.0.1:7890"
    export HTTP_PROXY="$http_proxy" HTTPS_PROXY="$https_proxy" ALL_PROXY="$all_proxy"
    export no_proxy="localhost,127.0.0.1,::1,192.168.0.0/16,10.0.0.0/8,172.16.0.0/12,*.local"
    export NO_PROXY="$no_proxy"
  }
  proxy_off() { unset http_proxy https_proxy all_proxy HTTP_PROXY HTTPS_PROXY ALL_PROXY no_proxy NO_PROXY; }
  nc -z -G 1 127.0.0.1 7890 >/dev/null 2>&1 && proxy_on
  ```

---

## 四、参考资料与上游项目

### 核心引导与内核补丁
- [Dortania OpenCore Install Guide](https://dortania.github.io/OpenCore-Install-Guide/) — OpenCore 官方权威装机与排障手册
- [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg) — OpenCore 引导加载器与配置规范
- [AMD_Vanilla](https://github.com/AMD-OSX/AMD_Vanilla) — AMD Ryzen 平台 macOS 内核补丁

### 硬件驱动（Kexts）
- [VirtualSMC](https://github.com/acidanthera/VirtualSMC) — SMC 模拟核心驱动
- [AppleALC](https://github.com/acidanthera/AppleALC) — 原生声卡注入（ALC269 使用 `alcid=11`）
- [OpenIntelWireless / itlwm](https://github.com/OpenIntelWireless/itlwm) — Intel AX210 Wi-Fi 驱动
- [OpenIntelWireless / IntelBluetoothFirmware](https://github.com/OpenIntelWireless/IntelBluetoothFirmware) — Intel 蓝牙固件与 `IntelBTPatcher`
- [BrcmPatchRAM / BlueToolFixup](https://github.com/acidanthera/BrcmPatchRAM) — macOS Monterey+ 蓝牙栈修复
- [AppleIGC](https://github.com/SongXiaoXi/AppleIGC) — Intel I225-V / I226-V 有线网卡社区驱动
- [NVMeFix](https://github.com/acidanthera/NVMeFix) — 第三方 NVMe 固态硬盘电源管理与兼容修复

### 常用生态工具
- [BetterDisplay](https://github.com/waydabber/BetterDisplay)（Sequoia 锁定 `v4.3.7`）
- [AltTab](https://github.com/lwouis/alt-tab-macos) — Windows 风格窗口切换
- [Stats](https://github.com/exelban/stats) — 菜单栏硬件状态监控
- [LinearMouse](https://github.com/linearmouse/linearmouse) — 开源鼠标侧键映射与滚轮/加速定制
- [FlClash](https://github.com/chen08209/FlClash) — 跨平台 Mihomo 代理客户端
- [oh-my-claude](https://github.com/wahaha1024/oh-my-claude) — Claude Code HUD 与主题插件套件
