"""
Shared Memory System - Communication between agents
PostgreSQL-backed with in-memory cache
"""

import json
import os
import psycopg2
from datetime import datetime
from typing import Any, Dict, List, Optional
from threading import Lock

class SharedMemory:
    """Memoria compartida entre todos los agentes"""
    
    def __init__(self):
        self.db_url = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/knowledge_base")
        self.cache = {}
        self.lock = Lock()
        self._init_db()
    
    def _init_db(self):
        """Inicializa la tabla de memoria compartida"""
        try:
            conn = psycopg2.connect(self.db_url)
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS agent_memory (
                    id SERIAL PRIMARY KEY,
                    agent_name TEXT NOT NULL,
                    key TEXT NOT NULL,
                    value JSONB,
                    timestamp TIMESTAMP DEFAULT NOW(),
                    session_id TEXT DEFAULT 'default'
                );
                CREATE INDEX IF NOT EXISTS idx_agent_memory_session ON agent_memory(session_id);
                CREATE INDEX IF NOT EXISTS idx_agent_memory_key ON agent_memory(key);
            """)
            conn.commit()
            cur.close()
            conn.close()
            print("✅ Shared memory initialized")
        except Exception as e:
            print(f"⚠️ Memory init (using cache only): {e}")
    
    def write(self, agent: str, key: str, value: Any, session: str = "default"):
        """Escribe en memoria compartida"""
        with self.lock:
            # Update cache
            cache_key = f"{session}:{key}"
            self.cache[cache_key] = {
                "agent": agent,
                "value": value,
                "timestamp": datetime.now().isoformat()
            }
            
            # Persist to DB
            try:
                conn = psycopg2.connect(self.db_url)
                cur = conn.cursor()
                cur.execute("""
                    INSERT INTO agent_memory (agent_name, key, value, session_id, timestamp)
                    VALUES (%s, %s, %s, %s, NOW())
                """, (agent, key, json.dumps(value), session))
                conn.commit()
                cur.close()
                conn.close()
            except:
                pass  # Cache is enough
    
    def read(self, key: str, session: str = "default") -> Optional[Any]:
        """Lee de memoria compartida"""
        cache_key = f"{session}:{key}"
        if cache_key in self.cache:
            return self.cache[cache_key]["value"]
        
        # Try DB
        try:
            conn = psycopg2.connect(self.db_url)
            cur = conn.cursor()
            cur.execute("""
                SELECT value FROM agent_memory 
                WHERE key = %s AND session_id = %s 
                ORDER BY timestamp DESC LIMIT 1
            """, (key, session))
            row = cur.fetchone()
            cur.close()
            conn.close()
            if row:
                return json.loads(row[0])
        except:
            pass
        return None
    
    def read_all(self, session: str = "default") -> Dict[str, Any]:
        """Lee toda la memoria de una sesión"""
        result = {}
        
        # From cache
        for k, v in self.cache.items():
            if k.startswith(f"{session}:"):
                result[k.split(":", 1)[1]] = v["value"]
        
        # From DB
        try:
            conn = psycopg2.connect(self.db_url)
            cur = conn.cursor()
            cur.execute("""
                SELECT key, value FROM agent_memory 
                WHERE session_id = %s 
                ORDER BY timestamp DESC
            """, (session,))
            for row in cur.fetchall():
                if row[0] not in result:
                    result[row[0]] = json.loads(row[1])
            cur.close()
            conn.close()
        except:
            pass
        
        return result
    
    def clear(self, session: str = "default"):
        """Limpia la memoria de una sesión"""
        with self.lock:
            # Clear cache
            keys_to_remove = [k for k in self.cache.keys() if k.startswith(f"{session}:")]
            for k in keys_to_remove:
                del self.cache[k]
            
            # Clear DB
            try:
                conn = psycopg2.connect(self.db_url)
                cur = conn.cursor()
                cur.execute("DELETE FROM agent_memory WHERE session_id = %s", (session,))
                conn.commit()
                cur.close()
                conn.close()
            except:
                pass

# Global instance
memory = SharedMemory()
