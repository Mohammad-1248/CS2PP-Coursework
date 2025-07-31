# Function 1: Read file and return edge list
def file_to_edge_list(*, file_name):
    edge_set = set()
    with open(file_name, 'r') as file:
        for line in file:
            node1, node2 = map(int, line.strip().split())
            edge = tuple(sorted((node1, node2)))
            edge_set.add(edge)
    return list(edge_set)

# Function 2: Convert edge list to neighbor list efficiently
def edge_to_neighbour_list_1(edge_list):
    neighbour_list = {}
    for node1, node2 in edge_list:
        if node1 not in neighbour_list:
            neighbour_list[node1] = set()
        if node2 not in neighbour_list:
            neighbour_list[node2] = set()
        neighbour_list[node1].add(node2)
        neighbour_list[node2].add(node1)
    return neighbour_list

# Function 3: Less efficient conversion to neighbor list
def edge_to_neighbour_list_2(edge_list):
    neighbour_list = {}
    nodes = set()
    for node1, node2 in edge_list:
        nodes.add(node1)
        nodes.add(node2)
    for node in nodes:
        neighbors = set()
        for n1, n2 in edge_list:
            if n1 == node:
                neighbors.add(n2)
            elif n2 == node:
                neighbors.add(n1)
        neighbour_list[node] = neighbors
    return neighbour_list

# Function 4: Inspect a node in the network
def inspect_node(*, network, node):
    if isinstance(network, list):
        edges = [(n1, n2) for n1, n2 in network if n1 == node or n2 == node]
        return edges
    elif isinstance(network, dict):
        return network.get(node, set())
    else:
        raise ValueError("Network must be an edge list (list) or neighbour list (dict).")

# Function 5: Compute degree statistics
def get_degree_statistics(neighbour_list):
    if not neighbour_list:
        return (0, 0, 0.0, 0)
    degrees = [len(neighbors) for neighbors in neighbour_list.values()]
    max_degree = max(degrees)
    min_degree = min(degrees)
    avg_degree = sum(degrees) / len(degrees)
    degree_counts = {}
    for degree in degrees:
        degree_counts[degree] = degree_counts.get(degree, 0) + 1
    most_common_degree = max(degree_counts.items(), key=lambda x: x[1])[0]
    return (max_degree, min_degree, avg_degree, most_common_degree)

# Function 6: Compute clustering coefficient
def get_clustering_coefficient(*, network, node):
    if node not in network or len(network[node]) < 2:
        return 0.0
    neighbors = network[node]
    possible_links = len(neighbors) * (len(neighbors) - 1) / 2
    actual_links = sum(1 for neighbor in neighbors for other in neighbors if other in network[neighbor]) / 2
    return actual_links / possible_links