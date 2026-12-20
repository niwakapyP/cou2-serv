"""
グラグ描画関数の処理速度計測関数
"""

from time import perf_counter
from glaph import plot_hourly
from glaph_samp import sample_timestamps
start = perf_counter()
image_base64 = plot_hourly(sample_timestamps)
elapsed = perf_counter() - start

print(f"処理時間: {elapsed:.3f}秒")