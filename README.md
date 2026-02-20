# 小红书登录Session管理

本项目用于保存和恢复小红书的登录状态，实现在不同电脑上免登录使用。

## 文件说明

| 文件 | 功能 |
|------|------|
| `refresh_session.py` | 打开浏览器登录小红书，自动保存session并推送到GitHub |
| `restore_login.py` | 使用保存的session在浏览器中恢复登录状态 |
| `verify_login.py` | 验证当前保存的session是否有效 |
| `session.json` | 登录状态文件（cookies + localStorage） |

## 使用方法

### 第一步：安装依赖

```bash
pip install playwright
playwright install chromium
```

### 第二步：登录并保存session

在已登录小红书账号的电脑上运行：

```bash
python refresh_session.py
```

程序会打开Chrome浏览器，**等待您手动登录小红书**，登录成功后自动保存session并推送到GitHub。

### 第三步：在其他电脑上恢复登录

```bash
# 先从GitHub拉取最新session
git pull origin main

# 恢复登录状态
python restore_login.py
```

### 验证session是否有效

```bash
python verify_login.py
```

## 注意事项

- `session.json` 包含登录凭证，请勿泄露给他人
- session可能有有效期，建议定期更新
- 如果登录失效，重新运行 `refresh_session.py` 更新session
