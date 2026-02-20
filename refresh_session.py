#!/usr/bin/env python3
"""
小红书登录脚本
功能：打开Chrome浏览器，登录小红书后自动更新session并上传到GitHub
"""
import asyncio
import os
import json
import subprocess
from datetime import datetime
from playwright.async_api import async_playwright


def git_commit_and_push():
    """提交session更新到GitHub"""
    try:
        cwd = os.path.dirname(os.path.abspath(__file__))

        # 添加session.json的更改
        subprocess.run(['git', 'add', 'session.json'], check=True, capture_output=True, cwd=cwd)

        # 检查是否有更改需要提交
        result = subprocess.run(
            ['git', 'status', '--porcelain'],
            capture_output=True, text=True, check=True, cwd=cwd
        )

        if not result.stdout.strip():
            print("没有需要提交的更改")
            return False

        # 提交更改
        commit_msg = f"Update session: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        subprocess.run(['git', 'commit', '-m', commit_msg], check=True, capture_output=True, cwd=cwd)

        # 推送到GitHub
        subprocess.run(['git', 'push', 'origin', 'main'], check=True, capture_output=True, cwd=cwd)

        print("✓ 已成功推送到GitHub")
        return True

    except subprocess.CalledProcessError as e:
        print(f"Git操作失败: {e}")
        print(e.stderr.decode() if e.stderr else "")
        return False


async def main():
    session_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'session.json')
    backup_dir = os.path.dirname(os.path.abspath(__file__))

    async with async_playwright() as p:
        # 读取已有的session作为参考（如果有）
        existing_session = None
        if os.path.exists(session_file):
            with open(session_file, 'r', encoding='utf-8') as f:
                existing_session = json.load(f)
            # 备份旧session
            backup_file = os.path.join(
                backup_dir,
                f'session_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
            )
            with open(backup_file, 'w', encoding='utf-8') as f:
                json.dump(existing_session, f, ensure_ascii=False, indent=2)
            print(f"已备份旧session到: {backup_file}")

        # 启动Chrome浏览器
        chrome_path = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

        browser = await p.chromium.launch(
            headless=False,
            executable_path=chrome_path,
            args=[
                '--no-first-run',
                '--no-default-browser-check',
            ]
        )

        # 使用已保存的session恢复登录状态
        if existing_session:
            context = await browser.new_context(storage_state=session_file)
        else:
            context = await browser.new_context()

        page = await context.new_page()

        # 访问小红书主页
        target_url = "https://www.xiaohongshu.com"
        print(f"正在打开: {target_url}")
        await page.goto(target_url)
        await page.wait_for_load_state('networkidle')

        print("\n页面已加载，等待您登录小红书...")
        print("请在浏览器中完成登录（扫码或账号密码登录均可）")
        print("登录成功后，程序会自动保存新的session\n")

        # 等待登录成功（检测登录状态：等待用户头像/用户信息出现，或URL变化）
        # 小红书登录成功后通常会跳转，或者出现用户头像
        try:
            print("等待登录完成（最多等待5分钟）...")

            # 等待页面出现登录后的元素（用户头像、个人中心等）
            # 使用多种可能的选择器
            await page.wait_for_selector(
                'a[href*="/user/profile"], .user-avatar, [class*="user-info"], '
                '[class*="avatar"], .side-bar-box',
                timeout=300000  # 5分钟超时
            )
            print("\n✓ 检测到登录成功！正在保存新的session...")

        except Exception as e:
            print(f"\n自动检测超时，尝试直接保存当前session...")

        # 保存session
        try:
            storage_state = await context.storage_state()
            with open(session_file, 'w', encoding='utf-8') as f:
                json.dump(storage_state, f, ensure_ascii=False, indent=2)

            print(f"✓ Session已保存到: {session_file}")

            # 检查cookies数量判断是否登录成功
            cookie_count = len(storage_state.get('cookies', []))
            print(f"  共保存 {cookie_count} 个cookies")

            if cookie_count > 0:
                # 自动提交并推送到GitHub
                print("\n正在推送到GitHub...")
                git_commit_and_push()
            else:
                print("⚠ 警告：cookies为空，可能未成功登录")

        except Exception as e:
            print(f"保存session失败: {e}")

        print("\n浏览器将保持打开状态以便确认。")
        print("确认登录成功后，请按 Ctrl+C 退出程序。")

        # 保持浏览器打开
        await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())
