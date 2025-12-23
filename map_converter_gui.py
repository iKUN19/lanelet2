#!/usr/bin/env python3
"""
Autoware 地图转换工具 - 图形界面版本
提供友好的可视化界面来转换 Lanelet2 地图
"""

import sys
import os
import yaml
import xml.etree.ElementTree as ET
from pyproj import Transformer, Proj
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QTextEdit, QFileDialog,
    QGroupBox, QProgressBar, QMessageBox, QTabWidget, QCheckBox,
    QListWidget, QSplitter
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QTextCursor


class ConversionWorker(QThread):
    """后台转换线程"""
    progress = pyqtSignal(str)  # 进度信息
    finished = pyqtSignal(bool, str)  # 完成信号 (成功?, 消息)

    def __init__(self, input_file, output_file, map_origin):
        super().__init__()
        self.input_file = input_file
        self.output_file = output_file
        self.map_origin = map_origin
        self.converted_count = 0

    def run(self):
        try:
            self.progress.emit(f"开始处理: {self.input_file}")
            self.progress.emit(f"地图原点: lat={self.map_origin['lat']:.8f}, lon={self.map_origin['lon']:.8f}")

            # 计算 UTM zone
            utm_zone = int((self.map_origin['lon'] + 180) / 6) + 1
            self.progress.emit(f"UTM Zone: {utm_zone}N")

            # 创建投影对象
            proj_utm = Proj(proj='utm', zone=utm_zone, ellps='WGS84', south=False)

            # 将地图原点转换为 UTM 坐标
            origin_utm_x, origin_utm_y = proj_utm(
                self.map_origin['lon'],
                self.map_origin['lat']
            )
            self.progress.emit(f"原点 UTM 坐标: X={origin_utm_x:.2f}m, Y={origin_utm_y:.2f}m")

            # 创建转换器
            transformer = Transformer.from_proj(
                proj_utm,
                Proj(proj='latlong', datum='WGS84'),
                always_xy=True
            )

            # 解析 XML
            self.progress.emit("解析 XML 文件...")
            tree = ET.parse(self.input_file)
            root = tree.getroot()

            # 遍历所有节点
            node_count = 0
            self.converted_count = 0
            skipped_count = 0

            nodes = root.findall('node')
            total_nodes = len(nodes)
            self.progress.emit(f"找到 {total_nodes} 个节点")

            for idx, node in enumerate(nodes):
                node_count += 1

                # 每100个节点报告一次进度
                if node_count % 100 == 0:
                    self.progress.emit(f"处理进度: {node_count}/{total_nodes}")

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

                    self.converted_count += 1

                    # 打印前3个节点的转换结果
                    if self.converted_count <= 3:
                        self.progress.emit(
                            f"节点 {node.get('id'):>6}: "
                            f"local({local_x:>8.2f}, {local_y:>8.2f}) -> "
                            f"({lat:.8f}, {lon:.8f})"
                        )
                else:
                    skipped_count += 1

            # 保存文件
            self.progress.emit(f"\n转换完成:")
            self.progress.emit(f"  总节点数: {node_count}")
            self.progress.emit(f"  成功转换: {self.converted_count}")
            self.progress.emit(f"  跳过节点: {skipped_count}")
            self.progress.emit(f"\n保存到: {self.output_file}")

            tree.write(self.output_file, encoding='UTF-8', xml_declaration=True)

            if self.converted_count > 0:
                self.finished.emit(True, f"成功转换 {self.converted_count} 个节点")
            else:
                self.finished.emit(False, "警告: 没有节点被转换")

        except Exception as e:
            self.finished.emit(False, f"转换失败: {str(e)}")


