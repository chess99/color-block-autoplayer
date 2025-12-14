# 找色块游戏自动游玩工具 (Color Block Game Auto-Player)

这个工具可以自动游玩“找不同色块”游戏。它使用 ADB 截取 Android 设备（或模拟器）的屏幕截图，分析图像找到颜色独特的方块，并模拟点击。

## 环境要求 (Requirements)

- Python 3
- 通过 ADB 连接的 Android 设备或模拟器
- 系统 PATH 中已安装并配置 ADB
- 已开启 USB 调试并授权设备

## 安装步骤 (Installation)

1. 克隆或下载本仓库。

2. 创建并激活虚拟环境（推荐）：

   **Windows:**

   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   ```

   **macOS/Linux:**

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. 安装依赖库：

   ```bash
   pip install -r requirements.txt
   ```

## 使用方法 (Usage)

1. 通过 USB 连接你的 Android 设备或启动模拟器。
2. 确保 ADB 能识别到你的设备：

   ```bash
   adb devices
   ```

   *如果没有显示设备，请检查手机是否开启了“USB调试”，并留意手机屏幕上的授权弹窗。*

3. 在手机上打开游戏 App，并进入游戏界面。

4. 运行脚本：

   ```bash
   python main.py
   ```

   *(如果使用虚拟环境，确保先激活或使用 `venv\Scripts\python main.py`)*

5. 输入 **[s]** 并回车，开始自动游玩。

6. 如需停止，可在终端按 `Ctrl+C`。

## 配置 (Configuration)

如果检测失败，可以在 `utils.py` 中调整参数：

- `min_area`: 检测方块的最小面积（防止检测到噪点）。
- `find_odd_block` 函数中的颜色阈值。

## 原理 (Logic)

1. **截图 (Capture)**: 通过 `adb exec-out screencap -p` 获取屏幕图像。
2. **检测 (Detect)**: 转换为 HSV 空间，过滤掉背景，寻找方形轮廓。
3. **分析 (Analyze)**: 计算每个方块的平均颜色。通过计算与其他颜色的距离总和，识别出“离群”的那个方块（即颜色不同的方块）。
4. **操作 (Action)**: 点击该方块的中心位置。
