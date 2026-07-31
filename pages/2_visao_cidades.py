#Importações
import pandas as pd
import streamlit as st
import numpy as np
import folium
import json
import plotly.express as px
from plotly import graph_objects as go

from branca.element import MacroElement, Template
from streamlit_folium import folium_static

from PIL import Image

#--------------------------------------------------------
# DICIONÁRIOS

COUNTRIES = {
    1: "India",
    14: "Australia",
    30: "Brazil",
    37: "Canada",
    94: "Indonesia",
    148: "New Zeland",
    162: "Philippines",
    166: "Qatar",
    184: "Singapure",
    189: "South Africa",
    191: "Sri Lanka",
    208: "Turkey",
    214: "United Arab Emirates",
    215: "England",
    216: "United States of America",
}

COLORS = {
    "3F7E00": "darkgreen",
    "5BA829": "green",
    "9ACD32": "lightgreen",
    "CDD614": "orange",
    "FFBA00": "red",
    "CBCBC8": "darkred",
    "FF7800": "darkred",
}

CURRENCY_FARE = {
    'Botswana Pula(P)': 0.073,
    'Brazilian Real(R$)': 0.18,
    'Dollar($)': 1.0,
    'Emirati Diram(AED)': 0.27,
    'Indian Rupees(Rs.)': 0.012,
    'Indonesian Rupiah(IDR)': 0.000062,
    'NewZealand($)': 0.60,
    'Pounds(£)': 1.27,
    'Qatari Rial(QR)': 0.27,
    'Rand(R)': 0.054,
    'Sri Lankan Rupee(LKR)': 0.0031,
    'Turkish Lira(TL)': 0.031
}

#-----------------------------------------------------------

#-----------------------------------------------------------
#FUNÇÕES
def clean_code(df1):
    #Remove duplicatas do Restaurant ID
    df1 = df1.drop_duplicates(subset=["Restaurant ID"])
    #Remove nan 
    df1 = df1.dropna(subset=["Restaurant Name", "Country Code", "City", "Address", "Locality", "Locality Verbose", "Longitude", "Latitude", "Cuisines", "Currency", "Latitude", "Longitude"])
    #Remover coluna 'Switch to order menu'
    df1.drop("Switch to order menu", axis=1, inplace=True)

    df1 = df1[df1["Restaurant ID"] != 16608070]

    return df1
    

def country_name(country_code):
    return COUNTRIES[country_code]


def color_name(color_code):
    return COLORS[color_code]
    

def create_price_tye(price_range):
    if price_range == 1:
        return "cheap"
    elif price_range == 2:
        return "normal"
    elif price_range == 3:
        return "expensive"
    else:
        return "gourmet"
        

def standard_currency(df1):
    df1["Dollar_fare"] = df1["Currency"].map(CURRENCY_FARE)

    df1["Avg Cost for two (Dollar$)"] = df1["Dollar_fare"] * df1["Average Cost for two"]
    
    return df1

def metric_func(df1, col, operation):
    df_aux = df1.loc[:, [col, "Avg Cost for two (Dollar$)"]].groupby(col).agg({"Avg Cost for two (Dollar$)":operation}).sort_values(by="Avg Cost for two (Dollar$)", ascending=False).reset_index()

    value = df_aux[col][0]

    return value


def bar_chart(df1, col, operation, y_col):   
    df_aux = df1.loc[:, ["City", col]].groupby(["City"]).agg(
{col: operation}
).sort_values(by=col, ascending=False).reset_index()
    
    fig = px.bar(df_aux.head(10), x="City", y=col, labels={"City": "Cidade", col:y_col}, text_auto=True, color="City", color_discrete_sequence=px.colors.qualitative.Plotly)

    fig.update_layout(showlegend=False)

    return fig


def pie_chart(df1, col):
    df_aux = df1.loc[:, [col, "City"]].groupby(col).count().reset_index()
    
    df_aux[col] = df_aux[col].map({1: "Sim", 0: "Não"})
    
    fig = px.pie(df_aux, values="City", names=col, color=col, color_discrete_sequence=px.colors.qualitative.Plotly)

    return fig

#----------------------------------------------------------------------

df = pd.read_csv('dataset/zomato.csv')
df1 = clean_code(df)

df1.loc[:, "Cuisines"] = df1["Cuisines"].str.split(",").str[0]

df1["Country Name"] = df1["Country Code"].apply(country_name)
df1["Rating color name"] = df1["Rating color"].apply(color_name)
df1["Restaurant Price Tye"] = df1["Price range"].apply(create_price_tye)
standard_currency(df1)

#-----------------------------------------------------------
# STREAMLIT PAGE
#-----------------------------------------------------------

# Sidebar

st.sidebar.markdown("# Filtro")

countries = df1["Country Name"].unique().tolist()
countries_options = st.sidebar.multiselect(label="Escolha um ou mais países para filtrar as informações", options=countries, default=countries)

#Filtro países
if not countries_options:
    st.sidebar.error("Selecione ao menos um país para continuar.")
    st.stop()

country_filter = df1["Country Name"].isin(countries_options)
df1 = df1.loc[country_filter, :]

#---------------------------------
#Main page
st.set_page_config(page_title="Visão Cidades e Restaurantes", page_icon="🏢",layout="wide")

with st.container():
    
    st.markdown("# 🏙️ Cidades e Restaurantes")

    col1, col2 = st.columns(2)

    with col1:
        value = metric_func(df1, "Restaurant Name", "max")
        st.metric(label="Restaurante com preço médio mais alto", value=value)
    
    with col2:
        value = metric_func(df1, "City", "mean")        
        st.metric(label="Cidade com preço médio mais alto", value=value)
        

with st.container():

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Top 10 cidades com melhor avaliação")
        fig = bar_chart(df1, "Aggregate rating", "mean", "Nota média")
        st.plotly_chart(fig,  use_container_width=True)

    with col2:
        st.markdown("### Top 10 cidades com mais restaurantes")
        fig = bar_chart(df1, "Restaurant ID", "count", "Nº de Restaurantes")
        st.plotly_chart(fig,use_container_width=True)

with st.container():

    col1, col2 = st.columns(2)

    with col1:
        
        st.markdown("### Percentual de restaurantes que têm delivery")
        fig = pie_chart(df1, "Is delivering now")
        st.plotly_chart(fig,use_container_width=True)

    with col2:
        st.markdown("### Percentual de restaurantes que aceitam reserva")
        fig = pie_chart(df1, "Has Table booking")
        st.plotly_chart(fig, use_container_width=True)

with st.container():
    st.markdown("### Top 10 cidades com mais culinarias distintas")
    fig = bar_chart(df1, "Cuisines", "nunique", "Culinárias")
    st.plotly_chart(fig, use_container_width=True)