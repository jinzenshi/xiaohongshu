#!/usr/bin/env python3
"""
验证小红书session是否有效
"""
import asyncio
from playwright.async_api import async_playwright
import os
import json


async def verify():
    session_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'session.json')

    # 检查session文件是否存在
    if not os.path.exists(session_file):
        print(f"错误: {session_file} 不存在")
        return

    # 读取并显示session信息
    with open(session_file, 'r', encoding='utf-8') as f:
        session_data = json.load(f)

    cookies = session_data.get('cookies', [])
    print(f"Session文件中包含 {len(cookies)} 个cookies")

    # 显示小红书相关的cookies
    xhs_cookies = [c for c in cookies if 'xiaohongshu' in c.get('domain', '') or 'xhscdn' in c.get('domain', '')]
    print(f"其中小红书域名的cookies: {len(xhs_cookies)} 个")
    for c in xhs_cookies:
        print(f"  - {c.get('name')}: {c.get('domain')}")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(storage_state=session_file)
        page = await context.new_page()

        # 访问小红书
        print("\n正在访问小红书验证登录状态...")
        await page.goto("https://www.xiaohongshu.com")
        await page.wait_for_timeout(5000)

        # 检查登录状态
        content = await page.content()
        current_url = page.url

        print(f"当前URL: {current_url}")

        # 判断是否登录成功：如果页面没有重定向到登录页，且有用户相关元素
        if 'login' in current_url.lower() or 'signin' in current_url.lower():
            print("✗ 未登录: 页面跳转到了登录页")
        elif len(xhs_cookies) > 0:
            print("✓ 登录状态可能有效（有小红书cookies）")
        else:
            print("⚠ 无法确定登录状态，建议运行 restore_login.py 手动确认")

        await browser.close()


if __name__ == "__main__":
    asyncio.run(verify())
