# Autoware Lanelet2 地图转换工具

[English](README.md) | 简体中文

用于 Autoware Universe 的 Lanelet2 地图转换和修复工具集。本工具可将本地笛卡尔坐标转换为 WGS84 经纬度坐标，使地图兼容 Autoware 的地图加载器。

## 功能特性

- **自动转换**：自动将 local_x/local_y 坐标转换为 lat/lon
- **图形界面**：提供友好的可视化操作界面
- **命令行工具**：支持脚本化批量处理
- **安全操作**：修改原文件前自动备份
- **多种模式**：支持交互式和非交互式模式

## 解决的问题

Autoware 要求 Lanelet2 地图包含经纬度坐标。然而，许多地图制作工具只输出本地笛卡尔坐标（local_x, local_y），导致以下错误：

```
ERROR: Longitude 0d more than 60d from center of UTM zone XX
```

本工具使用 `map_projector_info.yaml` 中的地图原点信息自动完成坐标转换。

## 系统要求

- Python 3.8+
- pyproj
- pyyaml
- PyQt5（仅图形界面需要）

## 安装

### 快速安装

```bash
git clone https://github.com/yourusername/autoware-map-converter.git
cd autoware-map-converter
pip install -r requirements.txt
```

### 手动安装

```bash
pip install pyproj pyyaml PyQt5
```

## 使用方法

### 图形界面版本（推荐新手使用）

```bash
./run_gui.sh
```

或者：

```bash
python3 map_converter_gui.py
```

### 命令行版本

#### 基本用法

```bash
python3 convert_map.py <地图目录路径>
```

#### 示例

```bash
python3 convert_map.py /path/to/autoware_map/main
```

地图目录应包含：
- `lanelet2_map.osm` - 需要转换的地图文件
- `map_projector_info.yaml` - 包含地图原点坐标

#### 工作流程

1. 从 `map_projector_info.yaml` 读取地图原点（纬度、经度）
2. 计算合适的 UTM 分区
3. 将本地坐标转换为 UTM，再转换为 WGS84 经纬度
4. 保存转换后的地图到 `lanelet2_map_fixed.osm`
5. 可选：备份并替换原文件

## 项目结构

```
autoware-map-converter/
├── README.md                      # 英文说明文档
├── README_CN.md                   # 本文件（中文文档）
├── LICENSE                        # 许可证文件
├── requirements.txt               # Python 依赖
├── convert_map.py                 # CLI 转换工具
├── fix_lanelet2_map.py           # 固定参数版本
├── map_converter_gui.py          # 图形界面应用
├── run_gui.sh                    # 图形界面启动脚本
├── docs/                         # 文档目录
│   ├── MAP_CONVERSION_GUIDE.md   # 详细使用指南
│   ├── GUI_USAGE_GUIDE.md        # 图形界面手册
│   └── 文件说明.txt               # 旧版中文说明
└── examples/                     # 示例文件
    └── batch_convert.sh          # 批量转换脚本
```

## 工作原理

### 坐标转换流程

```
本地笛卡尔坐标（米） → UTM 投影 → WGS84（经纬度）
```

1. **读取地图原点** 从 `map_projector_info.yaml`
2. **计算 UTM 分区**：`zone = int((经度 + 180) / 6) + 1`
3. **转换原点到 UTM**：获取原点的绝对 UTM 坐标
4. **对每个节点**：
   - 将本地偏移量加到原点 UTM 坐标
   - 将 UTM 转换为 WGS84 经纬度
   - 更新 OSM 文件中的节点属性

### 转换示例

如果地图原点位于：
- 纬度：26.748°N
- 经度：106.668°E
- 某节点位于 local_x=100m, local_y=200m

工具将：
1. 计算 UTM Zone 48N
2. 将原点转换为 UTM：(X=241234.56, Y=2960123.45)
3. 添加偏移量：(X=241334.56, Y=2960323.45)
4. 转换为经纬度：(26.74980°N, 106.66912°E)

## 验证

转换后，验证地图是否能在 Autoware 中正确加载：

```bash
# 应该看到此消息：
[map.lanelet2_map_loader]: Succeeded to load lanelet2_map. Map is published.
```

## 常见问题

### 没有节点被转换？

检查地图是否已经有经纬度值：

```bash
head -n 10 lanelet2_map.osm | grep "<node"
```

如果看到 `lat="XX.XX"` 和 `lon="YY.YY"`，则不需要转换。

### 缺少依赖？

```bash
pip install pyproj pyyaml PyQt5
```

### Autoware 仍然报错？

检查清单：
1. 确保转换后的文件已正确重命名为 `lanelet2_map.osm`
2. 替换地图文件后重启 Autoware
3. 验证 `map_projector_info.yaml` 包含正确的原点坐标
4. 检查文件权限

## 贡献

欢迎贡献！请随时提交 Pull Request。

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件。

## 致谢

- 为 [Autoware Universe](https://github.com/autowarefoundation/autoware.universe) 构建
- 使用 [pyproj](https://github.com/pyproj4/pyproj) 进行坐标转换
- 兼容 Lanelet2 OSM 格式

## 技术支持

- 问题反馈：[GitHub Issues](https://github.com/yourusername/autoware-map-converter/issues)
- 文档：查看 `docs/` 目录
- 示例：查看 `examples/` 目录

## 中国主要城市坐标参考

用于验证转换结果：

| 城市 | 纬度范围 | 经度范围 | UTM 分区 |
|------|----------|----------|----------|
| 贵阳 | 26.5° - 27.0°N | 106.5° - 107.0°E | 48N |
| 上海 | 31.0° - 31.5°N | 121.0° - 122.0°E | 51N |
| 北京 | 39.5° - 40.5°N | 116.0° - 117.0°E | 50N |
| 深圳 | 22.0° - 23.0°N | 113.5° - 114.5°E | 49N |
| 成都 | 30.0° - 31.0°N | 104.0° - 105.0°E | 48N |
| 广州 | 22.5° - 23.5°N | 113.0° - 114.0°E | 49N |

---

**版本**：1.0.0
**最后更新**：2024-12-23
**维护者**：Your Name <your.email@example.com>
