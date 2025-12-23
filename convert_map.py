#!/usr/bin/env python3
"""
Lanelet2 地图转换工具 - 通用版本
支持命令行参数，可转换任意地图

使用方法：
  python3 convert_map.py <地图目录路径>

示例：
  python3 convert_map.py /home/luo/autoware_map/main
  python3 convert_map.py /path/to/your/map
"""

import xml.etree.ElementTree as ET
from pyproj import Transformer, Proj
import sys
import os
import yaml

def read_map_projector_info(yaml_file):
    """读取 map_projector_info.yaml 文件"""
    try:
        with open(yaml_file, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)

        origin = data.get('map_origin', {})
        return {
            'lat': origin.get('latitude'),
            'lon': origin.get('longitude'),
            'alt': origin.get('altitude')
        }
    except Exception as e:
        print(f"错误：无法读取 {yaml_file}")
        print(f"详细信息: {e}")
        return None

def fix_lanelet2_map(input_file, output_file, map_origin):
    """
    将只有 local_x/local_y 的地图转换为包含 lat/lon 的地图
    """

    print(f"\n{'='*60}")
    print(f"  Lanelet2 地图转换工具")
    print(f"{'='*60}")
    print(f"\n输入文件: {input_file}")
    print(f"输出文件: {output_file}")
    print(f"\n地图原点:")
    print(f"  纬度: {map_origin['lat']}")
    print(f"  经度: {map_origin['lon']}")
    print(f"  海拔: {map_origin['alt']} 米")

    # 1. 创建投影对象
    utm_zone = int((map_origin['lon'] + 180) / 6) + 1
    print(f"\nUTM Zone: {utm_zone}N")

    proj_utm = Proj(proj='utm', zone=utm_zone, ellps='WGS84', south=False)

    # 2. 将地图原点转换为 UTM 坐标
    origin_utm_x, origin_utm_y = proj_utm(
        map_origin['lon'],
        map_origin['lat']
    )
    print(f"原点 UTM 坐标: X={origin_utm_x:.2f} m, Y={origin_utm_y:.2f} m")

    # 3. 创建 UTM 到 WGS84 的转换器
    transformer = Transformer.from_proj(
        proj_utm,
        Proj(proj='latlong', datum='WGS84'),
        always_xy=True
    )

    # 4. 解析 XML
    print(f"\n{'='*60}")
    print("开始转换...")
    print(f"{'='*60}\n")

    tree = ET.parse(input_file)
    root = tree.getroot()

    # 5. 遍历所有节点
    node_count = 0
    converted_count = 0
    skipped_count = 0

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

            # 打印前3个节点的转换结果
            if converted_count <= 3:
                print(f"节点 {node.get('id'):>6}: "
                      f"local({local_x:>8.2f}, {local_y:>8.2f}) -> "
                      f"({lat:.8f}, {lon:.8f})")
        else:
            skipped_count += 1
            if skipped_count <= 3:
                print(f"跳过节点 {node.get('id')}: 无 local_x/local_y 信息")

    # 显示统计
    print(f"\n{'='*60}")
    print(f"转换统计:")
    print(f"{'='*60}")
    print(f"  总节点数:     {node_count}")
    print(f"  成功转换:     {converted_count}")
    print(f"  跳过节点:     {skipped_count}")
    print(f"{'='*60}\n")

    # 6. 保存文件
    print(f"保存到: {output_file}")
    tree.write(output_file, encoding='UTF-8', xml_declaration=True)

    return converted_count

def main():
    """主函数"""

    # 检查命令行参数
    if len(sys.argv) < 2:
        print("\n使用方法:")
        print(f"  python3 {sys.argv[0]} <地图目录路径>")
        print("\n示例:")
        print(f"  python3 {sys.argv[0]} /home/luo/autoware_map/main")
        print(f"  python3 {sys.argv[0]} /path/to/your/map")
        print("\n说明:")
        print("  地图目录应包含以下文件:")
        print("  - lanelet2_map.osm         (必须)")
        print("  - map_projector_info.yaml  (必须)")
        print()
        sys.exit(1)

    map_directory = sys.argv[1]

    # 检查目录是否存在
    if not os.path.isdir(map_directory):
        print(f"\n错误: 目录不存在: {map_directory}")
        sys.exit(1)

    # 构建文件路径
    projector_file = os.path.join(map_directory, 'map_projector_info.yaml')
    input_file = os.path.join(map_directory, 'lanelet2_map.osm')
    output_file = os.path.join(map_directory, 'lanelet2_map_fixed.osm')
    backup_file = os.path.join(map_directory, 'lanelet2_map_old.osm')

    # 检查必需文件
    if not os.path.exists(projector_file):
        print(f"\n错误: 找不到 map_projector_info.yaml")
        print(f"路径: {projector_file}")
        sys.exit(1)

    if not os.path.exists(input_file):
        print(f"\n错误: 找不到 lanelet2_map.osm")
        print(f"路径: {input_file}")
        sys.exit(1)

    # 读取地图原点信息
    print("\n读取地图配置...")
    map_origin = read_map_projector_info(projector_file)

    if map_origin is None or None in map_origin.values():
        print("\n错误: map_projector_info.yaml 格式不正确")
        print("需要包含: map_origin.latitude, map_origin.longitude, map_origin.altitude")
        sys.exit(1)

    try:
        # 执行转换
        converted = fix_lanelet2_map(input_file, output_file, map_origin)

        if converted > 0:
            print(f"\n{'='*60}")
            print("✓ 转换成功！")
            print(f"{'='*60}\n")
            print("下一步操作:")
            print(f"  1. 备份原文件:")
            print(f"     cd {map_directory}")
            print(f"     mv lanelet2_map.osm lanelet2_map_old.osm")
            print(f"\n  2. 使用新文件:")
            print(f"     mv lanelet2_map_fixed.osm lanelet2_map.osm")
            print(f"\n  3. 重新启动 Autoware 测试")
            print()

            # 提供自动替换选项
            response = input("是否自动备份并替换文件？(y/n): ").strip().lower()
            if response == 'y':
                # 备份
                if os.path.exists(backup_file):
                    print(f"\n警告: 备份文件已存在: {backup_file}")
                    response = input("是否覆盖现有备份？(y/n): ").strip().lower()
                    if response != 'y':
                        print("操作已取消")
                        sys.exit(0)

                os.rename(input_file, backup_file)
                print(f"✓ 已备份原文件到: lanelet2_map_old.osm")

                os.rename(output_file, input_file)
                print(f"✓ 已替换为新文件")
                print("\n完成！现在可以使用 Autoware 加载该地图了。")
            else:
                print("\n请手动执行上述步骤。")
        else:
            print("\n警告: 没有节点被转换")
            print("可能的原因:")
            print("  - 地图文件已经包含经纬度信息")
            print("  - 地图文件格式不正确")
            print("  - 没有 local_x/local_y 标签")
            sys.exit(1)

    except FileNotFoundError as e:
        print(f"\n错误: 文件未找到 - {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
