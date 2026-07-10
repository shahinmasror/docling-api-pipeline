import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from pydantic import BaseModel
from pathlib import Path

from app.pipeline import DoclingPipeline
from app.utilits import DocumentUtils

app = FastAPI(title="Ultimate Docling + Playwright Pipeline API", version="4.0.0")

# গ্লোবাল পাইপলাইন অবজেক্ট
pipeline = DoclingPipeline()

TEMP_DIR = Path("temp_processing")
TEMP_DIR.mkdir(exist_ok=True)


# Pydantic মডেল
class TextInputRequest(BaseModel):
    text: str


class DeepWebScanRequest(BaseModel):
    url: str
    max_pages: int = 5  # ডেমো হিসেবে ৫টি পেজের লিমিট দেওয়া


def cleanup_file(path: Path):
    """ব্যাকগ্রাউন্ডে প্রসেস করা ফাইল বা ফোল্ডার ডিলিট করার মেথড"""
    if path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


# ১. অল-ইন-ওয়ান ফাইল এক্সট্রাক্টর (PDF, Word, Excel, CSV, TXT)
@app.post("/extract/file/", summary="Extract from Document Files")
async def extract_document_file(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    temp_file_path = TEMP_DIR / file.filename
    with temp_file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    output = pipeline.extract_from_file(temp_file_path)
    background_tasks.add_task(cleanup_file, temp_file_path)

    if output["status"] == "failed":
        raise HTTPException(status_code=500, detail=output)
    return output


# ২. ইমেজ এক্সট্রাক্টর (OCR)
@app.post("/extract/image/", summary="Extract from Images (PNG, JPG)")
async def extract_image_file(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if file.content_type not in ["image/png", "image/jpeg", "image/jpg"]:
        raise HTTPException(status_code=400, detail="শুধুমাত্র PNG, JPG বা JPEG ইমেজ দিন।")

    temp_img_path = TEMP_DIR / file.filename
    with temp_img_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    output = pipeline.extract_from_file(temp_img_path)
    background_tasks.add_task(cleanup_file, temp_img_path)
    return output


# ৩. র' টেক্সট বা স্ট্রিং ইনপুট প্রসেসর
@app.post("/extract/text-string/", summary="Extract from Raw String")
async def extract_raw_string(request: TextInputRequest):
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="টেক্সট ইনপুট খালি দেওয়া যাবে না।")
    return pipeline.extract_from_raw_text(request.text)


# ৪. জিপ ফাইল বাল্ক এক্সট্রাক্টর
@app.post("/extract/zip/", summary="Extract all files inside a ZIP")
async def extract_zip(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if not file.filename.endswith('.zip'):
        raise HTTPException(status_code=400, detail="শুধুমাত্র .zip ফাইল আপলোড করুন।")

    temp_zip_path = TEMP_DIR / file.filename
    extract_to_path = TEMP_DIR / f"unzipped_{file.filename.replace('.zip', '')}"

    with temp_zip_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    files_to_process = DocumentUtils.process_zip(temp_zip_path, extract_to_path)

    combined_results = []
    for f_path in files_to_process:
        res = pipeline.extract_from_file(f_path)
        combined_results.append(res)

    background_tasks.add_task(cleanup_file, temp_zip_path)
    background_tasks.add_task(cleanup_file, extract_to_path)

    return {"total_extracted_files": len(combined_results), "data": combined_results}


# ৫. প্লেরাইট অ্যান্টি-বট ডিপ ওয়েবসাইট স্ক্যানার
@app.post("/extract/deep-web-scan/", summary="Playwright anti-bot Website Scraper")
async def deep_web_scan(request: DeepWebScanRequest):
    """প্লেরাইট দিয়ে ডাইনামিক সাইট ক্রল করে সব লিংক বের করবে এবং ডক্লিং দিয়ে সব ডেটা এক রেসপন্সে নিয়ে আসবে"""
    print(f"প্লেরাইট স্টিলথ মোডে লিংক খোঁজা হচ্ছে: {request.url}")
    all_links = list(await DocumentUtils.get_all_internal_links_playwright(request.url))

    combined_markdown = ""
    pages_scanned = 0

    for url in all_links[:request.max_pages]:
        print(f"ডক্লিং ডেটা এক্সট্রাক্ট করছে: {url}")
        res = pipeline.extract_from_file(url)
        if res["status"] == "success":
            pages_scanned += 1
            combined_markdown += f"\n\n\n# Source URL: {url}\n\n"
            combined_markdown += res["markdown"]
            combined_markdown += "\n\n---"

    return {
        "target_root_url": request.url,
        "total_internal_links_found": len(all_links),
        "total_pages_scanned": pages_scanned,
        "combined_all_website_data": combined_markdown
    }