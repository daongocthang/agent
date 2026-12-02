# Setup IW Scan

Enable passwordless Wi-Fi scanning.

## Step: Configure IW Scan

```exec
bash scripts/setup-iw-scan.sh
```

```verify
bash scripts/setup-iw-scan.sh check
```

```rollback
bash scripts/setup-iw-scan.sh remove
```

## Note

Requires iw and sudo 1.9.10 or later.

```bash
sudo -n iw dev wlan0 scan
```
