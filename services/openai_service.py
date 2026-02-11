from typing import Dict, Any, Optional
from openai import OpenAI
from config import settings
import json
import logging

logger = logging.getLogger(__name__)


class OpenAIService:
    """Service for interacting with OpenAI GPT-4 API."""
    
    def __init__(self):
        """Initialize OpenAI client."""
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model
        self.temperature = settings.openai_temperature
    
    def generate_text(
        self,
        prompt: str,
        system_message: str = "You are a professional SEO content writer.",
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate text content using GPT-4.
        
        Args:
            prompt: User prompt
            system_message: System message to set context
            temperature: Temperature for generation (uses default if not specified)
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text
            
        Raises:
            Exception: If API call fails
        """
        try:
            logger.info(f"Generating text with GPT-4 (prompt length: {len(prompt)} chars)")
            
            messages = [
                {"role": "system", "content": system_message},
                {"role": "user", "content": prompt}
            ]
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature or self.temperature,
                max_tokens=max_tokens
            )
            
            content = response.choices[0].message.content
            logger.info(f"Generated {len(content)} characters of text")
            return content
            
        except Exception as e:
            logger.error(f"Error generating text with OpenAI: {str(e)}")
            raise Exception(f"Failed to generate text: {str(e)}")
    
    def generate_structured_data(
        self,
        prompt: str,
        system_message: str = "You are a professional SEO content analyst.",
        temperature: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Generate structured data using GPT-4 with JSON mode.
        
        Args:
            prompt: User prompt (should request JSON output)
            system_message: System message to set context
            temperature: Temperature for generation (uses default if not specified)
            
        Returns:
            Parsed JSON data as dictionary
            
        Raises:
            Exception: If API call fails or JSON parsing fails
        """
        try:
            logger.info(f"Generating structured data with GPT-4 (prompt length: {len(prompt)} chars)")
            
            messages = [
                {"role": "system", "content": system_message},
                {"role": "user", "content": prompt}
            ]
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature or self.temperature,
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            data = json.loads(content)
            logger.info(f"Generated structured data with {len(data)} top-level keys")
            return data
            
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON from OpenAI response: {str(e)}")
            raise Exception(f"Failed to parse structured data: {str(e)}")
        except Exception as e:
            logger.error(f"Error generating structured data with OpenAI: {str(e)}")
            raise Exception(f"Failed to generate structured data: {str(e)}")
