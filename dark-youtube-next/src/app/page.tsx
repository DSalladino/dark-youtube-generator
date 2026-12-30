'use client';

import { useState, useCallback } from 'react';

interface Roteiro {
  titulo: string;
  intro: string;
  outro: string;
  blocos: { titulo: string; inicio: number; fim: number; conteudo?: string }[];
  narracao_estimada: string;
}

interface Mockup {
  url: string;
  titulo: string;
  resolucao: string;
}

interface VideoResult {
  video_id: string;
  arquivo: string;
  download_url: string;
  qualidade: string;
  formato: string;
}

const NICHES = [
  { value: 'true_crime', label: 'True Crime' },
  { value: 'horror', label: 'Horror' },
  { value: 'mystery', label: 'Mystery' },
  { value: 'conspiracy', label: 'Conspiracy' },
  { value: 'paranormal', label: 'Paranormal' },
  { value: 'history', label: 'Historia Sombria' },
  { value: 'science', label: 'Ciencia Sombria' },
  { value: 'geopolitics', label: 'Geopolitica' },
  { value: 'psychology', label: 'Psicologia Sombria' },
  { value: 'technology', label: 'Tecnologia Dark' },
];

const VOICES = [
  { id: 'Antonio', label: 'Antonio (M)' },
  { id: 'Francisca', label: 'Francisca (F)' },
  { id: 'Thalita', label: 'Thalita (F)' },
  { id: 'Duarte', label: 'Duarte (M)' },
  { id: 'Raquel', label: 'Raquel (F)' },
];

const TOMS = [
  { value: 'dramatico', label: 'Dramatico e Intenso' },
  { value: 'suspense', label: 'Suspense e Misterioso' },
  { value: 'calmo', label: 'Calmo e Reflexivo' },
  { value: 'energetico', label: 'Energetico e Dinamico' },
  { value: 'sombrio', label: 'Sombrio e Tenebroso' },
];

const FORMATOS = [
  { value: 'shorts', label: 'Shorts (9:16)' },
  { value: 'reels', label: 'Reels (9:16)' },
  { value: 'tiktok', label: 'TikTok (9:16)' },
  { value: 'youtube-horizontal', label: 'YouTube (16:9)' },
  { value: 'square', label: 'Quadrado (1:1)' },
];

const QUALIDADES = [
  { value: '480p', label: '480p' },
  { value: '720p', label: '720p' },
  { value: '1080p', label: '1080p' },
  { value: '4k', label: '4K' },
];

