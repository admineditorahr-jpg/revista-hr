import { NextResponse } from 'next/server';

export async function POST(req) {
  try {
    const { messages } = await req.json();

    // Contexto editorial da "IA do Bem" para os 6 milhões de leitores da Revista HR
    const ultimaMensagem = messages[messages.length - 1]?.content || "";

    const respostaIA = `Olá! Que alegria conversar com você. Na Revista HR, nossa missão é cuidar de cada ser humano com informação útil sobre saneamento, medicina popular, vacinas, público 60+ e cozinha solidária. Sobre "${ultimaMensagem}", como posso te ajudar hoje?`;

    return NextResponse.json({ role: 'assistant', content: respostaIA });
  } catch (error) {
    return NextResponse.json({ error: 'Erro ao processar a IA do Bem' }, { status: 500 });
  }
}