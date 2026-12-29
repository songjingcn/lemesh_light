# LeMesh Light

Home Assistant 自定义集成：通过**纯本地 miIO/MIoT 协议**控制 LeMesh（乐式）Wi‑Fi 色温灯，不经过小米云端，不需要小米账号，不依赖 `python-miio`。

已在 `lemesh.light.wy02`（米家名称：墙壁灯 / 客卧灯）真机验证读写。

## 支持的设备

| 型号 | 说明 |
|---|---|
| `lemesh.light.wy02` | 情景 WiFi 色温灯 C 系列（已实测） |

其他 `lemesh.light.*` 型号允许添加，但属性映射未经验证，日志会给出提示。

## 实体

每台设备生成 2 个实体：

### `light`（灯）

| 能力 | MIoT 属性 | 说明 |
|---|---|---|
| 开关 | siid 2 / piid 1 | `true` / `false` |
| 亮度 | siid 2 / piid 2 | 设备侧 1–100，HA 侧 0–255 自动换算 |
| 色温 | siid 2 / piid 3 | 3000–6400 K，直接使用开尔文 |

### `select`（情景模式）

对应 `siid 2 / piid 5`，可选项：

| 值 | 名称 | 值 | 名称 |
|---|---|---|---|
| 0 | 自定义 | 11 | 电脑 |
| 1–4 | 自定义 1–4 | 12 | 会客 |
| 5 | 日光 | 13 | 娱乐 |
| 7 | 月光夜间 | 14 | 清晨唤醒 |
| 8 | 温馨 | 15 | 黄昏明亮 |
| 9 | 电视影院 | 16 | 夜晚助眠 |
| 10 | 阅读 | 17–20 | 我的 1–4 |

切换情景模式会连带改变亮度与色温（这是设备端行为）。实测写入当前档位不会产生副作用。

设备每 20 秒轮询一次；本地写入成功后立即刷新状态。设备离线时数据更新失败，HA 会标记实体为不可用并自动重试。

## 安装

### 手动

1. 下载 release 中的 `lemesh_light-x.y.z.zip`；
2. 解压后把 `custom_components/lemesh_light` 整个目录放到 Home Assistant 配置目录的 `custom_components/` 下；
3. 重启 Home Assistant；
4. 设置 → 设备与服务 → 添加集成 → 搜索 **LeMesh Light**。

### HACS

添加自定义仓库 `https://github.com/songjingcn/lemesh_light`（类别：Integration），安装后重启。

## 配置

在集成配置页填写：

| 字段 | 说明 |
|---|---|
| IP 地址 | 灯的局域网 IP，例如 `192.168.1.30` |
| miIO Token | 32 位十六进制 token |
| 名称 | 显示名称，例如「墙壁灯」 |

设备必须在米家 App 中完成绑定，且与 Home Assistant 处于同一网段。同一台设备重复添加会被唯一 ID 拦截，不会产生重复实体。

### 获取 token

任选其一：

- 使用 `token_extractor.exe`（Xiaomi Cloud Tokens Extractor）登录小米账号导出，输出中包含每台设备的 `IP` / `TOKEN`；
- 使用 `python-miio` 的 `miiocli cloud`；
- 从米家 App 的备份中提取。

注意：设备重置或重新配网后 token 会变化，旧的 token 会导致「设备能握手但请求超时」，此时需要用新 token 重新添加。

## 工作原理

1. UDP 54321 发送 32 字节 hello 包（magic `0x2131`），从响应头读取 `did` 与 `timestamp`；
2. `AES-128-CBC` 加密请求体，`key = md5(token)`，`iv = md5(key + token)`，PKCS7 填充；
3. 报文校验和 `md5(header + token + payload)`，头部时间戳为握手时间戳 + 2；
4. 命令为 MIoT 的 `get_properties` / `set_properties`，读取或写入上面列出的 siid/piid。

集成不发起任何公网请求。

## 已知限制

- 起夜灯、唤醒/助眠、遥控器配对等高级功能未实现；
- 这是色温灯，`siid 2 / piid 4` 的 RGB 字段虽然可读，但实际照射效果取决于色温与亮度；
- 设备 Wi‑Fi 信号弱时请求可能超时，建议在路由器上给灯设置静态 IP 或用 DHCP 绑定。

## 更新日志

### 1.1.1

- 修复启动报错 `AttributeError: 'int' object has no attribute 'total_seconds'`：
  `DEFAULT_SCAN_INTERVAL` 由整数 `20` 改为 `timedelta(seconds=20)`，符合
  `DataUpdateCoordinator.update_interval` 的类型要求，多台设备可正常添加。

### 1.1.0

- 新增 `select` 情景模式实体（`siid 2 / piid 5`）。

### 1.0.0

- 首个版本：`light` 开关、亮度、色温。

## 许可

MIT
