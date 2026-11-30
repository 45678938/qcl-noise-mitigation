# Publish to GitHub / 上传 GitHub

Suggested repository name / 建议仓库名：`qcl-noise-mitigation`

Suggested description / 建议英文简介：

> Quantum circuit learning for noise mitigation in spin-chain simulations: research notebooks, paper figures, and reproducible small-system benchmarks.

## GitHub Desktop

1. Open [GitHub Desktop](https://desktop.github.com/) and sign in. / 打开 GitHub Desktop 并登录。
2. Use **File → Add local repository** and select the unpacked project directory. If it is not yet a Git repository, use the offered creation option, making sure the selected path is the existing project directory. / 选择解压后的项目目录；如尚不是 Git 仓库，使用创建选项，确认路径就是现有项目文件夹。
3. Review the files and commit with a message such as `Package QCL research code and bilingual documentation`. / 检查文件并提交。
4. Click **Publish repository**, select your account and choose the repository name. Choose public visibility when ready for the academic webpage. / 点击发布仓库，选择自己的账号和名称；准备展示时设置为公开。
5. Copy the actual repository URL and send it to your webpage maintainer. / 把实际仓库链接发给维护个人网页的老师。

## Git command line / Git 命令行

Create an empty repository on GitHub first, without another README or .gitignore. Replace `YOUR-USERNAME` with your account name. / 先在 GitHub 创建空仓库，不再生成 README 或 .gitignore；把用户名占位符换成你的账号。

```bash
git init -b main
git add .
git commit -m "Package QCL research code and bilingual documentation"
git remote add origin https://github.com/YOUR-USERNAME/qcl-noise-mitigation.git
git push -u origin main
```

No remote repository was created during local assembly. No software license was assigned; the authors can choose and add one. / 本次整理没有创建远程仓库，也没有替作者选择许可证。

## Text for your academic webpage / 个人网页文案

**English:** Quantum Circuit Learning for Noise Mitigation — Research code and small-system benchmarks accompanying our work on noise mitigation in integrable spin-chain simulations.

**中文：** 量子线路学习与噪声缓解——可积自旋链量子模拟中噪声缓解研究的配套代码与小系统实验。

Reference / 参考：[GitHub Desktop local repositories](https://docs.github.com/en/desktop/adding-and-cloning-repositories/adding-a-repository-from-your-local-computer-to-github-desktop), [GitHub repository quickstart](https://docs.github.com/en/repositories/creating-and-managing-repositories/quickstart-for-repositories).
