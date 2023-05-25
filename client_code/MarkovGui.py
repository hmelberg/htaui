from ._anvil_designer import MarkovGuiTemplate
from anvil import *
import plotly.graph_objs as go
import anvil.server
import anvil.facebook.auth
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.users


from collections import defaultdict
import math
from datetime import datetime, timedelta
import random
import time

import decision
import markov

# colors
color_node = "#838b8b"
color_edge = "#bebebe" # "#c1cdcd"
color_selected = "#00BFFF"
color_unfocus = '#000000' # black text
color_focus = '#00BFFF' # blue
color_text = '#000000' # black 

distributions=[('Distribution', 'Parameters()'),
  ('beta', 'beta(a, b)'),
  ('gamma', 'gamma(shape, scale'),
  ('normal', 'normal(loc, scale)'),
  ('triangular', 'triangular(left, mode, right)'),
  ('uniform', 'uniform(low, high)'),
  ('binomial', 'binomial(n, p)'),
  ('chisquare', 'chisquare(df)'),
  ('choice', 'choice(items_list, replace_bool, p_list)'),
  ('dirichlet', 'dirichlet(alpha)'),
  ('exponential', 'exponential(scale)'),
  ('f', 'f(dfnum, dfden)'),
  ('geometric', 'geometric(p)'),
  ('gumbel', 'gumbel(loc, scale)'),
  ('hypergeometric', 'hypergeometric(ngood, nbad, nsample)'),
  ('laplace', 'laplace(loc, scale)'),
  ('logistic', 'logistic(loc, scale)'),
  ('lognormal', 'lognormal(mean, sigma)'),
  ('logseries', 'logseries(p)'),
  ('multinomial', 'multinomial(n, pvals)'),
  ('pareto', 'pareto(a)'),
  ('poisson', 'poisson(lam)'),
  ('power', 'power(a)'),
  ('rand', 'rand(a_list)'),
  ('randint', 'randint(low, high)'),
  ('randn', 'randn(a_list)'),
  ('random', 'random_sample()'),
  ('ranf', 'random_sample()'),
  ('rayleigh', 'rayleigh(scale)'),
  ('sample', 'random_sample()'),
  ('vonmises', 'vonmises(mu, kappa)'),
  ('wald', 'wald(mean, scale)'),
  ('weibull', 'weibull(a)'),
  ('zipf', 'zipf(a)')]


distributions=[('Distribution', 'Parameters()'),
  ('beta', 'beta(a, b)'),
  ('gamma', 'gamma(shape, scale'),
  ('normal', 'normal(loc, scale)'),
  ('triangular', 'triangular(left, mode, right)'),
  ('uniform', 'uniform(low, high)'),
  ('exponential', 'exponential(scale)'),
  ('lognormal', 'lognormal(mean, sigma)'),
  ('logseries', 'logseries(p)'),
  ('multinomial', 'multinomial(n, pvals)'),
  ('pareto', 'pareto(a)'),
  ('weibull', 'weibull(a)')]

class MarkovGui(MarkovGuiTemplate):
  def __init__(self, model_id=None, **properties):
    self.init_components(**properties)
    
    self.down_x=None
    self.down_y=None
    self.down_node=None
    self.down_edge = None
    self.down_time=datetime.utcnow()
    
    self.down_time_previous = None
    self.down_down_delta_time=None

    self.down_object=None
    
    self.down_x_previous=None
    self.down_y_previous=None
    self.down_node_previous=None 
    self.down_time_previous=None
    
    self.up_x=None
    self.up_y=None
    self.up_node=None
    self_up_edge=None
    self.up_time=None
    self.up_object=None
    
    self.node = defaultdict(dict)
    self.edge = defaultdict(dict)
    
    self.node_data = defaultdict(dict)
    self.edge_data = defaultdict(dict)
    self.graph_data = defaultdict(dict)
    
    self.node_data_num = defaultdict(defaultdict)
    self.edge_data_num = defaultdict(defaultdict)
    self.graph_data_num = defaultdict(defaultdict)
    
    self.graph_data['meta']['category']='markov'
    
    self.attrs_content={}
    
    self.distribution_drop_down.items = distributions
    
    self.zoom=1
    self.radius=20
    self.graph.font = "44px sans-serif"
    self.graph.font_size_node_name = "12px sans-serif"

   

    self.mouse_left_button='up' 
    self.mouse_x=None
    self.mouse_y=None
    
    self.cooperation=False
    
    self.model_name = None
    self.model_version = None 
    self.model_id = None
    
    user = anvil.users.get_user()
    self.user_name = user['email']
    
    
    self.parent_nodes=None 
    self.node_children_nodes=None
    self.root_node='root'
    self.end_nodes=None
    
  
    if model_id:
      self.load_click(model_id=model_id)
    else:  
        model=self.pack_model()
        self.model_name='No name, not saved'    
        self.model_version = 'No version description'    
        text = self.model_version
        self.model_versions_dd.items = [(text, self.model_id)]

    
    models = anvil.server.call('get_models', user=self.user_name, category='markov')
    
   
    models.append('No name, not saved')
    self.model_name_dd.items=models
    self.model_name_dd.selected_value=self.model_name

    self.redraw_graph()
    self.icer_name_dd.items=models
    self.redraw_graph()
      
  def pack_model(self):
    model={}
    model['nodes']=self.node
    model['edges']=self.edge
    model['node_data']=self.node_data
    model['edge_data']=self.edge_data
    model['graph_data']=self.graph_data
    return model 
 
  def assign_relations(self):
    parents={}
    children={}
    
    for edge in self.edge.keys():
      start_node, end_node = edge.split(',')
      if start_node in children:
        children[start_node].append(end_node)
      else:
        children[start_node]=[end_node]
      
      if end_node in parents:
        parents[end_node].append(start_node)
      else:
        parents[end_node]=[start_node]
