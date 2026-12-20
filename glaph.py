from datetime import date, datetime
from pathlib import Path
from io import BytesIO
import matplotlib
import base64
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker


matplotlib.rcParams["font.family"] = ["Yu Gothic", "Meiryo", "MS Gothic"]

def plot_hourly(timestamps):
    today = date.today()
    hourly_counts = {}

    for timestamp in timestamps:
        if not isinstance(timestamp, str):
            continue

        try:
            entered_at = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            continue

        if entered_at.date() != today:
            continue

        hour = entered_at.hour
        hourly_counts[hour] = hourly_counts.get(hour, 0) + 1

    fig, ax = plt.subplots(figsize=(6, 6), facecolor="black")
    ax.set_facecolor("black")

    if hourly_counts:
        first_hour = min(hourly_counts)
        last_hour = max(hourly_counts)
        hours = list(range(first_hour, last_hour + 1))
        values = [hourly_counts.get(hour, 0) for hour in hours]

        # 補間せず、集計点を直線で結ぶ
        ax.plot(
            hours,
            values,
            color="red",
            marker="o",
            markersize=5,
            linewidth=1.5,
        )

        ax.set_xlim(first_hour, last_hour)
        ax.set_xticks(hours)
        ax.set_xticklabels(
            [f"{hour:02d}:00" for hour in hours],
            rotation=45,
        )
        ax.set_ylim(bottom=0)
        ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    else:
        ax.text(
            0.5, 0.5, "データなし",
            transform=ax.transAxes,
            ha="center",
            va="center",
            color="red",
            fontsize=30,
        )
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)

    ax.tick_params(axis="both", colors="white")
    ax.grid(True, color="white", linewidth=0.8)

    for spine in ax.spines.values():
        spine.set_color("white")

    fig.tight_layout()
    buffer = BytesIO()
    fig.savefig(buffer, format="png", facecolor="black", dpi=90)
    plt.close(fig)

    image_bytes = buffer.getvalue()
    Path("glaph.png").write_bytes(image_bytes)

    return base64.b64encode(image_bytes).decode("ascii")