export default function Home() {
  const [tema, setTema] = useState('');
  const [niche, setNiche] = useState('history');
  const [estilo, setEstilo] = useState('cinematic');
  const [duracao, setDuracao] = useState(8);
  const [idioma, setIdioma] = useState('pt-BR');
  const [formato, setFormato] = useState('shorts');
  const [qualidade, setQualidade] = useState('1080p');
  const [fps, setFps] = useState(30);
  const [voz, setVoz] = useState('Antonio');
  const [tom, setTom] = useState('dramatico');

  const [gerando, setGerando] = useState(false);
  const [progresso, setProgresso] = useState(0);
  const [statusMsg, setStatusMsg] = useState('');
  const [eta, setEta] = useState('');

  const [roteiro, setRoteiro] = useState<Roteiro | null>(null);
  const [mockup, setMockup] = useState<Mockup | null>(null);
  const [videoResult, setVideoResult] = useState<VideoResult | null>(null);

  const updateProgress = useCallback((pct: number, msg: string, etaSec: number | null) => {
    setProgresso(pct);
    setStatusMsg(msg);
    if (etaSec !== null && etaSec > 0) {
      setEta(`Tempo restante: ~${etaSec}s`);
    } else if (pct >= 100) {
      setEta('Concluido!');
    } else {
      setEta('Tempo restante: calculando...');
    }
  }, []);

  const gerarVideoCompleto = useCallback(async () => {
    if (!tema.trim()) {
      alert('Digite um topico para o video');
      return;
    }

    setGerando(true);
    setProgresso(0);
    setStatusMsg('Iniciando...');
    setEta('');
    setRoteiro(null);
    setMockup(null);
    setVideoResult(null);

    try {
      // Etapa 1: Roteiro
      updateProgress(5, 'Gerando roteiro...', 120);
      const rotRes = await fetch('http://localhost:5000/api/gerar-routing', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ tema, niche, estilo, duracao, idioma }),
      });
      const rotData = await rotRes.json();
      if (!rotData.sucesso) throw new Error(rotData.erro);

      const jobId = rotData.job_id;
      setRoteiro(rotData.roteiro);
      updateProgress(15, 'Roteiro gerado!', 90);

      // Etapa 2: Mockup
      updateProgress(20, 'Gerando mockups de arte grafica...', 75);
      const mockupRes = await fetch('http://localhost:5000/api/gerar-mockup', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          tipo: 'thumbnail',
          titulo: rotData.roteiro.titulo,
          subtitulo: rotData.metadados.titulo,
          cor_primaria: '#dc2626',
          cor_fundo: '#0a0a12',
        }),
      });
      const mockupData = await mockupRes.json();
      if (mockupData.sucesso) setMockup(mockupData.mockup);

      // Etapa 3: Audio
      updateProgress(30, `Gerando narracao (${tom})...`, 60);
      const audioRes = await fetch('http://localhost:5000/api/gerar-audio', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          texto: rotData.roteiro.intro + ' ' + rotData.roteiro.narracao_estimada,
          voz,
          idioma,
          job_id: jobId,
          tom,
        }),
      });
      const audioData = await audioRes.json();

      updateProgress(50, 'Narracao gerada!', 45);

      // Etapa 4: Imagens
      updateProgress(55, 'Gerando imagens...', 40);
      const imgRes = await fetch('http://localhost:5000/api/gerar-imagens', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt: tema, estilo, cenas: 3, job_id: jobId }),
      });
      await imgRes.json();

      updateProgress(70, 'Imagens geradas!', 30);

      // Etapa 5: Video
      updateProgress(75, 'Montando video (pode demorar)...', 25);
      const vidRes = await fetch('http://localhost:5000/api/gerar-video', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          titulo: rotData.roteiro.titulo,
          qualidade,
          formato,
          cenas: rotData.roteiro.blocos,
          duracao: duracao * 60,
          job_id: jobId,
          fps: fps,
        }),
      });
      const vidData = await vidRes.json();
      if (!vidData.sucesso) throw new Error(vidData.erro);

      updateProgress(100, 'Video gerado com sucesso!', 0);
      setVideoResult(vidData);
    } catch (err: any) {
      alert('Erro: ' + (err.message || 'Erro desconhecido'));
      updateProgress(0, 'Erro na geracao', null);
    } finally {
      setGerando(false);
    }
  }, [tema, niche, estilo, duracao, idioma, formato, qualidade, fps, voz, tom, updateProgress]);

  return (
    <main className="min-h-screen bg-gradient-to-br from-gray-950 via-gray-900 to-red-950/20 text-white">
      <div className="container mx-auto px-4 py-8 max-w-7xl">
        {/* Header */}
        <header className="mb-8">
          <h1 className="text-4xl font-bold bg-gradient-to-r from-red-500 to-amber-500 bg-clip-text text-transparent">
            DarkTube Pro
          </h1>
          <p className="text-gray-400 mt-2">Maquina Profissional de Geracao de Videos para Redes Sociais</p>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Coluna de Configuracao */}
          <div className="lg:col-span-1 space-y-6">
            <div className="bg-gray-900/80 backdrop-blur rounded-2xl p-6 border border-gray-800">
              <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
                <i className="fas fa-sliders-h text-red-500"></i> Configuracao do Video
              </h2>

              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-1">Topico do Video</label>
                  <input
                    type="text"
                    value={tema}
                    onChange={(e) => setTema(e.target.value)}
                    placeholder="Ex: misterio do triangulo das bermudas"
                    className="w-full px-4 py-2 bg-gray-800 border border-gray-700 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent"
                  />
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-sm font-medium text-gray-300 mb-1">Nicho</label>
                    <select value={niche} onChange={(e) => setNiche(e.target.value)} className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg">
                      {NICHES.map((n) => <option key={n.value} value={n.value}>{n.label}</option>)}
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-300 mb-1">Estilo Visual</label>
                    <select value={estilo} onChange={(e) => setEstilo(e.target.value)} className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg">
                      <option value="cinematic">Cinematico</option>
                      <option value="dark">Sombrio</option>
                      <option value="documentary">Documentario</option>
                      <option value="horror">Horror</option>
                    </select>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-sm font-medium text-gray-300 mb-1">Duracao (min)</label>
                    <input type="number" value={duracao} onChange={(e) => setDuracao(parseInt(e.target.value))} min={1} max={30} className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-300 mb-1">Idioma</label>
                    <select value={idioma} onChange={(e) => setIdioma(e.target.value)} className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg">
                      <option value="pt-BR">Portugues (BR)</option>
                      <option value="pt-PT">Portugues (PT)</option>
                      <option value="en-US">Ingles (US)</option>
                      <option value="es-ES">Espanhol (ES)</option>
                    </select>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-sm font-medium text-gray-300 mb-1">Formato</label>
                    <select value={formato} onChange={(e) => setFormato(e.target.value)} className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg">
                      {FORMATOS.map((f) => <option key={f.value} value={f.value}>{f.label}</option>)}
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-300 mb-1">Qualidade</label>
                    <select value={qualidade} onChange={(e) => setQualidade(e.target.value)} className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg">
                      {QUALIDADES.map((q) => <option key={q.value} value={q.value}>{q.label}</option>)}
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-300 mb-1">FPS</label>
                    <select value={fps} onChange={(e) => setFps(parseInt(e.target.value))} className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg">
                      <option value={30}>30 FPS</option>
                      <option value={60}>60 FPS</option>
                    </select>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-sm font-medium text-gray-300 mb-1">Voz da Narracao</label>
                    <select value={voz} onChange={(e) => setVoz(e.target.value)} className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg">
                      {VOICES.map((v) => <option key={v.id} value={v.id}>{v.label}</option>)}
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-300 mb-1">Tom da Narracao</label>
                    <select value={tom} onChange={(e) => setTom(e.target.value)} className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg">
                      {TOMS.map((t) => <option key={t.value} value={t.value}>{t.label}</option>)}
                    </select>
                  </div>
                </div>

                <button
                  onClick={gerarVideoCompleto}
                  disabled={gerando}
                  className="w-full py-3 bg-gradient-to-r from-red-600 to-red-700 hover:from-red-700 hover:to-red-800 disabled:opacity-50 disabled:cursor-not-allowed rounded-lg font-semibold transition-all flex items-center justify-center gap-2"
                >
                  {gerando ? (
                    <><i className="fas fa-spinner fa-spin"></i> Gerando...</>
                  ) : (
                    <><i className="fas fa-play"></i> Gerar Video Completo</>
                  )}
                </button>
              </div>
            </div>

            {gerando && (
              <div className="bg-gray-900/80 backdrop-blur rounded-2xl p-6 border border-gray-800">
                <div className="flex justify-between items-center mb-2">
                  <span className="font-semibold">{statusMsg}</span>
                  <span className="text-sm text-gray-400">{eta}</span>
                </div>
                <div className="w-full h-3 bg-gray-800 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-gradient-to-r from-red-500 to-amber-500 rounded-full transition-all duration-500"
                    style={{ width: progresso + '%' }}
                  ></div>
                </div>
                <div className="text-right text-sm text-gray-400 mt-1">{progresso}%</div>
              </div>
            )}
          </div>

          <div className="lg:col-span-2 space-y-6">
            {roteiro && (
              <div className="bg-gray-900/80 backdrop-blur rounded-2xl p-6 border border-gray-800">
                <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
                  <i className="fas fa-file-alt text-amber-500"></i> Roteiro Gerado
                </h2>
                <h3 className="text-lg font-bold text-red-400 mb-2">{roteiro.titulo}</h3>
                {roteiro.intro && (
                  <p className="text-gray-300 text-sm mb-3"><strong className="text-amber-400">Intro:</strong> {roteiro.intro}</p>
                )}
                <div className="space-y-2 max-h-64 overflow-y-auto">
                  {roteiro.blocos?.map((bloco, idx) => (
                    <div key={idx} className="bg-gray-800/50 rounded-lg p-3">
                      <div className="flex justify-between items-center">
                        <strong className="text-amber-400">{bloco.titulo}</strong>
                        <span className="text-xs text-gray-500">{bloco.inicio}s - {bloco.fim}s</span>
                      </div>
                      {bloco.conteudo && <p className="text-gray-400 text-sm mt-1">{bloco.conteudo}</p>}
                    </div>
                  ))}
                </div>
                {roteiro.outro && (
                  <p className="text-gray-300 text-sm mt-3"><strong className="text-amber-400">Outro:</strong> {roteiro.outro}</p>
                )}
              </div>
            )}

            {mockup && (
              <div className="bg-gray-900/80 backdrop-blur rounded-2xl p-6 border border-gray-800">
                <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
                  <i className="fas fa-palette text-purple-500"></i> Mockup de Arte Grafica
                </h2>
                <img src={mockup.url} alt="Mockup" className="w-full rounded-lg border border-gray-700" />
                <div className="mt-2 text-sm text-gray-400">
                  <strong>{mockup.titulo}</strong> - {mockup.resolucao}
                </div>
              </div>
            )}

            {videoResult && (
              <div className="bg-gray-900/80 backdrop-blur rounded-2xl p-6 border border-gray-800">
                <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
                  <i className="fas fa-check-circle text-green-500"></i> Video Gerado
                </h2>
                <div className="flex gap-3">
                  <a
                    href={'http://localhost:5000' + videoResult.download_url}
                    download
                    className="flex-1 py-3 bg-gradient-to-r from-green-600 to-green-700 hover:from-green-700 hover:to-green-800 rounded-lg font-semibold text-center transition-all"
                  >
                    <i className="fas fa-download mr-2"></i> Download MP4
                  </a>
                </div>
                <div className="mt-3 text-sm text-gray-400">
                  <strong>ID:</strong> {videoResult.video_id} | <strong>Qualidade:</strong> {videoResult.qualidade} | <strong>Formato:</strong> {videoResult.formato}
                </div>
              </div>
            )}

            {!roteiro && !mockup && !videoResult && !gerando && (
              <div className="bg-gray-900/80 backdrop-blur rounded-2xl p-12 border border-gray-800 text-center">
                <i className="fas fa-film text-6xl text-gray-700 mb-4"></i>
                <p className="text-gray-500">Configure os parametros e clique em Gerar Video Completo</p>
                <p className="text-gray-600 text-sm mt-2">O roteiro, mockups e video serao exibidos aqui</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </main>
  );
}
