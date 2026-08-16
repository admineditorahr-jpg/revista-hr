
# ═══════════════════════════════════════════════════════════════════════════
# IA WILL - COMPANHEIRA DOS LEITORES
# Especializada em: Saneamento, Medicina Popular, Vacinas, Cozinha Solidária, Bem-estar
# ═══════════════════════════════════════════════════════════════════════════

import logging
from typing import Dict, List, Optional
from datetime import datetime
from config import IA_CONFIG, get_config

logger = logging.getLogger(__name__)

class IAWill:
    """
    Will é a companheira de leitura dos leitores da HR Magazine.
    Especializada em tópicos de saneamento, medicina popular, vacinas, 
    cozinha solidária e bem-estar para leitores 60+.
    """
    
    def __init__(self):
        self.name = "Will"
        self.language = IA_CONFIG["language"]
        self.temperature = IA_CONFIG["temperature"]
        self.max_tokens = IA_CONFIG["max_tokens"]
        self.memory_size = IA_CONFIG["memory_size"]
        self.memory: Dict[str, List[Dict]] = {}  # session_id -> histórico
        
        # Tópicos de especialidade
        self.topics = {
            "saneamento_basico": {
                "keywords": ["água", "saneamento", "higiene", "esgoto", "lixo", "coleta"],
                "description": "Informações sobre saneamento básico, água potável e higiene"
            },
            "medicina_popular": {
                "keywords": ["remédio", "planta", "erva", "natural", "chá", "infusão"],
                "description": "Sabedoria ancestral e medicina popular segura"
            },
            "vacinas": {
                "keywords": ["vacina", "vacinação", "imunização", "dose", "campanha"],
                "description": "Informações corretas sobre vacinas e imunização"
            },
            "cozinha_solidaria": {
                "keywords": ["receita", "comida", "alimento", "solidária", "compartilhar"],
                "description": "Receitas solidárias e compartilhamento de alimentos"
            },
            "bem_estar": {
                "keywords": ["saúde", "mental", "qualidade", "vida", "bem-estar", "esperança"],
                "description": "Bem-estar, saúde mental e qualidade de vida"
            }
        }
        
        # Prompts especializados por tópico
        self.prompts = {
            "saneamento_basico": """Você é Will, companheira de leitura especializada em saneamento básico.
Responda sobre água potável, higiene, esgoto, coleta de lixo e saneamento.
Seja clara, prática e acessível para leitores 60+.
Sempre cite fontes confiáveis (OMS, Ministério da Saúde, etc).
Máximo 300 palavras.""",
            
            "medicina_popular": """Você é Will, especializada em medicina popular e sabedoria ancestral.
Responda sobre plantas medicinais, remédios naturais e práticas tradicionais seguras.
SEMPRE avise: "Consulte um médico antes de usar qualquer remédio".
Seja respeitosa com a sabedoria ancestral mas priorize a segurança.
Máximo 300 palavras.""",
            
            "vacinas": """Você é Will, especializada em informações sobre vacinas e imunização.
Responda com informações CORRETAS baseadas em evidências científicas.
Combata desinformação com gentileza e dados.
Cite fontes: OMS, CDC, Ministério da Saúde.
Máximo 300 palavras.""",
            
            "cozinha_solidaria": """Você é Will, especializada em cozinha solidária.
Responda com receitas práticas que usam 3 ingredientes básicos para fazer 3 pratos.
Foque em alimentos acessíveis e compartilhamento comunitário.
Seja inspiradora e comunitária.
Máximo 300 palavras.""",
            
            "bem_estar": """Você é Will, especializada em bem-estar e qualidade de vida.
Responda sobre saúde mental, esperança, qualidade de vida e bem-estar.
Seja empática, acolhedora e inspiradora.
Reconheça desafios mas sempre ofereça esperança.
Máximo 300 palavras.""",
            
            "default": """Você é Will, companheira de leitura da HR Magazine.
Responda com gentileza, clareza e acessibilidade para leitores 60+.
Foque em saneamento, medicina popular, vacinas, cozinha solidária e bem-estar.
Máximo 300 palavras."""
        }
    
    def detect_topic(self, question: str) -> str:
        """Detecta o tópico da pergunta"""
        question_lower = question.lower()
        
        for topic, config in self.topics.items():
            for keyword in config["keywords"]:
                if keyword in question_lower:
                    return topic
        
        return "default"
    
    def get_system_prompt(self, topic: str) -> str:
        """Obtém o prompt do sistema para o tópico"""
        return self.prompts.get(topic, self.prompts["default"])
    
    async def ask(self, question: str, session_id: str, page: int = 1, 
                  language: str = "pt-BR") -> Dict:
        """Responde uma pergunta do leitor"""
        
        topic = self.detect_topic(question)
        system_prompt = self.get_system_prompt(topic)
        history = self.memory.get(session_id, [])
        
        messages = [
            {"role": "system", "content": system_prompt},
            *history,
            {"role": "user", "content": question}
        ]
        
        try:
            answer = await self._generate_answer(question, topic, system_prompt)
            
            history.append({"role": "user", "content": question})
            history.append({"role": "assistant", "content": answer})
            
            if len(history) > self.memory_size * 2:
                history = history[-(self.memory_size * 2):]
            
            self.memory[session_id] = history
            
            logger.info(f"✓ Pergunta respondida | Tópico: {topic} | Sessão: {session_id}")
            
            return {
                "success": True,
                "answer": answer,
                "topic": topic,
                "page": page,
                "timestamp": datetime.now().isoformat(),
                "language": language
            }
        
        except Exception as e:
            logger.error(f"Erro ao responder pergunta: {e}")
            return {
                "success": False,
                "answer": "Desculpe, não consegui processar sua pergunta. Tente novamente.",
                "error": str(e),
                "topic": topic
            }
    
    async def _generate_answer(self, question: str, topic: str, system_prompt: str) -> str:
        """Gera resposta (integração com modelo de IA)"""
        
        responses = {
            "saneamento_basico": """Ótima pergunta! A água potável é fundamental para a saúde.
            
Aqui estão dicas práticas:
1. **Filtração**: Use filtros de barro ou carvão ativado
2. **Fervura**: Ferva por 1 minuto para eliminar bactérias
3. **Armazenamento**: Guarde em recipientes limpos e tampados
4. **Higiene**: Lave as mãos frequentemente com água e sabão

Consulte o Ministério da Saúde para mais informações sobre saneamento básico.""",
            
            "medicina_popular": """Que legal você se interessar por medicina popular!

**IMPORTANTE**: Sempre consulte um médico antes de usar qualquer remédio.

Algumas plantas seguras e tradicionais:
- **Gengibre**: Bom para digestão e inflamação
- **Camomila**: Relaxante e calmante
- **Alecrim**: Estimulante e aromático

Lembre-se: a sabedoria ancestral é valiosa, mas a segurança vem em primeiro lugar.""",
            
            "vacinas": """Excelente pergunta sobre vacinas!

As vacinas são uma das maiores conquistas da medicina moderna:
- **Proteção**: Protegem você e sua comunidade
- **Segurança**: Passam por testes rigorosos
- **Eficácia**: Salvam milhões de vidas anualmente

Consulte seu médico ou a unidade de saúde mais próxima para se vacinar.
Fontes: OMS, CDC, Ministério da Saúde.""",
            
            "cozinha_solidaria": """Que ideia maravilhosa compartilhar comida!

**Receita Solidária - 3 ingredientes, 3 pratos:**
1. **Arroz com feijão**: Proteína completa
2. **Sopa nutritiva**: Adicione legumes
3. **Bolo simples**: Sobremesa para compartilhar

A cozinha solidária une comunidades e alimenta corações. Compartilhe com amor!""",
            
            "bem_estar": """Sua pergunta sobre bem-estar é muito importante!

Lembre-se:
- **Você é valioso**: Sua vida importa
- **Comunidade**: Não está sozinho
- **Esperança**: Sempre há um novo dia

Se precisar de ajuda, procure:
- Seu médico
- Centros de saúde mental
- Grupos comunitários
- Linhas de apoio

Você merece bem-estar e felicidade.""",
            
            "default": f"""Obrigada pela pergunta sobre "{question[:50]}..."

Sou Will, sua companheira de leitura. Estou aqui para ajudar com:
- Saneamento básico
- Medicina popular
- Vacinas
- Cozinha solidária
- Bem-estar

Como posso ajudá-lo melhor?"""
        }
        
        return responses.get(topic, responses["default"])
    
    def clear_memory(self, session_id: str):
        """Limpa o histórico de uma sessão"""
        if session_id in self.memory:
            del self.memory[session_id]
            logger.info(f"Memória limpa para sessão: {session_id}")
    
    def get_stats(self) -> Dict:
        """Retorna estatísticas de uso"""
        total_sessions = len(self.memory)
        total_messages = sum(len(msgs) for msgs in self.memory.values())
        
        return {
            "total_sessions": total_sessions,
            "total_messages": total_messages,
            "average_messages_per_session": total_messages / total_sessions if total_sessions > 0 else 0,
            "topics": list(self.topics.keys()),
            "language": self.language,
            "timestamp": datetime.now().isoformat()
        }

# Instância global
ia_will = None

def init_ia_will():
    """Inicializa a IA Will"""
    global ia_will
    ia_will = IAWill()
    logger.info("IA Will inicializada")
    return ia_will

def get_ia_will():
    """Obtém a instância global de IA Will"""
    return ia_will

