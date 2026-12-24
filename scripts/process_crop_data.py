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
        id=country["Code"],
        name=country["Entity"],
        year=country["Year"],
    )

def process_yield_data(yield_data):
    # In the future this should be loaded automatically from data, but there's only 4 so it's fine for now
    crops = ['Rice', 'Wheat', 'Soybean', 'Maize']
    year = yield_data['Year']
    countryId = yield_data['Code']
    for crop in crops:
        attach_yield(year, countryId, crop, yield_data[crop])

def attach_yield(year, countryId, crop, cropYield):
    if not (pd.isna(cropYield)):
        driver.execute_query(import_cypher.create_crop_yield_data, countryId=countryId, year=year, crop=crop, cropYield=cropYield)

# -------- Load data into neo4j --------

# Useful colums:
#   - Entity: the full name of the country
#   - Code: the id of the country
#   - Year: the year which we are describing
#   - Wheat: wheat yield data
#   - Maize: maize yield data
#   - Rice: rice yield data
#   - Soybean: soybean yield data
useful_columns = ['Entity', 'Code', 'Year', 'Wheat', 'Maize', 'Rice', 'Soybean']

# Load the crop data into a data frame
yield_data = pd.read_csv('data/yields-key-staple-crops.csv', encoding='iso-8859-1', index_col=False, usecols=useful_columns)

# -------- Load data into neo4j --------

# Open Neo4j Driver
logging.info("Began loading crop yield data into neo4j...")
driver = neo4j_config.open_driver()

# 1. Merge create the country with the key on date, any dates missed in the first pass will be created here
country_node_columns = ['Year', 'Code', 'Entity']
unique_countries = yield_data[country_node_columns].drop_duplicates().dropna(subset=['Code', 'Entity'])
unique_countries.apply(create_country, axis=1)

# 2. Create the crop yield node with the edge from the country
clean_yield_data = yield_data.drop_duplicates().dropna(subset=['Code', 'Entity'])
yield_data.apply(process_yield_data, axis=1)

# Close the neo4j driver
logging.info("Completed loading crop yield data into neo4j...")
driver.close()