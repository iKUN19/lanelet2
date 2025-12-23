# Lanelet2 地图转换工具使用说明

## 工具简介

这个工具用于修复只有 `local_x/local_y` 坐标但缺少 `lat/lon` 经纬度信息的 Lanelet2 地图文件（.osm 格式）。

**脚本位置**：`/home/luo/autoware/fix_lanelet2_map.py`

## 适用场景

当你的地图文件存在以下问题时使用：

- Autoware 报错：`Longitude 0d more than 60d from center of UTM zone XX`
- 地图节点的 `lat=""` 和 `lon=""` 为空
- 只有 `local_x`、`local_y`、`ele` 标签
- 有 `map_projector_info.yaml` 文件定义了地图原点

## 前置要求

确保已安装必要的 Python 库：

```bash
# 检查是否已安装
python3 -c "import pyproj; print('已安装')"

# 如果未安装，执行：
pip3 install pyproj
```

## 使用步骤

### 步骤 1：准备地图文件

确保你的地图目录包含以下文件：

```
/your/map/directory/
├── lanelet2_map.osm           # 需要修复的地图文件
├── map_projector_info.yaml    # 地图投影信息（必须）
├── pointcloud_map.pcd/        # 点云地图（可选）
└── metadata.yaml              # 元数据（可选）
```

### 步骤 2：查看地图原点信息

打开 `map_projector_info.yaml` 文件，查看地图原点：

```bash
cat /your/map/directory/map_projector_info.yaml
```

示例内容：
```yaml
projector_type: LocalCartesianUTM
vertical_datum: WGS84
map_origin:
  latitude: 26.7482052793      # 纬度
  longitude: 106.6682856392    # 经度
  altitude: 1261.13073730748   # 海拔
```

**记录下这三个数值，后续需要用到。**

### 步骤 3：修改转换脚本

编辑脚本文件：

```bash
nano /home/luo/autoware/fix_lanelet2_map.py
```

或使用任何文本编辑器，找到 `main()` 函数中的以下部分：

```python
def main():
    # 地图原点信息 (从 map_projector_info.yaml 读取)
    map_origin = {
        'lat': 26.7482052793,        # 修改为你的地图纬度
        'lon': 106.6682856392,       # 修改为你的地图经度
        'alt': 1261.13073730748      # 修改为你的地图海拔
    }

    # 文件路径
    input_file = '/home/luo/autoware_map/main/lanelet2_map.osm'     # 输入文件
    output_file = '/home/luo/autoware_map/main/lanelet2_map_fixed.osm'  # 输出文件
```

**修改以下内容**：
1. `map_origin` 中的 `lat`、`lon`、`alt` 改为你的地图原点坐标
2. `input_file` 改为你要转换的地图文件路径
3. `output_file` 改为输出文件路径（建议用 `_fixed.osm` 结尾）

### 步骤 4：运行转换脚本

```bash
cd /home/luo/autoware
python3 fix_lanelet2_map.py
```

**预期输出**：

```
开始处理地图文件: /your/map/lanelet2_map.osm
地图原点: lat=26.7482052793, lon=106.6682856392, alt=1261.13073730748
计算得到 UTM zone: 48N
原点 UTM 坐标: x=665900.38, y=2959634.40
解析 XML 文件...
节点 1: local(36.737, -19.323) -> lat/lon(26.74802654, 106.66865239)
节点 2: local(-92.000, -22.299) -> lat/lon(26.74801491, 106.66735787)
...
处理完成: 总共 1371 个节点，成功转换 1371 个节点
保存到: /your/map/lanelet2_map_fixed.osm
✓ 转换完成！
```

### 步骤 5：验证转换结果

查看转换后的文件前几行：

```bash
head -n 20 /your/map/lanelet2_map_fixed.osm
```

确认节点现在有了 `lat` 和 `lon` 值：

```xml
<node id="1" lat="26.74802654118" lon="106.66865239173">
  <tag k="local_x" v="36.737" />
  <tag k="local_y" v="-19.323" />
  <tag k="ele" v="-0.2992" />
</node>
```

### 步骤 6：备份并替换原文件

```bash
cd /your/map/directory

# 备份原文件
mv lanelet2_map.osm lanelet2_map_old.osm

# 使用修复后的文件
mv lanelet2_map_fixed.osm lanelet2_map.osm

# 确认文件
ls -lh lanelet2_map*
```

### 步骤 7：测试地图

启动 Autoware Planning Simulator：

```bash
bash /home/luo/autoware/start_planning_simulator.sh
```

检查日志中是否有成功信息：

```bash
# 在另一个终端查看 ROS 日志
ros2 topic echo /map/vector_map --once
```

如果看到以下信息表示成功：
```
[map.lanelet2_map_loader]: Succeeded to load lanelet2_map. Map is published.
```

## 常见问题

### Q1: 如何确定我的地图是否需要转换？

**检查方法**：

```bash
head -n 10 /your/map/lanelet2_map.osm | grep "<node"
```

如果看到 `lat=""` 和 `lon=""` 为空，就需要转换：
```xml
<node id="1" lat="" lon="">  <!-- 需要转换 -->
```

如果已有数值，则不需要转换：
```xml
<node id="1" lat="35.90204789" lon="139.93223217">  <!-- 正常 -->
```

