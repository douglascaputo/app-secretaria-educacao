import streamlit as st
import pandas as pd
from datetime import datetime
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

# 2. CONFIGURAÇÃO DE USUÁRIOS E SENHAS INDIVIDUAIS (NOVIDADE)
# Dicionário que liga o perfil à sua respectiva senha
senhas_usuarios = {
    "Diretor(a)": "escola2026",
    "Moema": "moedu@2026",
    "Clara": "claedu@2025",
    "Luciene": "luedu@2024",
    "Diana": "diedu@2026",
    "Brunão (Secretário)": "secbru@2026"
}

# 3. CONFIGURAÇÃO DO BACKEND (GOOGLE SHEETS)
conn = st.connection("gsheets", type=GSheetsConnection)

def carregar_pedidos():
    """Lê a planilha do Google Sheets."""
    try:
        df = conn.read(worksheet="Demandas", ttl=0)
        df = df.dropna(how="all")
        return df
    except Exception:
        colunas = ["Data", "Escola", "Nome do Diretor", "Categoria", "Descrição", "Responsáveis", "Status"]
        return pd.DataFrame(columns=colunas)

def salvar_pedido(novo_pedido):
    """Adiciona um novo pedido ao Google Sheets."""
    df_atual = carregar_pedidos()
    df_novo = pd.DataFrame([novo_pedido])
    df_final = pd.concat([df_atual, df_novo], ignore_index=True)
    conn.update(worksheet="Demandas", data=df_final)

# 4. TÍTULO DO APLICATIVO
st.title("SGE - Sistema de Gestão Escolar (Secretaria)")

# 5. SISTEMA DE LOGIN INDIVIDUAL (NOVIDADE)
st.sidebar.header("🔐 Acesso Restrito")

# 5.1 O usuário primeiro escolhe quem ele é (puxando a lista do dicionário)
usuario_logado = st.sidebar.selectbox("Quem está acessando?", list(senhas_usuarios.keys()))

# 5.2 O usuário digita a senha
senha_digitada = st.sidebar.text_input("Digite sua senha", type="password")

# 5.3 O "Guarda": Verifica se a senha digitada é igual à senha guardada para aquele usuário
if senha_digitada != senhas_usuarios[usuario_logado]:
    if senha_digitada != "": # Só mostra a mensagem de erro vermelho se ele tiver digitado algo
        st.sidebar.error("Senha incorreta!")
    
    # Aviso na tela principal bloqueando o acesso
    st.warning(f"Por favor, insira a senha correta no menu lateral para acessar o perfil de {usuario_logado}.")
    st.stop() # Bloqueia o programa aqui!

# Tudo que está abaixo desta linha só aparece se a senha individual estiver correta.

# 6. LISTA DE ESCOLAS OFICIAL
lista_de_escolas = [
    "José Aldo",
    "Recanto Feliz",
    "Sementinha",
    "Arco-íris",
    "José de Aquino",
    "Antônio Inácio"
]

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