#       if start_node!=end_node:
#         parent[end_node]= start_node
    
    nodes = self.nodes
    
    end_nodes = [node for node in nodes if node not in parent.values()]
    root_node = list(set(children.keys()) - set(parent.keys()))[0]

    self.parent_node=parent
    self.children_nodes=children
    self.root_node=root_node
    self.end_nodes=end_nodes
    
  def xy(self, node):
    return (self.node[node]['x'], self.node[node]['y'])
  
  def x(self, node):
    return self.node[node]['x']
  
  def y(self, node):
    return self.node[node]['y'] 
  
  def edge_xyxy(self, edge):
    xyxy = (self.x(edge[0]), self.y(edge[0]),self.x(edge[1]), self.y(edge[1]))
    
  def node_under_mouse(self,x,y):
    answer='air'
    if self.node:
      distance= [((x - self.x(node))**2) + ((y-self.y(node))**2) for node in self.node.keys()]
      
      if min(distance)<self.radius*self.radius:
          closest =  distance.index(min(distance))
          answer=self.node.keys()[closest]
    return answer
  
  def edge_under_mouse(self,x,y):
    answer='no'
    for edge in self.edge.keys():
      # edge from one node to another
      start_node, end_node = edge.split(',')
      if start_node != end_node:
        x1, y1 = self.xy(start_node)
        x2, y2 = self.xy(end_node)
        distance = DistancePointLine(x ,y, x1, y1, x2, y2)
        #maybe better to check all and find minimum before breaking out (on todolist)
        if distance<10:
          answer=edge
          # check if it is a bidirectional edge
          # if so, select the edge based on closeness to arrow
          start_node1, end_node1 = edge.split(',')
          for edge in self.edge.keys():
            start_node2, end_node2 = edge.split(',')
            #arrows in both directions?
            if (start_node2==end_node1) and (end_node2==start_node1):
              distance1 = ((x - self.x(end_node1))**2) + ((y-self.y(end_node1))**2)
              distance2 = ((x - self.x(end_node2))**2) + ((y-self.y(end_node2))**2)
              if distance2<distance1:
                answer=edge
              break
          break
      # edge from a node to itself
      elif start_node==end_node:
        edge_x, edge_y = self.xy(start_node)
        edge_x=edge_x+self.radius-(self.radius/4)
        edge_y=edge_y-self.radius+(self.radius/4)
        r=self.radius/2
        distance=(x - edge_x)**2 + (y-edge_y)**2
        distance=math.sqrt(distance)
        if distance<self.radius/2:
          answer=edge
          #print('clicked on self-edge')
          break
    return answer
  
  def graph_mouse_down(self, x, y, button, **event_args):
    self.mouse_left_button='down'
    self.down_time_previous=self.down_time
    self.down_time=datetime.utcnow()
    self.down_down_delta_time= (self.down_time - self.down_time_previous).microseconds
    
    self.down_node_previous = self.down_node
   
    self.down_node=self.node_under_mouse(x, y)
    
    # nodes take precedence over edges if hit both
    if self.down_node!='air':
      self.down_object='node'
    else:
      self.down_edge=self.edge_under_mouse(x,y)
      if self.down_edge=='no':
        self.down_object='air'
      else:
        self.down_object='edge'

    self.down_x_previous=self.down_x
    self.down_y_previous=self.down_y

    self.down_x=x
    self.down_y=y
      
  
  def graph_mouse_up(self, x, y, button, **event_args):
    self.mouse_left_button='up'
    self.up_time = datetime.utcnow()
    down_up_delta_time = (self.up_time - self.down_time).microseconds
    
    if self.down_time_previous:
      down_previous_up_delta_time = (self.up_time - self.down_time_previous).microseconds
    
    up_node=self.node_under_mouse(x,y)
    self.up_node=up_node
    
    up_edge=self.edge_under_mouse(x,y)
    self.up_edge=up_edge
    
    up_x=x
    up_y=y
   
    self.up_x=x
    self.up_y=y
    
    moved=(self.down_x-up_x)**2+(self.down_y-up_y)**2
    
    # clicked on edge
    if self.down_object=='edge' and (down_up_delta_time<500000):
      
      #self.node_dropdown.border=color_unfocus
      #self.make_attrs_gui()
      self.edge_dropdown.selected_value=self.down_edge
      self.make_attrs_gui()
      self.object_name.placeholder = self.edge[self.down_edge]['name']

      self.redraw_graph()
      self.draw_edge(self.down_edge, fill_color=color_selected)
       
    # double click --> create new node
    elif (self.down_node=='air') and (self.up_node=='air') and (self.down_down_delta_time<200000) and (moved<4):

    # if both click and release in air w/o moving (close in time and space), then create a new node
#     elif (self.down_node=='air') and (up_node=="air") and (moved<4) and (down_up_delta_time<200000):
      i=len(self.node)+1
      node_id = 'node ' + str(i)
      while node_id in self.node.keys():
        node_id = 'node ' + str(i)
        i=i+1
      self.node[node_id]={}  
      self.node[node_id]['x']=self.up_x
      self.node[node_id]['y']=self.up_y

      
      self.node[node_id]['name']=node_id
     
      self.fill_node_dd()
      self.node_dropdown.selected_value = node_id
      self.object_name.text=''
      self.object_name.placeholder=self.node[node_id]['name']
      
      self.down_node=node_id
      self.down_object='node'
      self.object_name.focus()
      self.redraw_graph()
      #self.draw_circle(self.node[node_id]['x'], self.node[node_id]['y'], r=self.radius, fill_color=color_selected)
      self.draw_node(self.down_node, r=self.radius, fill_color=color_selected)

      if self.cooperation:
        self.save_click()
    
    # select node - then select what to do with it
    elif (self.down_node!='air') and (self.up_node!='air') and (moved<4) and (self.down_node==self.up_node) and (down_up_delta_time<500000):
      self.node_dropdown.selected_value = self.down_node
      self.make_attrs_gui()
      self.object_name.placeholder=self.node[self.down_node]['name']
      self.object_name.focus()
      x, y = self.xy(self.down_node)
      self.redraw_graph()
      self.draw_node(self.down_node, fill_color =color_selected )
      #print('selected', x, y,self.down_node)
    
#     # long click on same node is delete (ask for confirmation?)
#     elif (self.down_node!='air') and (self.up_node==self.down_node) and (moved<6) and (down_up_delta_time>500000):
#       #print('delete')
#       self.delete_node_click()
#       if self.cooperation:
#         self.save_click()
      
#     # long click on same edge is delete (ask for confirmation?)
#     elif (self.down_edge!='air') and (moved<6) and (down_up_delta_time>500000):
#       #print('delete')
#       self.delete_edge_click()
#       if self.cooperation:
#         self.save_click()
        
    # create self reference
    # click on node, move 
    elif (self.down_node!='air') and (moved>10) and (self.down_node==self.up_node):
      #print('self reference', x, y,self.down_node)
      self.draw_self_reference(self.down_node)
      edge_id= self.down_node +','+ self.down_node
      self.edge[edge_id]={}
      node_name = self.node[self.down_node]['name']
      edge_name = node_name + ' to ' + node_name
      self.edge[edge_id]['name'] = edge_name
      self.edge[edge_id]['start_node'] = self.down_node
      self.edge[edge_id]['end_node'] = self.down_node
      self.edge[edge_id]['start_node_name'] = node_name
      self.edge[edge_id]['end_node_name'] = node_name
      
      self.fill_edge_dd()
      self.edge_dropdown.selected_value = edge_id      
      
      self.redraw_graph()
      
    #panning
    elif (self.down_node=='air') and (up_node =="air") and (moved>50):
      delta_x=up_x-self.down_x
      delta_y=up_y-self.down_y
      for node in self.node.keys():
        self.node[node]['x'] = self.node[node]['x']+delta_x
        self.node[node]['y'] = self.node[node]['y']+delta_y 
      self.redraw_graph()
    
    # create edge (click on node and release on node)
    elif (self.down_node!='air') and (self.up_node !='air') and (self.down_node != up_node):
      edge_id= self.down_node + ',' + self.up_node
      self.edge[edge_id]={}
      down_node_name = self.node[self.down_node]['name']
      up_node_name = self.node[self.up_node]['name']
      edge_name = down_node_name + ' to ' + up_node_name
      #todo: confusing: ditinguish bettern betweed id and name, see above, name is id of nodes, here name is name
      self.edge[edge_id]['name'] = edge_name 
      self.edge[edge_id]['start_node'] = self.down_node
      self.edge[edge_id]['end_node'] = self.up_node
      self.edge[edge_id]['start_node_name'] = down_node_name
      self.edge[edge_id]['end_node_name'] = up_node_name
      
      self.fill_edge_dd()
      self.edge_dropdown.selected_value = edge_id   
      
      self.redraw_graph()
      
      if self.cooperation:
        self.save_click() 
    
    # if let go in free space, move node (and its edges ... or maybe just not allow node moving?)
    elif (self.down_node !='air') and (up_node=='air'):
      self.node[self.down_node]['x'] = up_x
      self.node[self.down_node]['y'] = up_y
      self.redraw_graph()
    
  def draw_circle(self, x,y,r=20, fill_color = color_node):
    c = self.graph
    c.begin_path()
    c.arc(x, y, r, 0, 2 * 3.1418)
    c.close_path()
    c.stroke_style = fill_color
    c.line_width = 5
    c.fill_style = fill_color
    c.fill()
    c.stroke()
    
    
  def draw_node(self, node, r=None, fill_color=color_node):
    if r:
      r=r
    else:
      r=self.radius
    
    x, y = self.xy(node)
    c = self.graph
    c.begin_path()
    c.arc(x, y, r, 0, 2 * 3.1418)
    c.close_path()
    c.stroke_style = color_node
    c.line_width = 5
    c.fill_style = fill_color
    c.fill()
    c.stroke()
    
    
    label = self.node[node]['name']
    length = c.measure_text(label)
