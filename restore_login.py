#!/usr/bin/env python3
"""
小红书登录状态恢复脚本
功能：使用保存的session.json，在浏览器中恢复小红书登录状态
使用场景：在其他电脑上使用此脚本可以直接登录，无需重新扫码
"""
import asyncio
from playwright.async_api import async_playwright
import os
import json


async def main():
    session_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'session.json')

    if not os.path.exists(session_file):
        print(f"错误: 找不到 session.json 文件")
        print(f"请先运行 refresh_session.py 登录并保存session")
        return

    async with async_playwright() as p:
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

        # 创建一个带有保存好的 storage state 的 context
        context = await browser.new_context(storage_state=session_file)

        # 打开小红书主页
        page = await context.new_page()
        await page.goto("https://www.xiaohongshu.com")
        await page.wait_for_load_state('networkidle')

        print("✓ 浏览器已打开并尝试恢复登录状态。")
        print("  如果看到右上角显示用户头像，则说明登录成功。")
        print("\n按 Ctrl+C 退出程序")

        # 保持浏览器打开
        await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())
