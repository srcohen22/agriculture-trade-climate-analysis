# --------- Cypher queries to load data into neo4j ----------

# --------- Shared Queries -----------

# Cypher query to create country nodes
create_country = """
MERGE (c:Country {id: $id, name: $name, year: $year})
"""

# --------- Importing Trade Flow Data -----------

# Cypher query to create export resource nodes
create_resource_exports = """
MATCH (c:Country {id: $exporterId, year: $year})
MERGE (c)-[:EXPORTS]->(r:Resource:Export:$($resourceTag) {id: $resourceId, type: $type, year: $year, qty: $qty})
"""

# Cypher query to create import resource nodes
create_resource_imports = """
MATCH (c:Country {id: $importerId, year: $year})
MERGE (c)<-[:IMPORTS]-(r:Resource:Import:$($resourceTag) {id: $resourceId, type: $type, year: $year, qty: $qty})
"""

# Cypher query to create relationships between countries and resources
create_trade_flows = """
MATCH (export:Resource:Export {id: $exportId, year: $year})
MATCH (import:Resource:Import {id: $importId, year: $year})
MERGE (export)-[:FLOWS {weight: $weight}]->(import)
"""

# --------- Importing Crop Yield Data -----------

# Cypher query to create a crop yield data point node attached to a specific country
create_crop_yield_data = """
MATCH (c:Country {id: $countryId, year: $year})
MERGE (c)-[:GROWS]->(r:Resource:$($crop) {type: $crop, yield: $cropYield})
"""

# --------- Importing Disaster Data -----------

# Cypher query to create a disaster node attached to a specific country
create_disaster_node = """
MATCH (c:Country {id: $countryId, year: $year})
MERGE (c)-[:IMPACTED_BY]->(d:Disaster {type: $type, subtype: $subtype, year: $year, totalEvents: $totalEvents, affected: $affected, damage: $damage, damageAdj: $damageAdj})
"""