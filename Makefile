# Add PHONY targets
.PHONY: neo4j init load-all-data load-trade-data load-crop-yield-data load-disaster-data

# install and run neo4j container
neo4j:
	docker run \
		--publish=7474:7474 --publish=7687:7687 \
		--volume=$HOME/workspace/neo4j/data:/data \
		neo4j

# install necessary packages
init:
	pip install -r requirements.txt

# ------- Data loading scripts, only needs to be done once on an empty database -------

load-all-data: load-trade-data load-crop-yield-data load-disaster-data

load-trade-data:
	python3 -m scripts.process_trade_data

load-crop-yield-data:
	python3 -m scripts.process_crop_data

load-disaster-data:
	python3 -m scripts.process_disaster_data