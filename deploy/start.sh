#!/usr/bin/env bash
# 一条命令：虚拟屏幕 + 游戏 + VNC + 浏览器入口
# 用法： sudo bash deploy/start.sh
set -u

APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
DISP=":1"
export SDL_AUDIODRIVER=dummy          # 服务器没声卡，免得 ALSA 刷屏
export SDL_VIDEODRIVER=x11

# 1) 虚拟屏幕（游戏窗口 1280x720）
if ! pgrep -f "Xvfb $DISP" >/dev/null; then
  Xvfb "$DISP" -screen 0 1280x720x24 -nolisten tcp >/tmp/xvfb.log 2>&1 &
  sleep 1
fi

export DISPLAY="$DISP"

# 2) 游戏本体
if ! pgrep -f "$APP_DIR/深梦物语" >/dev/null; then
  # --nofocus：没有窗口管理器时窗口拿不到焦点，别让游戏等焦点
  ( cd "$APP_DIR" && ./深梦物语 --nofocus >/tmp/shenmeng.log 2>&1 & )
  sleep 2
fi

# 3) VNC：只监听本机，公网靠 nginx 转发 + 密码
if ! pgrep -x x11vnc >/dev/null; then
  x11vnc -display "$DISP" -localhost -forever -shared -repeat -nopw -quiet -rfbport 5901 \
    >/tmp/x11vnc.log 2>&1 &
  sleep 1
fi

# 4) websockify：把 VNC 变成浏览器能连的 WebSocket
if ! pgrep -f "websockify.*6080" >/dev/null; then
  websockify --web=/usr/share/novnc 127.0.0.1:6080 127.0.0.1:5901 \
    >/tmp/websockify.log 2>&1 &
  sleep 1
fi

echo "OK"
echo "  本地自测: curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:6080/vnc.html"
echo "  浏览器:   https://你的域名/shenmeng/vnc.html?autoconnect=1&resize=scale"