#     x=x-int(length)
    #print('drawing node', label, length, x)
#     y = y + self.radius/2
#     c.scale(2, 2)
#     c.fill_style=color_text
#     c.fill_text(label, x/2, y/2)
#     c.scale(0.5,0.5)
    x=x-int(length/2)
    #y = y + self.radius
    c.fill_style=color_text
    c.font = self.graph.font_size_node_name
    c.fill_text(label, x, y)
  
  
  def draw_line(self, x1, y1, x2, y2, direction=1, fill_color=color_edge):
    
    angle = math.atan2(y2-y1,x2-x1)
    headlen=10
    
    c = self.graph
    c.begin_path()
    c.move_to(x1,y1)
    c.line_to(x2,y2)
    c.move_to(x2,y2)
    c.line_to(x2-headlen*math.cos(angle-math.pi/6),y2-headlen*math.sin(angle-math.pi/6))
    c.move_to(x2,y2)
    c.line_to(x2-headlen*math.cos(angle+math.pi/6),y2-headlen*math.sin(angle+math.pi/6))
    c.close_path()

    c.stroke_style = fill_color
    c.line_width = 2
    c.fill_style = fill_color

    c.fill()
    c.stroke()
  
  
  def draw_self_reference(self, node, r = 5, color=color_edge):
    x, y = self.xy(node)
    x=x+self.radius-(self.radius/4)
    y=y-self.radius+(self.radius/4)
    r=self.radius/2
          
    c = self.graph
    c.begin_path()
    c.arc(x, y, r, 1 *3.1418 , 0.5 * 3.1418)
    
    # todo:try to draw arrow
    # one end of self-reference circle
#     x=x-self.radius-(self.radius/3)
#     #y=y+self.radius-(self.radius/3)
    
#     angle=1*3.1418
#     headlen=5
#     c.line_to(x-headlen*math.cos(angle-math.pi/6),y-headlen*math.sin(angle-math.pi/6))
#     c.move_to(x,y)
#     c.line_to(x-headlen*math.cos(angle+math.pi/6),y-headlen*math.sin(angle+math.pi/6))
#     #c.close_path()
    c.stroke_style = color
    c.line_width = 2
    #c.fill_style = fill_color
    #c.fill()
    c.stroke()
      
  
  def draw_edge_from_to(self, start_node, end_node):
    x1, y1 = self.xy(start_node)
    x2, y2 = self.xy(end_node)   
    self.draw_line(x1,y1, x2, y2)
  
  def draw_edge(self, edge, fill_color=color_edge):
    start_node, end_node = edge.split(',')
    x1, y1 = self.xy(start_node)
    x2, y2 = self.xy(end_node)

# https://www.geeksforgeeks.org/find-points-at-a-given-distance-on-a-line-of-given-slope/

    if start_node==end_node:
      self.draw_self_reference(start_node, color=fill_color) 
    else:
      # arrow should stop outside edge, not inside centre of circle
      dy=y2-y1
      dx=x2-x1
      center_length = math.sqrt(dy**2 + dx**2)
      edge_length = center_length - (self.radius+1)
      # nodes on same x position would get division by zero
      if x2==x1:
        b=0
        #print('b')
      else:
        b = (y2-y1)/(x2-x1)
        
      if x2>x1:
        x2 = x1+edge_length*math.sqrt(1/(1+b**2))
        x1 = x1 + self.radius*math.sqrt(1/(1+b**2))
      if x2<x1:
        x2 = x1-edge_length*math.sqrt(1/(1+b**2))
        x1 = x1 - self.radius*math.sqrt(1/(1+b**2))
      
      if (y2>y1) and (x2>x1):
        y2 = y1+edge_length*b*math.sqrt(1/(1+b**2))
        y1 = y1 + self.radius*b*math.sqrt(1/(1+b**2))

      elif (y2>y1) and (x2<x1):
        y2 = y1-edge_length*b*math.sqrt(1/(1+b**2))
        y1 = y1 - self.radius*b*math.sqrt(1/(1+b**2))

      elif (y2<y1) and (x2>x1):
        y2 = y1+edge_length*b*math.sqrt(1/(1+b**2))
        y1 = y1 + self.radius*b*math.sqrt(1/(1+b**2))
      
      elif (y1<y2) and (x1==x2):
        y1 = y1 + self.radius
        y2 = y2 - self.radius
        #print('hei')
      
      elif (y1>y2) and (x1==x2):
        y1 = y1 - self.radius
        y2 = y2 + self.radius

      else:
        y2=y1-edge_length*b*math.sqrt(1/(1+b**2))
        y1 = y1 - self.radius*b*math.sqrt(1/(1+b**2))

      self.draw_line(x1,y1, x2, y2, fill_color=fill_color) 
  
  def redraw_graph(self):
    c = self.graph
    c.begin_path()
    c.clear_rect(0,0,c.get_width(),c.get_height())
    c.close_path()
    
    for edge in self.edge.keys():
      self.draw_edge(edge)
    
    for node in self.node.keys():
      self.draw_node(node)
   

  
  def graph_mouse_move(self, x, y, **event_args):
    node = self.node_under_mouse(x, y)
    if node=='air':
      self.graph.tooltip=None
      #self.tooltip=str(x) + ',' + str(y)
    else:
      text= self.node[node]['name'] 
      if 'p' in self.node_data[node]:
        text = text + ' ' +self.node_data[node]['p']
      
      self.graph.tooltip=text
      #self.tooltip=str(x) + ',' + str(y)


  def update_attributes_click(self, **event_args):
    if self.down_object=='edge':
      for attr, content in self.attrs_content.items():
            self.edge_data[self.down_edge][attr]=content.text
    elif self.down_object=='node':
      for attr, content in self.attrs_content.items():
            self.node_data[self.down_node][attr]=content.text
    elif self.down_object=='model':
      for attr, content in self.attrs_content.items():
            self.graph_data['model_attrs'][attr]=content.text
    elif self.down_object=='version':
      for attr, content in self.attrs_content.items():
            self.graph_data['version_attrs'][attr]=content.text

        
  def make_attrs_gui(self):
    attrs_name={}
    attrs_content={}
    node=self.node_dropdown.selected_value
    self.attr_grid.clear()
    i=0

    if self.down_object=='edge':
      attrdict = self.edge_data[self.down_edge]
    elif self.down_object =='node':
      attrdict = self.node_data[self.down_node]
    elif self.down_object == 'model':
      attrdict = self.graph_data['model_attrs']
    elif self.down_object == 'version':
      attrdict = self.graph_data['version_attrs']
    
    for attr, content in attrdict.items():
      attrs_name[attr] = Label(text=attr)
      attrs_content[attr] = TextBox(text=str(content))
      row = chr(65+i)
      i=i+1
      self.attr_grid.add_component(attrs_name[attr], row=row, col_xs=0, width_xs=2)
      self.attr_grid.add_component(attrs_content[attr], row=row, col_xs=3, width_xs=8)
      attrs_content[attr].set_event_handler("pressed_enter", self.update_attributes_click)
    self.attrs_content=attrs_content
        
  def node_dropdown_change(self, **event_args):
    self.down_object='node'
    self.node_dropdown.foreground = color_focus
    self.edge_dropdown.foreground = color_unfocus
    self.down_node=self.node_dropdown.selected_value
    self.object_name.placeholder=self.down_node
    self.redraw_graph()
    self.draw_node(self.down_node, fill_color=color_selected)
    self.make_attrs_gui()

  def add_attribute_click(self, **event_args):
    if self.down_object=='edge':
      self.edge_data[self.down_edge][self.node_attribute_name.text]=self.node_attribute_value.text
    elif self.down_object=='node':
      self.node_data[self.down_node][self.node_attribute_name.text]=self.node_attribute_value.text
    self.node_attribute_value.text=None       
    self.make_attrs_gui()

    
  def delete_node_click(self, **event_args):
    del self.node[self.down_node]
    # remove all edges that point to or from the deleted node
    self.edge = {edge_id:attrs for edge_id, attrs in self.edge.items() if self.down_node not in edge_id}
    self.fill_node_edge_dd()
    self.redraw_graph()

  def fill_node_dd(self):
    self.node_dropdown.items =[(content['name'], node) for node, content in self.node.items()]
       
  def fill_edge_dd(self):
    self.edge_dropdown.items =[(content['name'], edge) for edge, content in self.edge.items()]
  
  def fill_node_edge_dd(self):
    self.node_dropdown.items =[(content['name'], node) for node, content in self.node.items()]
    self.edge_dropdown.items =[(content['name'], edge) for edge, content in self.edge.items()]
                         
  
  def delete_edge_click(self, **event_args):
    del self.edge[self.down_edge]
    self.fill_edge_dd()
    self.redraw_graph()

  def node_attribute_value_pressed_enter(self, **event_args):
    if self.down_object=='node':
      self.node_data[self.down_node][self.node_attribute_name.text]=self.node_attribute_value.text
    elif self.down_object=='edge':
      self.edge_data[self.down_edge][self.node_attribute_name.text]=self.node_attribute_value.text
    elif self.down_object=='model':
      self.graph_data['model_attrs'][self.node_attribute_name.text]=self.node_attribute_value.text
    elif self.down_object=='version':
      self.graph_data['version_attrs'][self.node_attribute_name.text]=self.node_attribute_value.text
    self.make_attrs_gui()
    self.node_attribute_value.text=None
   

  def edge_dropdown_change(self, **event_args):
    """This method is called when an item is selected"""
    #self.node_dropdown.selected_value=None
    self.down_object='edge'
    #self.node_dropdown.foreground = color_unfocus
    #self.edge_dropdown.foreground = color_focus
    new_edge=self.edge_dropdown.selected_value
    self.make_attrs_gui()
    self.redraw_graph()
    self.draw_edge(new_edge, fill_color = color_selected)
    self.make_attrs_gui()
    self.object_name.placeholder = self.edge[new_edge]['name']
    # also set self.down_edge = ?
    # also pan (move) canvas to object if it is outside current view
  
  def zoom_in_click(self, **event_args):
      z=-0.1  
      for node in self.node.keys():
        self.node[node]['x'] = (1+z)*self.node[node]['x'] -(z*self.down_x) 
        self.node[node]['y'] = (1+z)*self.node[node]['y'] -(z*self.down_y) 
      
      # approximately ok, but maybe not ok enough
      self.radius=self.radius*(1+z)
      self.redraw_graph()

  def zoom_out_click(self, **event_args):
      z=0.1 
      for node in self.node.keys():
        self.node[node]['x'] = (1+z)*self.node[node]['x'] -(z*self.down_x) 
        self.node[node]['y'] = (1+z)*self.node[node]['y'] -(z*self.down_y)
     
    # approximately ok, but maybe not ok enough
      self.radius=self.radius*(1+z)
      self.redraw_graph()
  

  def object_name_pressed_enter(self, **event_args):
    """
    renames selected object
    """
    if self.down_object=='edge':
      #nid = self.edge_dropdown.selected_value
      nid = self.down_edge