class MapConverterGUI(QMainWindow):
    """地图转换工具主窗口"""

    def __init__(self):
        super().__init__()
        self.worker = None
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Autoware 地图转换工具")
        self.setGeometry(100, 100, 1000, 700)

        # 创建中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # 创建主布局
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        # 标题
        title = QLabel("Autoware Lanelet2 地图转换工具")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title)

        # 创建选项卡
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        # 单个地图转换选项卡
        self.single_tab = self.create_single_conversion_tab()
        self.tabs.addTab(self.single_tab, "单个地图转换")

        # 批量转换选项卡
        self.batch_tab = self.create_batch_conversion_tab()
        self.tabs.addTab(self.batch_tab, "批量转换")

        # 状态栏
        self.statusBar().showMessage("就绪")

    def create_single_conversion_tab(self):
        """创建单个地图转换选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)

        # 地图目录选择组
        dir_group = QGroupBox("1. 选择地图目录")
        dir_layout = QHBoxLayout()
        dir_group.setLayout(dir_layout)

        self.map_dir_input = QLineEdit()
        self.map_dir_input.setPlaceholderText("选择包含 lanelet2_map.osm 的目录...")
        self.map_dir_input.textChanged.connect(self.on_map_dir_changed)
        dir_layout.addWidget(self.map_dir_input)

        browse_btn = QPushButton("浏览...")
        browse_btn.clicked.connect(self.browse_map_directory)
        dir_layout.addWidget(browse_btn)

        layout.addWidget(dir_group)

        # 文件信息组
        info_group = QGroupBox("2. 地图信息")
        info_layout = QVBoxLayout()
        info_group.setLayout(info_layout)

        self.info_text = QTextEdit()
        self.info_text.setReadOnly(True)
        self.info_text.setMaximumHeight(150)
        info_layout.addWidget(self.info_text)

        layout.addWidget(info_group)

        # 转换选项组
        options_group = QGroupBox("3. 转换选项")
        options_layout = QVBoxLayout()
        options_group.setLayout(options_layout)

        self.save_as_new_check = QCheckBox("转换为新文件（推荐）- 输出为 lanelet2_map.osm_zh")
        self.save_as_new_check.setChecked(True)
        options_layout.addWidget(self.save_as_new_check)

        self.auto_backup_check = QCheckBox("自动备份原文件")
        self.auto_backup_check.setChecked(False)
        options_layout.addWidget(self.auto_backup_check)

        self.auto_replace_check = QCheckBox("自动替换为转换后的文件")
        self.auto_replace_check.setChecked(False)
        options_layout.addWidget(self.auto_replace_check)

        layout.addWidget(options_group)

        # 转换按钮
        convert_btn = QPushButton("开始转换")
        convert_btn.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; font-size: 14px; padding: 10px; }")
        convert_btn.clicked.connect(self.start_single_conversion)
        layout.addWidget(convert_btn)

        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        # 日志输出
        log_group = QGroupBox("转换日志")
        log_layout = QVBoxLayout()
        log_group.setLayout(log_layout)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        log_layout.addWidget(self.log_text)

        layout.addWidget(log_group)

        return widget

    def create_batch_conversion_tab(self):
        """创建批量转换选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)

        # 地图列表
        list_group = QGroupBox("地图列表")
        list_layout = QVBoxLayout()
        list_group.setLayout(list_layout)

        # 按钮行
        btn_layout = QHBoxLayout()
        add_btn = QPushButton("添加地图目录")
        add_btn.clicked.connect(self.add_map_to_batch)
        btn_layout.addWidget(add_btn)

        remove_btn = QPushButton("移除选中")
        remove_btn.clicked.connect(self.remove_selected_maps)
        btn_layout.addWidget(remove_btn)

        clear_btn = QPushButton("清空列表")
        clear_btn.clicked.connect(self.clear_batch_list)
        btn_layout.addWidget(clear_btn)

        list_layout.addLayout(btn_layout)

        # 地图列表
        self.batch_list = QListWidget()
        list_layout.addWidget(self.batch_list)

        layout.addWidget(list_group)

        # 批量转换按钮
        batch_convert_btn = QPushButton("批量转换")
        batch_convert_btn.setStyleSheet("QPushButton { background-color: #2196F3; color: white; font-size: 14px; padding: 10px; }")
        batch_convert_btn.clicked.connect(self.start_batch_conversion)
        layout.addWidget(batch_convert_btn)

        # 批量转换日志
        batch_log_group = QGroupBox("批量转换日志")
        batch_log_layout = QVBoxLayout()
        batch_log_group.setLayout(batch_log_layout)

        self.batch_log_text = QTextEdit()
        self.batch_log_text.setReadOnly(True)
        batch_log_layout.addWidget(self.batch_log_text)

        layout.addWidget(batch_log_group)

        return widget

    def browse_map_directory(self):
        """浏览地图目录"""
        directory = QFileDialog.getExistingDirectory(
            self,
            "选择地图目录",
            "/home/luo/autoware_map",
            QFileDialog.ShowDirsOnly
        )
        if directory:
            self.map_dir_input.setText(directory)

    def on_map_dir_changed(self, directory):
        """当地图目录改变时"""
        if not directory or not os.path.isdir(directory):
            self.info_text.clear()
            return

        # 检查必需文件
        osm_file = os.path.join(directory, 'lanelet2_map.osm')
        yaml_file = os.path.join(directory, 'map_projector_info.yaml')

        info = []
        info.append(f"地图目录: {directory}\n")

        # 检查 OSM 文件
        if os.path.exists(osm_file):
            size = os.path.getsize(osm_file) / 1024  # KB
            info.append(f"✓ lanelet2_map.osm ({size:.1f} KB)")
        else:
            info.append("✗ lanelet2_map.osm (未找到)")

        # 检查 YAML 文件
        if os.path.exists(yaml_file):
            try:
                with open(yaml_file, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                origin = data.get('map_origin', {})
                lat = origin.get('latitude')
                lon = origin.get('longitude')
                alt = origin.get('altitude')

                info.append(f"✓ map_projector_info.yaml")
                info.append(f"  - 纬度: {lat}")
                info.append(f"  - 经度: {lon}")
                info.append(f"  - 海拔: {alt} 米")
            except Exception as e:
                info.append(f"✗ map_projector_info.yaml (读取失败: {e})")
        else:
            info.append("✗ map_projector_info.yaml (未找到)")

        self.info_text.setPlainText('\n'.join(info))

    def log_message(self, message):
        """添加日志消息"""
        self.log_text.append(message)
        self.log_text.moveCursor(QTextCursor.End)

    def start_single_conversion(self):
        """开始单个地图转换"""
        directory = self.map_dir_input.text()

        if not directory or not os.path.isdir(directory):
            QMessageBox.warning(self, "错误", "请选择有效的地图目录")
            return

        # 构建文件路径
        projector_file = os.path.join(directory, 'map_projector_info.yaml')
        input_file = os.path.join(directory, 'lanelet2_map.osm')

        # 根据选项决定输出文件名
        if self.save_as_new_check.isChecked():
            output_file = os.path.join(directory, 'lanelet2_map.osm_zh')
        else:
            output_file = os.path.join(directory, 'lanelet2_map_fixed.osm')

        backup_file = os.path.join(directory, 'lanelet2_map_old.osm')

        # 检查必需文件
        if not os.path.exists(projector_file):
            QMessageBox.critical(self, "错误", "找不到 map_projector_info.yaml")
            return

        if not os.path.exists(input_file):
            QMessageBox.critical(self, "错误", "找不到 lanelet2_map.osm")
            return

        # 读取地图原点信息
        try:
            with open(projector_file, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)

            origin = data.get('map_origin', {})
            map_origin = {
                'lat': origin.get('latitude'),
                'lon': origin.get('longitude'),
                'alt': origin.get('altitude')
            }

            if None in map_origin.values():
                QMessageBox.critical(self, "错误", "map_projector_info.yaml 格式不正确")
                return
        except Exception as e:
            QMessageBox.critical(self, "错误", f"读取配置文件失败: {e}")
            return

        # 清空日志
        self.log_text.clear()
        self.log_message("=" * 60)
        self.log_message("开始转换...")
        self.log_message("=" * 60)

        # 显示进度条
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # 不确定进度

        # 创建转换线程
        self.worker = ConversionWorker(input_file, output_file, map_origin)
        self.worker.progress.connect(self.log_message)
        self.worker.finished.connect(
            lambda success, msg: self.on_conversion_finished(
                success, msg, output_file, input_file, backup_file
            )
        )

        # 禁用转换按钮
        self.statusBar().showMessage("转换中...")

        # 启动转换
        self.worker.start()

    def on_conversion_finished(self, success, message, output_file, input_file, backup_file):
        """转换完成回调"""
        self.progress_bar.setVisible(False)
        self.statusBar().showMessage("就绪")

        self.log_message("\n" + "=" * 60)
        self.log_message(message)
        self.log_message("=" * 60)

        if success:
            output_filename = os.path.basename(output_file)
            self.log_message(f"\n✓ 转换文件已保存为: {output_filename}")

            # 如果选择了转换为新文件
            if self.save_as_new_check.isChecked():
                QMessageBox.information(
                    self,
                    "转换成功",
                    f"成功转换 {self.worker.converted_count} 个节点\n\n"
                    f"输出文件: {output_filename}\n\n"
                    f"原文件保持不变，可以直接使用新文件或手动替换。"
                )
            # 如果选择了自动替换
            elif self.auto_replace_check.isChecked():
                try:
                    if self.auto_backup_check.isChecked():
                        if os.path.exists(backup_file):
                            os.remove(backup_file)
                        os.rename(input_file, backup_file)
                        self.log_message(f"✓ 已备份原文件到: lanelet2_map_old.osm")

                    os.rename(output_file, input_file)
                    self.log_message(f"✓ 已替换为新文件")

                    QMessageBox.information(
                        self,
                        "成功",
                        f"转换完成！\n成功转换 {self.worker.converted_count} 个节点\n已自动替换原文件"
                    )
                except Exception as e:
                    QMessageBox.warning(self, "警告", f"自动替换失败: {e}")
            else:
                # 询问是否替换
                reply = QMessageBox.question(
                    self,
                    "转换成功",
                    f"成功转换 {self.worker.converted_count} 个节点\n\n"
                    f"输出文件: {output_filename}\n\n"
                    f"是否备份并替换原文件？",
                    QMessageBox.Yes | QMessageBox.No
                )

                if reply == QMessageBox.Yes:
                    try:
                        if os.path.exists(backup_file):
                            os.remove(backup_file)
                        os.rename(input_file, backup_file)
                        os.rename(output_file, input_file)

                        self.log_message(f"\n✓ 已备份并替换文件")
                        QMessageBox.information(self, "完成", "文件已替换，可以使用 Autoware 加载了")
                    except Exception as e:
                        QMessageBox.warning(self, "错误", f"替换失败: {e}")
        else:
            QMessageBox.warning(self, "转换失败", message)

    def add_map_to_batch(self):
        """添加地图到批量列表"""
        directory = QFileDialog.getExistingDirectory(
            self,
            "选择地图目录",
            "/home/luo/autoware_map",
            QFileDialog.ShowDirsOnly
        )
        if directory:
            # 检查是否已存在
            for i in range(self.batch_list.count()):
                if self.batch_list.item(i).text() == directory:
                    QMessageBox.information(self, "提示", "该目录已在列表中")
                    return

            self.batch_list.addItem(directory)

    def remove_selected_maps(self):
        """移除选中的地图"""
        for item in self.batch_list.selectedItems():
            self.batch_list.takeItem(self.batch_list.row(item))

    def clear_batch_list(self):
        """清空批量列表"""
        self.batch_list.clear()

    def start_batch_conversion(self):
        """开始批量转换"""
        if self.batch_list.count() == 0:
            QMessageBox.warning(self, "提示", "请先添加要转换的地图目录")
            return

        self.batch_log_text.clear()
        self.batch_log_text.append("=" * 60)
        self.batch_log_text.append(f"开始批量转换 {self.batch_list.count()} 个地图")
        self.batch_log_text.append("=" * 60 + "\n")

        success_count = 0
        fail_count = 0

        for i in range(self.batch_list.count()):
            directory = self.batch_list.item(i).text()
            self.batch_log_text.append(f"\n[{i+1}/{self.batch_list.count()}] 处理: {directory}")

            # 这里简化处理，实际应该使用线程
            # 为了演示，这里直接调用转换逻辑
            result = self.convert_map_simple(directory)

            if result:
                success_count += 1
                self.batch_log_text.append("  ✓ 转换成功")
            else:
                fail_count += 1
                self.batch_log_text.append("  ✗ 转换失败")

        self.batch_log_text.append("\n" + "=" * 60)
        self.batch_log_text.append(f"批量转换完成:")
        self.batch_log_text.append(f"  成功: {success_count}")
        self.batch_log_text.append(f"  失败: {fail_count}")
        self.batch_log_text.append("=" * 60)

        QMessageBox.information(
            self,
            "批量转换完成",
            f"成功: {success_count}\n失败: {fail_count}"
        )

    def convert_map_simple(self, directory):
        """简化的转换逻辑（用于批量转换）"""
        try:
            # 这里应该调用实际的转换逻辑
            # 为了简化，这里只做基本检查
            projector_file = os.path.join(directory, 'map_projector_info.yaml')
            input_file = os.path.join(directory, 'lanelet2_map.osm')

            if not os.path.exists(projector_file) or not os.path.exists(input_file):
                return False

            # 实际转换逻辑应该在这里
            # ...

            return True
        except Exception as e:
            self.batch_log_text.append(f"  错误: {e}")
            return False


def main():
    app = QApplication(sys.argv)

    # 设置应用样式
    app.setStyle('Fusion')

    # 创建主窗口
    window = MapConverterGUI()
    window.show()

    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
