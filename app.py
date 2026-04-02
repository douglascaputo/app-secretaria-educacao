import streamlit as st
import pandas as pd
from datetime import datetime
# NOVA BIBLIOTECA: Para conectar com o Google Sheets
from streamlit_gsheets import GSheetsConnection

# 1. CONFIGURAÇÃO DAS CATEGORIAS E RESPONSÁVEIS
categorias_responsaveis = {
    "Reforma e manutenção de prédio": ["Clara"],
    "Transporte": ["Clara"],
    "Suprimentos": ["Luciene"],
    "Recursos humanos": ["Luciene"],
    "Demandas pedagógicas": ["Moema"],
    "Centro de atendimento especializado": ["Diana"],
    "Licitação/dispensa": ["Moema", "Clara"],
    "Patrimônio": ["Luciene"],
    "Merenda": ["Luciene"] 
}

# 2. CONFIGURAÇÃO DO BACKEND (GOOGLE SHEETS)
# Estabelece a conexão com a internet para achar a planilha
conn = st.connection("gsheets", type=GSheetsConnection)

def carregar_pedidos():
    """Lê a planilha do Google Sheets."""
    try:
        # Lemos a aba da planilha chamada 'Demandas'
        # ttl=0 garante que ele sempre pegue o dado na hora, sem atrasos
        df = conn.read(worksheet="Demandas", ttl=0)
        # Remove linhas que estejam totalmente vazias na planilha
        df = df.dropna(how="all")
        return df
    except Exception:
        # Se for a primeira vez e não achar nada, cria a estrutura vazia
        colunas = ["Data", "Escola", "Nome do Diretor", "Categoria", "Descrição", "Responsáveis", "Status"]
        return pd.DataFrame(columns=colunas)

def salvar_pedido(novo_pedido):
    """Adiciona um novo pedido ao Google Sheets."""
    df_atual = carregar_pedidos()
    df_novo = pd.DataFrame([novo_pedido])
    df_final = pd.concat([df_atual, df_novo], ignore_index=True)
    # Atualiza a aba 'Demandas' com o pedido novo
    conn.update(worksheet="Demandas", data=df_final)

# 3. TÍTULO DO APLICATIVO
st.title("SGE - Sistema de Gestão Escolar (Secretaria)")

# 4. SISTEMA DE SEGURANÇA (SENHA)
st.sidebar.header("🔐 Acesso Restrito")
senha_digitada = st.sidebar.text_input("Digite a senha do sistema", type="password")

if senha_digitada != "educa@pref2026":
    st.warning("Por favor, insira a senha correta no menu lateral para acessar o sistema.")
    st.stop() 

# 5. LISTA DE ESCOLAS OFICIAL
lista_de_escolas = [
    "José Aldo",
    "Recanto Feliz",
    "Sementinha",
    "Arco-íris",
    "José de Aquino",
    "Antônio Inácio"
]

# 6. SISTEMA DE LOGIN DE USUÁRIOS
st.sidebar.header("Perfil de Usuário")
usuarios = ["Diretor(a)", "Moema", "Clara", "Luciene", "Diana", "Brunão (Secretário)"]
usuario_logado = st.sidebar.selectbox("Quem está acessando?", usuarios)

# 7. LÓGICA PARA O PERFIL: DIRETOR (CRIAR PEDIDOS)
if usuario_logado == "Diretor(a)":
    st.header("📝 Registrar Nova Demanda")
    
    with st.form("form_pedido"):
        escola = st.selectbox("Selecione a Escola", lista_de_escolas)
        nome_diretor = st.text_input("Nome do diretor")
        categoria = st.selectbox("Categoria da Demanda", list(categorias_responsaveis.keys()))
        descricao = st.text_area("Descrição do Pedido")
        
        enviado = st.form_submit_button("Enviar Pedido")
        
        if enviado:
            if nome_diretor and descricao:
                novo_pedido = {
                    "Data": datetime.now().strftime("%d/%m/%Y %H:%M"),
                    "Escola": escola,
                    "Nome do Diretor": nome_diretor,
                    "Categoria": categoria,
                    "Descrição": descricao,
                    "Responsáveis": ", ".join(categorias_responsaveis[categoria]),
                    "Status": "Pendente"
                }
                # Agora o salvar_pedido manda direto para o Google Sheets!
                salvar_pedido(novo_pedido)
                st.success("✅ Pedido salvo permanentemente no banco de dados!")
            else:
                st.error("Por favor, preencha o seu nome e a descrição do pedido.")

# 8. LÓGICA PARA PERFIS: SERVIDORES E SECRETÁRIO (VER PEDIDOS)
else:
    st.header(f"👋 Bem-vindo(a), {usuario_logado}")
    st.subheader("Caixa de Entrada de Demandas")
    
    df_pedidos = carregar_pedidos()
    
    if not df_pedidos.empty:
        if usuario_logado == "Brunão (Secretário)":
            st.dataframe(df_pedidos)
        else:
            filtro = df_pedidos["Responsáveis"].str.contains(usuario_logado)
            df_filtrado = df_pedidos[filtro]
            
            if not df_filtrado.empty:
                st.dataframe(df_filtrado)
            else:
                st.info("Você não tem nenhuma demanda pendente na sua área. Bom trabalho! 🎉")
    else:
        st.info("Nenhum pedido foi registrado no sistema ainda.")