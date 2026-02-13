"""LLM Analyzer component for Card Game Helper."""

import time
import logging
from concurrent.futures import ThreadPoolExecutor, Future
from typing import Optional, Callable
from PIL import Image

from src.llm_provider import LLMProvider, APIError
from src.interfaces import IGameAdapter
from src.models import GameState


logger = logging.getLogger(__name__)


class LLMAnalyzer:
    """Manages LLM API integration and analysis."""
    
    def __init__(self, provider: LLMProvider, api_key: str, max_workers: int = 4):
        """
        Initialize LLM Analyzer.
        
        Args:
            provider: LLM provider implementation (OpenAI, Claude, Gemini)
            api_key: API key for authentication
            max_workers: Maximum number of concurrent analysis threads
        """
        self.provider = provider
        self.api_key = api_key
        self.thread_pool = ThreadPoolExecutor(max_workers=max_workers)
        self.completion_callback: Optional[Callable[[str], None]] = None
        self.error_callback: Optional[Callable[[Exception], None]] = None
        
        logger.info(f"LLMAnalyzer initialized with {provider.__class__.__name__}")
    
    def set_completion_callback(self, callback: Callable[[str], None]):
        """
        Set callback to be called when analysis completes successfully.
        
        Args:
            callback: Function that takes recommendation string as parameter
        """
        self.completion_callback = callback
    
    def set_error_callback(self, callback: Callable[[Exception], None]):
        """
        Set callback to be called when analysis fails.
        
        Args:
            callback: Function that takes exception as parameter
        """
        self.error_callback = callback
    
    def analyze(self, screenshot: Image.Image, adapter: IGameAdapter):
        """
        Analyzes screenshot asynchronously.
        Submits to thread pool for non-blocking operation.
        
        Args:
            screenshot: PIL Image to analyze
            adapter: Game adapter for game-specific prompt generation
        """
        logger.debug("Submitting screenshot for async analysis")
        
        # Create GameState from screenshot
        from datetime import datetime
        game_state = GameState(
            screenshot=screenshot,
            timestamp=datetime.now(),
            window_handle=None,
            metadata={}
        )
        
        # Submit to thread pool
        future = self.thread_pool.submit(
            self._analyze_sync, screenshot, adapter, game_state
        )
        future.add_done_callback(self._on_analysis_complete)
    
    def _analyze_sync(
        self, 
        screenshot: Image.Image, 
        adapter: IGameAdapter,
        game_state: GameState
    ) -> str:
        """
        Synchronous analysis with retry logic and exponential backoff.
        
        Args:
            screenshot: PIL Image to analyze
            adapter: Game adapter for prompt generation and response formatting
            game_state: Current game state
            
        Returns:
            str: Formatted recommendation text
            
        Raises:
            APIError: If all retry attempts fail
        """
        # Generate game-specific prompt
        prompt = adapter.generate_llm_prompt(game_state)
        logger.debug(f"Generated prompt for {adapter.get_game_name()}")
        
        # Retry logic: up to 3 attempts (initial + 2 retries)
        max_attempts = 3
        last_error = None
        
        for attempt in range(max_attempts):
            try:
                logger.debug(f"API request attempt {attempt + 1}/{max_attempts}")
                
                # Send request to LLM API
                start_time = time.time()
                response = self.provider.send_request(
                    image=screenshot,
                    prompt=prompt,
                    api_key=self.api_key
                )
                elapsed_time = time.time() - start_time
                
                logger.info(f"LLM API response received in {elapsed_time:.2f}s")
                
                # Format recommendation using adapter
                recommendation = adapter.format_recommendation(response)
                logger.debug(f"Formatted recommendation: {recommendation}")
                
                return recommendation
                
            except APIError as e:
                last_error = e
                logger.warning(f"API request failed (attempt {attempt + 1}/{max_attempts}): {e}")
                
                # If not the last attempt, apply exponential backoff
                if attempt < max_attempts - 1:
                    backoff_time = 2 ** attempt  # 1s, 2s, 4s...
                    logger.debug(f"Retrying in {backoff_time}s...")
                    time.sleep(backoff_time)
                else:
                    # All attempts exhausted
                    logger.error(f"All {max_attempts} API attempts failed")
                    raise
            
            except Exception as e:
                # Unexpected error - don't retry
                logger.error(f"Unexpected error during analysis: {e}")
                raise APIError(f"Unexpected error: {e}")
        
        # Should not reach here, but just in case
        raise last_error if last_error else APIError("Analysis failed")
    
    def _on_analysis_complete(self, future: Future):
        """
        Callback when analysis completes (success or failure).
        
        Args:
            future: Future object containing analysis result or exception
        """
        try:
            # Get result (will raise exception if analysis failed)
            recommendation = future.result()
            logger.info("Analysis completed successfully")
            
            # Call completion callback if set
            if self.completion_callback:
                self.completion_callback(recommendation)
            
        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            
            # Call error callback if set
            if self.error_callback:
                self.error_callback(e)
    
    def shutdown(self, wait: bool = True):
        """
        Shutdown the thread pool.
        
        Args:
            wait: If True, wait for all pending tasks to complete
        """
        logger.info("Shutting down LLMAnalyzer thread pool")
        self.thread_pool.shutdown(wait=wait)