#       print(nid)
      new_name = self.object_name.text
      self.edge[nid]['name'] = self.object_name.text
      self.object_name.text=''
      self.object_name.placeholder=new_name
      items=[ (self.edge[edge_id]['name'], edge_id) for edge_id in self.edge.keys()] # maybe possible to just append?
      self.edge_dropdown.items=items
      self.edge_dropdown.selected_value=nid
      
    elif self.down_object=='node':
      nid = self.down_node
      #nid = self.node_dropdown.selected_value
      #print(nid)
      old_name = self.node[nid]['name']
      new_name = self.object_name.text
      self.node[nid]['name'] = self.object_name.text
      self.object_name.text=''
      self.object_name.placeholder=new_name
      
      
      # also rename edge names (automatically by default?)
      new_edge=defaultdict(dict)
      for edge, content in self.edge.items():
        start_name, end_name = content['name'].split(' to ')
        #print('start, end, old, new',start_name, end_name, old_name, new_name)
        if start_name==old_name:
          start_name = new_name
        if end_name==old_name:
          end_name=new_name
        new_edge_name=start_name + ' to '+end_name
        new_edge[edge]=content
        new_edge[edge]['name'] = new_edge_name
        self.edge=new_edge
        self.node_dropdown.selected_value=nid
        #self.object_name.placeholder=new_edge_name
      
    self.fill_node_edge_dd()
    self.object_name.focus()
    
    self.redraw_graph()
    if self.down_object=='node':
      self.draw_node(self.down_node, r=self.radius, fill_color=color_selected)
    elif self.down_object=='edge':
      self.draw_edge(self.down_edge, fill_color=color_selected)
    #self.object_name.visible=False
    
      
      
  def path_name(self, node_id):
    parent={}
    for node in self.edge.keys():
      start_node, end_node = node.split(',')
      if start_node!=end_node:
        parent[end_node]= start_node 
    
    #mother_id = parent[node_id]
    #mother = self.node[mother_id]['name']
      
    path=self.node[node_id]['name']
    #path_id = mother_id
    
    # yes! recursion!
    while node_id in parent:
      node_id = parent[node_id]
      node_name = self.node[node_id]['name']
      path = node_name +'.'+path
      #path_id = mother_id +'.'+path_id
      #mother_id = parent[mother_id]
      #mother = self.node[mother_id]['name']
      
    return path
      
  def graph2string_click(self, indent=4, **event_args):
    """This method is called when the button is clicked"""
    
    # maybe do not need to copy here
    node_data=self.node_data
    nodes = self.node.keys()
    
    rows=[]
    space=' '
    
    if 'default' in node_data:
        rows.append('default')
        for attr, data in node_data['default'].items():
            if attr:
                text = indent*level*space+attr+ '=' + str(data)
                rows.append(text)
    
    for node_id in self.node.keys():
        node = self.path_name(node_id)
        level=node.count('.')
        if '.' in node:
            last_name_id = node.rsplit('.',1)[1]
        else:
            last_name_id=node
            
        rows.append(indent*level*space+last_name)
        
        if node_data[node_id]:
            for attr, data in node_data[node_id].items():
                if attr:
                    text=indent*(node.count('.')+1)*space+attr+'='+data
                    rows.append(text)
    model = "\n".join(rows)
    
    self.text.text=model
    self.text.visible=True
    
    
    return model

  def string2graph_click(self, **event_args):
    text=self.text.text
    nodes_from_str, data_from_str = anvil.server.call("_str2model", text)
    #print(nodes_from_str)
    #print(data_from_str)

    edge=defaultdict(dict)
    node=defaultdict(dict)
    node_data=defaultdict(dict)
    
    for node_id in nodes_from_str:
      if '.' in node_id:
        name=node_id.split('.')[-1]
      else:
        name=node_id
      node[node_id]={}
      node[node_id]['name'] = name
      node[node_id]['x']= random.randint(30, 300)
      node[node_id]['y']= random.randint(30, 300)
      print('node', node_id, name)
    
      
      names = node_id.split('.')
      #print(names)
      #print(names[0:-1])
      
      if len(names)>1:
        for n, name in enumerate(names[0:-1]):
          start_node_id = ".".join(names[0:n+1])
          end_node_id = ".".join(names[0:n+2])
          edge_id = start_node_id + ',' + end_node_id
          edge_name= start_node_id.split('.')[-1] + ' to ' + end_node_id.split('.')[-1]
          #print('edge', edge_name, start_node_id, end_node_id)
          edge[edge_id]={}
          edge[edge_id]['name']=edge_name
    
      if node_id in data_from_str:
        node_data[node_id] = {}
        for attr, value in data_from_str[node_id].items():
          node_data[node_id][attr] = value
    
    #print(node.items())
    #print(edge)
    #print(node_data)
    
    self.node = node
    self.edge = edge
    self.node_data = node_data
    self.fill_node_edge_dd()
