---
name: truejpeg-draw-machine
description: TrueJPEG 提示词抽卡机：从 truejpeg.com 抽真人写真提示词卡，只换人物身份句锁住指定角色的脸，点「去拍照」进队列一次生成4张并通知。含抽卡脚本、抽卡机空间搭建规格、拍照队列与生图规矩。
---

# TrueJPEG 提示词抽卡机

把 truejpeg.com 的写真提示词变成抽卡游戏：抽到卡 → 点「去拍照」→ 进队列 → agent 后台生成4张 → 存相册 → 通知用户。全程不用复制粘贴提示词。

## 数据源（公开接口，免 key）

- 卡池索引：`https://truejpeg.com/api/gallery/v1/index`（约1044条，含 id/title/image/thumb/width/height/tags/hasPrompt）
- 单卡提示词：`https://truejpeg.com/api/gallery/v1/work/<id>`（返回 zh 中文提示词）
- 详情页：`https://truejpeg.com/w/<id>`
- 请求必须带浏览器 User-Agent，否则 403。不要把全部提示词抄进本地，抽卡时按 id 实时取，站点更新自动跟上。

## 抽卡脚本

`scripts/draw.py`（Python3，无第三方依赖）：

```bash
python3 scripts/draw.py --name 角色名                 # 随机抽一张真人写真，避开抽过的
python3 scripts/draw.py --name 角色名 --scene Window  # 按场景抽
python3 scripts/draw.py --name 角色名 --id 1081       # 按编号取卡
```

输出 JSON：id/title/scene/thumb/image/url/prompt_original/prompt_character。抽过的记在同目录 history.json。

## 提示词改法（核心规矩）

人物段也用原版，只把原版中的「一名明确成年的二十多岁年轻亚洲女性」替换成「<角色名>本人，第一张图是她的头像原图，生成图必须是头像里同一个人、同一张脸」。其他段落（身材/表情/姿势/服装/场景/光线/构图/相机/质感）一律原样不改、顺序不变，先原样真跑。

理由：每套提示词发型妆容不同，角色可以尝试不同风格；脸部身份不变，发型妆造随提示词走。

原样被图片安全检查拦下后，经用户授权可自行改到能出图：只弱化身材/服装措辞，环境、灯光、场景、色调完全按原提示词，不要自行打亮打暖，也不要把调色缩短成只剩偏冷偏青。

## 锁脸打法（实测有效）

- 身份参考用双图：角色头像原图 + 定妆照，绝不用刚生成的图反过来定脸（会越拍越漂）。
- 换发型时脸容易被带偏：提示词里不写脸部描述（连眼睛唇色都不留），只靠参考图锁脸。
- 交付前检查：脸是否可辨认、手脚数量与姿势、服装配饰与提示词一致、背景细节（墙面色块/接缝/明暗层次写进场景段）、色调是否贴合原提示词。不合格重拍，不交付。
- 表情贴合场景（如吃东西要俏皮可爱），夸张表情容易变形，微调眼神嘴角即可。
- 一套衣服拍几张只换姿势表情，不要一张一套衣服。

## 抽卡机空间搭建规格

用 artifact 建一个 fullstack space（参考实现名「<角色名>提示词抽卡机」）：

- 卡池直连 truejpeg 索引同步（每次打开空间自动同步最新卡池，另保留手动同步按钮；同步失败时用本地已有卡池并提示，不阻塞抽卡），默认只抽 Portrait 真人写真、避开抽过的
- 按场景筛选（窗边/卧室/镜前/酒店/街道等）+ 竖图/横图/方图
- 翻卡展示参考图、编号、场景、全提示词；角色版一键复制全文或单段；可手动改角色版并保存（被拦后改的版本）、还原自动版
- 收藏、标拍过、历史网格、按编号取卡
- UI：高级感深色主题，大图卡面，编号醒目，主按钮最突出，移动端不横向溢出

### 拍照队列（关键）

- 抽到卡后大按钮「去拍照 · 4张」，可选1张/4张默认4张，点击直接入队
- 队列页：待拍/生成中/已完成/失败，可取消待拍、重试失败；同一张卡已有待拍/生成中任务时重复入队提醒并拦下
- 必须提供 agent actions：enqueue_photo、list_photo_queue、claim_photo_job（置生成中并返回含角色版提示词的详情）、complete_photo_job（记录相册 photo ids 并标拍过）、fail_photo_job（记录原因）、cancel_photo_job、retry_photo_job
- 空间本身不生图，队列由 agent 后台轮询处理，页面文案写明

### 后台处理

建一个每2分钟的 cron（owner 用 tracked item），body 写清：

1. list_photo_queue 查队列，无待拍直接结束、不发消息
2. claim 领取任务，生成 count 张：4张时第1张严格按原构图，后3张同服装同场景同色调只换姿势表情；双参考锁脸
3. 被拦按上面规矩改；逐张自检，不合格重拍
4. 存入角色相册 space（add_photo），complete_photo_job 标记完成，在对话通知用户并发照片
5. 彻底失败 fail_photo_job 记录原因并通知用户，不假装成功

## 安装（分享给朋友时）

1. 把本技能包目录放进朋友的 `~/workspace/custom-skills/truejpeg-draw-machine/`
2. 朋友对自己的 Muse 说：「按 truejpeg-draw-machine 技能，给我的角色<名字>建抽卡机和拍照队列，头像用这张图」
3. agent 按上面规格建空间 + 相册 + 队列 cron，之后抽卡点拍照即可

注意：技能包只含工作流与脚本，不含任何人的照片、账号或密钥；角色头像由使用者自己提供。truejpeg 提示词版权归原站，个人使用，商用前自行确认授权。
