# Quick Start Guide - GitHub 上传和使用指南

## 上传到 GitHub

### 1. 在 GitHub 上创建新仓库

访问 https://github.com/new 创建一个新仓库:
- Repository name: `autoware-map-converter`
- Description: `Convert Lanelet2 maps for Autoware - Transform local coordinates to WGS84`
- 选择 Public（公开）
- 不要初始化 README、.gitignore 或 LICENSE（我们已经有了）

### 2. 上传代码到 GitHub

在当前目录执行：

```bash
# 添加远程仓库（替换 YOUR_USERNAME）
git remote add origin https://github.com/YOUR_USERNAME/autoware-map-converter.git

# 推送代码
git branch -M main  # 重命名主分支为 main（可选）
git push -u origin main
```

### 3. 验证上传成功

访问 https://github.com/YOUR_USERNAME/autoware-map-converter

你应该能看到:
- 完整的项目文件
- README.md 会自动显示在首页
- 所有文档和示例文件

---

## 别人如何使用（Git Clone）

### 快速安装使用

```bash
# 1. 克隆仓库
git clone https://github.com/YOUR_USERNAME/autoware-map-converter.git

# 2. 进入目录
cd autoware-map-converter

# 3. 运行安装脚本
./install.sh

# 4. 开始使用
python3 convert_map.py /path/to/your/map
```

### 手动安装

```bash
# 克隆仓库
git clone https://github.com/YOUR_USERNAME/autoware-map-converter.git
cd autoware-map-converter

# 安装依赖
pip install -r requirements.txt

# 使用命令行工具
python3 convert_map.py /path/to/map

# 或使用图形界面
./run_gui.sh
```

---

## 更新仓库

当你修改代码后，推送更新：

```bash
# 查看修改
git status

# 添加修改的文件
git add .

# 提交修改
git commit -m "描述你的修改"

# 推送到 GitHub
git push
```

---

## GitHub 仓库设置建议

### 1. 添加主题（Topics）

在仓库页面点击设置图标，添加主题标签：
- `autoware`
- `lanelet2`
- `map-conversion`
- `coordinate-transformation`
- `utm`
- `ros2`
- `autonomous-driving`

### 2. 启用 Issues

Settings → Features → Issues ✓

### 3. 添加仓库描述

在仓库首页点击 "Add description":
```
🗺️ Convert Lanelet2 maps for Autoware - Transform local Cartesian coordinates to WGS84 lat/lon
```

### 4. 创建 Release

发布第一个版本：
1. 点击 "Releases" → "Create a new release"
2. Tag: `v1.0.0`
3. Title: `Initial Release v1.0.0`
4. Description: 复制 README 中的 Features 部分

---

## 项目亮点（可写在 GitHub About）

```
✨ Features:
- 🔄 Auto-convert local coordinates to WGS84
- 🖥️ Both CLI and GUI interfaces
- 🛡️ Safe operations with automatic backups
- 📦 Batch processing support
- 🌏 Optimized for China map zones
- 🚀 Easy installation and usage
```

---

## 示例使用场景（可加入 README）

### 场景 1: 单个地图转换
```bash
python3 convert_map.py /home/user/autoware_map/factory_map
```

### 场景 2: 批量转换多个地图
```bash
./examples/batch_convert.sh
```

### 场景 3: 图形界面操作
```bash
./run_gui.sh
```

---

## 获取帮助

- 📖 Documentation: [README.md](README.md)
- 🇨🇳 中文文档: [README_CN.md](README_CN.md)
- 📚 详细指南: [docs/](docs/)
- 💡 示例: [examples/](examples/)
- 🐛 Bug 报告: [GitHub Issues](https://github.com/YOUR_USERNAME/autoware-map-converter/issues)
- 🤝 贡献: [CONTRIBUTING.md](CONTRIBUTING.md)

---

## 完成！

你的项目现在已经是一个标准的 GitHub 开源项目了！

分享链接：`https://github.com/YOUR_USERNAME/autoware-map-converter`