#     node_items = [(node[node_id]['name'], node_id) for node_id in node.keys()]
#     edge_items = [(edge[edge_id]['name'], edge_id) for edge_id in edge.keys()]
#     self.node_dropdown.items=node_items
#     self.edge_dropdown.items=edge_items
    
    self.redraw_graph()

  def pretty_graph_click(self, **event_args):
    """This method is called when the button is clicked""" 
    #G = anvil.server.call('graph2nx', nodes=self.node, edges=self.edge, node_data=self.node_data, edge_date=self.edge_data)
    img = anvil.server.call('drawdag', nodes=self.node, edges=self.edge, edge_data=self.edge_data, node_data=self.node_data, orientation='vertical')
    self.pretty_markov_graph.source=img
   
  def save_click(self,  **event_args):
      model=self.pack_model()
      anvil.server.call("save_existing_model",
                        model=model,
                        name=self.model_name, 
                        user=self.user_name,
                        version=self.model_version,
                        model_id=self.model_id,
                        category='markov')
      
  def save_as_click(self,  **event_args):
    both = FlowPanel()

    t = TextBox(placeholder="Name of model")
    v = TextBox(placeholder="Version description")
    
    both.add_component(t)
    both.add_component(v)

    c= confirm(content=both, 
               title="Enter the file information",
               buttons=[('OK', 'OK'), ('Cancel','Cancel')])
    
    if c=='OK':
      model=self.pack_model()
      self.model_name=t.text    
      self.model_version=v.text
      
      anvil.server.call("save_new_model",
                      model=model,
                      name=self.model_name, 
                      user=self.user_name,
                      version = self.model_version,
                      category='markov')
      
      self.model_name_dd.items = anvil.server.call('get_models', 
                                                 user=self.user_name,
                                                 category='markov')
      
      self.model_name_dd.selected_value = self.model_name
      
      self.model_id = anvil.server.call('get_row_id', 
                                         user=self.user_name, 
                                         model_name=self.model_name,
                                         version = self.model_version,
                                         category='markov')
      
      versions = self.model_versions_dd.items
      versions.append((self.model_version, self.model_id))
      
      self.model_versions_dd.items = versions
  
      self.model_versions_dd.selected_value = self.model_id
    
    
    
  def load_click(self, model_id=None, **event_args):
    """This method is called when the button is clicked"""
    if model_id is None:
      models = anvil.server.call('get_models', user=self.user_name, category='markov')
      t = DropDown(items=models)
      c = confirm("Select model to be loaded", content=t, buttons=[('OK', 'ok'), ('Cancel', 'cancel')])
      name=t.selected_value
      model=anvil.server.call('load_latest_row_by_name', 
                              user=self.user_name, 
                              name=name,
                              category='markov')
    else:
      model=anvil.server.call('load_row_by_id', row_id=model_id)
      
    content=model['content_dict']
    self.model_name = model['name']
    self.model_version = model['version']
    self.model_id = model.get_id()
    
    user_name = self.user_name
    model_name=self.model_name
    
    self.model_name_dd.selected_value = self.model_name
    
    versions = anvil.server.call('get_version2id_list', 
                                 user=user_name,
                                 model_name=model_name,
                                category='markov')
    
    self.model_versions_dd.items = versions

    
    
    self.node_data = defaultdict(dict)
    self.edge_data = defaultdict(dict)
    
    self.graph_data = defaultdict(dict)
    self.node = content['nodes']                                  
    self.edge = content['edges']
    self.node_data.update(content['node_data'])
    self.edge_data.update(content['edge_data'])
    self.graph_data.update(content['graph_data'])
    
    self.fill_node_edge_dd()
    self.model_versions_dd.selected_value = self.model_id
    #print('hi')
    self.redraw_graph()

    
  def front_page_click(self, **event_args):
    """This method is called when the link is clicked"""
    open_form('front')

  def distribution_drop_down_change(self, **event_args):
    self.parameter2.visible=False
    self.parameter3.visible=False
    
    parameters = self.distribution_drop_down.selected_value.split('(')[1].strip(')')
    parameters=parameters.split(',')
    self.parameter1.placeholder = parameters[0]
    self.parameter1.visible=True

    if len(parameters)>1:
      self.parameter2.placeholder = parameters[1]
      self.parameter2.visible=True
    if len(parameters)>2:
      self.parameter3.placeholder = parameters[2]
      self.parameter3.visible=True

  def parameter1_pressed_enter(self, **event_args):
    """This method is called when the user presses Enter in this text box"""
    if (self.parameter2.visible == True) and (self.parameter2.text==""):
      self.parameter2.focus
    else:
      self.create_attribute()
      
  def parameter2_pressed_enter(self, **event_args):
    """This method is called when the user presses Enter in this text box"""
    if (self.parameter3.visible == True) and (self.parameter3.text==""):
      self.parameter3.focus
    else:
      self.create_attribute()
      
  def parameter3_pressed_enter(self, **event_args):
    """This method is called when the user presses Enter in this text box"""
    self.create_attribute()
      
  def create_attribute(self):
    distribution_text = self.distribution_drop_down.selected_value.split('(')[0].strip(')')
    parameters_text = self.parameter1.text
    self.parameter1.visible=False
    self.parameter1.text=""
     
    if self.parameter2.visible == True:
      parameters_text = parameters_text + ',' + self.parameter2.text
      self.parameter2.visible=False
      self.parameter2.text=""

    if self.parameter3.visible == True:
      parameters_text = parameters_text + ',' + self.parameter3.text
      self.parameter3.visible=False
      self.parameter3.text=""

    full_text=distribution_text + '(' + parameters_text + ')'
    #print(full_text)
    self.distribution_drop_down.selected_value = "Parameters()"

    
    if self.down_object=='node':
      self.node_data[self.down_node][self.node_attribute_name.text]= full_text
    elif self.down_object=='edge':
      self.edge_data[self.down_edge][self.node_attribute_name.text]= full_text
    elif self.down_object=='model':
      self.graph_data['model_attrs'][self.node_attribute_name.text]= full_text
    elif self.down_object=='version':
      self.graph_data['version_attrs'][self.node_attribute_name.text]= full_text
      
    self.make_attrs_gui()    
    #self.distribution_drop_down.selected_value.split('(')[1].strip(')')
    #self.parameters.visible=True
    #self.distribution_doc.text=distribution[self.distribution_drop_down.selected_value]['doc']
    
    
  def pdf_graph_click(self, **event_args):
    #img = anvil.server.call('drawdag', nodes=self.node, edges=self.edge, edge_data=self.edge_data, node_data=self.node_data, orientation='vertical')
    #self.pretty_markov_graph.source=img
    img=self.pretty_markov_graph.source
    
    #my_media=self.file_loader_1.file
    #processed_image=anvil.server.call('process_image', my_media)
    download(img)
    pass

  def delete_click(self, **event_args):
    """Delete object clicked"""
    if self.down_object=='node':
      self.delete_node_click()
    elif self.down_object=='edge':
      self.delete_edge_click()

  def cooperate_click(self, **event_args):
    """This method is called when the button is clicked"""
    self.cooperate=True
    t = TextBox(placeholder="Usernames of co-modellers")
    alert(content=t, title="Enter the name of the other modellers")
    model=self.pack_model()
    
    #app_tables.open_models.add_row(user=self.user_name, name=self.model_name, content_dict=model)

  def model_name_dd_change(self, **event_args):
    user_name = self.user_name
    model_name=self.model_name_dd.selected_value
        
    row_content= anvil.server.call('load_latest_row_by_name', 
                              user=user_name, 
                              name=model_name,
                              category='markov')
    
    
    self.model_name = model_name
    self.model_version = row_content['version']
    self.model_id = row_content.get_id()
    
    versions = anvil.server.call('get_version2id_list', 
                                 user=user_name,
                                 model_name=model_name,
                                 category='markov')
    
    self.model_versions_dd.items = versions
    
    #self.model_versions_dd.selected_value = row_content['version']
    
    #print('version', versions[0])
    content= row_content['content_dict']
    
    #model_version_id = self.model_versions_dd.selected_value
    
