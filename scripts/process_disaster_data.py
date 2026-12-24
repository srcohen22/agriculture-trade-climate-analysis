# Load environment variables for neo4j connection and pandas library for data handling
import os
from dotenv import load_dotenv
load_dotenv()
import logging
import pandas as pd
from neo4j import GraphDatabase
import neo4j_utils.neo4j_config as neo4j_config
import neo4j_utils.data_import_cypher as import_cypher

# Initialize neo4j driver
driver = GraphDatabase.driver(
    os.getenv('NEO4J_URI'),
    auth=(
        os.getenv('NEO4J_USERNAME'), 
        os.getenv('NEO4J_PASSWORD')
    )
)

# --------- Cypher queries to load data into neo4j ----------

def create_country(country):
    driver.execute_query(
        import_cypher.create_country,
        id=country["ISO"],
        name=country["Country"],
        year=country["Year"],
    )

def process_disaster_data(disaster_data):
    countryId = disaster_data['ISO']

    driver.execute_query(import_cypher.create_disaster_node,
                         countryId=disaster_data['ISO'],
                         year=disaster_data['Year'],
                         type=disaster_data['Disaster Type'],
                         subtype=disaster_data['Disaster Subtype'],
                         totalEvents=disaster_data['Total Events'],
                         affected=disaster_data['Total Affected'],
                         damage=disaster_data['Total Damage (USD, original)'],
                         damageAdj=disaster_data['Total Damage (USD, adjusted)'])

# Useful Columns:
#   - Country: the full name of the country
#   - ISO: the id of the country
#   - Year: the year which we are describing
#   - Disaster Type: Type of disaster (drought, flood, etc...)
#   - Disaster Subtype: subtype of disaster (flash flood, riverine flood, forest fire, etc...)
#   - Total Events: How many events of this subtype in the year
#   - Total Affected: How many injuries, deaths, and homeless people
#   - Total Damage (USD, original): Value of all economic losses due to the disaster
#   - Total Damage (USD, adjusted): Value of all economic losses adjusted for inflation
useful_columns = ['Country', 'ISO', 'Year', 'Disaster Type', 'Disaster Subtype', 'Total Events', 'Total Affected', 'Total Damage (USD, original)', 'Total Damage (USD, adjusted)']

# Load the disaster data into a data frame
disaster_data = pd.read_csv('data/emdat-disaster-data.csv', encoding='iso-8859-1', index_col=False, usecols=useful_columns)

# -------- Load data into neo4j --------

# Open Neo4j Driver
logging.info("Began loading disaster data into neo4j...")
driver = neo4j_config.open_driver()

# 1. Merge create the countries, any existing countries in the database won't be duplicated
country_node_columns = ['Year', 'ISO', 'Country']
unique_countries = disaster_data[country_node_columns].drop_duplicates().dropna(subset=['ISO', 'Country'])
unique_countries['Year'] = unique_countries['Year'].astype(int)
unique_countries.apply(create_country, axis=1)

# 2. Create the disaster node with an edge from the country
clean_disaster_data = disaster_data.drop_duplicates().dropna(subset=['Disaster Type']).fillna("")
clean_disaster_data['Year'] = clean_disaster_data['Year'].astype(int)
clean_disaster_data.apply(process_disaster_data, axis=1)

# Close the neo4j driver
logging.info("Completed loading disaster data into neo4j...")
driver.close()