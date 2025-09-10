import time
import networkx as nx
import matplotlib.pyplot as plt

def input_topology():
    # Fixed sample topology (no manual input needed)
    nodes = ["1", "2", "3", "4"]
    edges = [
        ("1", "2", 2),
        ("2", "3", 4),
        ("3", "4", 1),
        ("4", "1", 7),
        ("1", "3", 3)
    ]
    return nodes, edges

def build_graph(nodes, edges):
    G = nx.Graph()
    G.add_nodes_from(nodes)
    for src, dst, w in edges:
        G.add_edge(src, dst, weight=w)
    return G

def distance_vector_routing(G):
    tables = {node: {n: (float('inf'), None) for n in G.nodes} for node in G.nodes}
    for node in G.nodes:
        tables[node][node] = (0, node)
        for neighbor in G.neighbors(node):
            tables[node][neighbor] = (G[node][neighbor]['weight'], neighbor)
    converged = False
    updates = 0
    start = time.time()
    rounds = 0
    while not converged:
        converged = True
        rounds += 1
        for node in G.nodes:
            for neighbor in G.neighbors(node):
                for dest in G.nodes:
                    cost = tables[node][neighbor][0] + tables[neighbor][dest][0]
                    if cost < tables[node][dest][0]:
                        tables[node][dest] = (cost, neighbor)
                        converged = False
                        updates += 1
    end = time.time()
    return tables, end - start, updates, rounds

def link_state_routing(G):
    tables = {}
    start = time.time()
    updates = 0
    for node in G.nodes:
        length, path = nx.single_source_dijkstra(G, node)
        tables[node] = {dst: (length[dst], path[dst][1] if len(path[dst]) > 1 else node) for dst in G.nodes}
        updates += len(G.nodes) - 1
    end = time.time()
    return tables, end - start, updates, 1

def print_tables(tables, algo):
    result = [f"\nRouting tables for {algo}:"]
    for node, table in tables.items():
        result.append(f"Node {node}:")
        for dest, (cost, next_hop) in table.items():
            result.append(f"  to {dest}: cost={cost}, next_hop={next_hop}")
    return "\n".join(result)

def plot_graph(G):
    pos = nx.spring_layout(G)
    nx.draw(G, pos, with_labels=True, node_color='lightblue')
    labels = nx.get_edge_attributes(G, 'weight')
    nx.draw_networkx_edge_labels(G, pos, edge_labels=labels)
    plt.savefig("network_topology.png")
    plt.close()

def main():
    nodes, edges = input_topology()
    G = build_graph(nodes, edges)
    plot_graph(G)

    dv_tables, dv_time, dv_updates, dv_rounds = distance_vector_routing(G)
    ls_tables, ls_time, ls_updates, ls_rounds = link_state_routing(G)

    # Prepare results
    dv_output = print_tables(dv_tables, "Distance Vector")
    ls_output = print_tables(ls_tables, "Link State")

    performance_metrics = (
        f"\nPerformance Metrics:\n"
        f"Distance Vector: Convergence Time={dv_time:.4f}s, Updates={dv_updates}, Rounds={dv_rounds}\n"
        f"Link State:      Convergence Time={ls_time:.4f}s, Updates={ls_updates}, Rounds={ls_rounds}\n"
    )

    final_output = (
        "Routing Simulation Results\n"
        "==========================\n\n"
        + dv_output + "\n\n"
        + ls_output + "\n\n"
        + performance_metrics
    )

    # Print on terminal
    print(final_output)

    # Save to file
    with open("routing_results.txt", "w") as f:
        f.write(final_output)

if __name__ == "__main__":
    main()