#     for version in self.model_versions_dd.items:
#       if version[1]== model_version_id:
#         model_version_name=version[0]
#         break
   
    self.node_data = defaultdict(dict)
    self.edge_data = defaultdict(dict)
    
    self.graph_data = defaultdict(dict)
    self.node = content['nodes']                                  
    self.edge = content['edges']
    self.node_data.update(content['node_data'])
    self.edge_data.update(content['edge_data'])
    self.graph_data.update(content['graph_data'])
    
    self.fill_node_edge_dd()
    
    #self.node_dropdown.items = [(self.node[node_id]['name'], node_id) for node_id, content in self.node.items()]
    #self.edge_dropdown.items = [(self.edge[edge_id]['name'], edge_id) for edge_id, content in self.edge.items()]
    
    self.redraw_graph()
    

  def check_for_changes_tick(self, **event_args):
    """This method is called Every [interval] seconds. Does not trigger if [interval] is 0."""
    content = anvil.server.call('get_last_change', row_id=self.model_id)
    if content:
      self.node_data = defaultdict(dict)
      self.edge_data = defaultdict(dict) 
      self.graph_data = defaultdict(dict)
      
      self.node = content['nodes']                                  
      self.edge = content['edges']
      self.node_data.update(content['node_data'])
      self.edge_data.update(content['edge_data'])
      self.graph_data.update(content['graph_data'])
      
      self.fill_node_edge_dd()
      
#       self.node_dropdown.items = [(self.node[node_id]['name'], node_id) for node_id, content in self.node.items()]
#       self.edge_dropdown.items = [(self.edge[edge_id]['name'], edge_id) for edge_id, content in self.edge.items()]
#       self.filename = name
      self.redraw_graph()
      

  def new_model_btn_click(self, **event_args):
    open_form('MarkovGui')


  def save_new_version_click(self, **event_args):
    """This method is called when the button is clicked"""
    t = TextBox(placeholder="Name of this version")
    c= confirm(content=t, 
               title="Enter the name of this version of the model",
               buttons=[('OK', 'OK'), ('Cancel','Cancel')])
    if c=='OK':
      model=self.pack_model()
      self.model_version=t.text    
      
      anvil.server.call("save_new_model",
                      model=model,
                      name=self.model_name, 
                      user=self.user_name,
                      version = self.model_version,
                      category='markov')
      
      self.model_versions_dd.items = anvil.server.call('get_version2id_list', 
                                                 user=self.user_name, 
                                                 model_name=self.model_name,
                                                 category='markov')
      
      
      
      self.model_id = anvil.server.call('get_row_id', 
                                         user=self.user_name, 
                                         model_name=self.model_name,
                                         version = self.model_version,
                                          category='markov')
      
      self.model_versions_dd.selected_value = self.model_id

  def model_name_btn_click(self, **event_args):
    """This method is called when the button is clicked"""
    self.down_object = 'model'
    self.make_attrs_gui()
    self.redraw_graph()

  def model_versions_dd_change(self, **event_args):
    """This method is called when an item is selected"""
    #open_form('MarkovGui', model_id=self.model_versions_dd.selected_value)
    self.load_click(model_id = self.model_versions_dd.selected_value)

  def layout_click(self, **event_args):
    pos = anvil.server.call('get_pos', 
                                nodes=self.node, 
                                edges=self.edge, 
                                edge_data=self.edge_data, 
                                node_data=self.node_data, 
                                orientation='vertical')
    for node, xy in pos.items():
        self.node[node]['x'] = xy[0]
        self.node[node]['y'] = 400-xy[1]
    self.redraw_graph()

  def simulate_btn_click(self, **event_args):
    """This method is called when the button is clicked"""
    
    states=list(self.node.keys())
    nodes=states
    
    # create transition matrix expression (as a vector)
    p_exprs = markov.make_prob_expr(nodes=nodes, 
                                    edge_data=self.edge_data, 
                                    p='p')
    
    start_distribution = [1 if node==nodes[0] else 0 for node in nodes]
    
    defaults=markov.dict2num(self.graph_data['model_attrs'])
    #todo: chamge the dict2num so defaults can be compund expressions
    
    defaults['rest'] = -1
    
    #p_exprs=markov.insert_default_num(defaults, expr)
    p_exprs=markov.insert_distribution_nums(p_exprs)
    print('pxpr after dist', p_exprs)
    current_dist=start_distribution
    dists=start_distribution
      
    for t in range(1, 200):
      defaults['step'] = t
      t2matrix = self.call_js('math.eval', p_exprs, defaults)
      t2matrix=markov.fix_rest(t2matrix) 
      new_dist = markov.vector_matrix_mul(v=current_dist, m=t2matrix)
      dists.extend(new_dist)
      current_dist=new_dist
         
    share={}
    all_traces=[]
    for state_num, state in enumerate(states):
      share[state]=dists[state_num::len(states)]     
      
      trace = go.Scatter(x = range(len(share[state])),
                        y = share[state],
                        mode = 'lines',
                        opacity=0.5,
                        name=self.node[state]['name'])
        
      all_traces.append(trace)
      
    self.plotly_plot.data = all_traces
    
    #print('share',state, share[state])
       
#     cost = {state: self.node_data_num[state]['c'] for state in states}
#     benefit = {state: self.node_data_num[state]['b'] for state in states}
#     #print('c', cost, 'b', benefit)
    
#     cum_cost=0
#     cum_benefit=0
    
