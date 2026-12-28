# 高迪 · Code to 3D

[English](README.md) · [来源与许可](NOTICE.md)

把悬挂的链条翻转过来，就能看见一座拱。这个项目把《西班牙需要高迪》里的九个场景拆给你看。上面是镜头，下面是剖开的模型，最底下的三行代码直接取自生成它的源文件。

![马塔罗木拱、翻转的悬索和圣家堂学校的波浪屋面。每个镜头下方同步展示模型与代码。](docs/process.gif)

原片用一分钟讲了 16 件作品。开源版选取其中能完全由代码生成的场景，组成 **25 秒有声短片**。建模、预览和渲染都可以在本地完成，无需 DCC 软件、生成服务账号或付费点数。

[中文短片 · MP4](https://github.com/piggggggy-notfound/gaudi-code-to-3d/releases/download/v1.1.0/reel-portrait-zh.mp4) · [英文短片 · MP4](https://github.com/piggggggy-notfound/gaudi-code-to-3d/releases/download/v1.1.0/reel-portrait-en.mp4) · [完整配乐 · MP3](audio/gaudi-score.mp3) · [无损原轨 · WAV](https://github.com/piggggggy-notfound/gaudi-code-to-3d/releases/download/v1.1.0/gaudi-score.wav)

## 配乐

这首 96 秒的器乐配乐由 OpenAI Sound 为《西班牙需要高迪》生成。短片使用最后 25 秒，单独渲染某个场景时也会从它在短片里的对应位置起奏。[音频脚本](src/score.py) 按每帧 2,000 个采样点裁切，处理首尾淡入淡出，直接保留原视频流。横版、竖版和中英文版默认都有配乐，需要无声画面时在渲染命令后加 `--silent`。

展厅下方可以播放完整配乐。进入页面时默认暂停，点播放后切换模型不会打断音乐。上方的 GIF 仅展示画面。

## 先看一座屋顶

使用 Python 3.9 或更高版本。以下命令适用于 macOS 和 Linux 的终端。Windows 用户可在 PowerShell 中用 `.venv\Scripts\Activate.ps1` 激活环境，再把命令里的 `python3` 换成 `python`。

```sh
git clone https://github.com/piggggggy-notfound/gaudi-code-to-3d.git
cd gaudi-code-to-3d
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 tools/preview.py --scene schools
```

打开 `build/preview.png`。左半边是三角网格，右半边是带材质颜色的模型。CPU 预览支持 [学校](docs/schools.png) 和 [悬索](docs/chains.png)。

![圣家堂学校的波浪屋顶，一半为网格，一半为砖墙材质](docs/schools.png)

## 生成模型

```sh
python3 gaudi.py list
python3 gaudi.py model chains
python3 gaudi.py model all
```

模型以 GLB 格式写入 `models/`，渲染器使用的几何数据写入 `work/`。再次生成时会更新同名文件。

| 命令参数 | 作品与细节 | 源码 |
| --- | --- | --- |
| lamp | 皇家广场的六盏灯 | [early.py](src/early.py) |
| wood | 马塔罗车间的十三道木拱 | [early.py](src/early.py) |
| teresa | 圣特蕾莎学院的拱廊 | [early.py](src/early.py) |
| museum | 镜面上方的多索悬挂模型 | [funicular.py](src/funicular.py) |
| chains | 从悬链到拱 | [studies.py](src/studies.py) |
| cast | 古埃尔工业村教堂的石膏白模 | [workshop.py](src/workshop.py) |
| bench | 古埃尔公园的碎瓷长椅 | [studies.py](src/studies.py) |
| schools | 圣家堂学校的薄砖曲面屋顶 | [school.py](src/school.py) |
| nave | 圣家堂中殿的分枝柱与星形穹顶 | [nave.py](src/nave.py) |

## 在浏览器里看模型

先生成 `chains` 或 `all`，再用 Node.js 20 以上版本和 npm 构建展厅。

```sh
npm ci
npm run build
python3 -m http.server --bind 127.0.0.1 8000
```

用支持 WebGL 2 的浏览器打开[本地展厅](http://127.0.0.1:8000/)。可以旋转、调光、切换线框和下载 GLB。也可以直接进入[学校场景](http://127.0.0.1:8000/?model=schools)。修改源码后重新生成对应模型，刷新网页即可查看。

## 在 Mac 上渲染

需要支持 Metal 光线追踪的 Mac、Xcode 命令行工具、含 libx264 的 FFmpeg、ffprobe、系统字体 Courier、Menlo 和宋体，并留出至少 2.5 GiB 空间。在上面的 Python 环境中运行以下命令。

```sh
python3 -m pip install -r requirements-metal.txt
python3 gaudi.py render chains --frames 12 --samples 2
python3 gaudi.py render reel --width 540 --samples 4 --language zh
python3 gaudi.py render schools --layout wide --language zh --width 1080
```

竖版短片保存在 `build/reel-portrait-zh.mp4`，540 × 960，每秒 24 帧，共 600 帧。横版单镜头保存在 `build/schools-wide-zh.mp4`，1080 × 540。增大 `--samples` 可以减少噪点。省略 `--language zh` 即可输出英文版。

可以从 [school.py](src/school.py) 的屋面函数开始改。[geom.py](src/geom.py) 负责导出，[surfaces.py](src/surfaces.py) 生成贴图，[light.metal](src/light.metal) 和 [portrait.metal](src/portrait.metal) 分别绘制主镜头与模型剖面。移动代码后，记得同步更新 [portrait_lines.py](src/portrait_lines.py) 的行号。从项目根目录运行 `python3 -m unittest discover -s tests -v` 可检查导出与代码摘录，安装 OpenCV 后还会检查所有镜头的相机数据。

## 署名和使用范围

本项目是对安东尼·高迪及其合作者作品的独立演绎。中殿彩窗和悬索网络按数学规则生成。馆内展品为 1983 年的复原件，实际彩窗由 Joan Vila-Grau 设计。项目与馆方无隶属或授权合作关系。

[MIT 许可](LICENSE)适用于项目有权授权的原创代码和文档。第三方建筑、艺术品和商标的权利仍归各自权利人。发布浏览器版本请保留 [Three.js 许可](gallery/THREE-LICENSE.txt)。原片母版、环境录音、第三方模型及设定图均未收录。详见[来源与许可范围](NOTICE.md)。
