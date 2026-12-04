import { Injectable } from '@angular/core';

import { AboutRow, AboutStep } from '../models/about.model';

@Injectable({ providedIn: 'root' })
export class AboutContentService {
  readonly authors: string[] = [
    'Cristina Siewert Jansen',
    'Marlon Sbardelatti',
    'Sofia Sousa Lindner',
  ];

  readonly steps: AboutStep[] = [
    {
      title: 'Entende o pedido',
      text: 'Junta o que você digitou, suas preferências e seu perfil em um único texto. Esse texto vira um vetor (BERT) e uma lista de termos lematizados (TF-IDF).',
    },
    {
      title: 'Busca em descrições e avaliações',
      text: 'Compara o pedido com a descrição de cada lugar e com as avaliações, usando BERT e TF-IDF com o mesmo peso.',
    },
    {
      title: 'Junta as duas listas',
      text: 'Reciprocal Rank Fusion combina o ranking das descrições com o das avaliações em um ranking único de lugares.',
    },
    {
      title: 'Confere o seu perfil',
      text: 'Procura nos textos de cada lugar os termos ligados às condições que você marcou, como “sem glúten” ou “sem lactose”.',
    },
    {
      title: 'Aplica horário e prioridades',
      text: 'Descarta lugares comprovadamente fechados e combina a relevância com distância, nota e tipo de refeição.',
    },
  ];

  readonly techniques: AboutRow[] = [
    {
      name: 'BERTimbau',
      text: 'Modelo BERT em português (neuralmind/bert-base-portuguese-cased). Gera os vetores de avaliações, descrições e consultas. Roda localmente, sem API externa.',
    },
    {
      name: 'TF-IDF e lematização',
      text: 'Acha termos específicos, como “lactose”. A lematização usa spaCy (pt_core_news_sm).',
    },
    {
      name: 'Similaridade de cosseno',
      text: 'Mede a proximidade entre o pedido e cada texto.',
    },
    {
      name: 'Reciprocal Rank Fusion',
      text: 'Une rankings de fontes diferentes sem depender da escala dos scores.',
    },
    {
      name: 'Regras sobre o texto',
      text: 'A adequação alimentar procura termos relacionados a cada condição. Não há modelo generativo (LLM) na aplicação.',
    },
  ];

  readonly dataFacts: string[] = [
    'Avaliações públicas do Google Reviews de restaurantes de Blumenau (SC).',
    '50 restaurantes, 34.808 avaliações, das quais 20.108 têm texto e formam a base de busca.',
    'Descrições vindas do Google Maps e do TripAdvisor, quando existem.',
    'Coleta feita com o Google Reviews Scraper Pro. Os dados ficam em um banco MongoDB.',
  ];

  readonly examples: AboutRow[] = [
    {
      name: '“comida vegana”',
      text: 'Vegecetera, Bodhilyn, Âme Gastronomia Funcional',
    },
    {
      name: '“opções sem glúten”',
      text: 'E pronto!, Leves Protein Coffee, Âme Gastronomia Funcional',
    },
    {
      name: '“pescados e frutos do mar”',
      text: 'Sabor Imperial, Saint Peter Restaurante',
    },
  ];

  readonly notebookResults: AboutRow[] = [
    {
      name: 'Classificação positivo/negativo',
      text: 'BERTimbau com regressão logística balanceada: F1 macro 0,879. BoW, TF-IDF e Word2Vec: entre 0,788 e 0,795.',
    },
    {
      name: 'Clusterização',
      text: 'Não separou temas como esperado, então ficou de fora. Com BERT e 3 grupos, separou textos curtos e em outros idiomas das avaliações com conteúdo.',
    },
    {
      name: 'Sentimento por aspecto, NER e relações',
      text: 'A análise por aspecto mostra o que é elogiado ou criticado. NER e relações têm pouca cobertura em avaliações curtas.',
    },
  ];

  readonly limitations: string[] = [
    'A adequação alimentar depende de termos nos textos e pode errar com negações, como “não tem opção sem glúten”. O AdapTaste não é orientação médica: confirme com o restaurante.',
    'A base é pequena e desigual: alguns lugares têm muito mais avaliações que outros.',
    'Cerca de 95,7% das avaliações com nota são positivas, então há pouca informação sobre o que desagrada.',
    'Horários e descrições vêm de fontes externas e podem estar desatualizados.',
    'Ainda não existem o grafo de conhecimento sobre alimentos, o agrupamento de lugares nem o chatbot previstos no projeto inicial.',
  ];

  readonly usage: AboutStep[] = [
    {
      title: 'Monte seu perfil',
      text: 'Em Perfil, escreva suas restrições e marque as condições alimentares. Tudo fica salvo só neste navegador.',
    },
    {
      title: 'Busque',
      text: 'Em Recomendações, digite um prato, uma cozinha ou uma necessidade, como “sem lactose”. Com a busca vazia, aparecem os lugares mais bem avaliados.',
    },
    {
      title: 'Ajuste os filtros',
      text: 'Em Filtros, defina o que pesa mais (de 1 a 5), o tipo de refeição e se o lugar precisa estar aberto. Permita a localização para ordenar por distância.',
    },
  ];
}
