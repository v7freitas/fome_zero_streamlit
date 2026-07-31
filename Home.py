#Importações
import pandas as pd
import streamlit as st
import numpy as np
import folium
import json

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


class HierarchicalRestaurantMap(MacroElement):
    """Camadas Leaflet que trocam conforme a aproximação do mapa."""

    _template = Template("""
    {% macro script(this, kwargs) %}
    const map = {{ this._parent.get_name() }};
    const mapData = {{ this.data_json|safe }};
    const zoomBreakpoints = { country: 3, city: 7, locality: 11 };
    const layers = {
        country: L.layerGroup(),
        city: L.layerGroup(),
        locality: L.layerGroup(),
        restaurant: L.layerGroup()
    };
    let activeLayer;

    const escapeHtml = (value) => String(value ?? "").replace(/[&<>'"]/g, (char) => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;"
    }[char]));

    const countIcon = (count) => L.divIcon({
        className: "",
        iconSize: [42, 42],
        iconAnchor: [21, 21],
        html: `<div style="width:38px;height:38px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#2563eb;color:white;font-weight:700;font-size:12px;border:2px solid white;box-shadow:0 1px 5px rgba(0,0,0,.45)">${count}</div>`
    });

    const ratingColor = (rating) => {
        const normalized = Math.max(0, Math.min(5, Number(rating) || 0));
        return `hsl(${normalized * 24}, 78%, 38%)`;
    };

    const restaurantIcon = (rating) => L.divIcon({
        className: "",
        iconSize: [30, 42],
        iconAnchor: [15, 42],
        html: `<div style="width:26px;height:26px;background:${ratingColor(rating)};border:2px solid white;border-radius:50% 50% 50% 0;transform:rotate(-45deg);box-shadow:0 1px 5px rgba(0,0,0,.45)"><div style="width:8px;height:8px;background:white;border-radius:50%;margin:7px"></div></div>`
    });

    const zoomTo = (row, minimumZoom) => {
        const samePoint = row.min_lat === row.max_lat && row.min_lon === row.max_lon;
        if (samePoint) {
            map.setView([row.lat, row.lon], minimumZoom);
            return;
        }

        map.fitBounds([[row.min_lat, row.min_lon], [row.max_lat, row.max_lon]], {
            padding: [30, 30],
            maxZoom: minimumZoom + 2
        });
        map.once("moveend", () => {
            if (map.getZoom() < minimumZoom) map.setZoom(minimumZoom);
        });
    };

    const addAggregateMarkers = (rows, layer, detailLevel, minimumZoom) => {
        rows.forEach((row) => {
            const label = `${escapeHtml(row.name)}: ${row.count} restaurantes`;
            const marker = L.marker([row.lat, row.lon], {
                icon: countIcon(row.count),
                title: `${row.name} — ${row.count} restaurantes`
            }).bindTooltip(label, { direction: "top" });
            marker.on("click", () => zoomTo(row, minimumZoom));
            marker.addTo(layer);
        });
    };

    addAggregateMarkers(mapData.countries, layers.country, "country", zoomBreakpoints.city);
    addAggregateMarkers(mapData.cities, layers.city, "city", zoomBreakpoints.locality);
    addAggregateMarkers(mapData.localities, layers.locality, "locality", zoomBreakpoints.locality + 2);

    mapData.restaurants.forEach((row) => {
        const popup = `<strong>${escapeHtml(row.name)}</strong><br>` +
            `${escapeHtml(row.city)} · ${escapeHtml(row.locality)}<br>` +
            `Nota média: ${Number(row.rating).toFixed(1)}<br>` +
            `${escapeHtml(row.cuisines)}`;
        L.marker([row.lat, row.lon], {
            icon: restaurantIcon(row.rating),
            title: `${row.name} — nota ${Number(row.rating).toFixed(1)}`
        }).bindTooltip(escapeHtml(row.name), { direction: "top" })
          .bindPopup(popup)
          .addTo(layers.restaurant);
    });

    const layerForZoom = () => {
        const zoom = map.getZoom();
        if (zoom <= zoomBreakpoints.country) return layers.country;
        if (zoom <= zoomBreakpoints.city) return layers.city;
        if (zoom <= zoomBreakpoints.locality) return layers.locality;
        return layers.restaurant;
    };

    const refreshLayer = () => {
        const nextLayer = layerForZoom();
        if (nextLayer === activeLayer) return;
        if (activeLayer) map.removeLayer(activeLayer);
        nextLayer.addTo(map);
        activeLayer = nextLayer;
    };

    map.on("zoomend", refreshLayer);
    refreshLayer();
    {% endmacro %}
    """)

    def __init__(self, data):
        super().__init__()
        self._name = "HierarchicalRestaurantMap"
        # Impede que um nome de restaurante encerre indevidamente a tag <script>.
        self.data_json = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")

