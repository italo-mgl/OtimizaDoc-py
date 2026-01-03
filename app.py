# app.py
import streamlit as st
import streamlit.components.v1 as components
from ui import style_utils
from core.core_logic import gerar_pdf_final

st.set_page_config(page_title="OtimizaDoc", layout="wide", initial_sidebar_state="collapsed")

# Injeta a interface via componente de HTML
# O scroll-behavior: smooth no CSS do style_utils garante o deslize suave
components.html(style_utils.get_full_interface(), height=950, scrolling=True)

if 'status' not in st.session_state:
    st.session_state.status = 'IDLE'

if st.session_state.status == 'IDLE':
    # Container invisível para servir de âncora de destino para os links do Header
    st.markdown('<div id="uploader-section" style="margin-top: -100px; padding-top: 100px;"></div>', unsafe_allow_html=True)
    
    _, col_mid, _ = st.columns([1, 2, 1])
    with col_mid:
        uploaded_file = st.file_uploader("", type="pdf", label_visibility="collapsed")
        st.markdown(style_utils.get_footer(), unsafe_allow_html=True)

        if uploaded_file:
            st.session_state.status = 'PROCESSING'
            st.session_state.file_content = uploaded_file.read()
            st.rerun()

elif st.session_state.status == 'PROCESSING':
    st.markdown('<div class="py-40 text-center">', unsafe_allow_html=True)
    with st.spinner(""):
        st.markdown('<i class="fas fa-circle-notch fa-spin text-red-600 text-7xl mb-6"></i>', unsafe_allow_html=True)
        st.markdown('<h2 class="text-3xl font-bold text-white tracking-tight">Otimizando seus documentos...</h2>', unsafe_allow_html=True)
        
        pdf_final = gerar_pdf_final(st.session_state.file_content)
        st.session_state.pdf_final = pdf_final
        st.session_state.status = 'COMPLETED'
        st.rerun()

elif st.session_state.status == 'COMPLETED':
    st.markdown('<div class="py-20">', unsafe_allow_html=True)
    _, col_mid, _ = st.columns([1, 1.5, 1])
    with col_mid:
        st.markdown("""
            <div class="bg-slate-800 border border-emerald-500/20 rounded-[2rem] p-12 text-center shadow-2xl">
                <div class="w-20 h-20 bg-emerald-500/20 text-emerald-500 rounded-full flex items-center justify-center mx-auto mb-6">
                    <i class="fas fa-check text-4xl"></i>
                </div>
                <h2 class="text-3xl font-bold text-white mb-2 tracking-tight">Sucesso! Pronto para Envio.</h2>
                <p class="text-slate-400 text-lg mb-10">Suas etiquetas foram higienizadas e organizadas.</p>
            </div>
        """, unsafe_allow_html=True)
        
        st.download_button(
            label="📥 BAIXAR PDF OTIMIZADO",
            data=st.session_state.pdf_final,
            file_name="OtimizaDoc_Final.pdf",
            mime="application/pdf",
            use_container_width=True
        )
        
        if st.button("← Otimizar novos arquivos", use_container_width=True):
            st.session_state.status = 'IDLE'
            st.rerun()