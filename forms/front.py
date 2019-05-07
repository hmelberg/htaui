from anvil import *
import anvil.server
import anvil.facebook.auth
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.users
from TreeGui import TreeGui
from MarkovGui import MarkovGui

class front(frontTemplate):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)

    # Any code you write here will run when the form opens.

  def link_1_click(self, **event_args):
    """This method is called when the link is clicked"""
    anvil.users.login_with_form()
    

  def create_decision_tree_click(self, **event_args):
    """This method is called when the button is clicked"""
    open_form(TreeGui())

  def create_markov_click(self, **event_args):
    """This method is called when the button is clicked"""
    open_form(MarkovGui())

  def delete_click(self, **event_args):
    """This method is called when the button is clicked"""
    pass

  def button_1_click(self, **event_args):
    """This method is called when the button is clicked"""
    pass