def aggregate_locations(group_columns, name_column):
    grouped = (
        map_df.groupby(group_columns, as_index=False)
        .agg(
            lat=("Latitude", "median"), lon=("Longitude", "median"),
            min_lat=("Latitude", "min"), max_lat=("Latitude", "max"),
            min_lon=("Longitude", "min"), max_lon=("Longitude", "max"),
            count=("Restaurant ID", "nunique")
        )
    )
    grouped["name"] = grouped[name_column]
    return grouped.loc[:, ["name", "lat", "lon", "min_lat", "max_lat", "min_lon", "max_lon", "count"]]

@st.cache_data
def convert_for_download(df1):
    return df1.to_csv().encode("utf-8")
    

#-----------------------------------------------------------

#-----------------------------------------------------------

df = pd.read_csv('dataset/zomato.csv')
df1 = clean_code(df)

df1.loc[:, "Cuisines"] = df1["Cuisines"].str.split(",").str[0]

df1["Country Name"] = df1["Country Code"].apply(country_name)
df1["Rating color name"] = df1["Rating color"].apply(color_name)
df1["Restaurant Price Tye"] = df1["Price range"].apply(create_price_tye)
standard_currency(df1)

csv = convert_for_download(df1)

#-----------------------------------------------------------
# STREAMLIT PAGE
#-----------------------------------------------------------

# Sidebar

image = Image.open("logo.png")

st.sidebar.image(image, width=240)

st.sidebar.title("Marketplace Fome Zero")
st.sidebar.markdown("### A plataforma que zera sua fome!")
st.sidebar.markdown("---")

st.sidebar.markdown("## Filtre os restaurantes")



countries = df1["Country Name"].unique().tolist()
countries_options = st.sidebar.multiselect(label="Escolha por país", options=countries, default=countries)



# price_for_two = st.sidebar.slider(label="Qual o valor médio da refeição que você procura? (Valor referente para duas pessoas em Dollar ($))", min_value=0, max_value=755, value=30)



st.sidebar.markdown("---")

st.sidebar.markdown("## Dados tratados para download")
st.sidebar.download_button(
    label="Download CSV",
    data= csv,
    file_name= "zomato_data.csv",
    mime= "text/csv",
    icon= ":material/download:",
)

#Filtro países
if not countries_options:
    st.sidebar.error("Selecione ao menos um país para continuar.")
    st.stop()

country_filter = df1["Country Name"].isin(countries_options)
df1 = df1.loc[country_filter, :]

#Filtro de preço
# price_filter = df1["Avg Cost for two (Dollar$)"] < price_for_two
# df1 = df1.loc[price_filter, :]

#---------------------------------
#Main page
st.set_page_config(page_title="Visão Global", page_icon="🌐",layout="wide")


with st.container():

    st.header("Bem vindo ao Fome Zero!")
    st.markdown("#### Acompanhe as principais métricas e indicadores dos nossos estabelecimentos.")

    def format_metric(value):
        return f"{int(value):,}".replace(",", ".")

    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(label="Restaurantes Cadastrados", value=format_metric(df1["Restaurant ID"].nunique()))
    
    with col2:
        st.metric(label="Países", value=format_metric(df1["Country Code"].nunique()))
    
    with col3:
        st.metric(label="Cidades", value=format_metric(df1["City"].nunique()))
    
    with col4:
        st.metric(label="Total de Avaliações", value=format_metric(df1["Votes"].sum()))
    
    with col5:
        st.metric(label="Culinárias disponíveis", value=format_metric(df1["Cuisines"].nunique()))

