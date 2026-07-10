import warnings

warnings.filterwarnings("ignore", category=RuntimeWarning)

import gc
from pathlib import Path
from typing import Union, Dict, Any
from docling.document_converter import DocumentConverter


class DoclingPipeline:
    def __init__(self):
        """ক্লাস ইনিশিয়েট হওয়ার সময় ডক্লিংয়ের মেইন কনভার্টার লোড হবে"""
        self.converter = DocumentConverter()

    def extract_from_file(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """PDF, DOCX, DOC, CSV, XLSX, XLS, TXT এবং ইমেজ (PNG, JPG) এক্সট্রাক্ট করার কমন মেথড"""
        path_obj = Path(file_path)
        if not path_obj.exists():
            return {"source": path_obj.name, "status": "failed", "error": "File not found"}

        try:
            result = self.converter.convert(path_obj)
            markdown_content = result.document.export_to_markdown()

            # উইন্ডোজ বা সার্ভারের র‍্যাম ফ্রি করার জন্য গার্বেজ কালেকশন
            del result
            gc.collect()

            return {
                "source": path_obj.name,
                "format": path_obj.suffix.lower(),
                "markdown": markdown_content,
                "status": "success"
            }
        except Exception as e:
            return {"source": path_obj.name, "status": "failed", "error": str(e)}

    def extract_from_raw_text(self, text_content: str) -> Dict[str, Any]:
        """সরাসরি কোনো টেক্সট স্ট্রিং ইনপুট দিলে তা ডক্লিং ফরম্যাটে প্রসেস করার মেথড"""
        try:
            temp_txt = Path("temp_raw_input.txt")
            temp_txt.write_text(text_content, encoding="utf-8")

            result = self.converter.convert(temp_txt)
            markdown_content = result.document.export_to_markdown()

            temp_txt.unlink()  # কাজ শেষে টেম্প ফাইল ডিলিট
            return {
                "input_type": "raw_string",
                "markdown": markdown_content,
                "status": "success"
            }
        except Exception as e:
            return {"input_type": "raw_string", "status": "failed", "error": str(e)}