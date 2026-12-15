# 把《深梦物语》放到 Ubuntu 服务器上，用浏览器玩

## 先说结论

它是 **MonoGame 桌面程序**（.NET 8 + SDL2 + OpenGL），不是网页游戏。把源码扔进网站目录、
用浏览器打域名是打不开的——浏览器不认 exe 也不认 .NET 窗口。

但**不改一行代码**也能做到"打开网页就玩"：在服务器上开一块虚拟屏幕，把游戏跑在虚拟屏幕上，
再把这块屏幕用 VNC 流到浏览器里（noVNC）。你看到的就是游戏窗口本身，键盘鼠标直接传进去。
这条路今天就能通，代价是**依赖网络延迟，而且没有声音**。

真正的网页版（纯 JS/WebGL、能分享链接给别人玩）需要改引擎层，那是另一个量级的事，放在后面说。

---

## 一、部署包和目录

包：`深梦物语-linux-x64.tar.gz`（自包含 .NET 8，不用装 dotnet，80MB，解压约 80MB）

```
sudo mkdir -p /opt/shenmeng
sudo tar -xzf 深梦物语-linux-x64.tar.gz -C /opt/shenmeng --strip-components=1
chmod +x /opt/shenmeng/深梦物语 /opt/shenmeng/deploy/start.sh
```

解压后 `/opt/shenmeng/` 里是：`深梦物语`（主程序）、`assets/`（全部素材）、
`deploy/`（启动脚本、systemd 单元、nginx 片段）。

## 二、装依赖（Ubuntu 20.04 / 22.04 / 24.04 通用）

```bash
sudo apt update
sudo apt install -y xvfb x11vnc novnc websockify \
  libgl1 libglx-mesa0 libgl1-mesa-dri \
  libx11-6 libxext6 libxrandr2 libxcursor1 libxi6 libxinerama1 libxss1
```

- 软件 OpenGL（llvmpipe）就够：游戏内部只有 640×360，放大到 1280×720 输出，纯 2D 贴图。
- 1 核 1G 的机器能跑，CPU 占用大约 5–10%，内存 150MB 上下。
- 24.04 若 `libasound2` 报错可以忽略，脚本里已经 `SDL_AUDIODRIVER=dummy`。

## 三、启动

```bash
sudo bash /opt/shenmeng/deploy/start.sh
```

它会依次拉起：`Xvfb :1`（1280×720 虚拟屏）→ `深梦物语`（游戏）→ `x11vnc`（只监听 127.0.0.1:5901）
→ `websockify`（127.0.0.1:6080，带 noVNC 网页）。

自测（在服务器上）：

```bash
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:6080/vnc.html   # 期望 200
tail -5 /tmp/shenmeng.log                                                # 期望 root=... tiles=...
```

两个端口都只绑本机，公网进不来，必须靠 nginx 转发。

## 四、挂到网页上（关键：别动现有站点）

**先备份**：

```bash
sudo cp -a /etc/nginx /root/nginx.bak.$(date +%F)
```

**加一个访问密码**（否则谁扫到地址都能玩、都能按你的键）：

```bash
sudo apt install -y apache2-utils
printf 'shenmeng:%s\n' "$(openssl passwd -apr1 '换成你的密码')" | sudo tee /etc/nginx/.shenmeng.pass
sudo chmod 640 /etc/nginx/.shenmeng.pass
```

**加 location**：把包里的 `deploy/nginx-shenmeng.conf` 那一段 `location /shenmeng/ { ... }`
粘进**现有站点的 `server { }` 内部**（宝塔：网站 → 设置 → 配置文件）。
裸 nginx 就新建 `/etc/nginx/conf.d/shenmeng.conf`，但要在前面补 `server { listen 80; server_name _; ... }` 包起来。

**测配置再重载**（这一步别跳，`nginx -t` 不过就别 reload）：

```bash
sudo nginx -t && sudo systemctl reload nginx
```

**打开**：

```
http://你的域名或IP/shenmeng/vnc.html?autoconnect=1&resize=scale
```

输入刚设的用户名 `shenmeng` 和密码，就连上了。点一下画面，键盘才进游戏：
`WASD` 走、空格交互、`E` 案卷、`Tab` 目标、`R/C/Q/G` 梦能力、`F5/F9` 存读档，鼠标点地也能走。

已有 HTTPS 站点的话，把同一个 `location` 再加进 443 那个 `server { }`，走 `https://` 更稳。

> 不要新开 80/8080 之类的端口去监听：443 和 80 已经被你的网站占了，抢端口会把网站弄挂。
> 也不要 `systemctl restart nginx`，用 `reload`。

## 五、开机自启

```bash
sudo cp /opt/shenmeng/deploy/shenmeng-web.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now shenmeng-web
systemctl status shenmeng-web --no-pager
```

## 六、体验与限制（先知道，再决定值不值）

- **延迟**：VNC 是逐帧传画面。国内同省 30–60ms 基本顺；跨省/手机 4G 会有 100–200ms 的滞后感，
  像素游戏走路能接受，连按交互键会觉得"慢半拍"。
- **没声音**：服务器没有声卡，VNC 协议本身也不传音频。要声音得另上音频通道（额外一套东西）。
- **一个人玩**：全服只有一个屏幕，你和别人看到的、按到的都是同一个角色。
- **一直在跑**：没人看的时候游戏也在跑（NPC 继续巡逻），CPU 占用稳定但不是 0。
- **手机浏览器**：能开，但 pinch 缩放 + 虚拟键盘体验一般，横屏全屏勉强能玩。

## 七、如果是奔着"发链接给别人玩"去的

那 VNC 不够，得做真网页版，两条路，工作量差很多：

1. **移植到 WebAssembly**：用 KNI 的 BlazorWASM 后端（MonoGame API 兼容层）替换 DesktopGL。
   我们这套代码是标准 MonoGame API + 运行时读 PNG/WAV（没有 XNB），移植面比一般项目小，
   但仍要改：资源改成 HTTP 拉取、音频 OpenAL → WebAudio、输入层；预计 2–4 天，且 Blazor
   WASM 首次加载 20–30MB。
2. **重写成前端**：把渲染和输入用 TypeScript + Canvas/WebGL 重写，逻辑照着 C# 搬。
   素材、地图、道具 JSON 全部可以直接复用，但相当于重做一版引擎，按周算。

现在建议：**先用 VNC 这条，今天就能玩**；等你确认手感和延迟能忍，再决定要不要投真网页版。