with st.container():

    st.markdown("#### Encontre seu restaurante em qualquer lugar do mundo de maneira rápida e prática.")

    map_columns = [
        "Restaurant ID", "Restaurant Name", "Country Name", "City", "Locality",
        "Longitude", "Latitude", "Aggregate rating", "Cuisines"
    ]
    map_df = df1.loc[:, map_columns].copy()

    map_data = {
        "countries": aggregate_locations(["Country Name"], "Country Name").to_dict("records"),
        "cities": aggregate_locations(["Country Name", "City"], "City").to_dict("records"),
        "localities": aggregate_locations(["Country Name", "City", "Locality"], "Locality").to_dict("records"),
        "restaurants": (
            map_df.rename(columns={
                "Restaurant ID": "id", "Restaurant Name": "name", "Country Name": "country",
                "City": "city", "Locality": "locality", "Longitude": "lon",
                "Latitude": "lat", "Aggregate rating": "rating", "Cuisines": "cuisines"
            })
            .loc[:, ["id", "name", "country", "city", "locality", "lon", "lat", "rating", "cuisines"]]
            .round({"lon": 6, "lat": 6, "rating": 1})
            .to_dict("records")
        )
    }

    m = folium.Map(
        location=[map_df["Latitude"].mean(), map_df["Longitude"].mean()],
        zoom_start=2,
        control_scale=True
    )
    m.add_child(HierarchicalRestaurantMap(map_data))
    folium_static(m, width=1024, height=600)

    # # Implementação anterior mantida apenas como referência durante a migração.
    # '''
    #         df_country_location = df1.loc[:, ["Country Name", "Longitude", "Latitude", "Restaurant ID"]].groupby(["Country Name"]).agg({"Longitude":"median", "Latitude":"median", "Restaurant ID":"nunique"}).reset_index()
        
    #         df_city_location = df1.loc[:, ["City", "Longitude", "Latitude", "Restaurant ID"]].groupby(["City"]).agg({"Longitude":"mean", "Latitude":"mean", "Restaurant ID":"nunique"}).reset_index()
        
    #         country_colormap = cm.LinearColormap(
    #         colors=['#3F7E00', '#5BA829', '#9ACD32', '#CDD614', '#FFBA00', '#FF7800'], 
    #         vmin=df_country_location["Restaurant ID"].min(),
    #         vmax=df_country_location["Restaurant ID"].max(),
    #         caption="Quantidade de restaurantes por país"
    #     )
        
    #     #     city_colormap = cm.LinearColormap(
    #     #     colors=['#3F7E00', '#5BA829', '#9ACD32', '#CDD614', '#FFBA00', '#FF7800'], 
    #     #     vmin=df_city_location["Restaurant ID"].min(),
    #     #     vmax=df_city_location["Restaurant ID"].max(),
    #     #     caption="Quantidade de restaurantes por cidade"
    #     # )
    
    # df_country_location

    # m = folium.Map(
    #     location=[
    #         df_country_location["Latitude"].mean(),
    #         df_country_location["Longitude"].mean()
    #     ],
    #     zoom_start=2
    # )

    # for index, location_info in df_country_location.iterrows():
    #     qtd_cidades = location_info["Restaurant ID"]
    #     cor = country_colormap(qtd_cidades)

    #     icon = folium.DivIcon(html=f"""
    #     <div style="
    #         background-color:{cor};
    #         border-radius:50%;
    #         width:36px; height:36px;
    #         display:flex; align-items:center; justify-content:center;
    #         color:white; font-weight:bold; font-size:12px;
    #         border:2px solid white;
    #         box-shadow: 0 0 4px rgba(0,0,0,0.4);">
    #         {qtd_cidades}
    #     </div>
    # """)
        
    #     folium.Marker([location_info["Latitude"],
    #                    location_info["Longitude"]],
    #                   tooltip=f"{location_info['Country Name']}: {qtd_cidades} restaurantes",
    #                   icon=icon).add_to(m)

 
     
    # folium_static(m, width=1024, height=600)
    # '''
