# Load environment variables for neo4j connection and pandas library for data handling
from dotenv import load_dotenv
load_dotenv()
from typing import Final
import argparse
import pandas as pd
import neo4j_utils.neo4j_config as neo4j_config
import neo4j_utils.data_import_cypher as import_cypher

# String Constants
YEAR: Final[str] = 'refYear'
REPORTER_CODE: Final[str] = 'reporterISO'
REPORTER_NAME: Final[str] = 'reporterDesc'
FLOW_CODE: Final[str] = 'flowCode'
PARTNER_CODE: Final[str] = 'partnerISO'
PRODUCT_CODE: Final[str] = 'cmdCode'
PRODUCT_NAME: Final[str] = 'cmdDesc'
TRADE_VALUE: Final[str] = 'primaryValue'

# -------- Functions to load data into neo4j --------
def create_countries(country):
    driver.execute_query(
        import_cypher.create_country,
        id=country[REPORTER_CODE],
        name=country[REPORTER_NAME],
        year=country[YEAR],
    )

def create_resources(resource):
    if (resource[FLOW_CODE] == 'X'):
        create_export_resources(resource)
    elif (resource[FLOW_CODE] == 'M'):
        create_import_resources(resource)
    else:
        print(resource)

def create_export_resources(resource):
    driver.execute_query(
        import_cypher.create_resource_exports,
        exporterId=resource[REPORTER_CODE],
        resourceId=resource["resourceId"],
        resourceTag=resource["resourceTag"],
        type=resource[PRODUCT_NAME],
        year=resource[YEAR],
        qty=resource[TRADE_VALUE],
    )

def create_import_resources(resource):
    driver.execute_query(
        import_cypher.create_resource_imports,
        importerId=resource[REPORTER_CODE],
        resourceId=resource["resourceId"],
        resourceTag=resource["resourceTag"],
        type=resource[PRODUCT_NAME],
        year=resource[YEAR],
        qty=resource[TRADE_VALUE],
    )

def create_import_flows(trade):
    driver.execute_query(
        import_cypher.create_trade_flows,
        exportId=trade['exportId'],
        weight=trade[TRADE_VALUE],
        importId=trade['importId'],
        year=trade[YEAR],
    )

# Open Neo4j Driver
driver = neo4j_config.open_driver()

# Useful colums:
#   - refPeriodId: year for data
#   - reporterISO: country code (for id)
#   - reporterDesc: country name
#   - flowCode: import/export id
#   - partnerISO: partner country id
#   - cmdCode: product code
#   - cmdDesc: product name
#   - primaryValue: value of trade (USD) <-- using this because it's the only consistent way the dataset quantifies amounts traded
useful_columns = [YEAR, REPORTER_CODE, REPORTER_NAME, FLOW_CODE, PARTNER_CODE, PRODUCT_CODE, PRODUCT_NAME, TRADE_VALUE]

# Load the trade data into a data frame
parser = argparse.ArgumentParser(description="Process a CSV file.")
parser.add_argument("file_path", help="Path to the input CSV file")
args = parser.parse_args()

print(f"Loading {args.file_path} into neo4j...")
trade_data = pd.read_csv(args.file_path, encoding='iso-8859-1', index_col=False, usecols=useful_columns)

# ---------- Load the country nodes into neo4j ------------
country_node_columns = [YEAR, REPORTER_CODE, REPORTER_NAME]
unique_countries = trade_data[country_node_columns].drop_duplicates()
unique_countries.apply(create_countries, axis=1)

# --------- Load the exports and imports into neo4j ----------
# Filtering on the world to find the total amount imported/exported by the country, will calculate exact values between countries in the next step
country_totals = trade_data.loc[trade_data[PARTNER_CODE] == 'W00'].drop_duplicates().dropna(subset=[REPORTER_CODE, PRODUCT_NAME])
country_totals['resourceId'] = country_totals[REPORTER_CODE] + "_" + country_totals[PRODUCT_NAME].str.extract(r'([A-Za-z]+)', expand=False).fillna("") + "_" + country_totals[FLOW_CODE]
country_totals['resourceTag'] = country_totals[PRODUCT_NAME].str.extract(r'([A-Za-z]+)')
country_totals.apply(create_resources, axis=1)

# ------------ Load trade flows between partner countries into neo4j ---------------
# Get the basic pairs of data for all exporters (we will use export data, maybe in the future look at using reported imports as well)
trade_partner_columns = [YEAR, REPORTER_CODE, PARTNER_CODE, TRADE_VALUE, FLOW_CODE, PRODUCT_NAME]
trade_pairs = trade_data.loc[trade_data[FLOW_CODE] == 'X', trade_partner_columns].drop_duplicates()

# Create the columns for export and import resource ids and load into neo4j
trade_pairs['exportId'] = trade_pairs[REPORTER_CODE] + "_" + trade_pairs[PRODUCT_NAME].str.extract(r'([A-Za-z]+)', expand=False).fillna("") + "_X"
trade_pairs['importId'] = trade_pairs[PARTNER_CODE] + "_" + trade_pairs[PRODUCT_NAME].str.extract(r'([A-Za-z]+)', expand=False).fillna("") + "_M"
trade_pairs.apply(create_import_flows, axis=1)

# Close the neo4j driver
print("Completed loading trade data into neo4j...")
neo4j_config.close_driver(driver)
