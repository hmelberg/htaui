import anvil.facebook.auth
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.users
import anvil.server

# This is a server module. It runs on the Anvil server,
# rather than in the user's browser.
#
# To allow anvil.server.call() to call functions here, we mark
# them with @anvil.server.callable.
# Here is an example - you can replace it with your own:
#
# @anvil.server.callable
# def say_hello(name):
#   print("Hello, " + name + "!")
#   return 42
#

#import statsmodels.api as sm
import networkx as nx
import matplotlib.pyplot as plt
import anvil.mpl_util


import anvil.media


import numpy as np
import matplotlib.pyplot as plt
from graphviz import Digraph
import graphviz as gv
#from graphviz import draw_graph
from io import BytesIO
import io

from networkx.drawing.nx_pydot import write_dot




def graph2nx(nodes=None, edges=None, node_data=None, edge_data=None, graph_data=None):
  G.add_edges_from = [(edge[0], edge[1], edge_data[edge]) for edge in edge.keys()]
  return G
                       
  



def write_media(fig):
  data = BytesIO()

  # ... do something that writes to 'data' as a file here ...
  # For example:
  data.write("foo")

  # Now reset the stream so you can read from it:
  data.seek(0)

  return anvil.BlobMedia("image/png", data.read(), name="my_file.png")



#with io.BytesIO() as output:
#    image.save(output, format="GIF")
#    contents = output.getvalue()

@anvil.server.callable
def draw_graph(G=None):
  if not G:
    G = nx.petersen_graph()
  plt.subplot(121)
  nx.draw(G, with_labels=True, font_weight='bold')
  plt.subplot(122)
  #nx.draw_shell(G, nlist=[range(5, 10), range(5)], with_labels=True, font_weight='bold')
  nx.write_dot(G,'graph.dot')
  
  return anvil.mpl_util.plot_image()

@anvil.server.callable
def to_nx(nodes=None, edges=None, node_data=None, 
            edge_data=None, graph_data=None, orientation='horizontal',
           label='p'):


  nx_graph=nx.Graph()

  for edge, content in edges.items():
    start_node, end_node = edge.split(',')
    start_node_name, end_node_name = content['name'].split(' to ')
    nx_graph.add_edge(start_node, end_node)
#     if edge_data:
#       if edge in edge_data:
#         if label in edge_data[edge]:
#           label_text=edge_data[edge][label]
  return nx_graph

#   root
#     umbrella
#         rain
#         sun
#     no umbrella
#         rain
#         sun


@anvil.server.callable
def drawdag(nodes=None, edges=None, node_data=None, 
            edge_data=None, graph_data=None, orientation='horizontal',
           label='p'):


# https://llimllib.github.io/pymag-trees/

  dot = Digraph(format='png')
  #for node in nodes.keys():
  #  dot.node(node, nodes[node]['name'])
  if orientation=='horizontal':
    dot.attr(rankdir='LR')
  #dot.attr(splines="ortho")
  for edge, content in edges.items():
    start_node, end_node = edge.split(',')
    start_node_name, end_node_name = content['name'].split(' to ')
    label_text=None
    if edge_data:
      if edge in edge_data:
        if label in edge_data[edge]:
          label_text=edge_data[edge][label]
    #dot.attr(fontsize=10)
    dot.edge(start_node, end_node, label=label_text)
    #dot.attr(fontsize=18)
    dot.node(start_node, start_node_name)
    dot.node(end_node, end_node_name)

  data = BytesIO()
  data.write(dot.pipe())
  data.seek(0)
  

  return anvil.BlobMedia("image/png", data.read(), name="image.png")




@anvil.server.callable
def get_coordinates(edges=None, orientation='horizontal'):


# https://llimllib.github.io/pymag-trees/

  dot = Digraph(format='png')
  #for node in nodes.keys():
  #  dot.node(node, nodes[node]['name'])
  if orientation=='horizontal':
    dot.attr(rankdir='LR')
  #dot.attr(splines="ortho")
  for edge, content in edges.items():
    start_node, end_node = edge.split(',')
    start_node_name, end_node_name = content['name'].split(' to ')
    dot.edge(start_node, end_node)
    dot.node(start_node, start_node_name)
    dot.node(end_node, end_node_name)

    dot.render()
    
  G = nx.Graph(dot)
  pos = nx.graphviz_layout(G)
  print(G)
  #n_france = gv.findnode(dot, "node 1")
  #pos = gv.getv(n_france, "pos")
  #print('pos', pos)

  return pos
  
# f = Digraph('finite_state_machine', filename='fsm.gv')
# f.attr(rankdir='LR', size='8,5')

# f.attr('node', shape='doublecircle')
# f.node('LR_0')
# f.node('LR_3')
# f.node('LR_4')
# f.node('LR_8')

# f.attr('node', shape='circle')
# f.edge('LR_0', 'LR_2', label='SS(B)')
# f.edge('LR_0', 'LR_1', label='SS(S)')
# f.edge('LR_1', 'LR_3', label='S($end)')
# f.edge('LR_2', 'LR_6', label='SS(b)')
# f.edge('LR_2', 'LR_5', label='SS(a)')
# f.edge('LR_2', 'LR_4', label='S(A)')
# f.edge('LR_5', 'LR_7', label='S(b)')
# f.edge('LR_5', 'LR_5', label='S(a)')
# f.edge('LR_6', 'LR_6', label='S(b)')
# f.edge('LR_6', 'LR_5', label='S(a)')
# f.edge('LR_7', 'LR_8', label='S(b)')
# f.edge('LR_7', 'LR_5', label='S(a)')
# f.edge('LR_8', 'LR_6', label='S(b)')
# f.edge('LR_8', 'LR_5', label='S(a)')

# f.view()

