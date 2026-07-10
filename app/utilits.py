import os
import random
import asyncio
import zipfile
from pathlib import Path
from typing import List, Set
from playwright.async_api import async_playwright
from playwright_stealth import stealth_async


class DocumentUtils:
    @staticmethod
    def process_zip(zip_path: Path, extract_to: Path) -> List[Path]:
        """জিপ ফাইল আনজিপ করে তার ভেতরের সব ডক্লিং সাপোর্টেড ফাইলের লিস্ট দেয়"""
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)

        supported_extensions = {'.pdf', '.docx', '.doc', '.xlsx', '.xls', '.csv', '.txt', '.png', '.jpg', '.jpeg'}
        found_files = []
        for file in extract_to.glob("**/*"):
            if file.suffix.lower() in supported_extensions:
                found_files.append(file)
        return found_files

    @staticmethod
    async def get_all_internal_links_playwright(base_url: str) -> Set[str]:
        """অ্যান্টি-বট বাইপাস করে সম্পূর্ণ হিউম্যান-লাইক ব্রাউজার এবং নতুন হেডলেস মোডে ক্রলিং"""
        links = set()

        async with async_playwright() as p:
            # '--headless=new' ব্যবহারের ফলে ব্রাউজার ব্যাকএন্ডে চললেও সাইট একে বট হিসেবে ধরবে না
            browser = await p.chromium.launch(
                headless=True,
                args=[
                    '--headless=new',
                    '--disable-blink-features=AutomationControlled',
                    '--start-maximized',
                    '--no-sandbox',
                    '--disable-infobars',
                    '--disable-dev-shm-usage',
                    '--window-size=1920,1080'
                ]
            )

            # রিয়েল প্রোফাইল ডিক্লেয়ারেশন
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
                viewport={"width": 1920, "height": 1080},
                locale="en-US",
                timezone_id="America/New_York"
            )

            page = await context.new_page()

            # স্টিলথ প্লাগইন অ্যাক্টিভেট করা যা ব্রাউজারের অটোমেশন ফিঙ্গারপ্রিন্ট লুকিয়ে ফেলে
            await stealth_async(page)

            try:
                # পেজে যাওয়া এবং পুরোপুরি ডম লোড হওয়া পর্যন্ত অপেক্ষা করা
                await page.goto(base_url, wait_until="domcontentloaded", timeout=30000)

                # মানুষের মতো স্ক্রলিং বিহেভিয়ার
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight / 2);")
                await asyncio.sleep(random.uniform(1.5, 3.0))  # র্যান্ডম ১.৫ থেকে ৩ সেকেন্ড বিরতি

                # পেজের সব <a> ট্যাগের href নিয়ে আসা
                hrefs = await page.evaluate(
                    """() => Array.from(document.querySelectorAll('a')).map(a => a.href)"""
                )

                for href in hrefs:
                    if not href:
                        continue
                    if base_url in href:  # শুধুমাত্র নিজস্ব ডোমেইনের ইন্টারনাল লিংক ফিল্টার
                        clean_url = href.split("#")[0].rstrip("/")
                        links.add(clean_url)

            except Exception as e:
                print(f"প্লেরাইট স্টিলথ ক্রলিং এরর: {e}")
            finally:
                await context.close()
                await browser.close()

        if not links:
            links.add(base_url)
        return links