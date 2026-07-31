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

def country_barchart(df1, col, operation):
    df_aux = df1.loc[:, ["Country Name", col]].groupby(["Country Name"]).agg({col:operation}).sort_values(by=col, ascending=False).reset_index()
    

    fig = px.bar(df_aux, x= "Country Name", y= col,  text_auto=True, labels= {
            "Country Name" : "",
            col : "Nº de Restaurantes"
        })
    
    return fig


def country_scatterchart(df1):
    df_aux = df1.loc[:, ["Aggregate rating", "Country Name", "Votes"]].groupby(["Country Name"]).agg(
aggRating = ("Aggregate rating", "mean"),
qttVotes = ("Votes","sum")
).reset_index().sort_values(by=["aggRating", "qttVotes"], ascending=[False, True])

    fig = px.scatter(df_aux, x="Country Name", y= "aggRating", size="qttVotes", color= "Country Name", labels={
    "Country Name": "País",
    "aggRating": "Nota média"
})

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
st.set_page_config(page_title="Visão Países", page_icon="🗺️",layout="wide")


with st.container():
    
    st.markdown("# 🌎 Países")

    st.markdown("### Restaurantes por País")
    
    fig = country_barchart(df1, "Restaurant ID", "count")

    st.plotly_chart(fig, use_container_width=True)

with st.container():

    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Custo do prato para duas pessoas por País (US$)")

        fig = country_barchart(df1, "Avg Cost for two (Dollar$)", "mean")
    
        st.plotly_chart(fig, use_container_width=True)

    
    with col2:
        st.markdown("### Culinárias por País")

        fig = country_barchart(df1, "Cuisines", "nunique")

        st.plotly_chart(fig, use_container_width=True)


with st.container():

    st.markdown("### Avaliação Média dos Restaurantes vs Número de Avaliações por País")

    fig = country_scatterchart(df1)

    st.plotly_chart(fig, use_container_width=True)