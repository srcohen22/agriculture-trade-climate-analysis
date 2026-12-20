# These are cypher queries to be ran to ensure data is imported correctly

# ----------- General Checks -----------

# Every node except for PREV relationships should only be connected to other nodes of the same year.
invalid_temporal_relationship = """
MATCH (n)-[r]->(m) WHERE n.year <> m.year AND NOT type(r) = 'PREV' RETURN count(DISTINCT n)
"""

# There should only be one of each country per year, this query should return 0
duplicate_country_nodes = """
MATCH (n:Country)
WHERE n.name IS NOT NULL
WITH n.name as name, n.year as year, collect(n) as sameCountry
WHERE size(sameCountry) > 1
RETURN name, year, size(sameCountry)
"""

# ----------- Trade Flow Checks -----------



# ----------- Crop Yield Checks -----------

# ----------- Disaster Checks -----------

# ----------- Analytical Queries -----------

# Returns a count of the nodes that have each label in the whole graph
graph_label_count = """
MATCH (a) WITH DISTINCT LABELS(a) AS temp, COUNT(a) AS tempCnt
UNWIND temp AS label
RETURN label, SUM(tempCnt) AS cnt
"""