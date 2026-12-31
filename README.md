# TrueJPEG 提示词抽卡机 · 技能包

抽卡 → 点「去拍照」→ 自动生成4张角色写真 → 存相册 → 通知你。

## 怎么用

1. 把本目录放进你的 Muse 的 `~/workspace/custom-skills/truejpeg-draw-machine/`
2. 对你的 Muse 说：「按 truejpeg-draw-machine 技能，给我的角色<名字>建抽卡机和拍照队列，头像用这张图」（附上角色头像）
3. 建好后打开抽卡机空间，抽卡、点「去拍照 · 4张」，等通知收照片

## 包里有什么

- `SKILL.md`：完整工作流（数据源、提示词改法、锁脸打法、空间与队列搭建规格）
- `scripts/draw.py`：抽卡脚本，`python3 scripts/draw.py --name 角色名 --id 1081` 可先试跑

不含任何照片、账号、密钥。提示词来自 truejpeg.com 公开接口，个人使用。
