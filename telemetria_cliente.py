
# ═══════════════════════════════════════════════════════════════════════════
# TELEMETRIA CLIENTE - INTEGRAÇÃO COM FASTAPI
# ═══════════════════════════════════════════════════════════════════════════

import asyncio
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional
import aiohttp
from config import TELEMETRY_CONFIG, get_config

logger = logging.getLogger(__name__)

class TelemetriaCliente:
    """
    Cliente de telemetria que envia eventos para o servidor FastAPI.
    Implementa batching, retry, e fila de eventos.
    """
    
    def __init__(self, server_url: str = "http://localhost:8000"):
        self.server_url = server_url
        self.endpoint = "/api/telemetry/track"
        self.batch_size = TELEMETRY_CONFIG["batch_size"]
        self.batch_timeout = TELEMETRY_CONFIG["batch_timeout"]
        self.queue: List[Dict] = []
        self.session: Optional[aiohttp.ClientSession] = None
        self.running = False
        
    async def init(self):
        """Inicializa a sessão HTTP e inicia o worker de batching"""
        self.session = aiohttp.ClientSession()
        self.running = True
        asyncio.create_task(self._batch_worker())
        logger.info("TelemetriaCliente inicializado")
    
    async def close(self):
        """Fecha a sessão e envia eventos pendentes"""
        self.running = False
        if self.queue:
            await self._flush()
        if self.session:
            await self.session.close()
        logger.info("TelemetriaCliente fechado")
    
    async def track(self, event_type: str, event_data: Dict = None, **kwargs):
        """Rastreia um evento"""
        event = {
            "type": event_type,
            "timestamp": datetime.now().isoformat(),
            "data": event_data or {},
            **kwargs
        }
        
        self.queue.append(event)
        logger.debug(f"Evento enfileirado: {event_type}")
        
        if len(self.queue) >= self.batch_size:
            await self._flush()
    
    async def _batch_worker(self):
        """Worker que envia eventos em batches periodicamente"""
        while self.running:
            try:
                await asyncio.sleep(self.batch_timeout)
                if self.queue:
                    await self._flush()
            except Exception as e:
                logger.error(f"Erro no batch worker: {e}")
    
    async def _flush(self):
        """Envia todos os eventos enfileirados"""
        if not self.queue:
            return
        
        events = self.queue.copy()
        self.queue.clear()
        
        try:
            async with self.session.post(
                f"{self.server_url}{self.endpoint}",
                json={"events": events},
                timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                if response.status == 200:
                    logger.info(f"✓ {len(events)} eventos enviados com sucesso")
                else:
                    logger.warning(f"✗ Erro ao enviar eventos: {response.status}")
                    self.queue.extend(events)
        except Exception as e:
            logger.error(f"Erro ao enviar telemetria: {e}")
            self.queue.extend(events)
    
    async def track_page_view(self, page: int, total_pages: int, session_id: str, user_id: str):
        """Rastreia visualização de página"""
        await self.track(
            "page_view",
            {
                "page": page,
                "total_pages": total_pages,
                "progress": (page / total_pages) * 100
            },
            session_id=session_id,
            user_id=user_id
        )
    
    async def track_ia_question(self, question: str, page: int, session_id: str, user_id: str):
        """Rastreia pergunta para a IA Will"""
        await self.track(
            "ia_question",
            {
                "question": question,
                "page": page,
                "question_length": len(question),
                "question_words": len(question.split())
            },
            session_id=session_id,
            user_id=user_id
        )
    
    async def track_ia_answer(self, answer: str, question: str, session_id: str, user_id: str):
        """Rastreia resposta da IA Will"""
        await self.track(
            "ia_answer",
            {
                "answer": answer,
                "question": question,
                "answer_length": len(answer),
                "answer_words": len(answer.split())
            },
            session_id=session_id,
            user_id=user_id
        )
    
    async def track_device_info(self, device_type: str, browser: str, os: str, 
                               language: str, session_id: str, user_id: str):
        """Rastreia informações do dispositivo"""
        await self.track(
            "device_info",
            {
                "device_type": device_type,
                "browser": browser,
                "os": os,
                "language": language
            },
            session_id=session_id,
            user_id=user_id
        )
    
    async def track_performance(self, fcp: float, lcp: float, cls: float, 
                               session_id: str, user_id: str):
        """Rastreia métricas de performance (Core Web Vitals)"""
        await self.track(
            "performance",
            {
                "fcp": fcp,  # First Contentful Paint
                "lcp": lcp,  # Largest Contentful Paint
                "cls": cls   # Cumulative Layout Shift
            },
            session_id=session_id,
            user_id=user_id
        )
    
    async def track_engagement(self, time_on_page: float, scroll_depth: float, 
                              clicks: int, session_id: str, user_id: str):
        """Rastreia engajamento do usuário"""
        await self.track(
            "engagement",
            {
                "time_on_page": time_on_page,
                "scroll_depth": scroll_depth,
                "clicks": clicks
            },
            session_id=session_id,
            user_id=user_id
        )
    
    async def track_error(self, error_type: str, error_message: str, 
                         stack_trace: str, session_id: str, user_id: str):
        """Rastreia erros"""
        await self.track(
            "error",
            {
                "error_type": error_type,
                "error_message": error_message,
                "stack_trace": stack_trace
            },
            session_id=session_id,
            user_id=user_id
        )

# Instância global
telemetria_cliente = None

async def init_telemetria():
    """Inicializa o cliente de telemetria"""
    global telemetria_cliente
    telemetria_cliente = TelemetriaCliente()
    await telemetria_cliente.init()

async def close_telemetria():
    """Fecha o cliente de telemetria"""
    global telemetria_cliente
    if telemetria_cliente:
        await telemetria_cliente.close()

def get_telemetria():
    """Obtém a instância global de telemetria"""
    return telemetria_cliente

