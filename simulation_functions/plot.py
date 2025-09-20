import matplotlib.pyplot as plt
from matplotlib import font_manager
import os
import numpy as np

# ---- 强制字体加载方案 ----
def set_chinese_font():
    """ macOS 中文字体终极配置函数 """
    try:
        # 方案1：苹方字体 (macOS 10.12+)
        font_path = '/System/Library/Fonts/PingFang.ttc'
        if os.path.exists(font_path):
            font_manager.fontManager.addfont(font_path)
            plt.rcParams['font.family'] = 'PingFang SC'
            return
    except:
        pass
    
    try:
        # 方案2：华文黑体 (旧版 macOS)
        font_path = '/System/Library/Fonts/STHeiti Medium.ttc'
        if os.path.exists(font_path):
            font_manager.fontManager.addfont(font_path)
            plt.rcParams['font.family'] = 'Heiti SC'
            return
    except:
        pass
    
    # 方案3：Arial Unicode MS (通用后备)
    plt.rcParams['font.sans-serif'] = ['Arial Unicode MS']

# 执行字体配置
set_chinese_font()
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示

# ---- 验证代码 ----
x = np.arange(5)
y = np.random.rand(5)

plt.figure(figsize=(8, 4))
plt.plot(x, y, marker='o', label=u'测试曲线')
plt.title(u"中文标题示例 (macOS专用模板)")
plt.xlabel(u"X轴中文标签")
plt.ylabel(u"Y轴中文标签")
plt.legend()
plt.tight_layout()

# 保存为文件验证
plt.savefig('mac_chinese_test.png', dpi=120, bbox_inches='tight')
plt.show()
