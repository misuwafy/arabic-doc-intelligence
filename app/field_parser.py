"""Structured field extraction from Arabic document text using OpenAI."""

import json
import os
from openai import OpenAI

EXTRACTION_PROMPT = """You are a document intelligence system specialized in Arabic documents.
Given the OCR-extracted text from an Arabic document, extract all structured fields you can find.

Return a JSON object with these fields (use null if not found):
{
    "document_type": "invoice / ID card / contract / letter / receipt / other",
    "document_type_ar": "Arabic name for document type",
    "names": ["list of person/company names found"],
    "dates": ["list of dates found (keep original format)"],
    "amounts": ["list of monetary amounts found"],
    "addresses": ["list of addresses found"],
    "phone_numbers": ["list of phone numbers found"],
    "id_numbers": ["list of ID/reference numbers found"],
    "key_fields": {"any other important key-value pairs found"},
    "summary_ar": "Brief Arabic summary of the document",
    "summary_en": "Brief English summary of the document"
}

IMPORTANT: Extract ALL information. Keep Arabic text as-is. Return ONLY valid JSON."""


class FieldParser:
    """Extract structured fields from OCR text using LLM."""

    def __init__(self, api_key: str = None):
        self.client = OpenAI(
            api_key=api_key or os.getenv("OPENAI_API_KEY", "")
        )

    def parse(self, ocr_text: str) -> dict:
        """Parse OCR text into structured fields.

        Args:
            ocr_text: Raw text extracted by OCR.

        Returns:
            dict of structured fields.
        """
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": EXTRACTION_PROMPT},
                    {"role": "user", "content": f"OCR Text:\n{ocr_text}"},
                ],
                response_format={"type": "json_object"},
                temperature=0.1,
            )
            content = response.choices[0].message.content
            return json.loads(content)
        except Exception as e:
            return {"error": str(e)}
