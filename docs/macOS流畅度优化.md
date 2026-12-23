# macOS 流畅度优化（MacBook 实测，黑苹果同样适用）

> 来源：2026-12-20 在 MacBook Pro（M1 / 16GB / macOS 27.0）上实测排查后沉淀。
> 原则：保留 Liquid Glass 玻璃感与时钟屏保，不开「降低透明度」，不关 Spotlight 索引/iCloud/Time Machine。

## 一、先诊断再优化

活动监视器看三项，判断卡顿来源：

| 指标 | 健康参考 | 本次实测（优化前） |
|---|---|---|
| 被压缩内存 | < 1GB | 7.5GB |
| 已使用的交换 | 0 | 1.63GB |
| WindowServer %CPU | 空闲个位数 | 39%–48% |
| 进程 / 线程数 | — | 794 / 5021 |

结论：CPU 没跑满，卡顿主因是**内存压缩积累 + 长驻进程状态劣化**（备忘录 518 线程未响应、WindowServer 累计 CPU 27 小时），不是算力不够。

## 二、收益最大：重启

- 压缩内存和 swap 文件在运行中不会自行缩小，重启是唯一清法。
- 重启时**不要勾「重新打开窗口」**。
- 实测效果：压缩 7.5GB → 236.5MB，swap 1.63GB → 0，进程 794 → 613，线程 5021 → 2694。
- 经验：压缩内存涨到几个 GB 就重启一次，别等 App 挂死。
- 开机后 corespotlightd/mds_stores 冲高是 Spotlight 补索引，插电空闲放一会儿自落，不要急着重建索引（重建反而全盘重扫更卡）。持续 60%+ 数小时再考虑把高频变动目录（node_modules、VM、构建输出）加入「聚焦 → 搜索隐私」。

## 三、系统设置优化（保留玻璃感）

- **减弱动态效果**：系统设置 → 无障碍 → 动态效果 → 开。玻璃材质保留，窗口动画/调度中心过渡变淡入淡出，WindowServer 少算动画帧。
- **不开启「降低透明度」**：它确实是降 WindowServer 负载最有效的单项（约 -40%~70%），但会失去玻璃感，按个人偏好取舍。
- **聚焦**：关「显示相关内容」（互联网/合作伙伴建议）、关「帮助 Apple 改进搜索」。
- **连续互通**：关 iPhone 小组件（iPhone 镜像保留）；隔空投送设「没有人」或「仅联系人」；隔空播放接收器不用就关（需触控 ID/密码确认）。
- **自动连接 iPhone**：关自动连接，用时手动连接（iPhone 镜像/连续互通）。
- 本来就该是关的（核查确认即可）：台前调度、桌面/台前调度小组件显示、程序坞建议 App、屏幕时间 App 与网站活动、菜单栏 Siri 图标。
- **时钟屏保保留**，不换静态壁纸。
- 窗口习惯：Chrome/Orca 等大窗别长期全屏叠放，合成表面越少 WindowServer 越轻。
- 显示缩放：缩放分辨率（如 1680×1050）比默认（1440×900）多一层渲染，空间够用时优先默认。

## 四、动画即时化（defaults 命令）

```bash
# 关闭窗口打开/关闭动画
defaults write NSGlobalDomain NSAutomaticWindowAnimationsEnabled -bool false

# 窗口缩放与弹窗即时响应
defaults write NSGlobalDomain NSWindowResizeTime -float 0.001

# 取消快速预览动画延迟
defaults write NSGlobalDomain QLPanelAnimationDuration -float 0

# 关闭访达动画（需重启访达生效）
defaults write com.apple.finder DisableAllAnimations -bool true
killall Finder

# 关闭窗口随壁纸动态着染色
defaults write NSGlobalDomain AppleReduceDesktopTinting -bool true
```

恢复默认：把对应键 `defaults delete NSGlobalDomain <键名>`（访达为 `defaults delete com.apple.finder DisableAllAnimations` 后 `killall Finder`），重新登录生效。

## 五、登录项与后台瘦身

- 系统设置 → 通用 → 登录项与扩展：登录时打开只留必需项；后台 App 活动关掉不用的（手势工具、剪贴板工具、IDE 的后台项等，关后台不影响手动打开）。
- 进程数降下来，内存压缩积累也慢。

## 六、明确不推荐

- 关 swap / `vm_compressor=0`：Apple Silicon 上可能 kernel panic。
- `killall WindowServer`：等于强制注销，未保存工作会丢；正常重启即可。
- 清空 `~/Library/Caches` 全家桶：治标，重建缓存更慢。
- 关 Spotlight 索引本身、iCloud 同步、Time Machine：省的少、丢的功能大。
- `sudo purge`：只能清缓存，治不了压缩内存积累。
