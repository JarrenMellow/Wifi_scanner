import subprocess
import re


def scan_wifi():
    try:
        result = subprocess.check_output(
            ["netsh", "wlan", "show", "networks", "mode=bssid"],
            text=True,
            encoding="utf-8",
            errors="ignore"
        )
    except subprocess.CalledProcessError:
        return []

    networks = []

    current_ssid = None
    current_channel = None
    current_signal = None

    for line in result.splitlines():
        line = line.strip()

        # SSID
        if line.startswith("SSID") and " : " in line:
            current_ssid = line.split(" : ", 1)[1].strip()

        # Channel
        elif "Channel" in line:
            match = re.search(r"\d+", line)
            if match:
                current_channel = int(match.group())

        # Signal
        elif "Signal" in line:
            match = re.search(r"\d+", line)
            if match:
                current_signal = int(match.group())

        # End of a BSSID block
        elif line == "" and current_ssid and current_channel and current_signal:
            networks.append({
                "ssid": current_ssid,
                "channel": current_channel,
                "signal": current_signal
            })

            # reset signal/channel
            current_channel = None
            current_signal = None

    return networks


if __name__ == "__main__":
    data = scan_wifi()
    for d in data:
        print(d)