#     for state in states:
#       cost_sum = [cost[state]*s for s in share[state]]
#       benefit_sum = [benefit[state]*s for s in share[state]]
#       cum_cost = cum_cost+sum(cost_sum)
#       cum_benefit = cum_benefit+sum(benefit_sum)
#       #print('sum', cost_sum, benefit_sum)
#     print(cum_cost, cum_benefit)   

        
  def simulate_only_num_(self, **event_args):
    """This method is called when the button is clicked"""
    model=self.pack_model()
    markov.model2expr(model)
    
    states=list(self.node.keys())
    
    defaults=markov.dict2num(self.graph_data['model_attrs'])
    self.graph_data_num['model_attrs'] = defaults
    
    # ad hoc, make sure nodes have cost and benefit, and if not, assign 0
    # more general solution, all global node vars should have user defined defaults
    # should probably refactor to use get and default 0
    for state in states:
       self.node_data_num[state]['c'] = 0
       self.node_data_num[state]['b'] = 0 
      
    for node, attrs in self.node_data.items():
        for name, expr in attrs.items():
          self.node_data_num[node][name] = decision.text2num(expr, defaults=defaults)
    
    for edge, attrs in self.edge_data.items():
        for name, expr in attrs.items():
          self.edge_data_num[edge][name] = decision.text2num(expr, defaults=defaults)
    

    ematrix = defaultdict(dict)
    tmatrix = defaultdict(dict)
    column = defaultdict(dict)
    
    for edge in self.edge.keys():
      from_state, to_state = edge.split(',')
      p=self.edge_data_num[edge]['p']
      e=self.edge_data[edge]['p'] 
      tmatrix[from_state][to_state]=p
      ematrix[from_state][to_state]=e
      #column[to_state][from_state]=p

#     tmatrix=markov.fix_matrix(matrix=tmatrix, 
#                                states=self.node.keys(), 
#                                edges=self.edge.keys())
    
    ematrix=markov.fix_matrix(matrix=ematrix, 
                               states=self.node.keys(), 
                               edges=self.edge.keys())
     
    #do probabilities sum to one
#     for state in states:
#       print(tmatrix[state].values())
      
#     tmatrix = markov.valid_tmatrix(tmatrix, sum_to_one=True)
    
    
    #print(tmatrix)
    zeros = [0]*(len(states)-1)
    start_distribution = [1]
    start_distribution.extend(zeros)
    
    t2matrix=[]
    e2matrix=[]
    for state in states:
#       t2matrix.extend(tmatrix[state].values())
      e2matrix.extend(ematrix[state].values())
    
    
    #print(t2matrix)
    e2string = [str(trans_p) for trans_p in e2matrix]
    
    #e2string = ','.join(e2matrix)
    #print(e2string)
    share = markov.get_pop(states=states,
                           start_vector=start_distribution, 
                           expr=e2string, 
                           defaults=defaults, 
                           steps=300)
          
      
    trace = go.Scatter(x = range(len(share[state])),
                       y = share[state],
                       mode = 'lines',
                       opacity=0.5,
                       name=self.node[state]['name'])
      
    all_traces.append(trace)
      
    self.plotly_plot.data = all_traces
    
    #print('share',state, share[state])
       
    cost = {state: self.node_data_num[state]['c'] for state in states}
    benefit = {state: self.node_data_num[state]['b'] for state in states}
    #print('c', cost, 'b', benefit)
    
    cum_cost=0
    cum_benefit=0
    
    for state in states:
      cost_sum = [cost[state]*s for s in share[state]]
      benefit_sum = [benefit[state]*s for s in share[state]]
      cum_cost = cum_cost+sum(cost_sum)
      cum_benefit = cum_benefit+sum(benefit_sum)
      #print('sum', cost_sum, benefit_sum)
    print(cum_cost, cum_benefit)   

               
        
        
  def model_name_btn_click(self, **event_args):
    """This method is called when the button is clicked"""
    self.down_object = 'model'
    self.make_attrs_gui()
    
  def version_btn_click(self, **event_args):
    """This method is called when the button is clicked"""
    self.down_object = 'version'
    self.make_attrs_gui()
    self.redraw_graph()

  def node_btn_click(self, **event_args):
    self.down_object = 'node'
    self.down_node = self.node_dropdown.selected_value
    self.object_name.placeholder = self.node[self.down_node]['name']  
    self.make_attrs_gui()
    self.redraw_graph()
    self.draw_node(self.down_node, fill_color=color_selected)
    
  def edge_btn_click(self, **event_args):
    self.down_object = 'edge'
    self.down_edge = self.edge_dropdown.selected_value
    self.object_name.placeholder = self.edge[self.down_edge]['name']  
    self.make_attrs_gui()
    self.redraw_graph()
    self.draw_edge(self.down_edge, fill_color=color_selected)
    

  def get_last_model_btn_click(self, **event_args):
    """This method is called when the button is clicked"""
    user = anvil.users.get_user()
    last_model_id = user['last_model_id']
    self.load_click(model_id=last_model_id)

  def psa_btn_click(self, **event_args):
    states=list(self.node.keys())
    nodes=states
    sim_cost=[]
    sim_benefit=[]
    
    # create transition matrix expression (as a vector)
    p_exprs = markov.make_prob_expr(nodes=nodes, 
                                    edge_data=self.edge_data, 
                                    p='p')

    for n  in range(100):
      defaults=markov.dict2num(self.graph_data['model_attrs'])
      #todo: chamge the dict2num so defaults can be compund expressions
      
      defaults['rest'] = -1
      
      #p_exprs=markov.insert_default_num(defaults, expr)
      p_exprs=markov.insert_distribution_nums(p_exprs)

      total_cost, total_benefit=self._one_generation(p_exprs=p_exprs, 
                                                    defaults=defaults,
                                                    nodes=nodes)
      
      sim_cost.append(total_cost)
      sim_benefit.append(total_benefit)

    trace = go.Scatter(x = sim_cost,
                       y = sim_benefit,
                        mode = 'markers',
                        opacity=0.5)
        
      
    self.plotly_plot.data = trace

    
  def _one_generation(self, p_exprs, defaults, nodes):
    states=nodes
    start_distribution = [1 if node==nodes[0] else 0 for node in nodes]
    current_dist=start_distribution
    dists=start_distribution
    
    for t in range(1, 200):
        defaults['step'] = t
        t2matrix = self.call_js('math.eval', p_exprs, defaults)
        t2matrix=markov.fix_rest(t2matrix) 
        new_dist = markov.vector_matrix_mul(v=current_dist, m=t2matrix)
        dists.extend(new_dist)
        current_dist=new_dist    
          
    cost_exprs = [self.node_data[node]['c'] for node in states]
    cost_exprs = markov.insert_distribution_nums(cost_exprs)
    cost_nums = self.call_js('math.eval',cost_exprs , defaults)

    benefit_exprs = [self.node_data[node]['b'] for node in states]
    benefit_exprs = markov.insert_distribution_nums(benefit_exprs)
    benefit_nums = self.call_js('math.eval',benefit_exprs , defaults)

    share={}
    cost={}
    benefit={}
    
    for state_num, state in enumerate(states):
      share[state]=dists[state_num::len(states)]
      cost[state] = sum(share[state])*cost_nums[state_num]
      benefit[state] = sum(share[state])*benefit_nums[state_num]
    
    total_cost = sum([costs for costs in cost.values()])
    total_benefit = sum([benefits for benefits in benefit.values()])
    
    return total_cost, total_benefit
  

  def icer_name_dd_change(self, **event_args):
    user_name = self.user_name
    model_name=self.icer_name_dd.selected_value
    
    versions = anvil.server.call('get_version2id_list', 
                                 user=user_name,
                                 model_name=model_name,
                                 category='markov')
    print('v', versions)
    
    self.icer_versions_dd.items = versions

  def unpack(self, model):
    node=model['node']
    edge=model['edge']
    node_data=mode['node_data']
    edge_data=model['edge_data']
    graph_data=model['graph_data']
    return node, edge, node_data, edge_data, graph_data
  
  def _npsa(self, model, n=100, plot=True): #todo:factor out, no need for self here
    node=model['nodes']
    edge=model['edges']
    node_data=model['node_data']
    edge_data=model['edge_data']
    graph_data=model['graph_data']
    
    states=list(node.keys())
    nodes=states
    
    sim_cost=[]
    sim_benefit=[]
    
    # create transition matrix expression (as a vector)
    p_exprs = markov.make_prob_expr(nodes=nodes, 
                                    edge_data=edge_data, 
                                    p='p')

    for n  in range(100):
      defaults=markov.dict2num(graph_data['model_attrs'])
      #todo: chamge the dict2num so defaults can be compund expressions
      
      defaults['rest'] = -1
      
      #p_exprs=markov.insert_default_num(defaults, expr)
      p_exprs=markov.insert_distribution_nums(p_exprs)
  

        
      total_cost, total_benefit=self._one_generation(p_exprs=p_exprs, 
                                                     defaults=defaults,
                                                     nodes=states)
      
      sim_cost.append(total_cost)
      sim_benefit.append(total_benefit)
    return sim_cost, sim_benefit
  
  def run_icer_psa_btn_click(self,  plot=True, **event_args):
    """This method is called when the button is clicked"""
    model=self.pack_model()
    cost1, benefit1  = self._npsa(model)
    model2_id=self.icer_versions_dd.selected_value
    print(model2_id)
    model2=anvil.server.call('load_model_by_row_id' , row_id=model2_id)
    print(model2)
    
    model3=defaultdict(dict)
    model3['edges']=defaultdict(dict)
    model3['nodes']=defaultdict(dict)
    model3['edge_data']=defaultdict(dict)
    model3['node_data']=defaultdict(dict)
    model3['graph_data']=defaultdict(dict)


    model3['nodes'].update(model2['nodes'])

    model3['edges'].update(model2['edges']) # stupid name and type confusion, refactor later
    model3['node_data'].update(model2['node_data'])

    model3['edge_data'].update(model2['edge_data'])
    model3['graph_data'].update(model2['graph_data'])

    
    cost2, benefit2 = self._npsa(model3)
    icer_cost = [c[0]-c[1] for c in zip(cost1, cost2)]
    icer_benefit = [b[0]-b[1] for b in zip(benefit1, benefit2)]
    
    if plot:
      trace = go.Scatter(x = icer_cost,
                        y = icer_benefit,
                          mode = 'markers',
                          opacity=0.5)
      self.plotly_plot.data = trace
    return icer_cost, icer_benefit
  
  def acceptability_curve_btn_click(self, **event_args):
    dc, db = self.run_icer_psa_btn_click(plot=False)
    ratios = [c/b for c, b in zip(dc, db)]
    n=len(ratios)
    belows=[]
    
    x = range(0, 100000, 1000)
    for threshold in x:
      below = [ratio<threshold for ratio in ratios]
      pct = sum(below)/n
      belows.append(pct)
      
    trace1 = go.Scatter(x = x,
                       y = belows,
                       mode = 'lines',
                       opacity=0.5)
    self.plotly_plot.data = [trace1]

  def rename_btn_click(self, **event_args):
    self.object_name.visible=True
    self.object_name.focus()
    

  def del_btn_click(self, **event_args):
    self.delete_click()

  def share_click(self, **event_args):
    
    email_box = TextBox(placeholder="Type email address(es) of user to share the model with")

    c= confirm(content=email_box, 
               title="Who to share the model with?",
               buttons=[('OK', 'OK'), ('Cancel','Cancel')])
    
    if c=='OK':
      model=self.pack_model()
      
      model=self.pack_model()
      anvil.server.call("save_existing_model",
                        model=model,
                        name=self.model_name, 
                        user=self.user_name,
                        version=self.model_version,
                        model_id=self.model_id,
                        category='markov')
      
      share_with=email_box.text.split(',')
      
      for user in share_with:
        anvil.server.call("save_existing_model",
                  model=model,
                  name=self.model_name, 
                  user=user,
                  version=self.model_version,
                  model_id=self.model_id,
                  category='markov')
            
       
      users=email_box.text
      shared_with_area = TextArea(text='The model is no shared with the following user(s): '+ users)
      
      c=confirm(content=shared_with_area, 
               title='Shared model confirmed', large=True,
               buttons=[('OK', 'OK')])
        

  
