"""
Token Optimization Module for MiBimax
Strategies to reduce API costs and optimize token usage
"""
import hashlib
import json
import time
import os
from datetime import datetime, timedelta

CACHE_DIR = "/tmp/mibimax_cache"
os.makedirs(CACHE_DIR, exist_ok=True)

class TokenOptimizer:
    def __init__(self):
        self.cache_hits = 0
        self.cache_misses = 0
        
    def get_cache_key(self, prompt: str, model: str = "MiniMax-M2.7") -> str:
        """Generate cache key from prompt hash"""
        content = f"{model}:{prompt}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    def get_cached_response(self, prompt: str, max_age_seconds: int = 3600) -> str | None:
        """Get cached response if exists and not expired"""
        cache_key = self.get_cache_key(prompt)
        cache_file = f"{CACHE_DIR}/{cache_key}.json"
        
        if not os.path.exists(cache_file):
            self.cache_misses += 1
            return None
        
        try:
            with open(cache_file, 'r') as f:
                data = json.load(f)
            
            cached_time = datetime.fromisoformat(data['cached_at'])
            age = (datetime.now() - cached_time).total_seconds()
            
            if age > max_age_seconds:
                os.remove(cache_file)
                self.cache_misses += 1
                return None
            
            self.cache_hits += 1
            return data['response']
        except:
            self.cache_misses += 1
            return None
    
    def save_cached_response(self, prompt: str, response: str):
        """Save response to cache"""
        cache_key = self.get_cache_key(prompt)
        cache_file = f"{CACHE_DIR}/{cache_key}.json"
        
        data = {
            'prompt': prompt[:100] + '...' if len(prompt) > 100 else prompt,
            'response': response,
            'cached_at': datetime.now().isoformat(),
            'tokens_saved': len(prompt.split()) + len(response.split())
        }
        
        with open(cache_file, 'w') as f:
            json.dump(data, f)
    
    def get_stats(self) -> dict:
        """Get cache statistics"""
        total = self.cache_hits + self.cache_misses
        hit_rate = (self.cache_hits / total * 100) if total > 0 else 0
        
        # Count cache files
        cache_count = len([f for f in os.listdir(CACHE_DIR) if f.endswith('.json')])
        
        return {
            'cache_hits': self.cache_hits,
            'cache_misses': self.cache_misses,
            'hit_rate': f"{hit_rate:.1f}%",
            'cached_responses': cache_count
        }
    
    def clear_cache(self, older_than_days: int = 7):
        """Clear old cache files"""
        count = 0
        for f in os.listdir(CACHE_DIR):
            if f.endswith('.json'):
                path = f"{CACHE_DIR}/{f}"
                age_days = (time.time() - os.path.getmtime(path)) / 86400
                if age_days > older_than_days:
                    os.remove(path)
                    count += 1
        return count


# Prompt optimization strategies
class PromptOptimizer:
    """Optimize prompts to reduce token usage"""
    
    @staticmethod
    def compress_system_prompt(prompt: str) -> str:
        """Compress system prompt by removing redundancy"""
        # Remove extra whitespace
        compressed = ' '.join(prompt.split())
        return compressed
    
    @staticmethod
    def truncate_history(messages: list, max_tokens: int = 50000) -> list:
        """Truncate conversation history to fit token limit"""
        total_tokens = sum(len(m.split()) for m in messages)
        
        if total_tokens <= max_tokens:
            return messages
        
        # Keep recent messages, remove oldest
        truncated = []
        tokens = 0
        
        for msg in reversed(messages):
            msg_tokens = len(msg.split())
            if tokens + msg_tokens <= max_tokens:
                truncated.insert(0, msg)
                tokens += msg_tokens
            else:
                break
        
        return truncated
    
    @staticmethod
    def extract_key_info(text: str, max_length: int = 500) -> str:
        """Extract key information from long text"""
        if len(text) <= max_length:
            return text
        
        # Simple extraction - take first and last sentences
        sentences = text.replace('!', '.').replace('?', '.').split('.')
        
        if len(sentences) <= 2:
            return text[:max_length] + '...'
        
        first = sentences[0].strip()
        last = sentences[-1].strip() if sentences[-1].strip() else sentences[-2].strip()
        
        result = f"{first}... {last}"
        return result[:max_length] + '...' if len(result) > max_length else result
    
    @staticmethod
    def create_efficient_prompt(context: str, task: str, max_context_tokens: int = 30000) -> str:
        """Create an efficient prompt with optimized context"""
        # Compress context if too long
        if len(context) > max_context_tokens * 4:  # rough chars per token
            context = context[:max_context_tokens * 3] + "... [truncated]"
        
        return f"Context: {context}\n\nTask: {task}"

# Global optimizer instance
optimizer = TokenOptimizer()
prompt_optimizer = PromptOptimizer()
