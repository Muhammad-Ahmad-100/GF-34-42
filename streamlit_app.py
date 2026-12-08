"""GF-39: Streamlit dashboard for exported routes; includes labeled synthetic demo."""
import json
import networkx as nx
import streamlit as st
import streamlit.components.v1 as components
from map import build_map


def demo_data():
    # Illustrative coordinates and metrics, NOT real roads or algorithm runs.
    nodes = {'a':[33.70,73.04], 'i':[33.68,73.06], 'h':[33.66,73.08], 'b':[33.69,73.04], 'c':[33.67,73.08]}
    paths = {'ACO':['a','b','i','h'], 'PSO':['a','i','c','h'], 'Dijkstra':['a','i','h'], 'A*':['a','i','h']}
    return {'nodes':nodes, 'edges':[[u,v] for p in paths.values() for u,v in zip(p,p[1:])], 'scenarios':[{'id':'Synthetic incident 1','start':'a','incident':'i','hospital':'h','routes':{name:{'route':p,'travel_time':None,'path_length':None,'runtime':None,'rerouting_time':None} for name,p in paths.items()}}]}


def make_graph(data):
    graph = nx.DiGraph()
    for node,(lat,lon) in data['nodes'].items():
        graph.add_node(str(node), y=lat,x=lon)
    for u,v in data['edges']:
        if str(u) not in graph or str(v) not in graph:
            raise ValueError('Edge references unknown node')
        graph.add_edge(str(u),str(v))
    return graph


def main():
    st.set_page_config(page_title='Ambulance Route Optimization',layout='wide')
    st.title('Ambulance Route Optimization')
    st.caption('Group F | Evaluation and Visualization')
    uploaded = st.file_uploader('Upload integrated route results (JSON)',type=['json'])
    try:
        data = json.load(uploaded) if uploaded else demo_data()
        if uploaded is None:
            st.warning('Synthetic demonstration only: paths are illustrative, not algorithm outputs or verified roads. Metrics are unavailable.')
        graph = make_graph(data)
        scenarios = data['scenarios']
        scenario = st.selectbox('Emergency scenario', scenarios, format_func=lambda s:s['id'])
        name = st.selectbox('Routing algorithm',list(scenario['routes']))
        record = scenario['routes'][name]
        route = record.get('route') or []
        st.write('Route available' if route else 'No route found')
        cols = st.columns(4)
        for col,(key,label,unit) in zip(cols,[('travel_time','Travel time','s'),('path_length','Path length','m'),('runtime','Runtime','s'),('rerouting_time','Rerouting time','s')]):
            value = record.get(key)
            col.metric(label, 'N/A' if value is None else f'{float(value):.3f} {unit}')
        show_all = st.checkbox('Compare all available routes')
        selected = scenario['routes'] if show_all else {name:record}
        routes = {k:[str(n) for n in (v.get('route') or [])] for k,v in selected.items()}
        fmap = build_map(graph,routes,*[str(scenario[k]) for k in ('start','incident','hospital')])
        html = fmap.get_root().render()
        components.html(html,height=550)
        st.download_button('Save route map',html,'routes.html','text/html')
    except (ValueError,KeyError,TypeError,IndexError) as error:
        st.error(f'Invalid route data: {error}')

if __name__ == '__main__':
    main()
