"""
Sistema de cache inteligente para otimizar performance do scraping
"""

import asyncio
import hashlib
import json
import os
import time
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
import pickle

class ScrapingCache:
    """Cache inteligente para resultados de scraping"""
    
    def __init__(self, cache_dir: str = "cache", default_ttl: int = 1800):  # 30 minutos
        self.cache_dir = cache_dir
        self.default_ttl = default_ttl
        self.memory_cache = {}
        self.cache_stats = {
            'hits': 0,
            'misses': 0,
            'saves': 0
        }
        
        # Cria diretório de cache
        os.makedirs(cache_dir, exist_ok=True)
    
    def _generate_key(self, site: str, search_term: str, additional_params: Optional[Dict] = None) -> str:
        """Gera chave única para cache baseada nos parâmetros"""
        key_data = {
            'site': site.lower(),
            'search_term': search_term.lower(),
            'params': additional_params or {}
        }
        key_string = json.dumps(key_data, sort_keys=True)
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def _get_cache_path(self, cache_key: str) -> str:
        """Retorna caminho do arquivo de cache"""
        return os.path.join(self.cache_dir, f"{cache_key}.cache")
    
    def _is_cache_valid(self, cache_path: str, ttl: int) -> bool:
        """Verifica se o cache ainda é válido"""
        if not os.path.exists(cache_path):
            return False
        
        cache_time = os.path.getmtime(cache_path)
        current_time = time.time()
        
        return (current_time - cache_time) < ttl
    
    async def get(self, site: str, search_term: str, ttl: Optional[int] = None) -> Optional[List[Dict[str, Any]]]:
        """Recupera dados do cache se válidos"""
        cache_key = self._generate_key(site, search_term)
        cache_ttl = ttl or self.default_ttl
        
        # Verifica cache em memória primeiro
        if cache_key in self.memory_cache:
            memory_entry = self.memory_cache[cache_key]
            if time.time() - memory_entry['timestamp'] < cache_ttl:
                self.cache_stats['hits'] += 1
                return memory_entry['data']
            else:
                # Remove cache expirado da memória
                del self.memory_cache[cache_key]
        
        # Verifica cache em disco
        cache_path = self._get_cache_path(cache_key)
        if self._is_cache_valid(cache_path, cache_ttl):
            try:
                with open(cache_path, 'rb') as f:
                    cached_data = pickle.load(f)
                
                # Adiciona ao cache em memória
                self.memory_cache[cache_key] = {
                    'data': cached_data,
                    'timestamp': time.time()
                }
                
                self.cache_stats['hits'] += 1
                return cached_data
                
            except Exception as e:
                print(f"Erro ao ler cache {cache_key}: {e}")
                # Remove arquivo corrompido
                try:
                    os.remove(cache_path)
                except:
                    pass
        
        self.cache_stats['misses'] += 1
        return None
    
    async def set(self, site: str, search_term: str, data: List[Dict[str, Any]]) -> None:
        """Salva dados no cache"""
        cache_key = self._generate_key(site, search_term)
        
        # Salva em memória
        self.memory_cache[cache_key] = {
            'data': data,
            'timestamp': time.time()
        }
        
        # Salva em disco de forma assíncrona
        cache_path = self._get_cache_path(cache_key)
        try:
            with open(cache_path, 'wb') as f:
                pickle.dump(data, f)
            self.cache_stats['saves'] += 1
        except Exception as e:
            print(f"Erro ao salvar cache {cache_key}: {e}")
    
    def clear_expired(self) -> int:
        """Remove caches expirados e retorna quantidade removida"""
        removed_count = 0
        
        # Limpa cache em memória
        current_time = time.time()
        expired_keys = []
        for key, entry in self.memory_cache.items():
            if current_time - entry['timestamp'] > self.default_ttl:
                expired_keys.append(key)
        
        for key in expired_keys:
            del self.memory_cache[key]
            removed_count += 1
        
        # Limpa cache em disco
        try:
            for filename in os.listdir(self.cache_dir):
                if filename.endswith('.cache'):
                    cache_path = os.path.join(self.cache_dir, filename)
                    if not self._is_cache_valid(cache_path, self.default_ttl):
                        os.remove(cache_path)
                        removed_count += 1
        except Exception as e:
            print(f"Erro ao limpar cache em disco: {e}")
        
        return removed_count
    
    def get_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do cache"""
        total_requests = self.cache_stats['hits'] + self.cache_stats['misses']
        hit_rate = (self.cache_stats['hits'] / max(1, total_requests)) * 100
        
        return {
            'hit_rate': round(hit_rate, 2),
            'total_hits': self.cache_stats['hits'],
            'total_misses': self.cache_stats['misses'],
            'total_saves': self.cache_stats['saves'],
            'memory_entries': len(self.memory_cache),
            'disk_entries': len([f for f in os.listdir(self.cache_dir) if f.endswith('.cache')])
        }
    
    def clear_all(self) -> None:
        """Limpa todo o cache"""
        # Limpa memória
        self.memory_cache.clear()
        
        # Limpa disco
        try:
            for filename in os.listdir(self.cache_dir):
                if filename.endswith('.cache'):
                    os.remove(os.path.join(self.cache_dir, filename))
        except Exception as e:
            print(f"Erro ao limpar cache: {e}")
        
        # Reset estatísticas
        self.cache_stats = {'hits': 0, 'misses': 0, 'saves': 0}

# Instância global do cache
scraping_cache = ScrapingCache()

class CachedBaseScraper:
    """Mixin para adicionar cache aos scrapers"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.cache = scraping_cache
        self.use_cache = True
        self.cache_ttl = 1800  # 30 minutos por padrão
    
    async def search_products_cached(self, search_term: str) -> List[Dict[str, Any]]:
        """Versão com cache do search_products"""
        if not self.use_cache:
            return await self.search_products(search_term)  # type: ignore
        
        # Tenta recuperar do cache
        site_name = getattr(self, 'name', self.__class__.__name__)
        cached_results = await self.cache.get(site_name, search_term, self.cache_ttl)
        if cached_results is not None:
            print(f"  Cache HIT para {site_name} - {search_term}")
            return cached_results
        
        # Cache miss - executa scraping
        print(f"  Cache MISS para {site_name} - {search_term}")
        results = await self.search_products(search_term)  # type: ignore
        
        # Salva no cache se houver resultados
        if results:
            await self.cache.set(site_name, search_term, results)
        
        return results