import { NextResponse } from 'next/server';

export async function POST(req) {
  try {
    const dados = await req.json();
    // Registra os dados de navegação e uso para melhorias contínuas da edição
    console.log('[TELEMETRIA HR]', JSON.stringify(dados));
    return NextResponse.json({ status: 'sucesso', registrado: true });
  } catch (error) {
    return NextResponse.json({ error: 'Erro na telemetria' }, { status: 500 });
  }
}
