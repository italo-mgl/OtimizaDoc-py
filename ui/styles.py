# styles.py

def get_css():
    return """
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap" rel="stylesheet">
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        body, .stApp { background-color: #0F172A; color: white; font-family: 'Inter', sans-serif; }
        [data-testid="stHeader"] { background: rgba(0,0,0,0); }
        .stMarkdown div { line-height: 1.6; }
        
        /* Ajuste do botão nativo para parecer com o seu design */
        div.stButton > button {
            background-color: #DC2626 !important;
            color: white !important;
            border-radius: 12px !important;
            border: none !important;
            padding: 1rem !important;
            font-weight: bold !important;
            transition: all 0.3s ease;
        }
        div.stButton > button:hover {
            transform: scale(1.02);
            box-shadow: 0 10px 15px -3px rgba(220, 38, 38, 0.3);
        }
        
        /* Esconder lixo do Streamlit */
        #MainMenu, footer, header {visibility: hidden;}
    </style>
    """

def header_html():
    return """
    <nav class="fixed top-0 left-0 right-0 z-50 backdrop-blur-md bg-slate-900/80 border-b border-slate-800 p-4">
        <div class="max-w-7xl mx-auto flex justify-between items-center">
            <div class="flex items-center gap-2">
                <div class="w-10 h-10 bg-red-600 rounded-lg flex items-center justify-center text-white">
                    <i class="fas fa-boxes-packing text-xl"></i>
                </div>
                <span class="text-xl font-bold text-white">Otimiza<span class="text-red-600">Doc</span></span>
            </div>
            <div class="flex gap-4">
                <span class="text-slate-400 text-sm hidden md:block">MADE FOR SELLERS 🚀</span>
            </div>
        </div>
    </nav>
    <div style="margin-top: 80px;"></div>
    """

def hero_html():
    return """
    <div class="max-w-5xl mx-auto text-center py-16 px-4">
        <div class="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-red-900/30 text-red-400 text-xs font-bold mb-6">
            <i class="fas fa-bolt"></i> ECONOMIZE 75% EM PAPEL
        </div>
        <h1 class="text-5xl md:text-6xl font-extrabold text-white mb-6">
            Sua Logística <span class="text-red-600">Otimizada.</span>
        </h1>
        <p class="text-slate-400 text-lg max-w-2xl mx-auto">
            Arraste suas etiquetas Shopee. Nós limpamos, atualizamos a data e organizamos 4 pedidos por folha A4.
        </p>
    </div>
    """

def footer_html():
    return """
    <div class="py-10 text-center border-t border-slate-800 mt-20">
        <p class="text-slate-500 text-xs uppercase tracking-widest">© 2025 OtimizaDoc - Eficiência Logística</p>
    </div>
    """