"""Natural language search over extracted documents using OpenAI."""

import json
import os
from openai import OpenAI
from app.db import get_all_documents

SEARCH_PROMPT = """You are a document search assistant. You help users find information
from a collection of processed Arabic documents.

Given the user's question and the document database, provide a helpful answer.
If the question is in Arabic, respond in Arabic. If in English, respond in English.

Be specific — cite document names and exact extracted values when possible."""


class DocumentSearch:
    """Natural language search over stored documents."""

    def __init__(self, api_key: str = None):
        self.client = OpenAI(
            api_key=api_key or os.getenv("OPENAI_API_KEY", "")
        )

    def query(self, question: str) -> str:
        """Answer a question about stored documents."""
        docs = get_all_documents()
        if not docs:
            return "No documents in the database yet. Upload some first!"

        # Build context from stored documents
        context_parts = []
        for doc in docs[:20]:  # Limit to 20 most recent
            context_parts.append(
                f"--- Document: {doc['filename']} ---\n"
                f"Type: {doc['document_type']}\n"
                f"Text: {doc['raw_text'][:500]}\n"
                f"Names: {doc['names']}\n"
                f"Dates: {doc['dates']}\n"
                f"Amounts: {doc['amounts']}\n"
                f"Addresses: {doc['addresses']}\n"
                f"Summary (AR): {doc['summary_ar']}\n"
                f"Summary (EN): {doc['summary_en']}\n"
            )

        context = "\n".join(context_parts)

        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SEARCH_PROMPT},
                {"role": "user", "content": (
                    f"Documents:\n{context}\n\n"
                    f"Question: {question}"
                )},
            ],
            temperature=0.2,
        )
        return response.choices[0].message.content
