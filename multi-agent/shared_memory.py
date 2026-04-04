"""
Shared Memory - Memoria compartida entre agentes
"""

import json
import time
from datetime import datetime
from typing import Any, Dict, Optional
from threading import Lock

class SharedMemory:
    """Memoria compartida para el equipo de agentes"""
    
    def __init__(self, max_size: int = 100):
        self._memory: Dict[str, Any] = {}
        self._history: list = []
        self._max_size = max_size
        self._lock = Lock()
        
    def write(self, key: str, value: Any, agent: str = "system") -> None:
        """Escribe en la memoria compartida"""
        with self._lock:
            self._memory[key] = {
                "value": value,
                "agent": agent,
                "timestamp": datetime.now().isoformat()
            }
            
            # Add to history
            self._history.append({
                "action": "write",
                "key": key,
                "agent": agent,
                "timestamp": datetime.now().isoformat()
            })
            
            # Limit history size
            if len(self._history) > self._max_size:
                self._history = self._history[-self._max_size:]
    
    def read(self, key: str) -> Optional[Any]:
        """Lee de la memoria compartida"""
        with self._lock:
            return self._memory.get(key, {}).get("value")
    
    def read_all(self) -> Dict[str, Any]:
        """Lee toda la memoria"""
        with self._lock:
            return {k: v["value"] for k, v in self._memory.items()}
    
    def get_history(self, limit: int = 10) -> list:
        """Obtiene historial de acciones"""
        return self._history[-limit:]
    
    def clear(self) -> None:
        """Limpia la memoria"""
        with self._lock:
            self._memory = {}
            self._history = []
    
    def search(self, query: str) -> list:
        """Busca en la memoria"""
        results = []
        query_lower = query.lower()
        with self._lock:
            for key, data in self._memory.items():
                value_str = str(data.get("value", "")).lower()
                if query_lower in value_str or query_lower in key.lower():
                    results.append({"key": key, **data})
        return results
