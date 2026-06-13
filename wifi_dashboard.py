import time
import matplotlib.pyplot as plt
from collections import Counter, deque
from wifi_scan import scan_wifi

history = deque(maxlen=20)

plt.ion()
fig = plt.figure(figsize=(14, 8))


def get_current_network():
    import subprocess
    try:
        result = subprocess.check_output(
            ["netsh", "wlan", "show", "interfaces"],
            text=True,
            encoding="utf-8",
            errors="ignore"
        )

        ssid = None
        channel = None

        for line in result.splitlines():
            line = line.strip()

            if line.startswith("SSID") and "BSSID" not in line:
                ssid = line.split(":", 1)[1].strip()

            if "Channel" in line:
                try:
                    channel = int(line.split(":")[1].strip())
                except:
                    pass

        return ssid, channel

    except:
        return None, None


while True:

    scan = scan_wifi()
    history.append(scan)


    # RAW DATA (for graph)
    
    all_raw = [n for s in history for n in s]

    channels = [
        n.get("channel")
        for n in all_raw
        if isinstance(n.get("channel"), int)
    ]

    congestion = Counter(channels)

    
    # DEDUPED DATA
   
    best_networks = {}

    for n in all_raw:
        ssid = n.get("ssid")
        signal = n.get("signal", 0)

        if not ssid:
            continue

        if ssid not in best_networks or signal > best_networks[ssid]["signal"]:
            best_networks[ssid] = n

    unique_networks = list(best_networks.values())

    top_networks = sorted(
        unique_networks,
        key=lambda x: x["signal"],
        reverse=True
    )[:5]

    current_ssid, current_channel = get_current_network()

    
    # PLOT
    
    plt.clf()

    #BAR CHART 
    ax1 = plt.subplot(2, 2, 1)

    channels_full = list(range(1, 14))
    values = [congestion.get(ch, 0) for ch in channels_full]

    bars = ax1.bar(channels_full, values)

    ax1.set_title("Wi-Fi Channel Congestion")
    ax1.set_xlabel("Channel")
    ax1.set_ylabel("Activity")
    ax1.set_xticks(channels_full)

    if current_channel in channels_full:
        bars[current_channel - 1].set_color("red")
        ax1.text(current_channel, max(values + [1]), "YOU",
                 ha="center", color="red", fontweight="bold")

    #TOP NETWORKS
    ax2 = plt.subplot(2, 2, 2)
    ax2.set_title("Top Networks")
    ax2.axis("off")

    ax2.text(
        0,
        0.5,
        "\n".join([
            f"{n['ssid']}\n  {n['signal']}%  Ch:{n['channel']}"
            for n in top_networks
        ]),
        fontsize=10
    )

    #CURRENT CONNECTION
    ax3 = plt.subplot(2, 2, 3)
    ax3.set_title("Current Connection")
    ax3.axis("off")

    ax3.text(
        0,
        0.5,
        f"SSID: {current_ssid}\nChannel: {current_channel}",
        fontsize=12,
        fontweight="bold"
    )

    #ALL NETWORKS (NEW COLUMN)
    ax4 = plt.subplot(2, 2, 4)
    ax4.set_title("All Detected Networks")
    ax4.axis("off")

    if unique_networks:
        all_text = "\n".join([
            f"{n['ssid']} | Ch {n['channel']} | {n['signal']}%"
            for n in unique_networks[:12]   # limit for readability
        ])
    else:
        all_text = "No networks detected"

    ax4.text(
        0,
        0.5,
        all_text,
        fontsize=9
    )

    plt.tight_layout()
    plt.pause(1.5)