"""LLM client for OpenAI integration"""

import os
from typing import Optional, Dict, Any
from pageindex_ai.config.settings import settings
from pageindex_ai.core.exceptions import LLMException


class LLMClient:
    """Client for LLM operations (OpenAI)"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.OPENAI_API_KEY
        self.model = settings.OPENAI_MODEL
        self.temperature = settings.LLM_TEMPERATURE
        self.max_tokens = settings.LLM_MAX_TOKENS

        if not self.api_key:
            raise LLMException("OPENAI_API_KEY not set")

        try:
            import openai
            self.openai = openai
            self.openai.api_key = self.api_key
        except ImportError:
            raise LLMException("openai package not installed")

    def call(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Call OpenAI API
        Returns: {response, tokens_input, tokens_output}
        """
        try:
            messages = []

            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})

            messages.append({"role": "user", "content": prompt})

            response = self.openai.ChatCompletion.create(
                model=self.model,
                messages=messages,
                temperature=temperature or self.temperature,
                max_tokens=max_tokens or self.max_tokens,
            )

            return {
                "response": response["choices"][0]["message"]["content"],
                "tokens_input": response["usage"]["prompt_tokens"],
                "tokens_output": response["usage"]["completion_tokens"],
                "total_tokens": response["usage"]["total_tokens"],
            }
        except Exception as e:
            raise LLMException(f"LLM call failed: {str(e)}")

    def generate_summary(self, text: str, max_length: int = 100) -> str:
        """Generate summary of text"""
        prompt = f"""Provide a concise summary (max {max_length} characters) of the following text:

{text[:1000]}

Summary:"""

        result = self.call(prompt, max_tokens=100)
        return result["response"].strip()

    def extract_json(self, prompt: str) -> Dict[str, Any]:
        """
        Call LLM and extract JSON response
        """
        try:
            result = self.call(prompt)
            response_text = result["response"].strip()

            # Try to parse JSON
            import json
            # Find JSON in response (might be wrapped in markdown code blocks)
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]

            json_data = json.loads(response_text)
            return json_data
        except Exception as e:
            raise LLMException(f"Failed to extract JSON from LLM response: {str(e)}")