### Q2: 如何知道我的地图使用的 UTM zone？

**计算公式**：
```
UTM zone = int((经度 + 180) / 6) + 1
```

**示例**：
- 经度 106.668° → UTM zone 48N
- 经度 139.932° → UTM zone 54N
- 经度 -122.419° (美国西海岸) → UTM zone 10N

脚本会自动计算，但了解这个有助于验证结果。

### Q3: 转换后坐标看起来不对怎么办？

**验证坐标合理性**：

1. 检查纬度范围：
   - 中国范围：约 18° - 54° N
   - 贵阳附近：约 26° - 27° N

2. 检查经度范围：
   - 中国范围：约 73° - 135° E
   - 贵阳附近：约 106° - 107° E

3. 使用在线工具验证：
   - Google Maps: 输入坐标查看位置
   - https://www.latlong.net/

**如果坐标错误，检查**：
- `map_projector_info.yaml` 中的原点是否正确
- 是否使用了正确的 UTM zone
- `local_x/local_y` 单位是否为米

### Q4: 可以批量转换多个地图吗？

可以！修改脚本添加循环：

```python
# 批量转换示例
maps_to_convert = [
    {
        'input': '/path/to/map1/lanelet2_map.osm',
        'output': '/path/to/map1/lanelet2_map_fixed.osm',
        'origin': {'lat': 26.748, 'lon': 106.668, 'alt': 1261.13}
    },
    {
        'input': '/path/to/map2/lanelet2_map.osm',
        'output': '/path/to/map2/lanelet2_map_fixed.osm',
        'origin': {'lat': 31.230, 'lon': 121.473, 'alt': 10.0}
    }
]

for map_info in maps_to_convert:
    fix_lanelet2_map(
        map_info['input'],
        map_info['output'],
        map_info['origin']
    )
```

### Q5: 转换失败怎么办？

**常见错误及解决**：

1. **`ModuleNotFoundError: No module named 'pyproj'`**
   ```bash
   pip3 install pyproj
   ```

2. **`FileNotFoundError: [Errno 2] No such file or directory`**
   - 检查输入文件路径是否正确
   - 使用绝对路径而非相对路径

3. **`处理完成: 总共 XXX 个节点，成功转换 0 个节点`**
   - 地图文件可能已经有经纬度
   - 或者 XML 格式不标准，没有 `local_x/local_y` 标签

4. **Autoware 仍然报错**
   - 确认已替换原文件
   - 重启 Autoware
   - 检查 `map_projector_info.yaml` 是否匹配

## 快速参考

### 一行命令转换（适合熟练用户）

```bash
# 1. 编辑脚本中的路径和坐标
# 2. 运行转换
python3 /home/luo/autoware/fix_lanelet2_map.py

# 3. 备份并替换
cd /your/map/directory && \
  mv lanelet2_map.osm lanelet2_map_old.osm && \
  mv lanelet2_map_fixed.osm lanelet2_map.osm
```

### 文件清单

转换完成后，你的地图目录应该包含：

```
/your/map/directory/
├── lanelet2_map.osm           # 修复后的地图（可用）
├── lanelet2_map_old.osm       # 原始备份
├── map_projector_info.yaml    # 投影信息
├── pointcloud_map.pcd/        # 点云地图
└── metadata.yaml              # 元数据
```

## 技术原理

**转换流程**：

```
1. 读取地图原点经纬度 (lat₀, lon₀)
2. 计算 UTM zone = int((lon₀ + 180) / 6) + 1
3. 将原点转换为 UTM 坐标 (UTM_x₀, UTM_y₀)
4. 对每个节点：
   - 读取 local_x, local_y
   - 计算全局 UTM: (UTM_x, UTM_y) = (UTM_x₀ + local_x, UTM_y₀ + local_y)
   - 将 UTM 转换回经纬度 (lat, lon)
   - 更新节点属性
5. 保存修复后的文件
```

**坐标系统**：
- **输入**：Local Cartesian (米)，以地图原点为参考
- **中间**：UTM 投影坐标 (米)，绝对坐标
- **输出**：WGS84 经纬度 (度)

## 示例：转换其他地图

### 示例 1：上海某工厂地图

```python
# 在脚本中修改：
map_origin = {
    'lat': 31.230416,      # 上海
    'lon': 121.473701,
    'alt': 10.0
}

input_file = '/home/luo/autoware_map/shanghai_factory/lanelet2_map.osm'
output_file = '/home/luo/autoware_map/shanghai_factory/lanelet2_map_fixed.osm'
```

### 示例 2：深圳某园区地图

```python
# 在脚本中修改：
map_origin = {
    'lat': 22.543096,      # 深圳
    'lon': 114.057865,
    'alt': 20.0
}

input_file = '/home/luo/autoware_map/shenzhen_park/lanelet2_map.osm'
output_file = '/home/luo/autoware_map/shenzhen_park/lanelet2_map_fixed.osm'
```

## 联系与支持

如有问题，检查以下内容：
1. Python 版本：`python3 --version` (建议 3.8+)
2. pyproj 版本：`python3 -c "import pyproj; print(pyproj.__version__)"`
3. 地图文件格式是否为标准 OSM XML
4. 地图原点坐标是否正确

---

**最后更新**：2025-11-28
**适用版本**：Autoware Universe (ROS 2 Humble)
