"""LLM provider abstraction for Card Game Helper."""

from abc import ABC, abstractmethod
from PIL import Image


class LLMProvider(ABC):
    """Abstract base class for LLM provider implementations."""
    
    @abstractmethod
    def send_request(self, image: Image.Image, prompt: str, api_key: str) -> str:
        """
        Sends vision API request and returns response.
        
        Args:
            image: PIL Image to analyze
            prompt: Text prompt for the LLM
            api_key: API key for authentication
            
        Returns:
            str: Response text from the LLM
            
        Raises:
            APIError: If the API request fails
        """
        pass



class OpenAIProvider(LLMProvider):
    """OpenAI GPT-4 Vision implementation."""
    
    def send_request(self, image: Image.Image, prompt: str, api_key: str) -> str:
        """
        Sends request to OpenAI Vision API.
        
        Args:
            image: PIL Image to analyze
            prompt: Text prompt for the LLM
            api_key: OpenAI API key
            
        Returns:
            str: Response text from GPT-4 Vision
            
        Raises:
            APIError: If the API request fails
        """
        import base64
        import io
        import json
        import urllib.request
        import urllib.error
        
        # Convert image to base64
        buffer = io.BytesIO()
        image.save(buffer, format='PNG')
        image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        # Prepare API request
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        payload = {
            "model": "gpt-4-vision-preview",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{image_base64}"
                            }
                        }
                    ]
                }
            ],
            "max_tokens": 500
        }
        
        try:
            request = urllib.request.Request(
                url,
                data=json.dumps(payload).encode('utf-8'),
                headers=headers
            )
            
            with urllib.request.urlopen(request, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
                return result['choices'][0]['message']['content']
                
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            raise APIError(f"OpenAI API error: {e.code} - {error_body}")
        except urllib.error.URLError as e:
            raise APIError(f"Network error: {e.reason}")
        except (KeyError, json.JSONDecodeError) as e:
            raise APIError(f"Invalid API response: {e}")
        except Exception as e:
            raise APIError(f"Unexpected error: {e}")


class APIError(Exception):
    """Exception raised when LLM API requests fail."""
    pass



class ClaudeProvider(LLMProvider):
    """Anthropic Claude Vision implementation."""
    
    def send_request(self, image: Image.Image, prompt: str, api_key: str) -> str:
        """
        Sends request to Claude Vision API.
        
        Args:
            image: PIL Image to analyze
            prompt: Text prompt for the LLM
            api_key: Anthropic API key
            
        Returns:
            str: Response text from Claude
            
        Raises:
            APIError: If the API request fails
        """
        import base64
        import io
        import json
        import urllib.request
        import urllib.error
        
        # Convert image to base64
        buffer = io.BytesIO()
        image.save(buffer, format='PNG')
        image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        # Prepare API request
        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01"
        }
        
        payload = {
            "model": "claude-3-opus-20240229",
            "max_tokens": 500,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/png",
                                "data": image_base64
                            }
                        },
                        {
                            "type": "text",
                            "text": prompt
                        }
                    ]
                }
            ]
        }
        
        try:
            request = urllib.request.Request(
                url,
                data=json.dumps(payload).encode('utf-8'),
                headers=headers
            )
            
            with urllib.request.urlopen(request, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
                return result['content'][0]['text']
                
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            raise APIError(f"Claude API error: {e.code} - {error_body}")
        except urllib.error.URLError as e:
            raise APIError(f"Network error: {e.reason}")
        except (KeyError, json.JSONDecodeError) as e:
            raise APIError(f"Invalid API response: {e}")
        except Exception as e:
            raise APIError(f"Unexpected error: {e}")



class GeminiProvider(LLMProvider):
    """Google Gemini Vision implementation."""
    
    def send_request(self, image: Image.Image, prompt: str, api_key: str) -> str:
        """
        Sends request to Google Gemini API.
        
        Args:
            image: PIL Image to analyze
            prompt: Text prompt for the LLM
            api_key: Google API key
            
        Returns:
            str: Response text from Gemini
            
        Raises:
            APIError: If the API request fails
        """
        import base64
        import io
        import json
        import urllib.request
        import urllib.error
        
        # Convert image to base64
        buffer = io.BytesIO()
        image.save(buffer, format='PNG')
        image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        # Prepare API request
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro-vision:generateContent?key={api_key}"
        headers = {
            "Content-Type": "application/json"
        }
        
        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": prompt
                        },
                        {
                            "inline_data": {
                                "mime_type": "image/png",
                                "data": image_base64
                            }
                        }
                    ]
                }
            ]
        }
        
        try:
            request = urllib.request.Request(
                url,
                data=json.dumps(payload).encode('utf-8'),
                headers=headers
            )
            
            with urllib.request.urlopen(request, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
                return result['candidates'][0]['content']['parts'][0]['text']
                
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            raise APIError(f"Gemini API error: {e.code} - {error_body}")
        except urllib.error.URLError as e:
            raise APIError(f"Network error: {e.reason}")
        except (KeyError, json.JSONDecodeError) as e:
            raise APIError(f"Invalid API response: {e}")
        except Exception as e:
            raise APIError(f"Unexpected error: {e}")
