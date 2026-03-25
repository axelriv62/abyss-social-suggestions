"""
This module handles the extraction of graph data into CSV format.
It exports nodes and relationships separately to follow standard graph data exchange formats.
"""

import csv
import os
from src.neo4j.init import graph

def export_graph_to_csv(output_dir: str = "exports") -> None:
    """
    Export all nodes and relationships from Neo4j to separate CSV files.
    :param output_dir: The directory where CSV files will be saved (string).
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    nodes_query = """
        MATCH (n)
        RETURN n.id AS id, 
               labels(n)[0] AS label, 
               n.username AS username, 
               n.name AS name,
               n.tags AS tags
        """
    nodes_data = graph.run(nodes_query).data()
    _write_csv(os.path.join(output_dir, "nodes.csv"), nodes_data)

    edges_query = """
    MATCH (source)-[r]->(target)
    RETURN source.id AS source_id, 
           target.id AS target_id, 
           type(r) AS relationship_type
    """
    edges_data = graph.run(edges_query).data()
    _write_csv(os.path.join(output_dir, "edges.csv"), edges_data)

    print(f" Graph successfully exported to '{output_dir}/nodes.csv' and '{output_dir}/edges.csv'")


def _write_csv(filepath: str, data: list) -> None:
    """
    Helper function to write a list of dictionaries to a CSV file.
    :param filepath: Path to the output file.
    :param data: List of dictionaries to write.
    """
    if not data:
        print(f" No data to export for {filepath}")
        return

    keys = data[0].keys()
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(data)


if __name__ == "__main__":
    export_graph_to_csv()