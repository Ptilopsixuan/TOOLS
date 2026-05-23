import pandas as pd
import matplotlib
# 强制设置matplotlib后端为Agg（解决画布tostring_rgb属性问题）
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import cv2
from pathlib import Path
import warnings

# 忽略matplotlib的警告信息
warnings.filterwarnings('ignore')

# -------------------------- 读取Excel数据 --------------------------
def read_excel_data(file_path, sheet_name):
    """读取Excel指定工作表，返回横坐标和纵坐标数据"""
    try:
        # 读取Excel文件指定工作表，第一行为标题
        df = pd.read_excel(file_path, sheet_name=sheet_name)
        print(f"成功读取Excel文件[{sheet_name}]工作表，数据形状: {df.shape}")
        print(f"列名列表: {df.columns.tolist()}")
        
        # 检查xa列是否存在
        if X_COL_NAME not in df.columns:
            raise ValueError(f"[{sheet_name}]工作表中未找到标题为'{X_COL_NAME}'的列，现有列名: {df.columns.tolist()}")
        
        # 提取横坐标（xa列）和纵坐标（第1列）
        x_data = df[X_COL_NAME].values
        y_data = df.iloc[:, Y_COL].values
        
        # 去除空值
        valid_mask = ~(np.isnan(x_data) | np.isnan(y_data))
        x_data = x_data[valid_mask]
        y_data = y_data[valid_mask]
        
        if len(x_data) == 0:
            raise ValueError(f"[{sheet_name}]工作表中有效数据为空，请检查Excel文件中的数据")
        
        print(f"[{sheet_name}]工作表有效数据量: {len(x_data)} 行")
        return x_data, y_data, df  # 额外返回df用于获取列名
    
    except FileNotFoundError:
        raise FileNotFoundError(f"未找到文件: {file_path}，请检查文件路径是否正确")
    except ValueError as e:
        raise ValueError(f"工作表读取异常: {str(e)}")
    except Exception as e:
        raise Exception(f"读取Excel数据失败: {str(e)}")

# -------------------------- 绘制单帧图像（修复画布转换问题） --------------------------
def plot_frame(x_data, y_data, frame_idx, total_frames, y_col_name):
    """绘制单帧散点图"""
    # 创建画布（指定Agg后端）
    fig, ax = plt.subplots(figsize=(VIDEO_SIZE[0]/100, VIDEO_SIZE[1]/100), dpi=100)
    
    # 计算当前帧应显示的数据点数量（渐进式显示）
    points_per_frame = len(x_data) / total_frames
    current_points = int(min((frame_idx + 1) * points_per_frame, len(x_data)))
    
    # 绘制散点图
    ax.scatter(
        x_data[:current_points], 
        y_data[:current_points],
        c='red',  # 点的颜色
        s=4,      # 点的大小
        alpha=0.7, # 透明度
    )

    # 用线依次连接已出现的散点
    ax.plot(
        x_data[:current_points],
        y_data[:current_points],
        color='steelblue',
        linewidth=1.0,
        alpha=0.8
    )
    
    # 设置图表样式
    ax.set_xlabel(f'δ (mm)', fontsize=12)
    ax.set_ylabel(f'F (kN)', fontsize=12)
    ax.set_title(f'Quasi-static', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    
    # 调整布局防止文字被截断
    plt.tight_layout()
    
    # 修复：使用BytesIO和PIL转换图像（替代tostring_rgb）
    from io import BytesIO
    from PIL import Image
    
    buf = BytesIO()
    fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
    buf.seek(0)
    img = Image.open(buf)
    img = np.array(img)
    plt.close(fig)
    buf.close()
    
    # 调整图像大小以匹配视频分辨率
    img = cv2.resize(img, VIDEO_SIZE)
    # 转换颜色空间（RGB -> BGR，因为OpenCV使用BGR）
    img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
    
    return img

# -------------------------- 生成视频 --------------------------
def create_video(x_data, y_data, y_col_name):
    """生成散点图视频"""
    # 计算总帧数
    total_frames = VIDEO_DURATION * FPS
    print(f"开始生成视频，总帧数: {total_frames}")
    
    # 创建视频写入对象
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')  # MP4编码
    video_writer = cv2.VideoWriter(
        VIDEO_OUTPUT,
        fourcc,
        FPS,
        VIDEO_SIZE
    )
    
    if not video_writer.isOpened():
        raise Exception("无法创建视频写入对象，请检查输出路径和编码")
    
    # 逐帧生成并写入视频
    for frame_idx in range(total_frames):
        img = plot_frame(x_data, y_data, frame_idx, total_frames, y_col_name)
        video_writer.write(img)
        
        # 打印进度
        if (frame_idx + 1) % (FPS * 1) == 0:
            print(f"进度: {frame_idx + 1}/{total_frames} 帧 ({(frame_idx + 1)/total_frames*100:.1f}%)")
    
    # 释放资源
    video_writer.release()
    cv2.destroyAllWindows()
    print(f"视频生成完成！输出文件: {Path(VIDEO_OUTPUT).absolute()}")

# -------------------------- 主程序 --------------------------
if __name__ == "__main__":
# -------------------------- 配置参数 --------------------------
    # EXCEL_FILE = "0104.xlsx"  # Excel文件路径
    # SHEET_NAME = "sum"  # 指定读取的工作表名称
    # X_COL_NAME = "xa"  # 标题为xa的列作为横坐标
    # Y_COL = 0  # 第1列作为纵坐标（索引从0开始）
    EXCEL_FILE, SHEET_NAME, X_COL_NAME, Y_COL = "0104.xlsx", "sum", "xe", 4

    # VIDEO_DURATION = 30
    # FPS = 24
    # VIDEO_SIZE = (1280, 720)
    VIDEO_DURATION, FPS,  VIDEO_SIZE= 30, 24, (1280, 720)

    VIDEO_OUTPUT = EXCEL_FILE.split(".")[0] + X_COL_NAME + ".mp4"

    try:
        # 读取数据（指定sum工作表）
        x_data, y_data, df = read_excel_data(EXCEL_FILE, SHEET_NAME)
        
        # 获取纵坐标列名（用于图表显示）
        y_col_name = df.columns[Y_COL]
        
        # 生成视频
        create_video(x_data, y_data, y_col_name)
        
    except Exception as e:
        print(f"程序执行失败: {str(e)}")
        import traceback
        traceback.print_exc()  # 打印详细错误堆栈，方便排查