# Based on https://maprantala.com/2010/05/16/measuring-distance-from-a-point-to-a-line-segment/
def lineMagnitude (x1, y1, x2, y2):
    lineMagnitude = math.sqrt(math.pow((x2 - x1), 2)+ math.pow((y2 - y1), 2))
    return lineMagnitude

#Calc minimum distance from a point and a line segment (i.e. consecutive vertices in a polyline).
def DistancePointLine (px, py, x1, y1, x2, y2):
    #http://local.wasp.uwa.edu.au/~pbourke/geometry/pointline/source.vba
    LineMag = lineMagnitude(x1, y1, x2, y2)

    if LineMag < 0.00000001:
        DistancePointLine = 9999
        return DistancePointLine

    u1 = (((px - x1) * (x2 - x1)) + ((py - y1) * (y2 - y1)))
    u = u1 / (LineMag * LineMag)

    if (u < 0.00001) or (u > 1):
        #// closest point does not fall within the line segment,
        # take the shorter distance
        #// to an endpoint
        ix = lineMagnitude(px, py, x1, y1)
        iy = lineMagnitude(px, py, x2, y2)
        if ix > iy:
            DistancePointLine = iy
        else:
            DistancePointLine = ix
    else:
        # Intersecting point is on the line, use the formula
        ix = x1 + u * (x2 - x1)
        iy = y1 + u * (y2 - y1)
        DistancePointLine = lineMagnitude(px, py, ix, iy)

    return DistancePointLine


def __str2model(model, tabs=None):
    
    rows = model.splitlines()
    
    # substitute tab with space    
    if tabs:
        indent=[4*(len(row) - len(row.lstrip(' '))) for row in rows]
    else: 
        indent=[len(row) - len(row.lstrip(' ')) for row in rows]
         
    #delete comment rows and split rows with semicolon
    newrows=[]
    for row in rows:
        if row.startswith('#'):
            row=''
        if ';' in row:
            indent=len(row)-len(row.lstrip())
            lines = row.split(';')

            for line in lines:
                newrow=' '*indent + line.strip()
                newrows.append(newrow)
        else:
            newrows.append(row)
    rows=newrows
    
    # remove empty lines
    rows = [row for row in rows if row.strip()!='']
    
    previous_indent=0
    all_nodes=[]
    all_data={}
    
    for row in rows:
        indent=len(row)-len(row.lstrip())
        row=row.strip()
        
        #subtree
        if (row.startswith('subtree')) and (indent>0):
            subtree = [node for node in all_nodes if node.startswith(row)]
            renamed = [node.replace('subtree', path) for node in subtree]
            all_nodes.extend(renamed)
            #print('hei')
            previous_indent=indent
        else:
            if indent==0:
                path=row
            elif indent > previous_indent:
                path=path+'.'+row
            elif indent < previous_indent:
                
                go_back=int((previous_indent - indent)/4)
                #print(go_back, previous_indent,  indent)
                #splitted = path.split('.')
                #path = '.'.join(splitted[0:max-go_back]) + '.' +  row
                path=path.rsplit('.',go_back+1)[0] + '.' +  row
            elif indent == previous_indent:
                path=path.rsplit('.',1)[0] + '.' + row
            previous_indent=indent
            #print(path)
            all_nodes.append(path)
            path = path.split('=')[0]
    # umbrella.sun.p=0.9
    structural_nodes=[]
    for node in all_nodes:
        if '=' in node:
            structure, data = node.split('=')
            structure=structure.strip()
            data=data.strip()
            node_id, attr = structure.rsplit('.',1)
            if node_id in all_data:
                all_data[node_id].update({attr:data})
            else:
                all_data[node_id]={}
                all_data[node_id].update({attr:data})
                
        else:
            structural_nodes.append(node)
            
    return structural_nodes, all_data
