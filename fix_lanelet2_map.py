#!/usr/bin/env python3
"""
修复 Lanelet2 地图文件：将 local_x/local_y 坐标转换为 lat/lon 坐标
"""

import xml.etree.ElementTree as ET
from pyproj import Transformer, Proj
import sys

def fix_lanelet2_map(input_file, output_file, map_origin):
    """
    将只有 local_x/local_y 的地图转换为包含 lat/lon 的地图

    Args:
        input_file: 输入的 OSM 文件路径
        output_file: 输出的 OSM 文件路径
        map_origin: 字典 {'lat': ..., 'lon': ..., 'alt': ...}
    """

    print(f"开始处理地图文件: {input_file}")
    print(f"地图原点: lat={map_origin['lat']}, lon={map_origin['lon']}, alt={map_origin['alt']}")

    # 1. 创建投影对象
    # 根据经度确定 UTM zone: zone = int((lon + 180) / 6) + 1
    utm_zone = int((map_origin['lon'] + 180) / 6) + 1
    print(f"计算得到 UTM zone: {utm_zone}N")

    proj_utm = Proj(proj='utm', zone=utm_zone, ellps='WGS84', south=False)

    # 2. 将地图原点转换为 UTM 坐标
    origin_utm_x, origin_utm_y = proj_utm(
        map_origin['lon'],
        map_origin['lat']
    )
    print(f"原点 UTM 坐标: x={origin_utm_x:.2f}, y={origin_utm_y:.2f}")

    # 3. 创建 UTM 到 WGS84 的转换器
    transformer = Transformer.from_proj(
        proj_utm,
        Proj(proj='latlong', datum='WGS84'),
        always_xy=True
    )

    # 4. 解析 XML
    print("解析 XML 文件...")
    tree = ET.parse(input_file)
    root = tree.getroot()

    # 5. 遍历所有节点
    node_count = 0
    converted_count = 0

    for node in root.findall('node'):
        node_count += 1

        # 获取 local_x 和 local_y
        local_x = None
        local_y = None

        for tag in node.findall('tag'):
            if tag.get('k') == 'local_x':
                local_x = float(tag.get('v'))
            elif tag.get('k') == 'local_y':
                local_y = float(tag.get('v'))

        if local_x is not None and local_y is not None:
            # 计算全局 UTM 坐标
            utm_x = origin_utm_x + local_x
            utm_y = origin_utm_y + local_y

            # 转换为经纬度
            lon, lat = transformer.transform(utm_x, utm_y)

            # 更新节点属性
            node.set('lat', f'{lat:.11f}')
            node.set('lon', f'{lon:.11f}')

            converted_count += 1

            # 打印前5个节点的转换结果作为示例
            if converted_count <= 5:
                print(f"节点 {node.get('id')}: local({local_x:.3f}, {local_y:.3f}) -> lat/lon({lat:.8f}, {lon:.8f})")

    print(f"\n处理完成: 总共 {node_count} 个节点，成功转换 {converted_count} 个节点")

    # 6. 保存文件
    print(f"保存到: {output_file}")
    tree.write(output_file, encoding='UTF-8', xml_declaration=True)
    print("✓ 转换完成！")

    return converted_count

def main():
    # 地图原点信息 (从 map_projector_info.yaml 读取)
    map_origin = {
        'lat': 26.7482052793,
        'lon': 106.6682856392,
        'alt': 1261.13073730748
    }

    # 文件路径
    input_file = '/home/luo/autoware_map/main/lanelet2_map.osm'
    output_file = '/home/luo/autoware_map/main/lanelet2_map_fixed.osm'

    try:
        converted = fix_lanelet2_map(input_file, output_file, map_origin)

        if converted > 0:
            print("\n下一步操作:")
            print("1. 备份原文件: mv lanelet2_map.osm lanelet2_map_old.osm")
            print("2. 使用新文件: mv lanelet2_map_fixed.osm lanelet2_map.osm")
            print("3. 重新启动 Autoware 测试")
        else:
            print("\n警告: 没有节点被转换，请检查输入文件格式")
            sys.exit(1)

    except FileNotFoundError:
        print(f"错误: 找不到输入文件 {input_file}")
        sys.exit(1)
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
