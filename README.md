# 十二块，搭座城堡

BB-0544 · 儿童积木分解爆炸图 · 60 秒 · 1920 × 1080 · 24 fps

[60 秒轻量审片](BB-0544/08_preview/Twelve_review.mp4)　·　[1080p 成片](https://github.com/wsd465/urban-meme/releases/download/BB0544-v1/Twelve_60s.mp4)　·　[10 秒拆装试片](Trial/Twelve_10s_Pilot.mp4)　·　[联系表](Trial/Contact.jpg)

第一镜展示完整拆装。第二、三镜沿红顶、黄柱、木墙到底座依次分开。第四镜绕到正面，能数清四层十二件。第五、六镜沿原路径合拢。

## 查看主工程

下载 [工程主包](https://github.com/wsd465/urban-meme/releases/download/BB0544-v1/Twelve_Project_v1_1.zip)，解压后用 Blender 4.5.3 LTS 打开 BB-0544/01_project/Twelve.blend。六个场景独立保存模型、材质、层级控制骨骼、动画相机和已烘焙刚体缓存。查看模型和成片仅需主包。仓库直接提供可浏览的源文件、核验记录与轻量审片。

## 恢复完整剪辑

使用本页 Code → Download ZIP 下载仓库并解压。进入含 download.py 的目录，使用 Python 3.10 或更高版本运行以下命令，预留 23 GB 空间。

```text
python download.py Twelve_Delivery
```

程序仅使用 Python 标准库，从 [本次发布](https://github.com/wsd465/urban-meme/releases/tag/BB0544-v1) 获取 1 个主包和 120 个独立图序包。下载中断可重复运行。它会对照 [下载摘要](Downloads.sha256) 校验各包，解压至 Twelve_Delivery/BB-0544，然后逐文件核对 SHA-256。成功后打开 05_edit/Twelve_Edit.blend。

手动恢复时，把主包和 SH010 至 SH060 的全部 ZIP 解压至同一个父目录，合并 BB-0544 文件夹。每镜 20 包，每包 12 帧，共 1440 张 16 位 RGB PNG。成片在主包内，也可单独下载。逐帧图仅存放在发布页。

[使用说明](BB-0544/阅读说明.md)　·　[复验记录](BB-0544/验收记录.md)　·　[权属与使用授权](BB-0544/02_assets/权属与使用授权附件.md)　·　[文件清单](BB-0544/manifest.json)

公开链接供本订单交付与核验使用，不另行授予公众使用许可。

![六镜首中尾](Trial/Contact.jpg)
