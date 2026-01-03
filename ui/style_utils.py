# style_utils.py

def get_full_interface():
    styles = """
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
        * { font-family: 'Inter', sans-serif !important; scroll-behavior: smooth; }
        html { scroll-behavior: smooth; }
        body { scroll-behavior: smooth; }
        .stApp { background-color: #0F172A; }
        #MainMenu, footer, header {visibility: hidden;}
        .block-container { padding-top: 0rem !important; max-width: 100% !important; }
        
        /* Garantir que os ícones FontAwesome sejam renderizados */
        .fas, .fa, i[class*="fa-"] {
            font-family: "Font Awesome 6 Free" !important;
            font-weight: 900 !important;
            display: inline-block !important;
            font-style: normal !important;
            font-variant: normal !important;
            text-rendering: auto !important;
            line-height: 1 !important;
        }
        
        /* Estilização Premium do Dropzone */
        [data-testid="stFileUploader"] { 
            background-color: #0F172A !important; 
            border: 2px dashed #64748B !important; 
            border-radius: 24px !important; 
            padding: 80px 40px !important; 
            min-height: 450px !important;
            position: relative !important;
        }
        
        [data-testid="stFileUploader"] > div {
            background-color: transparent !important;
        }
        
        [data-testid="stFileUploader"] > div > div {
            background-color: transparent !important;
            border: none !important;
        }
        
        [data-testid="stFileUploader"] > div > div > div {
            background-color: transparent !important;
        }
        
        [data-testid="stFileUploader"] button {
            background-color: white !important; 
            color: #0F172A !important; 
            border-radius: 12px !important; 
            font-weight: 700 !important; 
            padding: 0.75rem 2rem !important;
            border: none !important;
            transition: all 0.2s ease !important;
        }
        
        [data-testid="stFileUploader"] button:hover {
            background-color: #F1F5F9 !important;
            transform: scale(1.02) !important;
        }
        
        [data-testid="stBaseButton-secondary"] { 
            background-color: white !important; 
            color: #0F172A !important; 
            border-radius: 12px !important; 
            font-weight: 700 !important; 
            padding: 0.75rem 2rem !important; 
            border: none !important;
        }
        
        /* Personalizar textos do file uploader */
        [data-testid="stFileUploader"] p {
            display: none !important;
        }
        
        /* Esconder textos padrão e adicionar textos customizados via JavaScript */
        [data-testid="stFileUploader"] > div > div > div > p {
            display: none !important;
        }
    </style>
    <script>
        // Personalizar textos do file uploader após o carregamento
        function customizeFileUploader() {
            const uploader = document.querySelector('[data-testid="stFileUploader"]');
            if (uploader) {
                // Esconder textos padrão
                const defaultTexts = uploader.querySelectorAll('p');
                defaultTexts.forEach(p => {
                    if (p.textContent.includes('Nenhum arquivo') || 
                        p.textContent.includes('Drag and drop') || 
                        p.textContent.includes('Limit') ||
                        p.textContent.includes('No file')) {
                        p.style.display = 'none';
                    }
                });
                
                // Modificar botão "Browse files"
                const buttons = uploader.querySelectorAll('button');
                buttons.forEach(button => {
                    if (button.textContent.includes('Browse') || 
                        button.textContent.includes('Choose') ||
                        button.textContent.trim() === 'Browse files') {
                        button.textContent = 'Selecionar Arquivos';
                    }
                });
                
                // Modificar textos dentro do uploader
                const allText = uploader.innerText || uploader.textContent || '';
                if (allText.includes('Drag and drop')) {
                    const dragText = Array.from(uploader.querySelectorAll('*')).find(el => 
                        el.textContent && el.textContent.includes('Drag and drop')
                    );
                    if (dragText) {
                        dragText.textContent = dragText.textContent.replace('Drag and drop file here', 'Arraste e solte seu arquivo aqui');
                    }
                }
                
                // Modificar limite de arquivo
                const limitText = Array.from(uploader.querySelectorAll('*')).find(el => 
                    el.textContent && (el.textContent.includes('Limit') || el.textContent.includes('200MB'))
                );
                if (limitText) {
                    limitText.textContent = limitText.textContent.replace(/Limit \d+MB.*PDF/i, 'Limite 200MB por arquivo • PDF');
                }
            }
        }
        
        // Executar após o carregamento
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', customizeFileUploader);
        } else {
            customizeFileUploader();
        }
        
        // Tentar novamente após um delay para garantir
        setTimeout(customizeFileUploader, 500);
        setTimeout(customizeFileUploader, 1000);
        setTimeout(customizeFileUploader, 2000);
        
        // Observar mudanças no DOM
        const observer = new MutationObserver(customizeFileUploader);
        observer.observe(document.body, { childList: true, subtree: true });
    </script>
    """
    
    # Header com logo fa-box (ícone de caixa) e navegação com scroll suave
    header = """
    <nav class="flex justify-between items-center py-6 px-10 max-w-7xl mx-auto mb-10">
        <a href="javascript:window.location.reload()" class="flex items-center gap-2 cursor-pointer hover:opacity-80 transition-opacity">
            <div class="w-10 h-10 bg-red-600 rounded-lg flex items-center justify-center text-white">
                <i class="fas fa-box text-xl"></i>
            </div>
            <span class="text-2xl font-bold text-white tracking-tight">Otimiza<span class="text-red-500">Doc</span></span>
        </a>
        <div class="hidden md:flex items-center gap-8 text-slate-400 font-medium text-sm">
            <a href="javascript:window.location.reload()" class="hover:text-white transition-colors duration-200 cursor-pointer">Como funciona</a>
            <a href="javascript:window.location.reload()" class="hover:text-white transition-colors duration-200 cursor-pointer">Preços</a>
            <a href="javascript:window.location.reload()" class="hover:text-white transition-colors duration-200 cursor-pointer">API</a>
            <a href="javascript:window.location.reload()" class="bg-red-600 text-white px-6 py-2 rounded-full font-bold hover:bg-red-700 transition-colors duration-200 cursor-pointer">Login</a>
        </div>
    </nav>
    """
    
    # Hero com banner, título, descrição e cards de estatísticas
    # Ícones corretos: fa-file (folha), fa-clock (relógio), fa-seedling (plantinha/meio ambiente)
    hero = """
    <div class="text-center px-4 max-w-7xl mx-auto">
        <div class="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-red-900/20 text-red-500 text-xs font-bold mb-8 border border-red-900/30">
            <i class="fas fa-bolt"></i> ECONOMIZE ATÉ 75% EM IMPRESSÃO
        </div>
        <h1 class="text-5xl md:text-7xl font-extrabold text-white mb-6 leading-tight">
            Sua Logística <br>
            <span class="text-red-500">Muito Mais Otimizada.</span>
        </h1>
        <p class="text-slate-400 text-lg md:text-xl max-w-3xl mx-auto mb-16">
            Automatize a limpeza e agrupamento de etiquetas (4-em-1). Pare de perder tempo cortando papel e comece a escalar suas vendas.
        </p>
        
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-5xl mx-auto mb-24">
            <div class="bg-slate-800/40 border border-slate-700/50 p-8 rounded-3xl backdrop-blur-sm">
                <i class="fas fa-file text-red-500 text-3xl mb-4"></i>
                <div class="text-4xl font-black text-white mb-1">12.453</div>
                <div class="text-slate-500 text-xs font-bold uppercase tracking-widest">Folhas A4 economizadas</div>
            </div>
            <div class="bg-slate-800/40 border border-slate-700/50 p-8 rounded-3xl backdrop-blur-sm">
                <i class="fas fa-clock text-blue-500 text-3xl mb-4"></i>
                <div class="text-4xl font-black text-white mb-1">70h</div>
                <div class="text-slate-500 text-xs font-bold uppercase tracking-widest">Tempo de triagem poupado</div>
            </div>
            <div class="bg-slate-800/40 border border-slate-700/50 p-8 rounded-3xl backdrop-blur-sm">
                <i class="fas fa-seedling text-emerald-500 text-3xl mb-4"></i>
                <div class="text-4xl font-black text-white mb-1">84.5kg</div>
                <div class="text-slate-500 text-xs font-bold uppercase tracking-widest">Redução de CO2 (Papel)</div>
            </div>
        </div>
    </div>
    """
    return styles + header + hero

