from ._anvil_designer import PreferencesTemplate
from anvil import *
import anvil.server
import anvil.facebook.auth
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.users

class Preferences(PreferencesTemplate):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(model, **properties)

    # Any code you write here will run when the form opens.
    
    
  node_attrs = model['node_data'].keys()
  edge_attrs = model['edge_data'].keys()
  self.tooltip_include_dd.items = node_attrs + edge_attrs
  
  def tooltip_include_dd_change(self, **event_args):
    include = self.tooltip_include_dd.items
    exclude = self.tooltip_exclude_dd.items
    exclude.append(self.tooltip_include_dd.selected_value)
    include.remove(self.tooltip_include_dd.selected_value)
    self.tooltip_exclude_dd.items = exclude
    self.tooltip_include_dd.items = include
     

  def tooltip_exclude_dd_change(self, **event_args):
    include = self.tooltip_include_dd.items
    exclude = self.tooltip_exclude_dd.items
    exclude.remove(self.tooltip_include_dd.selected_value)
    include.append(self.tooltip_include_dd.selected_value)
    self.tooltip_exclude_dd.items = exclude
    self.tooltip_include_dd.items = include