def get_dropzone_wrapper():
    """Retorna HTML para wrapper visual do dropzone com ícone e texto"""
    return """
    <div class="max-w-4xl mx-auto px-4 mb-8">
        <div class="bg-slate-900 border-2 border-dashed border-slate-600 rounded-3xl p-16 text-center min-h-[400px] flex flex-col items-center justify-center relative">
            <i class="fas fa-cloud-arrow-up text-red-500 text-7xl mb-6"></i>
            <h2 class="text-3xl font-bold text-white mb-4">Solte seus PDFs brutos aqui</h2>
            <p class="text-slate-400 text-lg mb-8 max-w-xl mx-auto">
                Arraste as etiquetas da Shopee ou Mercado Livre. Nós cuidamos da higienização e do layout 4-em-1 automaticamente.
            </p>
        </div>
    </div>
    """

def get_footer():
    return """
    <div class="flex justify-center gap-6 mt-10 mb-20 text-[10px] font-bold text-slate-500 uppercase tracking-widest">
        <span><i class="fas fa-shield-halved mr-1 text-red-500"></i> PRIVACIDADE GARANTIDA</span>
        <span class="text-slate-700">•</span>
        <span><i class="fas fa-file-pdf mr-1 text-red-500"></i> MAX 50MB</span>
    </div>
    """